# Repository structure: the evidence behind the layout rules and the structure score

Researched 2026-12-13. It covers the rules in `procedures/structure.md`, the "Structure" lines of `.idleflow/conventions.md`, the "First code" task, the `structure` finding in `review-conform`, and the seven dimensions of `scripts/structure.py`. Every claim carries the URL of a source that was opened on that date. Where only an abstract, a preprint or an archived copy was read, that is said.

## Summary

- **Best supported:** keeping a change inside one module, and keeping the reach of dependencies short. Both have independent measurements on several projects. Neither has a validated threshold.
- **Supported, but more weakly:** module cycles, which is why they weigh less than locality. Files in package cycles do have more bugs, but the widest study read here found package cycles the least harmful of the six structure problems it compared.
- **Not measured:** feature against layer folders, imports out of shared code, where account code goes, and "no folder before it has a file". These rest on practitioners and vendors.
- **Mixed:** one repository against several. Sources agree on what to ask; the measurements point both ways.
- **idleflow's own starting values:** every weight, scale end, cap and band in `scripts/structure.py`. No source validates any of them. Two match a tool's default (30 files in a commit, 20 entries in a folder).

Strength labels: **independent** (measured, with no product the result favours), **vendor-measured** (measured by a company the result favours), **vendor guidance** (advice without a measurement), **opinion** (a practitioner's or project's argument or example).

## 1. Rules for the layout

### One repository, unless a line must be hidden or published

Rule: recommend one repository; split on one line when some code must be hidden or public; a repository each only when the parts share nothing, release independently and belong to separate teams.

- Nx calls the choice "mostly organizational". It recommends several repositories when access control per repository is a hard requirement or teams share little code, and names internal beside public code as a usual line to split on (https://nx.dev/docs/kb/monorepo-vs-polyrepo.md). Vendor guidance; Nx sells monorepo tooling.
- Sourcegraph, whose product works across repositories, gives the same tests: release cadence, team boundaries and read access (https://sourcegraph.com/blog/monorepo-vs-polyrepo). Vendor guidance. It also says nobody has measured one organisation building the same product both ways.
- A Google study surveyed engineers who had used both and checked their answers against tool logs. One repository gave visibility, reuse and central dependency management; several gave freedom of toolchain, access control and stability (https://research.google/pubs/advantages-and-disadvantages-of-a-monolithic-codebase/, abstract only). Measured, at one company that uses a single repository.
- Hidden code forces a split only because of the host: Google's own system has file-level access lists (https://cacm.acm.org/research/why-google-stores-billions-of-lines-of-code-in-a-single-repository/), while on ordinary Git hosting the repository is the unit of permission (https://sourcegraph.com/blog/monorepo-vs-polyrepo).

What was measured after a move:

- **Segment** made 32 improvements to its shared libraries in the last year of separate services and 46 a year later (https://www.twilio.com/en-us/blog/developers/best-practices/goodbye-microservices). It also merged over 140 services into one and stopped tests making live HTTP calls, so the repository alone does not explain the gain. It had split a single repository earlier, because one broken test blocked every deploy. Its own account.
- **Block** split Cash App's services out of a monorepo when CI slowed, then moved about 450 repositories back into one after their dependencies drifted. It reports 30-minute builds becoming 10, with build fixes required before a project joined (https://engineering.block.xyz/blog/from-polyrepo-fragmentation-to-monorepo-leverage). Its own account.
- **Uber** gives no number for the gain in build efficiency it reports (https://www.uber.com/blog/go-monorepo-bazel).
- **Faros** compared 320 teams over a year: the median pull request took 19 hours to merge in monorepos and 2 hours in separate repositories. It does not conclude that monorepos are inherently slower, and points to tooling and ownership (https://www.faros.ai/blog/monorepo-vs-polyrepo-benchmark-data). Vendor-measured, across different teams; the strongest number found against the recommendation.

For agents, Sourcegraph says that a missing repository hides context and a large monorepo can overwhelm local search, and that neither outcome follows from topology alone (https://sourcegraph.com/blog/monorepo-vs-polyrepo). Vendor-measured.

**Reading:** the questions are well supported. Recommending one repository is a reasonable default, not a measured result.

### `apps/` and `packages/`, and workspace tooling only once a package is shared

- Turborepo recommends `apps/` for applications and services and `packages/` for everything else (https://turborepo.dev/docs/crafting-your-repository/structuring-a-repository). Nx describes a flat `packages/` and a grouped `apps/` plus `libs/` (https://nx.dev/docs/kb/folder-structure). Vendor guidance and convention; nothing measured.
- Vercel agrees that a single app with no shared package gains nothing from a monorepo. It disagrees on timing: "a monorepo without incremental builds and a shared cache is strictly worse than a polyrepo", so plan caching from day one or stay with separate repositories (https://vercel.com/i/monorepos-full-stack-teams). Vendor guidance; Vercel makes the caching tool.
- For a mix of languages, Vercel recommends separate repositories or a separate scope for its JavaScript tool, because the other languages need their own build tooling (same page). idleflow keeps them together, one top-level folder per part.

**Reading:** waiting for the first shared package is idleflow's own choice, to avoid unused tooling. Until then CI may run everything; revisit the rule if builds get slow.

### Feature folders by default

Rule: one folder per thing the product does, so a typical change stays in one folder.

- Parnas (1972), from two decompositions of one small program, argued for modules built around decisions that are likely to change, not processing steps (https://wstomv.win.tue.nl/edu/2ip30/references/criteria_for_modularization.pdf). Opinion with a worked example.
- Martin's Common Closure Principle: "Classes that change together are packaged together" (http://butunclebob.com/ArticleS.UncleBob.PrinciplesOfOod). Opinion.
- Angular's style guide says to organise by feature area and to avoid folders such as `components`, `directives` and `services` (https://angular.dev/style-guide). Nx says to group by business domain, not technical type (https://nx.dev/docs/kb/folder-structure). Vendor guidance.
- Fowler accepts layers at the top for smaller systems, and advises domain modules that are layered inside once a layer gets too big (https://martinfowler.com/bliki/PresentationDomainDataLayering.html). Opinion. It supports offering `layer`.
- Shopify is the main warning. Packages drawn from business names "have little relation to how the code actually runs" in many cases, and every component got a very large list of violations. It now uses domains as folders that hold smaller functional packages (https://shopify.engineering/a-packwerk-retrospective). One company's own account.

No study comparing the two was found. The support is indirect: changes that cross modules go with more defects (see Locality), and agents resolve fewer issues when the fix spans files (Multi-SWE-bench, https://arxiv.org/abs/2504.02605; SWE-bench Pro, https://arxiv.org/abs/2509.16941; both preprints by a benchmark's makers). Those count files, not folders, and harder tasks need more files anyway.

### The framework's fixed folders come first

Next.js fixes its routing folders and says it is otherwise "unopinionated" about how project files are organised (https://nextjs.org/docs/app/getting-started/project-structure). At Shopify, a `public` folder that broke the Rails layout caused confusion and duplicate folders (https://shopify.engineering/a-packwerk-retrospective). Vendor guidance plus one company's account. A fixed folder is a constraint, so the rule needs little support.

### Shared code: on the second use, and it imports no feature

- Nx: promote code into `shared` when a second domain needs it, not from the start (https://nx.dev/docs/kb/folder-structure). Vendor guidance.
- Feature-Sliced Design: a file may import only from layers strictly below its own, and Shared, the lowest, holds no business logic (https://feature-sliced.design/docs/reference/layers, https://feature-sliced.design/docs/reference/slices-segments). Opinion, in the form of a published method. It also forbids one feature importing another, which idleflow does not enforce.
- Shopify reports that its checker's clear value was "holding the line against new dependencies at the base layer" (https://shopify.engineering/a-packwerk-retrospective). This is the closest practical support. The same article says that fixing violations often made code harder to understand.

No measurement of the harm was found.

### Tests stay where they are

idleflow only records the place. Angular puts unit tests beside the code (https://angular.dev/style-guide); no source read here measures one placement against another.

### Accounts: `auth/`, `users/`, `onboarding/`

- GitLab's enforced list of modules has separate entries for `Authn`, `Authz`, `Onboarding` and `Users`, the last described as "user lifecycle and profile settings" (https://gitlab.com/gitlab-org/gitlab/-/raw/master/config/bounded_contexts.yml). The closest match found. <!-- vocab: allow -->
- Feature-Sliced Design groups login and registration together on the frontend (https://feature-sliced.design/docs/guides/examples/auth).

Both are examples, not measurements, and they differ on where registration goes. Neither says when one folder is enough: "one table with a password, one folder" is idleflow's own line.

### No folder before it has a file

Feature-Sliced Design says to add a layer only when it brings value (https://feature-sliced.design/docs/reference/layers), and Nx says not to worry about the exact structure at the start, since moving a folder is cheap (https://nx.dev/docs/kb/folder-structure). Nothing measured.

### One `check` command, and a lint that fails on a forbidden import

- Anthropic advises giving Claude something that returns pass or fail, and calls the command that runs it the single most useful line in `CLAUDE.md` (https://code.claude.com/docs/en/best-practices). Vendor guidance.
- ETH Zurich found that agents use a tool when the instruction file names it: `uv` ran 1.6 times per task when named and under 0.01 times when not (https://arxiv.org/abs/2602.11988). Independent, preprint. Naming a command gets it run; the study did not show that it raises success.
- Ready tools exist for import rules: import-linter for Python (https://import-linter.readthedocs.io/en/stable/contract_types/) and dependency-cruiser for JavaScript (https://github.com/sverweij/dependency-cruiser/blob/main/doc/rules-reference.md). OpenAI checks dependency directions with custom linters in a large repository written by agents (https://openai.com/index/harness-engineering/). One vendor's account.

Two parts are idleflow's own: making the first task prove that the lint fails on a bad import, and letting a `structure` finding in `review-conform` block a task.

## 2. The score

Each dimension gives 0 to 10 on a straight line between two ends. The weighted mean gives healthy (8 or more), watch (5 to 8) or act (below 5). Bands and straight line are idleflow's own.

| Dimension | Weight | Full marks → zero | Evidence that the signal matters | Evidence for these numbers |
|---|---|---|---|---|
| Cycles | 7.5 | 0% → 50% of files in cyclic modules | Independent; small effect at package level | None for the scale. A vendor sets 0% as the limit |
| Coupling | 10 | 20% → 50% of files reached up to 100 files, falling to 10% → 40% at 1,000 | Independent, 41 projects | That the share falls as projects grow: measured. The ends: none |
| Boundaries | 7.5 | 0% → 5% of imports | Opinion and one company's account | None |
| Locality | 10 | 80% → 20% of commits in one module | Independent, 6 projects, direct | None |
| File size | 5 | 0% → 50% of lines in files over 500 | Independent that size matters; evidence against a threshold | None. Lint defaults differ |
| Topology | 5 | 0% → 5% of imports, or a fixed 4 | Vendor guidance | None |
| Naming | 2.5 | 2% → 40% | Independent but narrow | 20 matches a tool that calls it arbitrary |

### Cycles (7.5)

Measures the share of files in modules that import each other in a circle. Any circle keeps the band from healthy.

- **For.** In four systems, components that moved between dependency cycles were more likely to be defect-prone than those that moved outside them (https://doi.org/10.1109/csmr-wcre.2014.6747180, abstract). In a study of two, components related to cycles held most of the critical defects (https://www.sintef.no/en/publications/publication/1065078/, abstract). Classes near cycles can also change more often, and a cycle's place in the package tree does not tell harmful from harmless (https://hal.science/hal-01203525, abstract). All independent, but about classes and components, not top-level folders.
- **Against a higher weight.** Mo and others studied 19 projects. Files in package cycles had more bugs on average than other files in every project, by 40% to 487%. But of the six patterns compared, "Package Cycle has the smallest impact"; an unstable interface and a file with both high fan-in and high fan-out had the largest (https://www.cs.drexel.edu/~yc349/papers/2019/tse2019.pdf, author's copy). Independent, and the closest to what idleflow measures.
- **The cap.** Structure101 fixes its limit for package-level tangles at 0%, "always considered undesirable" (https://www.sonarsource.com/structure101/docs/java/studio/content/xs/excess-complexity). Vendor guidance.

**Reading:** cycles are worth reporting, but the 19-project study does not support giving them the top weight. They had it until 2026-12-13.

### Coupling (10)

Measures the average share of files that a file depends on, directly or through others. This is the propagation cost of MacCormack, Rusnak and Baldwin.

- Mozilla's redesign cut its propagation cost from 17.35% to 2.78% (https://www.hbs.edu/ris/Publication%20Files/05-016.pdf, working paper). Independent. It shows that a redesign can move the number, not that the number predicts defects.
- The link to upkeep comes from the Decoupling Level paper. Over 41 projects, propagation cost correlated with six measures of maintenance difficulty at r = 0.53 to 0.68. The paper's own metric, Decoupling Level, did better, at −0.61 to −0.77 (https://www.cs.drexel.edu/~yc349/papers/2016/icse2016-DL.pdf, author's copy). Independent of any vendor, though the authors propose the better metric. **idleflow computes the weaker of the two.**
- The same paper warns that propagation cost falls as the number of files grows and can swing between releases known to be stable. 70% of open-source projects with over 1,000 files were below 20%, against about 48% of smaller ones.
- Across its 129 projects the median was 18%, and the 20th and 80th percentiles were 8% and 34%. With the ends for 100 files those score 10, 10 and 5.3; with the ends for 1,000 files, 7.3, 10 and 2.0. The match is loose: the paper counts all static dependencies, idleflow only imports.
- At one firm, files in the cyclic core had 3.4 times the expected bug fixes of files at the edge, across eight releases of one C++ product (Sturtevant's MIT thesis, https://dsmsuite.github.io/external/CostOfComplexityReport.pdf, a public mirror). Independent, one product. The core is itself a large cycle, so this supports Cycles too.

**Reading:** the weight is defensible. The ends follow the number of files because the paper found that the number does; their values, and the 100 and 1,000 files between which they move, are idleflow's own.

### Boundaries (7.5)

Measures imports from `shared_dir` into a feature, over all imports. Any such import keeps the band from healthy.

Support is the import rule in section 1. No study was found that ties this kind of import to defects or cost. The "modularity violation" of Mo and others is something else: files with no dependency between them that still change together (https://www.cs.drexel.edu/~yc349/papers/2019/tse2019.pdf). That supports Locality, not this dimension.

**Reading:** it checks a rule the project chose, so it is fair to score, but defect evidence does not support 7.5. The 5% end and the cap are idleflow's own.

### Locality (10)

Measures, over the newest 500 commits, the share of commits changing 2 to 30 code files that stayed in one module.

- The most direct study covers five open-source projects and one commercial one. Changes that crossed module boundaries went with defects more than changes inside a module, in every project and under every fine-grained way of drawing the modules; in the open-source projects file size was controlled for (https://cse.unl.edu/~hbagheri/publications/2015MSR.pdf). Independent. The correlations are modest, 0.20 to 0.52.
- **The same study limits the shipped measure.** Top-level packages were the one view it rejected as too coarse: in one project nearly 65% of files sat in one of them. Lower-level packages worked as well as the clustering methods. idleflow's module is the first folder below the repository or below a grouping folder, which is close to the rejected view. The script looks a folder deeper mainly when one folder holds 80% of the files.
- Hassan found that the entropy of changes predicted faults better than earlier changes did in all six systems tested. Against earlier faults, the better of his two models was significantly ahead in four of the six (https://sailresearch.github.io/sail-website/data/pdfs/ICSE2009_PredictingFaultsUsingTheComplexityOfCodeChanges.pdf). Independent, but his entropy is the scatter of all changes in a period, not whether one commit crosses a module.
- Code Maat also leaves change sets of more than 30 out of its coupling analysis by default (https://github.com/adamtornhill/code-maat).

**Reading:** this has the most direct evidence of the seven, so it weighs more than Cycles. The 80% and 20% ends, the 500 commits and the minimum of 50 are idleflow's own.

### File size (5)

Measures the share of lines in files over 500 lines.

- **Size matters.** More lines went with more defects in the co-change study above, with other factors held constant (https://cse.unl.edu/~hbagheri/publications/2015MSR.pdf).
- **No threshold was found.** El Emam and others tested class size on three systems and report "unambiguous evidence that there is no threshold effect" (https://www.ehealthinformation.ca/web/default/files/wp-files/1074.pdf, the technical report behind their 2002 journal paper). Independent.
- **Splitting may not help.** Koru and others found in ten open-source products that defects grow more slowly than size, so smaller modules have proportionally more (https://link.springer.com/article/10.1007/s10664-008-9080-x, abstract). El Emam's report disputes this kind of result as an artefact of the arithmetic. The question is open.
- **CodeScene's study is not about size.** Its 15 times more defects in low-quality code is measured on Code Health, its own score built from many code smells (https://arxiv.org/abs/2203.04374). Vendor-measured.
- **500 has company, not proof.** ESLint says there is no objective maximum, reports recommendations of 100 to 500 lines, and defaults to 300 (https://eslint.org/docs/latest/rules/max-lines).

**Reading:** a low weight is right. Treat 500 as a prompt to look, not a limit.

### Topology (5)

Lowers the score for the project's own code held in submodules, for several apps under `topology: single`, and for imports by path from one package into another.

- Turborepo's boundaries check, still experimental, reports imports of files outside the package's own folder (https://turborepo.dev/docs/reference/boundaries). Vendor guidance for the third case.
- The Pro Git book describes friction with submodules, mainly when switching branches (https://git-scm.com/book/en/v2/Git-Tools-Submodules). Opinion; no study of their cost was found.

**Reading:** a consistency check, not a predictor of defects. The fixed score of 4 and the 5% end are idleflow's own.

### Naming (2.5)

Adds the share of files under a generic name (`util`, `helpers`, `common`, `misc`, `stuff`) to half the share of entries in folders with more than 20 entries.

- **Generic names have been measured.** Over seven long-lived projects, five had a period when files with `util` in the path had at least 2.75 times the odds of being in a vulnerability fix. The odds peaked early, when few files had been fixed, and later fell below one in at least one project; the Linux kernel never showed the effect (https://arxiv.org/abs/2604.28146). Independent. The authors say that the name itself does not cause the problem.
- Go's blog advises against packages named `util`, `common` or `misc`, because the name tells the caller nothing (https://go.dev/blog/package-names). Vendor guidance.
- **Breadth has been measured for one agent, at the root only.** A study of one model on 45,769 tasks found the number of top-level folders to be the fourth strongest predictor of failure out of 54 features, after three describing the size and spread of the fix (https://drops.dagstuhl.de/storage/00lipics/lipics-vol394-esem2026/LIPIcs.ESEM.2026.3/LIPIcs.ESEM.2026.3.pdf). Independent. The authors warn that it may not carry over to other agents, and it says nothing about folders lower down.
- **20 is admitted to be arbitrary.** The linter for Feature-Sliced Design flags more than 20 slices in a group and says the number "has been set to 20 arbitrarily" (https://github.com/feature-sliced/steiger/blob/master/packages/steiger-plugin-fsd/src/excessive-slicing/README.md).

**Reading:** a low weight fits. The generic-name half has slightly more than opinion behind it.

### What the score does not claim

The script says that it scores maintainability, not how fast an agent works. The one test read is narrow: Borg and others had models refactor 5,000 single Python files from programming contests. Five mid-sized models broke healthy code 15 to 30% less often. For Claude Sonnet 4.5 and Claude Code the direction was the same, but not statistically significant on a smaller sample of 1,000 (https://arxiv.org/abs/2601.02200). Vendor-measured: two of the four authors work at CodeScene.

## 3. What a change to the score should consider

In order of how much evidence stands behind it:

1. Drop the cap for a small circle.
2. Compute Decoupling Level for Coupling instead of propagation cost.
3. Measure Locality one folder deeper when a top-level module is large.
4. Describe Boundaries and Topology as checks of the project's own rules, not as predictors of defects.

No weight has been tested against defects or cost in repositories that idleflow scored.

## 4. Looked for and not found

- A comparison of feature folders with layer folders.
- A measured account of a move from one repository to several. Segment and Block both made that move and later reversed it.
- Defect or cost data for shared code importing a feature, submodules holding a project's own code, or the place of account code.
- A study of agents that isolates folder structure, with the same code arranged two ways.
- A source for three claims made when the rules were proposed: single-file changes succeed 55–58% of the time and multi-file ones 11–25%; deeper folder trees go with higher agent success; one agent's edit of the wrong file came from a search with too many hits. None is used above.

## 5. Sources that could not be opened

- **Not read at all:** FloQast's post on its monorepos (https://www.floqast.com/engineering-blog/from-chaos-to-clarity-how-floqast-transformed-development-with-monorepos, 404), and Al-Mutawa and others on the shape of package cycles in Java (https://doi.org/10.1109/ASWEC.2014.15, no response from the repository copy). Neither is cited above.
- **Read as an Internet Archive copy:** the papers at cs.drexel.edu (certificate error) and the CACM article on Google's repository (403).
- **Read as an abstract only:** the dependency-cycle papers (paywalled, and 403 at sintef.no), Koru and others (paywalled), and Google's survey (404 for the PDF).
- **Read in another version:** Sturtevant's thesis from a mirror (404 for the file at dspace.mit.edu), and El Emam's class-size study as its technical report (403 for a copy of the journal paper).
