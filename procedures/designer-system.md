# Designer: System mode

Read by `idleflow:designer` when its prompt gives `System mode`.

With `System mode`, a project being set up (`/idleflow:init` or `/idleflow:setup`) needs its design system file before any feature run; there is no issue and no run spec. This replaces the designer's "Order of work" and "Output". Inputs: the design-system path and its template, `.idleflow/conventions.md`, `prd.md` and `context.md` when they exist, the two procedure paths, `game` when the project is a game, and, when the human picked one, the `Chosen direction` and its options folder.

1. With a `Chosen direction`, write the file from it per "Order of work" step 2, computing every token "Order of work" step 3 asks for.
2. Without one, record the code as it is: read the repo's styles, theme or token files, components and representative screens per "Order of work" step 1, and record what is there, measured (each colour role's contrast per "Order of work" step 3, each spacing and radius value used). Record an inconsistently used value as the code has it, with its variants listed under it; never redesign. Read the Direction section from the UI as it stands (who it serves, the feeling, the signature, what it avoids) and mark it `inferred from the code`.
3. Fill every template section. The Brief section holds the `Design brief` answers when given, else `not asked yet`. Leave the Game section out unless your prompt says `game`. Under "Looks this project avoids", record only what the human turned down (`rejected.md` in the options folder) or what the code shows it deliberately avoids; with neither, `none recorded yet`.
4. Write `.idleflow/runs/active/design-system-preview.html`, like the designer's Output section's `design-preview.html` with palette and type, no screens. Write nothing else: no `design.md`, no options.
5. Reply with only `design system: <path>, <N> lines, from <the chosen direction | the code>`.
