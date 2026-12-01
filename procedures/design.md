# Design handbook

Read by `idleflow:designer` before it designs and by `idleflow:review-design` before it reviews. The numbers, pairings and checklists it refers to are in `procedures/design-data.md`. The principles behind these rules, each with varied, sourced examples and when it does not apply, are the design knowledge base, `docs/research/design-knowledge.md` in the plugin (the `docs` folder beside the `procedures` folder): read the sections a decision touches before deciding it, and cite the principle a finding or a choice rests on. Its examples show a principle at work; never copy one as a look.

The rules are written for a browser UI. On a native mobile, native desktop or cross-platform stack, the data file's "Platforms other than the web" section gives the units, type, motion and component conventions that replace the web-specific ones here.

**One set of rules.** When other design skills are installed (in the skill folder in the home directory or the project's, or in an installed plugin), the repo's design system wins over them, then this handbook; a skill's rule that contradicts either is not followed, and a rule a skill adds that the design system lacks is offered to the human for the design system, never followed on its own.

A screen is designed when someone who has never seen it can tell in two seconds what it is for and what to do first, and would recognise it again tomorrow. Correct, accessible and consistent is the floor; distinct is the goal.

## 1. Decide the direction before any pixel

Write four lines before choosing a single token:

1. **Who and when.** The end user and the moment they are in: what they are doing, where, and what they need from the screen right then.
2. **Two words for the feel**, pulling in different directions so the result has tension. A word every product could claim decides nothing; do not use one.
3. **The signature.** One thing an end user would describe to a friend: a single choice in type, colour, layout or motion carried further than other products carry it. One, done fully, not five half-done.
4. **What it refuses.** The look it must not drift into (see section 9).

Every later choice is checked against these four lines. When two options both fit, pick the one a competitor would not.

**Start from the category, decide by the direction.** Before the four lines turn into tokens, reason from the product's category and its end users to a whole starting system (style, palette, type pairing, spacing scale, and what that category must avoid), as the data file's "From product category to a starting system" says. The category is only the starting point: the four lines and the design brief decide, and each part they change from the category's row is recorded in the design system with its reason.

**A chosen style stays chosen.** When the direction chooses a style, the design system records it once: the `Style:` line under Direction names it, and the "Style family" section under it holds the rule set: its type, its colour use, its space, its shape, its depth and its motion, with the reason the direction chose it. The rule set comes from `skills/ux-craft/reference/styles.md` in the plugin when that file exists and names the family; otherwise the designer writes it from the family's defining traits, one line per area. Every later screen follows that rule set as it follows the tokens, so later screens do not drift back to defaults; a screen that departs from it does so only where its spec records why.

## 2. Type carries most of the identity

- Pair two families with different characters: a display face with personality for headings, a quiet, highly legible face for text. A single family works only when its weights and widths are used as a deliberate system.
- Avoid the platform default stack as the whole identity unless the product must feel native; it signals that no one decided.
- Build sizes from a ratio (section "Type scales" in the data file), not from ad hoc pixels. Five to seven steps cover almost every product.
- Text blocks run 45 to 75 characters wide. Body line height 1.4 to 1.6; headings tighter, 1.05 to 1.25.
- Weight and size make hierarchy before colour does. If a heading needs colour to stand out, the scale is too flat.
- Load fonts with `font-display: swap`, subset them, and set fallback metrics so the layout does not jump.

## 3. Colour is a set of roles, not a swatch list

- Define roles: page, surface, raised surface, border, text, muted text, accent, accent text, and the states (info, success, warning, danger). Components use roles, never raw values.
- One dominant hue and one accent used sparingly beat an even spread of five colours. Tint the neutrals slightly toward the dominant hue so greys do not look dead.
- Contrast is measured, not eyeballed: body text at least 4.5:1 against its background, large text and UI boundaries at least 3:1 (WCAG 2.2 AA). Record the ratio next to each text role.
- Dark mode is its own set of role values, not an inversion: lower the saturation of accents, raise surfaces by lightness rather than shadow, keep text off pure white.
- Colour never carries meaning alone: pair it with a cue that does not depend on colour.
- Structure is low-contrast and content high-contrast: borders, dividers and surfaces sit close to the page, so text and the actions stand out from them.
- Use near-black and near-white, never the pure values, for text and surfaces; the neutrals carry the slight tint above.

## 4. Space, grid and layout

- One spacing scale on a 4 or 8 point base. Every margin, padding and gap comes from it.
- Group by proximity: space inside a group is clearly smaller than space between groups.
- A grid gives order; breaking it once, on purpose, gives interest. Asymmetry, overlap and generous negative space are tools, not accidents.
- Density follows the work: a screen an end user works in all day holds more per view than one they meet once. Do not average them.
- Mobile first. Breakpoints come from where the content breaks, not from device names. No horizontal scroll at any width; touch targets at least 44 by 44 points.
- Separate with space first, then a fine dividing line; a boxed card is for content that is one object an end user acts on.
- One depth technique per theme (shadow, border or surface lightness), and no shadows on dark surfaces, which lift by lightness instead.
- A container's outer padding is at least its inner padding, and a nested element's corner radius is the outer radius minus the gap between them.

## 5. Hierarchy and flow

- One primary action per view, visibly heavier than the rest. Secondary actions look secondary.
- Order the screen by the question the end user arrives with, then what they do next.
- Headings describe; buttons say what happens, naming the action and what it acts on, never a generic verb.
- Show progress and position in multi-step flows; never strand someone without a way back.

## 6. Motion explains, it does not decorate

- Animate to show cause and effect: where something came from, where it went, what changed state.
- Durations: 120 to 200 ms for small feedback, 200 to 350 ms for panels and page elements, longer only for deliberate storytelling. Ease out when entering, ease in when leaving.
- One orchestrated entrance beats scattered effects on every element.
- Plain CSS transitions cover most needs. Motion that plain transitions cannot express justifies an animation library (the data file names the usual picks); propose it through the library step, never add it silently.
- Honour `prefers-reduced-motion`: replace movement with a fade or nothing.
- **Feedback at the element.** Every result of an end user's action shows motion on the element it concerns, matching its meaning: a refusal answers on the input with a short refusal movement beside its message, a pending action turns in place into its progress and then its result, an added or removed item grows or collapses where it is so its neighbours move rather than jump.
- **Continuity between screens.** A move between screens is not a hard cut: an element both screens share moves and reshapes from its place on the first to its place on the next, and the rest arrives around it, through the platform's shared-element or view transitions or the motion library's layout animation.
- **Placement near the trigger.** A menu, popover or sheet opens from and next to the control that opened it; where the platform fixes the position, the opening motion still starts at the trigger.
- Feedback and continuity are required motion, since they explain cause and effect; the limits on decorative motion above still hold. Under reduced motion each becomes a fade or an instant change, and no meaning is lost: a refusal still shows its message.
- The spec lists, for each screen, the feedback for every state change and the transition for every way in and out: what moves, from where to where, and the token it uses, and where each menu, popover or sheet opens.

## 7. Every state is designed

For each screen, design every state, the feedback that moves it from one to the next and the transition for each way in and out (§6): empty (first use, with the action that fills it), loading (skeletons shaped like the content, not spinners everywhere), partial, error (what happened, what to do, without blame), success, and offline where it applies. For each control: default, hover, focus-visible, active, disabled, and invalid. Forms: visible labels, help text before the error, errors next to the field, input kept on failure.

## 8. Accessibility is part of the design, not a pass at the end

Semantic structure (landmarks, headings in order, real buttons and links), full keyboard use with a visible focus ring, logical focus order, labels for every input, text alternatives for meaningful images, no information in colour alone, content that survives 200 % zoom, and motion that respects the end user's settings. ARIA only where native elements cannot express it.

## 9. Signs a screen looks generic

The signs are the catalogue in `procedures/slop.md`, beside this file: the one list idleflow keeps, with the evidence for each pattern, read by the designer, the design reviewer and `/idleflow:unslopify` alike. How design uses it:

- **A pattern is a default unless the direction chooses it.** Use one only for a reason tied to the direction's two words or the subject, and write that choice into the design system, in the section it decides, with its reason and the pattern's catalogue id in parentheses. A choice recorded there, or in the run's spec for one screen, is read as chosen by every later check; one that is not recorded is read as a default.
- **Replace a default with a decision tied to the direction**, removing before adding, and never with a pattern of another look in the catalogue: trading one generated look for another is not a fix.
- **A palette is only a note** (`procedures/slop.md`, its weights): it is no reason to change a palette the direction chose, and no reason to keep one nothing chose.
- **Judge the whole by craft, not taste**, as the catalogue's verdict section says: whether the screen's choices follow from its own subject and the people it is for.

## 10. Components and libraries

- Reuse what the repo already has before adding anything; extend its components to the new tokens.
- When a project needs a component set and has none, the human chooses it through the library step, which offers shadcn/ui first as the default for a React project: its components are copied into the repo and owned there, on accessible primitives, so they take the project's tokens. A closed theme that fights custom tokens comes last (see the data file).
- How each interaction is built, with its numbers, its states and a working example, is in the UX craft skill, `skills/ux-craft/SKILL.md` in the plugin (the `skills` folder beside the `procedures` folder). A spec names the practices a screen uses as `ux-craft: <topic> — <practice>`.
- Component galleries are references for patterns and structure. Do not paste their code without checking its licence and fitting it to the tokens.
- A library is proposed through idleflow's library step with its reason and cost; the human accepts it before any task installs it.

## 11. What the design files hold

`design-brief` (one run, `procedures/design-brief.md`): the human's answers on references, feel, end users, what is fixed and what to avoid, asked before any direction is proposed and kept in the design system's Brief section.

`design-system` (lasting, shared by every run; its sections are `templates/design-system.md`, and only a project with screens people see has one, a frontend or a game, never an API or a backend): the direction's four lines, the platform it designs for, the chosen style family's rule set when the direction chose one, the tokens (type families and scale, colour roles for light and dark with contrast ratios, spacing, radius, elevation, motion durations and easing, breakpoints), the component inventory with what each is for, the libraries in use, the looks the project avoids, and for a game its art direction, HUD and menus, in-game text, feedback timing and how it reads at each screen size.

`design-options` (one run, before the design system exists): three directions for the human to choose from, each a `direction.md` (the four lines and the tokens, contrast measured) and a `preview.html` that opens from disk and shows the palette, the type pairing and the issue's main screen in light and dark, plus `rejected.md` with the human's reason for each set they turned down. The chosen one is carried into `design-system`.

`design-variants` (one run, for a component or interaction the spec leaves open): two or three versions of it behind a switcher on one `preview.html` in `design-variants/<slug>/`, which opens from disk with all CSS inline, no script and no request to another host, the switcher built from form controls and CSS, plus `variants.md` naming each version and what it decides. It is shown as `procedures/talking.md` **Showing something visual** says; the human picks one, and the pick and its reason go into the design system's Components section. This is `design-options` at the level of one component.

`design-preview` (one run): a page beside `design`, opened from disk or shown as an artifact, with the palette and its contrast, the type scale and each screen of the spec as a layout sketch at phone and desktop width; at setup or init, `design-system-preview` shows the palette and type alone.

`design` (one run): for each screen the run touches, its purpose, the layout from top to bottom on phone and desktop, the hierarchy, every state from section 7, the motion, the accessibility notes, and which tokens and components it uses. A spec is concrete enough that two implementers working in parallel build screens that look like one product. A requirement of the issue that also holds, or only holds, where no screen shows it (any output the product gives outside its screens) is listed under "Not on a screen" with that surface, so the plan carries it to the task that builds the surface.
