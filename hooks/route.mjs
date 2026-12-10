// Routing for the human's own messages (ROUTING=on in the repo's .idleflow/idleflow.conf).
//
// Each message the human sends is classified locally (scripts/route-classify.sh): the kind of work
// and its risk, and from the routing map that kind's model and effort. Every request of that turn
// in the main conversation then goes out at that route. Subagents are not touched here: idleflow
// routes the agents it spawns itself (idleflow-run.sh route).
//
// The prompt cache is kept per model, so changing the model writes the whole conversation into
// the new model's cache. A move to a stronger model is made whenever the route asks for it; a move
// to a cheaper one only when the saving over the next few turns repays that write. Effort changes
// freely. A model the human picks with /model is kept for the rest of the session, and so is the
// session's model whenever routing is off, the repo has no idleflow, or anything here fails.
// Below Claude Code 2.1.332 the requests cannot be rewritten: the mod changes nothing and says so
// once.

const MIN_VERSION = [2, 1, 332];
// The Claude Code models the tiers of config/models.conf resolve to, weakest first, as routeweights
// prints them; these until it has been read.
let FAMILIES = ['haiku', 'sonnet', 'opus', 'fable'];
// A cheaper model has to repay its cache write within this many turns. Each turn reads the cached
// conversation at the model's cache-read share of its input price (below), and the move writes it
// once at 1.25 times the new model's, so it pays when
// HORIZON * (read now * weight now - read after * weight after) >= 1.25 * weight after.
const HORIZON_TURNS = 5;
const CACHE_READ = { haiku: 0.1, sonnet: 0.05, opus: 0.05, fable: 0.025 };
// a family the table does not know yet reads its cache at the usual share
const CACHE_READ_USUAL = 0.05;
const CACHE_WRITE = 1.25;

function versionAtLeast(version, floor) {
  const parts = /^(\d+)\.(\d+)\.(\d+)/.exec(version ?? '');
  if (!parts) return false;
  for (let i = 0; i < 3; i++) {
    const a = Number(parts[i + 1]);
    if (a !== floor[i]) return a > floor[i];
  }
  return true;
}

// The family of a model id or alias, one of FAMILIES; null for any other.
function familyOf(model) {
  const m = String(model ?? '').toLowerCase();
  return FAMILIES.find((name) => m.includes(name)) ?? null;
}

// Whether a move from the model serving now to the routed one is worth making.
export function worthSwitching(from, to, weights, messageCount) {
  if (!from || !to || from === to) return false;
  const now = weights[from];
  const after = weights[to];
  if (!(now > 0) || !(after > 0)) return false;
  if (after > now) return true;
  // A conversation of one exchange has next to nothing cached to write again.
  if (messageCount <= 2) return true;
  const read = (family) => CACHE_READ[family] ?? CACHE_READ_USUAL;
  return HORIZON_TURNS * (read(from) * now - read(to) * after) >= CACHE_WRITE * after;
}

// What one session knows: kept by the module, so a reload starts it over.
function newState() {
  return {
    texts: new Map(), // turnId -> the human's text the turn answers
    turns: new Map(), // turnId -> { model, effort } decided at the turn's first step, or null
    lastDecided: null, // a continuation (no text of its own) keeps the route of the turn it goes on
    weights: null,
    sessionModel: null, // the model the human chose (at the session's start or with /model)
    humanPicked: false, // /model or /effort ran during the session: model and effort are theirs from then on
    routedModel: null, // the model the last routed turn ran on
    supported: null,
    toldOld: false,
    commandNext: false, // a slash command ran: the next main turn is its own
    confPath: null, // the repo's .idleflow/idleflow.conf, once found
    confCwd: null, // the session folder it was found from
  };
}

async function isSupported($, st) {
  if (st.supported !== null) return st.supported;
  const v = await $.session.version().catch(() => null);
  st.supported = versionAtLeast(v?.version, MIN_VERSION);
  return st.supported;
}

// Whether the repo the session works in has ROUTING=on, read from its .idleflow/idleflow.conf
// (the nearest one above the session's folder) without starting a process, so a session with
// routing off pays nothing per message. A file found is kept for that folder and read again
// each time; while none is found, or after the session moves to another folder, it is looked
// for again, so routing turned on during the session reaches the next message.
async function routingOn($, st) {
  const cwd = String(await $.session.cwd()).replace(/[\\/]+$/, '');
  if (!st.confPath || st.confCwd !== cwd) {
    st.confPath = null;
    st.confCwd = cwd;
    let dir = cwd;
    for (let i = 0; i < 40 && dir; i++) {
      const path = `${dir}/.idleflow/idleflow.conf`;
      const found = await $.fs.read(path).then(() => true, () => false);
      if (found) {
        st.confPath = path;
        break;
      }
      const up = dir.replace(/[\\/][^\\/]*$/, '');
      if (up === dir) break;
      dir = up;
    }
  }
  if (!st.confPath) return false;
  const text = await $.fs.read(st.confPath).catch(() => '');
  let on = false;
  for (const raw of String(text).split('\n')) {
    const line = raw.replace(/\r$/, '');
    if (line.startsWith('ROUTING=')) on = line.slice('ROUTING='.length) === 'on';
  }
  return on;
}

async function routeOf($, st, text) {
  if (!(await routingOn($, st))) return null;
  const env = await $.process.hookEnv();
  const root = env.CLAUDE_PLUGIN_ROOT;
  if (!root) return null;
  const cwd = await $.session.cwd();
  const ran = await $.process.run(['bash', `${root}/scripts/route-classify.sh`], {
    env,
    stdin: JSON.stringify({ prompt: text, cwd }),
    timeoutMs: 10000,
  });
  const line = ran.stdout.trim();
  if (ran.exitCode !== 0 || !line) return null;
  const route = JSON.parse(line);
  // `{}`: routing is on, and the classifier could not place the message
  if (route && typeof route === 'object' && Object.keys(route).length === 0) return UNPLACED;
  if (!st.weights) {
    // "<tier> <weight> <Claude Code model>" per tier, weakest first
    const w = await $.process.run(
      ['bash', '-c', 'source "$1/scripts/rt.sh" && idleflow_rt routeweights "$1/config/routing.conf" "$2"', 'route', root,
        st.confPath ? st.confPath.replace(/idleflow\.conf$/, 'routing.conf') : '-'],
      { env, timeoutMs: 10000 },
    );
    const table = {};
    const families = [];
    for (const row of w.stdout.split('\n')) {
      const [, n, model] = row.trim().split(/\s+/);
      if (!model || model === '-' || !(Number(n) > 0)) continue;
      const name = model.toLowerCase();
      if (!families.includes(name)) families.push(name);
      table[name] = Math.max(table[name] ?? 0, Number(n));
    }
    if (w.exitCode === 0 && families.length > 0) {
      FAMILIES = families;
      st.weights = table;
    }
  }
  if (!st.weights || !familyOf(route.model) || typeof route.effort !== 'string') return null;
  return route;
}

const UNPLACED = Symbol('unplaced');

export const register = (on) => {
  const st = newState();

  on('turn.start', async ($, e, next) => {
    if (e.agentId === undefined && e.text) st.texts.set(e.turnId, e.text);
    return next(e);
  });

  on('turn.step', async function* ($, e, next) {
    if (e.agentId !== undefined) return yield* next(e);
    let decided = st.turns.get(e.turnId);
    if (decided === undefined) {
      decided = null;
      let text;
      try {
        text = st.texts.get(e.turnId);
        st.texts.delete(e.turnId);
        const current = familyOf(await $.session.model());
        // the session's model moved without us: the human chose it
        if (st.sessionModel !== null && current !== st.sessionModel) st.humanPicked = true;
        st.sessionModel = current;
        // a slash command runs on the session's own model and effort: a command such as a feature
        // run orchestrates and decides, and is never sent down on the last message's cheap route
        const command = st.commandNext || (text !== undefined && text.trimStart().startsWith('/'));
        st.commandNext = false;
        // once the human has chosen a model or an effort, the session's own are used, unchanged
        const route = command || st.humanPicked ? null : text === undefined ? UNPLACED : await routeOf($, st, text);
        if (route === UNPLACED) {
          // a continuation, or a message the classifier cannot place: the turn goes on as the last
          // routed one did, so its cache is not dropped for a model the saving does not justify
          decided = st.lastDecided;
        } else if (route) {
          if (!(await isSupported($, st))) {
            if (!st.toldOld) {
              st.toldOld = true;
              const v = await $.session.version().catch(() => null);
              $.ui.toast(`idleflow routing needs Claude Code 2.1.332 or later (this is ${v?.version ?? 'unknown'}): your messages run on the model and effort you chose`);
            }
          } else {
            const serving = familyOf(st.routedModel ?? e.model) ?? familyOf(e.model);
            let model = serving;
            // a kind the human pinned runs where they pinned it, whatever the cache costs
            const pinned = route.pinned === true;
            if (pinned || worthSwitching(serving, familyOf(route.model), st.weights, e.messageCount)) model = familyOf(route.model);
            decided = { model, effort: route.effort };
          }
        }
      } catch {
        decided = null;
      }
      st.turns.set(e.turnId, decided);
      st.lastDecided = decided;
    }
    if (!decided) {
      st.routedModel = null; // this turn runs on the session's own model, and its cache follows it
      return yield* next(e);
    }
    const request = { ...e, effort: decided.effort };
    if (decided.model && decided.model !== familyOf(e.model)) request.model = decided.model;
    st.routedModel = decided.model;
    return yield* next(request);
  });

  // /model or /effort, typed by the human: what they pick (the one already in use included) is theirs
  on('command.run', async ($, e, next) => {
    if (e.command === 'model' || e.command === 'effort') {
      st.humanPicked = true;
      st.lastDecided = null;
    }
    st.commandNext = true;
    return next(e);
  });

  on('turn.complete', async ($, e, next) => {
    if (e.agentId === undefined) {
      st.turns.delete(e.turnId);
      st.texts.delete(e.turnId);
    }
    return next(e);
  });
};
