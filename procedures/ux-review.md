# UX review: how idleflow finds where an end user gets stuck

Read by `idleflow:review-ux`, inside a run and from `/idleflow:ux`. This review judges whether an end user can get through the app by using it; how a screen looks against its spec is the design reviewer's. Before walking, read the design knowledge base, `docs/research/design-knowledge.md` in the plugin (the `docs` folder beside the `procedures` folder), sections "Feedback and continuity", "Usability principles" and "Forms and input", and name the principle each finding breaks. A finding's fix names the practice in the UX craft skill (`skills/ux-craft/` in the plugin) that removes it, when one does.

## 1. Whose journeys

Before opening anything, work out who the end users are and what they come to do, from `journeys.md` when your prompt gives it, whose journeys come first, then `prd.md`, the issue or the run's plan, `design.md` and the app's entry points. A **journey** is one thing an end user comes to do, from where they arrive to the moment they can tell it is done. A task's review walks the journeys its change touches; an audit walks the journeys end users depend on most, including the first one a new end user takes.

Walk each journey knowing the product only from what the screen shows, never from the code, the spec or the conventions. A step clear only to someone who read the code is a finding.

## 2. Each step: the four questions

At every step, ask the four questions of the cognitive walkthrough ([NN/g](https://www.nngroup.com/articles/cognitive-walkthroughs/), [the method](https://en.wikipedia.org/wiki/Cognitive_walkthrough)):

1. Will the end user try to do the right thing here, given what they want and what the screen tells them?
2. Will they notice that the control or path for it is there?
3. Will they connect that control with what they want to do?
4. After they use it, will they see that they moved forward, or what went wrong?

A "no" is where the end user gets **stuck** (cannot go on), **confused** (cannot tell what to do or what happened) or **misled** (the screen suggests something that is not so).

## 3. Beyond the happy path

Walk each journey more than once:

- with the input an end user would actually give, wrong and unusual input included;
- with nothing there yet, with a lot there, and with the network or the service slow or failing;
- going back, reloading, leaving halfway and returning;
- at phone and desktop widths, by keyboard alone, and with the browser's zoom raised;
- across every state the journey can reach: empty, loading, error, partial, done.

Judge each against the usability heuristics ([NN/g, ten usability heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/)): the system shows its status; it speaks the end user's language; the end user can undo and leave; it is consistent within itself and with what end users know; it prevents errors before reporting them; it shows options rather than relying on memory; it serves new and practised end users; it shows only what the step needs; errors say what happened and how to recover; help is there where needed.

At every step, read the browser console and the failed network requests, and write what they held on that step's `checks_run:` line (`console: none` when empty). An error or failed request is a finding when an end user meets its effect (a step that does not respond, missing content, a wrong result), at the severity of that effect; otherwise it is recorded there and is not a finding.

## 4. A finding

A finding is a place an end user gets stuck, confused or misled; never a matter of taste, and never a code fault the correctness reviewer covers. Each has:

- the journey and the step, and the width and state it happened in;
- a screenshot of that moment;
- what the end user tried, what they saw, and why it stops, confuses or misleads them, in their terms;
- the cause in the product: the screen, the copy, the order or the missing state;
- the smallest change that removes it, in the project's own components and tokens.

Severity, after the usability severity scale ([0 to 4](https://www.cl.cam.ac.uk/teaching/1718/IntDesign/Heuristic.pdf)):

- **blocking**: an end user cannot finish the journey, or is misled into a result they did not want: something lost or sent they did not mean, or a journey shown as done that is not.
- **major**: most end users get past it only after a wrong try or a guess, or finish without being sure it worked.
- **minor**: it slows end users or makes them hesitate, and they still finish sure of the result.

## 5. Honest about what was walked

A journey or state that could not be reached because it needs something the app under review lacks is reported as not walked, with what was missing; never assumed to work. Enter nothing that could reach anyone real or any real outside system: walk only the app the review was given, with test data.
