# Design data

Search this file for what you need; do not read it whole.

Reference values for `procedures/design.md`. Starting points, not rules: the direction decides, and a value used here is recorded in the repo's design system with the reason. The product's category gives the first starting point (the next section); the platform the stack builds for decides which units and conventions apply ("Platforms other than the web").

## From product category to a starting system

Before any token, reason from what kind of product this is and who its end users are to a whole starting system, so no part of it is picked alone:

1. **Name the kind.** Place the product in one row of the table below from the issue, `prd.md`, the design brief and the end users they name. A product between two kinds takes each part from the kind its main screen serves.
2. **Name the end users' moment.** How often they come, how long they stay, what is at stake for them, and the device and setting they use it in. A product used all day leans dense and quiet; one met once, or at a high-stakes moment, leans spacious and calm.
3. **Take the whole row.** Style, palette, pairing, scale, space and shape, and motion come from the same row, with what that kind must avoid. These are where step 3 of the designer starts, not the answer.
4. **Let the direction decide.** The direction's four lines (`procedures/design.md` §1) and the design brief overrule any part of the row: a signature, a reference the human named or a refusal changes it. Record in the design system each part the direction changed and why, so a later run knows the row was a start and not a rule.
5. **Measure.** Every colour taken from the row is measured again once the system sets its own lightness, with the formula below.

| Kind of product | End users and their moment | Style to start from | Palette | Pairing | Scale | Space and shape | Motion | What this kind avoids |
|---|---|---|---|---|---|---|---|---|
| Work tools used all day: developer, analytics, operations, admin | experts on the same screens for hours, scanning and acting fast | quiet, dense, flat, borders over shadows | night console | precise, technical; terminal-native for logs and code | 1.2 | 4 point base, tight groups, sharp or soft radius | quick feedback only; frequent actions do not animate | decorative motion, marketing-sized type in the work area, colour that competes with data |
| Trust-critical services: money, health, public services, legal | anyone, often anxious or in a hurry, where a mistake costs them | calm, plain, generous, conventional controls | clinic calm, bank vault | civic, trustworthy | 1.25 | 8 point base, generous space, soft radius | standard, never delaying a result | playful type, alarming colour outside the danger state, novelty controls, hidden fees or steps |
| Reading and learning: publishing, courses, documentation, long-form | readers staying long, often on a phone | text first, editorial, chrome that recedes | ink and paper | reading-first, accessible; warm editorial | 1.25 or 1.333 | 8 point base, measure-led columns, sharp radius | almost none in the text, a single orchestrated entrance at most | lines past 75 characters, low-contrast body text, interface competing with the text |
| Consumer and community: social, hobby, personal, causes and outdoors | people at leisure, returning often, on a phone | warm, characterful, rounded, touch-first | studio pop, forest field | friendly, characterful | 1.25 | 8 point base, round radius | expressive feedback on success, restrained elsewhere | corporate neutrality with nothing of its own, notification and badge noise, engagement tricks |
| Commerce and hospitality: retail, booking, food | buyers comparing, then committing to pay | product or place first, clean, confident | market energy | elegant consumer; warm editorial for food and lifestyle | 1.25 | 8 point base, soft radius | quick, on the action the buyer takes | an accent spread past the primary action, surprises at the last step, urgency that is not true |
| Creative and expressive: studios, portfolios, events, art | visitors deciding whether they like the maker | one bold idea carried far, asymmetric, image-led | studio pop or one the direction invents | expressive, creative; calm editorial | 1.333 or 1.5 | the scale broken once on purpose | one orchestrated sequence | a template layout, a look borrowed whole from a reference |
| Energy and launch: sport, fitness, campaigns, hardware launches | visitors to persuade in seconds | loud type, strong contrast, big blocks | market energy | bold, athletic; future-facing | 1.5 | 8 point base, large gaps, sharp or pill | one entrance, motion tied to the story | motion that delays the content, claims with no proof near them |
| Games | players in play, eyes on the action | the art direction, in the design system's Game section | from the art direction | from the art direction, legible at distance | from the art direction | HUD placed by what it does (design knowledge base §10.4) | feedback timed to input (§10.1, §10.2) | UI that hides play, text too small at distance |

## Type pairings

All are open-licence families on Google Fonts. Display face first, text face second, grouped by the kind of product each suits (the table above). A row whose display face reads as a generator's fallback (the `fallback-serif` and `fallback-sans` patterns of `procedures/slop.md`) names the kind of face instead: the designer picks one of that kind for the brief, never a face a slop pattern names.

| Kind | Feel | Display | Text | Suits |
|---|---|---|---|---|
| Work tools | precise, technical | a technical grotesque | IBM Plex Sans | developer products, analytics |
| Work tools | terminal-native | IBM Plex Mono | IBM Plex Sans | CLIs, logs, infrastructure |
| Trust-critical | civic, trustworthy | Newsreader | Public Sans | government, health, finance |
| Reading and learning | reading-first, accessible | Literata | Atkinson Hyperlegible | learning, long-form, low-vision end users |
| Reading and learning | warm editorial | a warm soft-serif | Source Sans 3 | publishing, food, lifestyle |
| Consumer and community | friendly, characterful | a characterful grotesque | Figtree | consumer apps, communities |
| Commerce and hospitality | elegant consumer | DM Serif Display | DM Sans | retail, hospitality |
| Creative and expressive | calm editorial | a calm high-contrast serif | Geist | portfolios, studios, essays |
| Creative and expressive | expressive, creative | an expressive wide display | Manrope | agencies, events, art |
| Energy and launch | bold, athletic | Archivo Black | Archivo | sport, fitness, campaigns |
| Energy and launch | future-facing | Unbounded | Onest | hardware, crypto, launches |

## Design traditions

Named traditions from print, information design, wayfinding, packaging and interface history, each held together by a discipline of its own: how it orders information, what its grid and type do, and what colour is for. A direction can start from one instead of from a screen style: it names the tradition and the one discipline it takes from it, takes the type direction as a kind of face first and the named family second (all open-licence families on Google Fonts), and reads the last column as a check its review applies. Like every row in this file it is a starting point. A tradition is taken when the product's subject, the brief or its references point to it, never as the next default; once chosen, the design system records it as `Style: <the tradition> (written for this project)`, with a Style family rule set for all six areas written from its discipline, and the last column as a `never:` in its Type or Colour use line. None of these is a style in the UX craft skill's `reference/styles.md`; where a row sits near one of those styles, what it names under "What disciplines it" is what it adds beyond that style's look.

| Tradition | What disciplines it | Real example | Suits | Type direction | What turns it into a costume |
|---|---|---|---|---|---|
| Paperback house rules | A written rulebook that every book follows: paragraph indents, punctuation, capitals, small capitals and italics, references and footnotes, and folios. Covers are standardised. | Penguin Books under Jan Tschichold, 1947–1949: the Penguin Composition Rules ([1](https://en.wikipedia.org/wiki/Penguin_Composition_Rules)) | reading and learning | an old-style book serif with true small caps, used in every role on the text page: EB Garamond | the orange cover as a hero banner; the discipline is the rulebook for the text page |
| Textbook margin notes | Sidenotes, margin notes and small figures sit in the margin beside the text that refers to them, and graphics are woven into the text. Text is greyscale; colour is kept for figures. | Edward Tufte's books, and Tufte CSS on the web ([2](https://edwardtufte.github.io/tufte-css/)) | reading and learning | one book serif in two voices, italic at a smaller size in the margin: Spectral | a cream page with an empty margin; the margin must hold real notes tied to lines |
| Picture statistics | A larger quantity is shown by more pictograms of the same size, never a bigger one. Each pictogram stands for a fixed value in its chart, is drawn flat rather than in perspective, and always comes with words. | Isotype, Otto Neurath and Gerd Arntz, Vienna 1925–1934 ([3](https://en.wikipedia.org/wiki/Isotype_(picture_language))) | reading and learning, trust-critical reports | one geometric sans in a few weights: Jost | a stock icon set scaled by value (`stock-icons` in `procedures/slop.md`) |
| Field guide plates | Painted portraits rather than photographs, grouped into plates. Arrows or lines point to the field marks that identify each species: features anyone can see, not the technical ones. | Peterson Field Guides and the Peterson Identification System ([4](https://en.wikipedia.org/wiki/Peterson_Field_Guides)) | reading and learning, hobby and outdoors | a compact text serif with a real italic, a narrow bold grotesque for keys: Literata with Archivo Narrow | vintage nature texture with no field marks pointed out |
| Explanation graphics | Charts must be statistically accountable, using pictures the reader can recognise and count. The order is headline, brief description, then clearly labelled parts, and a writer's metaphor can lead to a simple visual idea. | Nigel Holmes, graphics director at Time magazine ([5](https://en.wikipedia.org/wiki/Nigel_Holmes), [6](https://visualisingdata.com/2015/11/six-questions-with-nigel-holmes/)) | reading and learning | grotesques for headlines and labels with a Times-like text serif, as in Time's redesign of that period ([7](https://eyemagazine.com/feature/article/crashing-through-the-type)): Libre Franklin with Tinos | big numbers with icons and no explanation |
| Museum labels | A fixed text hierarchy with a word count per level: intro panel 150–180, section panel 130–150, object label 50–60, group label 70–80. Tombstone-only labels are used where a longer panel carries the story. Once the hierarchy is set, it is kept. | Victoria and Albert Museum, "Writing Gallery Text at the V&A: A Ten Point Guide" ([8](https://www.vam.ac.uk/blog/wp-content/uploads/VA_Gallery-Text-Writing-Guidelines_online_Web.pdf), [9](https://www.vam.ac.uk/blog/museum-life/getting-it-write)) | reading and learning, product detail | one superfamily, humanist sans for the tombstone, its serif for the text: Alegreya Sans with Alegreya | white space and tiny grey captions (`tiny-text`); the tradition is the word count per level |
| Road signing | Colour by route category: motorway white on blue, primary white on green, other routes black on white. Mixed-case destinations. One face in two weights, the lighter for white on dark and the bolder for black on white. | Jock Kinneir and Margaret Calvert, the Transport typeface and British road signs, 1957–1963 ([10](https://en.wikipedia.org/wiki/Road_signs_in_the_United_Kingdom), [11](https://en.wikipedia.org/wiki/Transport_(typeface))) | trust-critical services | one signage grotesque in two weights, its mono for codes: Overpass, drawn from the US road-sign face ([12](https://overpassfont.org/)), with Overpass Mono | every heading made a sign panel with arrows |
| Pharmacy label | The drug name is printed large on top of the bottle. The most important facts (patient, drug, instructions) go on the upper half, in a primary area separate from the secondary one. A coloured ring per household member, and redesigned warning icons. | Deborah Adler's ClearRx for Target, 2005 ([13](https://en.wikipedia.org/wiki/ClearRx), [14](https://lemelson.mit.edu/resources/deborah-adler)) | trust-critical services, health | one sans built for legibility, regular and bold, tabular figures: Atkinson Hyperlegible Next | a clinical teal look with no primary area and no owner colour |
| Plain government service | One thing per page, with a page heading, back link and continue button on each question page. The error message is shown in red next to the field and repeated in an error summary. Colours are assigned by purpose (focus, error, links), never by hex value. | the GOV.UK Design System and Service Manual ([15](https://www.gov.uk/service-manual/design/form-structure), [16](https://design-system.service.gov.uk/patterns/question-pages/), [17](https://design-system.service.gov.uk/components/error-message/), [18](https://design-system.service.gov.uk/styles/colour/)) | trust-critical services | one plain grotesque in two weights at a large base size: Public Sans | the government header on a product that is not one (it impersonates), or five questions on one page |
| Manual page | Every entry opens with the same sections (NAME with a one-line description, SYNOPSIS, DESCRIPTION), then FILES, SEE ALSO, DIAGNOSTICS and BUGS where they apply, set by troff's man macros in proportional type, with bold, italic and small fonts for emphasis. | the Unix Programmer's Manual, Seventh Edition, 1979, typeset with troff ([19](https://plan9.io/7thEdMan/), [20](https://en.wikipedia.org/wiki/Man_page), [21](https://en.wikipedia.org/wiki/Troff)) | work tools | a text serif with bold for literal input and italic for arguments; a mono only in code examples: Source Serif 4 with Source Code Pro | monospace on everything or a fake terminal window (`mono-costume`) |
| Flight-deck checklist | Sans-serif type, lower case for running text, and no look-alike characters. An x-height of at least 0.10 inch and line spacing of at least 25–33% of type size. One or two type styles for emphasis and no long italics. Black on white or yellow. | Asaf Degani, "On the typography of flight-deck documentation", NASA CR-177605, 1992 ([22](https://ntrs.nasa.gov/citations/19930010781)) | work tools, trust-critical operations | one humanist sans with distinct I, l and 1, regular and bold only: Fira Sans | an aviation costume (cockpit dials, stencil type, hazard stripes) with small, dense, all-caps text |
| Financial terminal | A black interface. Functions are called by typed mnemonic commands that end in GO. Keys are colour-coded by role: yellow market-sector keys, red Cancel, green GO. | the Bloomberg Terminal, first released 1982 ([23](https://en.wikipedia.org/wiki/Bloomberg_Terminal)) | work tools | one superfamily, sans for labels and its mono for prices and codes: Chivo with Chivo Mono | a neon dashboard with glow and decorative charts |
| Guidebook symbols | Each entry takes as little as two lines, with symbols in place of prose. The symbols are the same in every edition and language. | the Michelin Guide ([24](https://en.wikipedia.org/wiki/Michelin_Guide)) | commerce and hospitality | a compact grotesque in regular and bold with a symbol set drawn for the product: Schibsted Grotesk | stars as decoration with no key |
| Generic packaging | Black, bold, all-lowercase Helvetica naming the plain contents, on one bright yellow ground across the range, where other generic lines used black on white. | Loblaws' No Name, 1978, by Don Watt ([25](https://en.wikipedia.org/wiki/No_Name_(brand))) | commerce and hospitality, value retail | one neo-grotesque in one bold weight, lowercase: Hanken Grotesk | ironic ugliness; the original is earnest |
| Access-to-tools catalogue | Sections of tools and books, each listed with images, review, uses, price and supplier. Set on an IBM Selectric Composer: Univers for the bulk of the text, reviews in italics, a serif for quoted books, a display face for headings. | the Whole Earth Catalog ([26](https://en.wikipedia.org/wiki/Whole_Earth_Catalog), [27](https://sites.udel.edu/anomalousbooks/?p=156), [28](https://www.lloydkahn.com/?p=390)) | consumer and community | a grotesque in the Univers manner with its italic for reviews, a book serif for quotations: Archivo with Libre Caslon Text | hippie texture over reviews with no price, supplier or reviewer behind them |
| Record sleeve | Bold colours and experimental type in mixed cases. Session photographs are tinted and cropped hard, sometimes a tiny photo overpowered by massive type. Asymmetry and negative space. | Reid Miles at Blue Note Records, 1956–1967 ([29](https://en.wikipedia.org/wiki/Album_covers_of_Blue_Note_Records), [30](https://www.udiscovermusic.com/stories/best-blue-note-album-covers/)) | creative and expressive | one condensed grotesque across its whole weight range, the much-imitated condensed-sans look ([31](https://www.allaboutjazz.com/designing-jazz-the-iconic-album-covers-of-reid-miles)): Big Shoulders | jazz clichés as collage (saxophones, smoke, halftone grain) with no photograph doing the work |
| Event mark extended | One mark (the five rings merged into "68" and the word Mexico) whose radiating parallel lines are extended to fit the format they appear on, printed in vivid colours. | Mexico 1968 Olympics, Lance Wyman with Eduardo Terrazas under Pedro Ramírez Vázquez ([34](https://en.wikipedia.org/wiki/1968_Summer_Olympics), [35](https://en.wikipedia.org/wiki/Lance_Wyman)) | energy and launch | display lettering drawn from the product's own mark, with a plain grotesque for text: Rubik | a stock multi-line display font (Monoton) as stripes, with no mark for the lines to grow from |

## Type scales

Base 16 px. Round to whole pixels; set line height per step.

| Ratio | Name | Steps (px) | Use |
|---|---|---|---|
| 1.2 | minor third | 13, 16, 19, 23, 28, 33, 40 | dense apps, dashboards |
| 1.25 | major third | 13, 16, 20, 25, 31, 39, 49 | most products |
| 1.333 | perfect fourth | 12, 16, 21, 28, 38, 50, 67 | marketing, editorial |
| 1.5 | perfect fifth | 11, 16, 24, 36, 54, 81 | posters, landing heroes |

## Colour recipes

Written in OKLCH (lightness, chroma, hue) because equal lightness steps look equal. Build the neutrals first, then the accent, then the states; check every text role's contrast with the formula below before recording it.

Grouped by the kind of product each suits. Measured contrast is for a light page at L 0.98, text at L 0.22 and muted text at L 0.48, all at the neutrals' hue and chroma (a dark-first recipe: page L 0.18, text L 0.93, muted L 0.72); "on accent" is the better of white and a near-black neutral at L 0.2 as text on an accent fill. A system that sets its own lightness measures again.

| Kind | Feel | Neutrals | Accent | Measured contrast | Notes |
|---|---|---|---|---|---|
| Work tools | night console | hue 255, chroma 0.015, dark first | electric green, L 0.82 C 0.17 H 150 | text 15.3, muted 7.6, accent on page 11.5, near-black on accent 11.0 | dark surfaces stepped by lightness |
| Trust-critical | clinic calm | hue 220, chroma 0.01 | teal, L 0.53 C 0.09 H 195 | text 16.4, muted 6.2, accent on page 4.8, white on accent 5.0 | low chroma everywhere, generous space |
| Trust-critical | bank vault | hue 250, chroma 0.01 | navy, L 0.35 C 0.08 H 260, with gold L 0.75 C 0.12 H 85 | text 16.3, muted 6.2, navy on page 10.7, white on navy 11.4; gold on page 2.1, gold on navy 5.1, near-black on gold 8.1 | gold for highlights on navy or under near-black text, never as text on the page |
| Reading and learning | ink and paper | hue 85, chroma 0.008 | deep red, L 0.52 C 0.17 H 28 | text 16.3, muted 6.2, accent on page 5.7, white on accent 6.0 | warm off-white page, near-black text |
| Consumer and community | studio pop | hue 300, chroma 0.01 | two accents at equal lightness, L 0.53, C 0.2 H 330 and C 0.1 H 180 | text 16.3, muted 6.2, accents on page 5.6 and 4.7, white on them 5.9 and 5.0 | playful; keep text neutral |
| Consumer and community | forest field | hue 130, chroma 0.012 | moss, L 0.5 C 0.1 H 140, plus ochre second accent L 0.62 C 0.12 H 75 | text 16.4, muted 6.2, moss on page 5.5, white on moss 5.8; ochre on page 3.5, near-black on ochre 4.9 | earthy, outdoors, sustainability; ochre for large text and boundaries only |
| Commerce and hospitality, Energy and launch | market energy | hue 60, chroma 0.012 | saturated orange, L 0.68 C 0.19 H 45 | text 16.3, muted 6.2, accent on page 2.9, near-black on accent 5.9 | accent only on the primary action, as a fill under near-black text, never as text |

Contrast ratio, WCAG 2.x: for each colour take the sRGB channels c in 0..1, linearise with `c <= 0.04045 ? c/12.92 : ((c+0.055)/1.055)^2.4`, luminance `L = 0.2126 R + 0.7152 G + 0.0722 B`, ratio `(L_lighter + 0.05) / (L_darker + 0.05)`. Text needs at least 4.5, large text (24 px, or 19 px bold) and UI boundaries at least 3. A short script computes it; never estimate it.

## Spacing, radius, elevation

- Spacing (px): 2, 4, 8, 12, 16, 24, 32, 48, 64, 96, 128.
- Radius sets, pick one: sharp 0 / 2 / 4; soft 4 / 8 / 12; round 8 / 16 / 24; pill 999 for chips and buttons only.
- Elevation: three levels at most. Light theme: a small, tight shadow with low opacity for raised surfaces, a larger soft one for overlays. Dark theme: raise by surface lightness, not shadow.

## Motion

| Token | Duration | Easing | Use |
|---|---|---|---|
| instant | 100 ms | linear | colour and opacity on hover |
| quick | 150 ms | cubic-bezier(0.2, 0, 0, 1) | buttons, toggles, small feedback |
| standard | 250 ms | cubic-bezier(0.2, 0, 0, 1) | panels, menus, cards |
| enter | 300 ms | cubic-bezier(0, 0, 0.2, 1) | elements arriving |
| exit | 200 ms | cubic-bezier(0.4, 0, 1, 1) | elements leaving |
| story | 500 to 900 ms | per sequence | one orchestrated entrance or scroll sequence |

Stagger list items by 30 to 60 ms, at most eight before the rest appear together.

Feedback and transitions use their own tokens, so each kind keeps one feel across the product:

| Token | Duration | Easing | Use |
|---|---|---|---|
| feedback | 150 to 200 ms | the quick curve | a change on the element an action concerns: refusal, pending to result, an item added or removed |
| transition | 250 to 400 ms | the standard curve | a move between screens, a shared element travelling from its place on one to its place on the next |
| reduced | 0 to 150 ms | linear | what feedback and transitions become under reduced motion: a fade or an instant change |

## Primary sources

The visual, animation and interaction rules of `procedures/design.md` rest on these. The designer cites from them; the design knowledge base (`docs/research/design-knowledge.md`) holds their worked examples.

- Visual restraint (contrast of structure and content, separation, depth, padding, neutrals): Refactoring UI, https://refactoringui.com/; Apple Human Interface Guidelines, Color and Layout, https://developer.apple.com/design/human-interface-guidelines/color, https://developer.apple.com/design/human-interface-guidelines/layout
- Interface details and placement: Vercel Web Interface Guidelines, https://vercel.com/design/guidelines; Rauno Freiberg, Invisible details of interaction design, https://rauno.me/craft/interaction-design; Apple Human Interface Guidelines, Menus and Popovers, https://developer.apple.com/design/human-interface-guidelines/menus, https://developer.apple.com/design/human-interface-guidelines/popovers
- Motion, feedback and continuity: Apple Human Interface Guidelines, Motion and Feedback, https://developer.apple.com/design/human-interface-guidelines/motion, https://developer.apple.com/design/human-interface-guidelines/feedback; Emil Kowalski, Great animations, https://emilkowal.ski/ui/great-animations; Carbon Design System, Motion, https://carbondesignsystem.com/elements/motion/overview/; Android, shared elements, https://developer.android.com/develop/ui/compose/animation/shared-elements; Nielsen Norman Group, The role of animation and motion in UX, https://www.nngroup.com/articles/animation-purpose-ux/, and Executing UX animations: duration and motion characteristics, https://www.nngroup.com/articles/animation-duration/

## Breakpoints

Start from content: where a line gets too long or a row too cramped. Common landing points: 480, 768, 1024, 1280, 1536 px. Check every screen at 360 and 390 px wide (small phones) and at 1440 px.

## Platforms other than the web

The rest of this file assumes markup and stylesheets in a browser. Pick the class of platform from the stack `context.md` reports (its entry points, conventions and the component library it records), or from "Stack decisions" in `.idleflow/conventions.md` when `context.md` names none. A browser UI uses the file as written; a game uses its art direction; the three classes below replace the web's units and conventions and keep the rest of the handbook (direction, roles, contrast, states, accessibility). Record the class in the design system's Direction section, so every later run designs for the same platform.

**Native mobile UI**, built with a mobile OS's own toolkit:
- **Units.** The platform's density-independent unit, never physical pixels; the spacing scale keeps its 4 or 8 base in that unit. Type sizes in the platform's scalable text unit, so the end user's text-size setting applies to every text role.
- **Type.** The platform's system face is the default for body text and controls, since it carries the OS's text-size steps and rendering; a brand face goes to headings and the signature, and scales with the setting too. Map the scale's steps onto the platform's named text styles where it has them. Every screen holds at the largest accessibility text size: it reflows, and nothing the end user needs is truncated.
- **Touch.** Targets at least 44 by 44 points on one mobile OS family's guidelines and 48 by 48 density-independent pixels on the other, with at least 8 between neighbours. Content stays inside the safe areas, clear of cut-outs, rounded corners, the status bar and the home indicator; the system's edge gestures stay free of custom ones.
- **Components.** The platform's own navigation (its tab bar, its stack with a back action, its system back gesture or button, which works on every screen), sheets, pickers, alerts, share and permission prompts; a custom component keeps the platform behaviour it replaces. Text fields set the keyboard type and autofill hint, and the focused field scrolls above the keyboard.
- **Motion.** The platform's own transitions for navigation and sheets; springs rather than fixed curves for motion a gesture drives, following the finger and interruptible at any point; the OS reduce-motion setting replaces movement with a fade. Haptics only with feedback that means something, and never when the system turns them off.
- **Colour.** Light and dark follow the system appearance; the platform's dynamic or wallpaper-derived colour is used only where the direction allows; the high-contrast setting gets its own role values.
- **Check at** the smallest and largest supported phone, landscape where the app rotates, tablet where it runs there, the largest text size, and dark appearance.

**Native desktop UI**, built with a desktop OS's own toolkit:
- **Units.** Logical pixels, scaled by the display's scale factor; images vector or supplied at every scale the OS uses, never only at 1x.
- **Type.** The system face is the default for controls and menus; the base size follows the OS default for its controls, 13 to 15 logical pixels, and honours the system text scaling. Desktop work screens take the 1.2 scale.
- **Input.** Pointer and keyboard first: every action reachable from the keyboard, the OS's standard shortcuts kept, the app's own shown beside their menu items; a context menu on secondary click; hover and visible focus on every control. Targets at least 24 by 24 pixels (WCAG 2.2, 2.5.8), larger for the primary action.
- **Window.** Resizable down to a minimum size the spec states, with content that reflows; size and position remembered; title bar, menu placement, window controls and dialog button order follow the OS the app runs on, which differs between desktop OSes; drag and drop where the content suggests it.
- **Components.** Native controls, or custom ones that behave like them; the OS's own file, print and colour dialogs; the system accent colour taken where the direction allows.
- **Motion.** Restrained and short; the OS reduce-motion setting is honoured.
- **Check at** the smallest supported window and a large display, at 100 % and 200 % scale, in light, dark and the OS's high-contrast mode, on each desktop OS the app ships for.

**Cross-platform UI frameworks**, one codebase for several platforms, whether the framework draws its own widgets or maps to each OS's native ones:
- **Adapt or brand, per part.** Navigation, the back action, system dialogs, text input, scroll physics and system type follow each platform's convention, because end users bring them from every other app; the brand carries in colour, headings, illustration and the components that are the product's own. Record in the design system which components adapt per platform and which keep one look.
- **Units.** The framework's logical unit; the spacing and type scales are mapped into it once, in the framework's theme, and widgets read tokens from that theme, never raw values.
- **Type.** The framework's text scaling tied to the OS text-size setting; rendering differs between platforms, so each is checked on its own.
- **Motion.** The framework's animation system, with each platform's standard page and sheet transitions; reduce motion is read from the OS.
- **Check on** every target platform, not one, with each platform's largest text size and dark appearance, and against the native-mobile or native-desktop list above for each.

## Rules a screenshot cannot show

What an interface must get right that a screenshot does not reveal. `scripts/ui-rules-scan.sh` reads the part of these that the source shows; the rest is judged from the code and the screens. The severity in parentheses is the one a design review gives.

- **Controls.** Every control has an accessible name; one that shows only an icon carries a text alternative (`major`).
- **Inputs.** Each input has a visible label (`major`), the input type and on-screen keyboard its value needs, and the autocomplete hint for what it holds (`minor`); paste is never blocked (`major`).
- **Media.** Images, video and embedded frames reserve their space with a width and height or an aspect ratio, so the layout does not shift when they load (`minor`).
- **Numbers.** Numbers an end user compares, in columns, tables, totals or values that change in place, use tabular figures (`minor`).
- **Typography.** Quotes, apostrophes, ellipses and dashes are the typographic characters, and a number stays on one line with its unit (`minor`).
- **Locale.** Dates, times, numbers and currency are formatted for the end user's locale by the platform's formatter, never assembled by hand (`minor`).
- **Touch.** No action is reachable only on hover (`major`); controls respond to a tap without waiting on double-tap zoom, and custom controls leave no tap highlight (`minor`).
- **Browser and theme.** The page declares its colour scheme and theme colour, so the browser's own interface and form controls follow the theme (`minor`).
- **Focus.** Every interactive element shows a focus-visible state; an outline that is removed is replaced (`major`).
- **Zoom.** The viewport lets an end user zoom (`major`).

## Checklists by screen type

- **Landing**: one promise in the first view, one primary action, proof near the claim it supports, a page that still works with images off.
- **Sign up and sign in**: the fewest fields, a visible password rule before the error, the way back and the way to the other form, errors that do not reveal which accounts exist.
- **Onboarding**: one goal per step, a visible count of steps, skip where possible, a first useful result before any setup that can wait.
- **Dashboard**: the one number or list the end user came for at the top left, comparison context for every number, empty states that say how data arrives, no chart without a question it answers.
- **List and table**: sortable headers that show the sort, a sticky header for long lists, row actions on hover and in a menu for touch, filters that show what is filtered, pagination or virtual scroll past a few hundred rows.
- **Detail**: the identity of the item first, primary action near it, related items after the main content.
- **Form and settings**: groups with headings, labels above fields, sensible defaults, save state shown, destructive actions separated and confirmed.
- **Search**: results as the end user types where cheap, the query echoed, no-result states that suggest a next step.
- **Checkout and payment**: total always visible, steps shown, nothing new at the last step, errors that keep entered data.
- **Error and empty pages**: what happened in plain words, what to do next, a way home.
- **Mobile navigation**: at most five top-level destinations, the current one marked, reachable by thumb.

## Libraries to propose

Proposed through idleflow's library step with research and the human's yes; never installed by a design agent.

| Need | First choice | Also consider | Note |
|---|---|---|---|
| timelines, scroll-linked sequences, text and SVG animation | GSAP (free for commercial use, its plugins included) | Motion for React-only projects | GSAP's licence prohibits use inside tools that let people build visual animations without code; check it if the product is such a tool |
| simple transitions | CSS transitions and `@keyframes` | View Transitions API | no dependency |
| React components owned in the repo | shadcn/ui (components copied in, built on Radix primitives, MIT) | Radix primitives directly, React Aria | style them with the design system's tokens |
| Vue or Svelte components | shadcn-vue, shadcn-svelte, Bits UI | Radix Vue | same approach as above |
| icons | Lucide | Phosphor, Tabler | one set per product, at consistent stroke widths |
| pattern references | 21st.dev | the repo's own components first | references for structure; check the licence of any code before using it |
