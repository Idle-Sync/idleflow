// Drives hooks/route.mjs through a stand-in for the mod API, for scripts/selftest.sh.
//
//   node route-mod-check.mjs <file URL of hooks/route.mjs>
//
// Prints one line per failed expectation and exits 1 when any failed. The stand-in serves one
// settings file, answers the classifier with whatever route a turn sets, and records what each
// request was sent with and how many processes the mod started.

const { register } = await import(process.argv[2]);

const hooks = {};
register((event, hook) => {
  hooks[event] = hook;
});

const CONF = '/r/.idleflow/idleflow.conf';
let conf = null; // the settings file's text; null while there is none
let route = null; // what the classifier answers this turn
let sessionModel = 'claude-opus-5-5';
let sessionEffort = 'high';
let processes = 0;
const $ = {
  fs: {
    read: async (path) => {
      if (path === CONF && conf !== null) return conf;
      throw new Error('ENOENT');
    },
  },
  process: {
    hookEnv: async () => ({ CLAUDE_PLUGIN_ROOT: '/plugin' }),
    run: async (argv) => {
      processes++;
      if (String(argv[1]).endsWith('route-classify.sh')) return { exitCode: 0, stdout: route ? JSON.stringify(route) : '{}' };
      return { exitCode: 0, stdout: 'fast 1 haiku\nstandard 20 sonnet\nfrontier 40 opus\nplanner 80 fable\n' };
    },
  },
  session: {
    model: async () => sessionModel,
    cwd: async () => '/r/sub',
    version: async () => ({ version: '2.1.333' }),
  },
  ui: { toast: () => {} },
};

let n = 0;
async function turn(text, routeNow, messageCount = 40) {
  route = routeNow;
  const turnId = `t${++n}`;
  await hooks['turn.start']($, { turnId, text }, async (e) => e);
  let sent = null;
  const step = { turnId, index: 0, model: sessionModel, effort: sessionEffort, messageCount };
  for await (const _ of hooks['turn.step']($, step, async function* (e) {
    sent = e;
    return {};
  })) {
    // the stand-in streams nothing
  }
  await hooks['turn.complete']($, { turnId }, async (e) => e);
  return sent;
}
const command = (name) => hooks['command.run']($, { command: name, args: '' }, async (e) => e);

const failures = [];
// a model is named by its family: the session's own id and the alias name the same model
const family = (m) => ['haiku', 'sonnet', 'opus', 'fable'].find((f) => String(m).includes(f)) ?? String(m);
function expect(what, sent, model, effort) {
  const got = `${family(sent?.model)}/${sent?.effort}`;
  if (got !== `${family(model)}/${effort}`) failures.push(`${what}: sent ${got}, expected ${model}/${effort}`);
}
const chat = { kind: 'chat', model: 'haiku', effort: 'low', pinned: false };
const money = { kind: 'build', model: 'opus', effort: 'high', pinned: false };

expect('no settings file', await turn('thanks', chat), 'claude-opus-5-5', 'high');
if (processes !== 0) failures.push(`no settings file: ${processes} process(es) started`);

conf = 'ROUTING=off\n';
expect('routing off', await turn('thanks', chat), 'claude-opus-5-5', 'high');
if (processes !== 0) failures.push(`routing off: ${processes} process(es) started`);

conf = 'ROUTING=on\n';
expect('routing turned on during the session', await turn('thanks', chat), 'haiku', 'low');
expect('a risky message moves up at once', await turn('fix the refund code', money), 'opus', 'high');
expect('an unplaced message keeps the last route', await turn('yes', null), 'opus', 'high');
expect('a slash command runs on the session route', await turn('/idleflow:feature add export', chat), 'claude-opus-5-5', 'high');

await command('effort');
const before = processes;
expect('after /effort the human\'s own model and effort', await turn('thanks', chat), 'claude-opus-5-5', 'high');
if (processes !== before) failures.push('after /effort: the classifier still ran');

for (const line of failures) console.log(line);
process.exit(failures.length ? 1 : 0);
