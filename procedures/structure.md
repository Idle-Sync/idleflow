# How a project's code is laid out

Read by `/idleflow:init` and `/idleflow:setup` when a project has two or more parts that deploy on their own, or accounts. The result goes into the lines under "Structure" in `.idleflow/conventions.md`; what each value means: `procedures/conventions-guide.md` §Structure.

## Decide

In a project with code, record what the code already does, citing the folders that show it, and ask only about a line the code answers two ways (no human present: leave that line `unset`). In a new one, ask in one AskUserQuestion call what the human's answers leave open (no human present: take the Recommended options).

**Where the parts live** (`topology:`), only with two or more parts that deploy on their own:
- **One repository** (`monorepo`) — one change can cross every part, and they never drift apart. Cons: everyone sees all the code, and CI must learn to run only what a change affects.
- **Split on one line** (`split`) — the part that must be public, or hidden from some contributors, gets its own repository; the rest stays together. Cons: a change across the line takes two pull requests.
- **A repository each** (`split`) — each part has its own releases and access. Cons: a change that crosses parts takes several pull requests, and shared code drifts.

Recommend the first; the second when some code must be hidden or published on its own; the third only when the parts share no code, types or API contract, release independently and belong to separate teams. On a split, also ask which part this repository holds, and write it as a line under the settings. When the whole project is one part, write `single` without asking.

**How folders are grouped** (`grouping:`):
- **By feature (Recommended)** (`feature`) — one folder per thing the product does, so a typical change stays in one folder. Cons: code two features need must be moved out by hand.
- **By layer** (`layer`) — one folder per kind of code. Pros: familiar, quick to start. Cons: most changes touch every folder.

## Rules for the result

- The framework's fixed folders come first; the grouping applies inside them.
- In one repository: `apps/` for what deploys and `packages/` for shared code when the parts share a language, else one top-level folder per part. Workspace tooling only once a package is shared; the stack research proposes it.
- `shared_dir:` is the folder for code two features or parts already use, `none` when the code shares nothing.
- `tests_in:` is where the tests already are.
- Accounts: sign-in, sign-up, password reset and sessions in `auth/`; profiles and preferences in `users/`; sign-up with approval, invites or a plan choice in `onboarding/`. When accounts are one table with a password, one folder holds it all.
- No folder before it has a file.

Write `topology:` and `grouping:`, and in a project with code also `shared_dir:` and `tests_in:`; a new project leaves those two `unset`, since its language and test runner are not chosen yet. Under the settings add, in at most three lines, each rule above that this project's plans must follow, its accounts folders included. In a new project, also write which parts deploy and what they share into `brainstorm.md` under "Structure", for the stack research.
