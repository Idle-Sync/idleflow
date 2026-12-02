# The light skills

Each command used most has a light, fast version beside it, a skill one calls directly, named after it with `-quick`: `/idleflow:design-quick`, `/idleflow:ux-quick`, `/idleflow:unslopify-quick`. `/idleflow:quick` is the light form of `/idleflow:feature` and `/idleflow:fix`. A light skill leaves out the agents, rounds and records that make the full command safe for large or risky work, and keeps what stops it from being careless. Every light skill reads this file and follows it, beside its own steps.

## Same knowledge

A light skill reads what the full command reads: `.idleflow/conventions.md`, the lessons that apply to the files it changes (`bash "$RUN" lessons <paths>`, as the `lessons` skill's **Find** says), the design system file (`bash "$RUN" path design-system`) and the design brief in it, the plugin's `docs/research/design-knowledge.md` for design questions, and the `ux-craft` skill (`${CLAUDE_PLUGIN_ROOT}/skills/ux-craft/SKILL.md`) for any screen. It is fast because it does less, not because it knows less. How it talks to the human: `${CLAUDE_PLUGIN_ROOT}/procedures/talking.md`.

## Step up

Before it changes anything, a light skill weighs whether the ask is too big or too risky for it, from the code it reads: the change spreads over many files or several areas, alters stored data or a migration, moves money, or touches sign-in, permissions or secrets. When it is, say so in one sentence with the evidence (the files or the code that show it), and ask **The full command (Recommended)** / **Keep it quick**. **The full command** names the command and starts it with the same ask; a light skill whose run is not one the full command goes on with first stops any preview it started and finishes its run (`finish done`). **Keep it quick** goes on, and the trail says why it looked risky. A light skill that builds checks again as it goes: `bash "$RUN" quick-check` after each commit, and a change that has outgrown the light way (exit 1) is offered the full command the same way, its lines as the evidence. A step-up after the light build has committed runs `bash "$RUN" blitz --leave` first: the checkout goes back to the branch the run started from, and the light commits stay on their own branch, which the run's `issue.md` then names in a line `Earlier light attempt: <branch> (read it; never merge it as it is)` before the full run goes on with this same run as `skills/quick/SKILL.md` step 2 says for **The full command**.

Every answer a light skill takes for a human who is not present, or that autopilot takes, is recorded as `procedures/talking.md` **Deciding for a human who is not there** says.

The step-up check holds in prototyping mode too: a risky change in a prototype is still offered the full path. Under `asking: autopilot` it is asked when the human named the light way for this request; otherwise autopilot takes the recommendation. With no human present, take the full command.

## The first question

Every product has a surface someone meets: a screen, a command line, an interface other code calls, a library's calls, a script's output, a conversation. Before building, ask:

- **Preview it first**: an artifact of that surface, the fastest way to get the feel of it, with nothing in the project changed;
- **Spike it**: throwaway code run in a scratch folder outside the project, to learn whether it works at all;
- **Build it**: real code on a branch of its own, which is slower.

**Preview it first** is the recommendation in prototyping mode, **Build it** outside it. A change with no surface of its own to show skips the question and builds. With no human present, take the recommendation.

## The preview by kind of change

The preview shows the surface the change touches, so the human can react to it before code exists:

| What the change touches | The preview | What it lets the human feel |
|---|---|---|
| A screen | a rendered mock at phone and desktop width, made as `/idleflow:design-quick` makes one | the look, the flow, the feedback |
| A command-line tool | a rendered terminal session: the help text, example runs with realistic output, the error messages, the verbose and machine-readable outputs | whether the commands and flags feel natural, and whether the output and errors read well |
| An interface other code calls over a network | the contract as a page: each operation with an example request and response, the error shapes, a sequence diagram of the main flow | whether it is pleasant to call and its names make sense |
| A library | its usage first: the code a caller writes, the signatures and types, the error a misuse gets | whether it reads well in a caller's code |
| A script or a data pipeline | a dry run on sample data: the input, the output as a table, a before and after diff, a flow diagram | whether the result is what was meant |
| A bot, an agent or a conversation | a scripted transcript, with the failure and off-topic turns | the tone, and where the conversation goes wrong |
| Architecture or infrastructure | a diagram of the parts and the data flow, a rough cost, and what fails when each part goes down | the shape and the cost |
| An algorithm, or whether something can work at all | a spike, not a preview | feasibility, before anything enters the repo |

Write the preview as one page that works opened from disk (inline CSS, no script, no request to another host), in the run folder, and show it as `procedures/talking.md` **Showing something visual** says: a private artifact when the session can publish one, otherwise the file's path. Sample data in a preview is invented for it and says so; it never copies real records. When the human asks for a change, change the page and show it again, until they are done.

## Artifacts first

A light skill's result is an artifact first: the preview, the design, the findings with their fixes. Nothing in the project's code changes before the human answers **Keep it as an artifact** / **Build it in the code**. In prototyping mode **Keep it as an artifact** is the recommendation; outside it, **Build it in the code** is. The build option always says plainly that it is slower, even in quick mode, because it changes files, runs the gate and checks the result, in the browser for a screen. With no human present, take the recommendation.

## The preview becomes the spec

A kept preview is never thrown away. When the human chooses to build, now or later through `/idleflow:quick` or a full command given the kept artifact's path, the approved preview becomes the acceptance criteria and the build is checked against it: each thing the preview shows is checked in the built code, by running it and comparing where it can run, and a screen at both widths. A spike never touches the project; only its findings carry forward, as notes beside the ask.

## Spike it

Make a scratch folder outside the repo (`mktemp -d`), write the throwaway code there, and run it with the inputs that decide the question. Never import from the repo by path into the spike, never write into the repo from it, and never install anything for it without the human's yes. Write what it showed to `spike.md` in the run folder: the question, what was run, the results with their timing, and the answer. Then ask **Build it** / **Stop here**.

## Guard rails

A light skill works on a branch of its own, never pushes, never touches secrets, never adds a dependency without the human's yes, never runs a repo command the human has not approved (`bash "$RUN" commands`), and shows anything visual as an artifact.

## Finishing

Before every `finish` of a light skill's run, whichever way it ends, ask the **Plugin gaps** question as `commands/feature.md` step 9 says.

## The trail

A light skill ends with: what it did, with the branch or the artifact; what it skipped; and the full command that would do the rest, with its arguments, ready to paste.

## Prototyping mode

Prototyping is for getting the feel of something before building it or putting proper time into it, so the cheapest thing that shows the idea wins: an artifact the human can react to comes before code, and code comes when the idea has earned it. A project is prototyping when `care: blitz` is in force (`bash "$RUN" modes` prints `care: blitz`), or when the human says so for the request.

- A full command that has a light version offers it first, as the recommended option, and runs it unless the human chooses the full command. When the human named the light way for this request (blitz, quick, a prototype), it runs without asking.
- In UI and UX work the artifact is the default result, and building it in the code is offered second.
- The step-up check still applies.
- Outside prototyping mode the light skills are there to call directly, and the full commands stay the default.

## MVP mode

Under `care: mvp`, a `/idleflow:feature` or `/idleflow:fix` run whose classifier found `risk: low`, `new_dependency: false` and size S or M builds the light way of `/idleflow:quick` too, as `procedures/modes.md` **MVP** says; it is not prototyping mode, so **Build it** stays the recommendation at the first question. Two rules hold it to a higher bar than a prototype:
- **Tests for the main flows.** The build adds tests for each feature's main flows: the happy path and the obvious failure. A flow with no test the build can add is an untested path on the debt list.
- **The review is required.** The correctness check runs on every MVP build, and each of its blocking findings is fixed before the change is done. A blocking finding the fix cannot clear steps the change up to the full command, as **Step up** says, with no **Keep it quick**; it never goes to the debt file. A change to a screen also gets the design review, run the same way.

Everything else an MVP build skips goes to the debt file, as in prototyping mode.
