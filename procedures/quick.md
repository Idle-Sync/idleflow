# The light skills

The most used commands each have a light, fast skill named after it with `-quick`: `/idleflow:design-quick`, `/idleflow:ux-quick`, `/idleflow:unslopify-quick`. `/idleflow:quick` is the light form of `/idleflow:feature` and `/idleflow:fix`. A light skill drops the full command's agents, rounds and records, and keeps what stops it being careless. Every light skill follows this file beside its own steps.

## Same knowledge

A light skill reads what the full command reads: `.idleflow/conventions.md`, the lessons for the files it changes (`bash "$RUN" lessons <paths>`, as the `lessons` skill's **Find** says), the design system file (`bash "$RUN" path design-system`) and its design brief, the plugin's `docs/research/design-knowledge.md` for design questions, and the `ux-craft` skill (`${CLAUDE_PLUGIN_ROOT}/skills/ux-craft/SKILL.md`) for any screen. How it talks to the human: `${CLAUDE_PLUGIN_ROOT}/procedures/talking.md`.

## Step up

Before changing anything, weigh from the code whether the ask is too big or risky for the light way: the change spreads over many files or several areas, alters stored data or a migration, moves money, or touches sign-in, permissions or secrets. When it is, say so in one sentence with the evidence (the files or code that show it), and ask **The full command (Recommended)** / **Keep it quick**.

- **The full command** names the command and starts it with the same ask. A light skill whose run the full command does not go on with first stops any preview it started and finishes its run (`finish done`).
- **Keep it quick** goes on, and the trail says why it looked risky.
- A light skill that builds runs `bash "$RUN" quick-check` after each commit; a change that has outgrown the light way (exit 1) is offered the full command the same way, with its lines as the evidence.
- A step-up after the light build has committed runs `bash "$RUN" blitz --leave` first: the checkout returns to the run's starting branch and the light commits stay on their own branch. The run's `issue.md` then names it in a line `Earlier light attempt: <branch> (read it; never merge it as it is)`, and the full run goes on with this same run as `skills/quick/SKILL.md` step 2 says for **The full command**.

Every answer a light skill takes for an absent human, or that autopilot takes, is recorded as `procedures/talking.md` **Deciding for a human who is not there** says.

The step-up check holds in prototyping mode too. Under `asking: autopilot` it is asked when the human named the light way for this request; otherwise autopilot takes the recommendation. With no human present, take the full command.

## The first question

Every product has a surface someone meets: a screen, a command line, an interface other code calls, a library's calls, a script's output, a conversation. Before building, ask:

- **Preview it first**: an artifact of that surface, with nothing in the project changed;
- **Spike it**: throwaway code run in a scratch folder outside the project, to learn whether it works at all;
- **Build it**: real code on a branch of its own, which is slower.

Recommend **Preview it first** in prototyping mode, **Build it** outside it. A change with no surface of its own skips the question and builds. With no human present, take the recommendation.

## The preview by kind of change

The preview shows the surface the change touches, before code exists:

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

Write the preview as one page that works opened from disk (inline CSS, no script, no request to another host), in the run folder, and show it as `procedures/talking.md` **Showing something visual** says: a private artifact when the session can publish one, otherwise the file's path. Sample data is invented and says so; never copy real records. On each requested change, change the page and show it again, until the human is done.

## Artifacts first

A light skill's result is an artifact first: the preview, the design, the findings with their fixes. No project code changes before the human answers **Keep it as an artifact** / **Build it in the code**. Recommend **Keep it as an artifact** in prototyping mode, **Build it in the code** outside it. The build option always says plainly that it is slower, even in quick mode: it changes files, runs the gate and checks the result, in the browser for a screen. With no human present, take the recommendation.

## The preview becomes the spec

A kept preview is never thrown away. When the human chooses to build, now or later through `/idleflow:quick` or a full command given the kept artifact's path, the approved preview becomes the acceptance criteria: each thing it shows is checked in the built code, by running it and comparing where it can run, and a screen at both widths. A spike never touches the project; only its findings carry forward, as notes beside the ask.

## Spike it

Make a scratch folder outside the repo (`mktemp -d`), write the throwaway code there, and run it with the inputs that decide the question. Never import from the repo by path, never write into the repo from it, and never install anything for it without the human's yes. Write `spike.md` in the run folder: the question, what was run, the results with their timing, and the answer. Then ask **Build it** / **Stop here**.

## Guard rails

A light skill works on a branch of its own, never pushes, never touches secrets, never adds a dependency without the human's yes, never runs a repo command the human has not approved (`bash "$RUN" commands`), and shows anything visual as an artifact.

## Finishing

Before every `finish` of a light skill's run, however it ends, ask the **Plugin gaps** question as `commands/feature.md` step 9 (`procedures/feature-9-retro.md`) says.

## The trail

A light skill ends with: what it did, with the branch or the artifact; what it skipped; and the full command that would do the rest, with its arguments, ready to paste.

## Prototyping mode

A project is prototyping when `care: blitz` is in force (`bash "$RUN" modes` prints `care: blitz`), or when the human says so for the request. The cheapest thing that shows the idea wins: an artifact before code.

- A full command with a light version offers it first, as the recommended option, and runs it unless the human chooses the full command. When the human named the light way for this request (blitz, quick, a prototype), it runs without asking.
- In UI and UX work the artifact is the default result; building it in the code is offered second.
- The step-up check still applies.
- Outside prototyping mode the light skills are called directly, and the full commands stay the default.

## MVP mode

Under `care: mvp`, a `/idleflow:feature` or `/idleflow:fix` run whose classifier found `risk: low`, `new_dependency: false` and size S or M builds the light way of `/idleflow:quick`, as `procedures/modes.md` **MVP** says. It is not prototyping mode: **Build it** stays the recommendation at the first question. Two extra rules:
- **Tests for the main flows.** The build adds tests for each feature's main flows: the happy path and the obvious failure. A flow with no test the build can add is an untested path on the debt list.
- **The review is required.** The correctness check runs on every MVP build, and each blocking finding is fixed before the change is done. A blocking finding the fix cannot clear steps the change up to the full command, as **Step up** says, with no **Keep it quick**; it never goes to the debt file. A change to a screen also gets the design review, run the same way.

Everything else an MVP build skips goes to the debt file, as in prototyping mode.
