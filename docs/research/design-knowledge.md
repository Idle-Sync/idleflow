# Design knowledge base

Research date: 2026-11-30

These principles change slowly, but the sources behind them do change. When this date is more than a year old, fetch the sources again and check that each one still says what is cited here.

## Method

Sources were chosen for authority and first-hand standing: published design systems from the organisations that run them (Apple, Google's Material team, GOV.UK, IBM Carbon, Atlassian, Shopify), W3C standards and the WAI-ARIA Authoring Practices, research groups that run their own studies (Nielsen Norman Group, Baymard Institute), named practitioners writing about their own craft (Matthew Butterick, Anthony Hobday, Adam Wathan and Steve Schoger, Emil Kowalski, Rauno Freiberg, Vercel's design team), and for games, the designers and researchers who did the work (Steve Swink, Martin Jonasson and Petri Purho, Celia Hodent, Microsoft's Xbox accessibility team, the Game Accessibility Guidelines group, and the Chalmers thesis written with EA DICE). Blog summaries of these sources were not used.

Every URL below was fetched on 2026-11-30 and read to confirm that it makes the claim attributed to it. Apple's guideline pages render with JavaScript, so they were read through the documentation data feed for the same page; the page URL is cited. The Material Design site (m3.material.io) serves no readable text to a fetcher, so Material guidance is cited from Google's Android developer documentation and the Material Components documentation, which state the same system. Sources that could not be reached were left out. All wording is paraphrased; numbers are given as the source states them.

Examples under "Seen in" illustrate a principle across different kinds of product. They are not templates: two products can follow the same principle and look nothing alike.

## 1. Type

### 1.1 Size body text for the reading distance and the platform
- **Principle**: Set body text large enough to read comfortably at the distance the device is used from, and never go below the platform's stated minimum. Thin weights need more size to stay legible.
- **Why**: Text that is hard to read slows every task on the screen, and the right size differs between a phone in the hand, a laptop on a desk and a television across a room.
- **Seen in**: a government service web page that sets body copy at 19px on all screens; an iPhone app using the 17pt default body style with nothing below 11pt; a console game whose menu text is at least 26px tall at 1080p because players sit on a sofa several metres away.
- **Not when**: dense secondary text such as table captions or timestamps can sit below body size, but not below the platform minimum. Making every piece of text large flattens the hierarchy just as badly as making it small.
- **Sources**: https://practicaltypography.com/summary-of-key-rules.html, https://developer.apple.com/design/human-interface-guidelines/typography, https://design-system.service.gov.uk/styles/type-scale/, https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101, https://anthonyhobday.com/sideprojects/saferules/

### 1.2 Keep running text to a readable line length
- **Principle**: Lines of prose should hold roughly 45 to 90 characters; around 70 is a common target. Measure in characters, not in pixels, and check it at every screen width.
- **Why**: On long lines the eye loses its place when it returns to the start of the next line; very short lines break phrases apart.
- **Seen in**: a news article page that caps its text column while images span wider; a desktop app's settings pane where help paragraphs wrap well before the window edge; a game dialogue box that wraps at no more than 80 characters, or 40 for Chinese, Japanese or Korean.
- **Not when**: short UI labels, table cells and code are not prose and follow their own constraints. Responsive layouts often break this rule on wide screens, so check it rather than assume it.
- **Sources**: https://practicaltypography.com/line-length.html, https://anthonyhobday.com/sideprojects/saferules/, https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101

### 1.3 Build hierarchy with few typefaces and a small set of styles
- **Principle**: Use one or two typefaces and a short list of named text styles, and make the hierarchy from size, weight and colour. Around three clear size levels covers most screens.
- **Why**: Each extra face or style adds noise and makes it harder to tell what matters; a short list also keeps parallel screens consistent.
- **Seen in**: a desktop analytics tool that uses one family in three weights for headings, labels and body; an Android app that adopts five of Material's fifteen default type roles and drops the rest; an editorial site that pairs a display face for headlines with a text face for articles.
- **Not when**: a game title screen or a campaign page may use a stylised display face, but players and readers should still get a plain face for running text, and a game that uses a stylised font should offer a plain option. Product screens and long reading may need different styles: Carbon keeps compact, fixed-size type for product work and larger, responsive type for editorial pages.
- **Sources**: https://carbondesignsystem.com/elements/typography/overview/, https://developer.apple.com/design/human-interface-guidelines/typography, https://anthonyhobday.com/sideprojects/saferules/, https://www.nngroup.com/articles/visual-hierarchy-ux-definition/, https://developer.android.com/develop/ui/compose/designsystems/material3, https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101

### 1.4 Let people resize text without breaking the layout
- **Principle**: Use the platform's scalable text styles and design layouts that grow with the text: rows get taller, side-by-side items stack, and nothing important is truncated. Never disable browser or pinch zoom, and let web content reflow to one column at 320 CSS pixels.
- **Why**: Many people change text size for comfort or need; a layout that clips or overlaps at larger sizes excludes them.
- **Seen in**: an iOS mail list whose rows grow taller and stack metadata under the subject at accessibility sizes; a console game that lets players scale text to 200 percent of the default without scrolling in two directions; a web app that still works at 400 percent browser zoom.
- **Not when**: some chrome, such as tab bar titles, can stay at a fixed size while content grows. Do not scale decoration along with text if it crowds out content.
- **Sources**: https://developer.apple.com/design/human-interface-guidelines/typography, https://developer.apple.com/design/human-interface-guidelines/layout, https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101, https://www.w3.org/WAI/WCAG22/Understanding/reflow.html, https://vercel.com/design/guidelines

### 1.5 Tune line spacing and tracking to size and length
- **Principle**: Give body text line spacing of about 120 to 145 percent of its size, more for long passages; tighten spacing and letter spacing as text gets larger and loosen them as it gets smaller.
- **Why**: Large headings look loose with body spacing, and small text crowds without extra room; long passages need room for the eye to track lines.
- **Seen in**: a reading app that uses loose leading for chapters and tight leading for list rows; a marketing page whose large headline has reduced letter spacing; a game's quest log that sets at least 1.5 line spacing in multi-line blocks.
- **Not when**: tight leading suits one- and two-line rows, but Apple advises against it for three or more lines.
- **Sources**: https://practicaltypography.com/summary-of-key-rules.html, https://anthonyhobday.com/sideprojects/saferules/, https://developer.apple.com/design/human-interface-guidelines/typography, https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101

### 1.6 Get the typographic details right
- **Principle**: Use curly quotes, the real ellipsis character, tabular figures where numbers are compared, and non-breaking spaces between a number and its unit. Use bold and italic sparingly and never together; keep all caps to less than a line.
- **Why**: These small errors read as carelessness, and in data they cause real misreads when columns of digits do not line up.
- **Seen in**: a pricing table that uses tabular figures so totals align; a file manager that keeps "10 MB" on one line; a game menu that uses short all-caps tab names but sentence case for descriptions.
- **Not when**: code and input fields should show exactly what the end user typed, straight quotes included.
- **Sources**: https://practicaltypography.com/summary-of-key-rules.html, https://vercel.com/design/guidelines, https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101

## 2. Colour and contrast

### 2.1 Meet contrast minimums for text, controls and their states
- **Principle**: Text needs at least 4.5:1 contrast with its background, large text (about 24px, or about 18.5px bold) at least 3:1, and the visible parts of controls, their states and meaningful graphics at least 3:1 against what is next to them.
- **Why**: Low contrast makes text and controls disappear for people with low vision, on glossy screens and in sunlight.
- **Seen in**: a form whose input borders are dark enough to find the field without the label; a toggle whose off state is still visible against the page; a line chart whose data line stands out from the grid behind it.
- **Not when**: disabled controls, pure decoration and logos are exempt. Do not borrow the disabled look to make an active control "subtle".
- **Sources**: https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html, https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html, https://carbondesignsystem.com/elements/color/overview/, https://atlassian.design/foundations/color

### 2.2 Never let colour be the only signal
- **Principle**: Whatever colour communicates, such as state, error, selection, link or category, must also be shown by text, shape, icon, pattern or position.
- **Why**: Colour-blind end users, monochrome displays and bright light all remove colour, and colour meanings differ between cultures.
- **Seen in**: a stock app that shows a sign and an arrow beside the red or green change; a form that marks errors with an icon and a message, not red text alone; a team game that gives each side a distinct marker shape as well as a colour.
- **Not when**: colour can still lead; this rule only forbids it from being alone.
- **Sources**: https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html, https://developer.apple.com/design/human-interface-guidelines/color, https://atlassian.design/foundations/color, https://gameaccessibilityguidelines.com/full-list/

### 2.3 Assign colour by role, not by value
- **Principle**: Name colours by their job (surface, text, border, primary action, danger, focus) and apply them through tokens, using each foreground role on its matching background role.
- **Why**: Roles keep meaning stable when themes change and stop a colour being used where it fails contrast.
- **Seen in**: Atlassian's tokens, named for property, role and state; Material's on-primary text placed on primary containers so the pair always contrasts; GOV.UK's functional colour function that keeps services current when the palette changes.
- **Not when**: one-off illustration and marketing art need not be forced into UI roles. Do not create a new token for every component.
- **Sources**: https://atlassian.design/foundations/color, https://developer.android.com/develop/ui/compose/designsystems/material3, https://design-system.service.gov.uk/styles/colour/, https://developer.apple.com/design/human-interface-guidelines/color

### 2.4 Keep each colour's meaning consistent and reserve signal colours
- **Principle**: Once a colour means something, such as interactive, danger or focus, do not reuse it for something else.
- **Why**: People learn a colour's meaning quickly; reuse makes them doubt every instance.
- **Seen in**: a web app whose link colour never appears on plain text; a government site that uses its focus colour only for the focused element; a desktop app whose selected state and focus ring look different so keyboard end users can tell them apart.
- **Not when**: meaning is cultural; in some markets red marks a rise in price, so check the audience rather than assume.
- **Sources**: https://developer.apple.com/design/human-interface-guidelines/color, https://design-system.service.gov.uk/styles/colour/, https://atlassian.design/foundations/color

### 2.5 Let neutrals carry most of the interface
- **Principle**: Most of a working interface is neutral; colour is kept for primary actions, state and the few things that need attention. Define the shades up front, including more greys than seems necessary, with distinct brightness steps, rather than generating near-duplicates on the fly.
- **Why**: Colour only draws the eye when it is scarce.
- **Seen in**: a code editor where greys dominate and colour marks errors and changed lines; a project tool where one action colour leads and secondary actions are grey; a shooter's HUD where colour is kept for health and threats.
- **Not when**: brand-led pages, children's products and celebratory moments may use colour more freely, as long as signal colours stay distinct.
- **Sources**: https://carbondesignsystem.com/elements/color/overview/, https://www.refactoringui.com/previews/building-your-color-palette, https://atlassian.design/foundations/color, https://anthonyhobday.com/sideprojects/saferules/

### 2.6 Design every colour for light, dark and high-contrast settings
- **Principle**: Give each colour a light, a dark and an increased-contrast value, and test them on different displays and in different light.
- **Why**: People switch appearance modes and contrast settings, and a colour that works in one context can fail in another.
- **Seen in**: an iPad app that provides light, dark and increased-contrast variants for each custom colour; Carbon's two light and two dark themes mapped from the same tokens; a game that offers a high-contrast text option.
- **Not when**: a product that ships only one mode still needs contrast options; Apple asks for both light and dark values even then.
- **Sources**: https://developer.apple.com/design/human-interface-guidelines/color, https://carbondesignsystem.com/elements/color/overview/, https://atlassian.design/foundations/color, https://gameaccessibilityguidelines.com/full-list/

## 3. Space, layout and hierarchy

### 3.1 Group by proximity
- **Principle**: Put related things close together and unrelated things further apart, so grouping is visible before anything is read.
- **Why**: People see nearby items as belonging together; space that contradicts meaning makes a screen hard to parse.
- **Seen in**: a checkout page where each address field sits tight to its label and sections are separated by larger gaps; a phone settings screen with grouped rows; a game inventory where equipped items are grouped apart from the backpack.
- **Not when**: equal spacing for items that really are equal, such as rows in a list, is correct.
- **Sources**: https://lawsofux.com/law-of-proximity/, https://atlassian.design/foundations/spacing, https://developer.apple.com/design/human-interface-guidelines/layout

### 3.2 Take spacing from a scale
- **Principle**: Choose spacing from a small set of related values rather than typing arbitrary numbers, and match the size of the step to the size of the relationship.
- **Why**: A scale makes spacing consistent across screens and people, and keeps the difference between "related" and "separate" readable.
- **Seen in**: Atlassian's scale built on an 8px base, with small steps for inside components and large ones for page layout; a mobile banking app whose card padding and section gaps come from the same scale; a desktop tool that uses a denser part of the same scale for toolbars.
- **Not when**: optical alignment sometimes needs a nudge off the scale, such as an icon that looks off-centre when it is mathematically centred.
- **Sources**: https://atlassian.design/foundations/spacing, https://anthonyhobday.com/sideprojects/saferules/

### 3.3 Give each screen one focal point and order by importance
- **Principle**: Decide what matters most on each screen, make it the most prominent element, and place it where people start looking; limit large or loud elements to one or two.
- **Why**: When several things compete, people do not know where to start; the squint test shows quickly what dominates.
- **Seen in**: a booking site where the search form outweighs promotions; a phone camera app where the shutter is the dominant control; a strategy game's turn screen where "End turn" is the most prominent action.
- **Not when**: dashboards for monitoring may need several equal panels; there, make the alert state the focal point instead.
- **Sources**: https://www.nngroup.com/articles/visual-hierarchy-ux-definition/, https://developer.apple.com/design/human-interface-guidelines/layout, https://atlassian.design/foundations/elevation

### 3.4 Align everything to something
- **Principle**: Every element should share an edge, centre, baseline or grid line with something else; use optical alignment where the maths looks wrong.
- **Why**: Alignment makes a screen scannable and makes related items read as related; near-misses look like mistakes.
- **Seen in**: a settings page where labels and controls share a column edge; an article page where captions align to the text column; a game's stat screen where numbers align on the right so they compare.
- **Not when**: a play triangle or an arrow often needs to sit off mathematical centre to look centred.
- **Sources**: https://anthonyhobday.com/sideprojects/saferules/, https://vercel.com/design/guidelines, https://developer.apple.com/design/human-interface-guidelines/layout

### 3.5 Lay out for the space available, not the device
- **Principle**: Adapt layout to the actual width, height, text size and safe areas, and keep the same functions at every size, changing only how they are arranged.
- **Why**: Windows resize, phones rotate, notches and system bars cover edges, and people zoom; layouts tied to one device break on the next.
- **Seen in**: an iPad app that turns a tab bar into a sidebar in wide windows; a web app checked on phone, laptop and ultra-wide screens; a mobile game whose menus stay usable at several aspect ratios without covering the game.
- **Not when**: maps, data tables and games may need two-dimensional scrolling for the part that needs it, but the surrounding controls must still reflow.
- **Sources**: https://developer.apple.com/design/human-interface-guidelines/layout, https://developer.apple.com/design/human-interface-guidelines/designing-for-games, https://www.w3.org/WAI/WCAG22/Understanding/reflow.html, https://vercel.com/design/guidelines

### 3.6 Separate with space and contrast before lines
- **Principle**: Use space, a background change or a light shadow to separate regions before adding borders, and avoid stacking two hard dividers side by side.
- **Why**: Many borders make a screen busy and cut it into boxes that compete with content.
- **Seen in**: a mail app that separates list and reading pane with a background tone rather than a heavy rule; a product page that separates sections with space alone; a desktop tool that uses one divider between panels rather than a border on each.
- **Not when**: dense tables and spreadsheets often need lines to keep rows trackable.
- **Sources**: https://refactoringui.com/, https://anthonyhobday.com/sideprojects/saferules/, https://developer.apple.com/design/human-interface-guidelines/layout

### 3.7 Design for real content at its extremes
- **Principle**: Lay out every screen for empty, sparse, dense and error states, with long names, missing images and many items.
- **Why**: Layouts drawn with ideal sample data break with real data, and empty or error states are often the first thing a new end user sees.
- **Seen in**: a project tool whose empty board explains the next step; a contacts app that handles very long names without overlap; a game leaderboard that works with one entry and with ten thousand.
- **Not when**: none; this is a check, not a style.
- **Sources**: https://vercel.com/design/guidelines

## 4. Depth and restraint

### 4.1 Use elevation to show layering, with a few fixed levels
- **Principle**: Define a small number of elevation levels, each with a job (sunken backdrop, base, raised movable item, overlay above everything), and use them only for those jobs.
- **Why**: Depth tells people what sits above what and what can be moved; random shadows make that signal meaningless.
- **Seen in**: Atlassian's levels, where draggable cards are raised and a dragged card rises to the overlay level until it is dropped; a web app whose menus and dialogs share one overlay level; an Android app using Material's tonal elevation so higher surfaces take a stronger tone.
- **Not when**: flat products can show layers with tone or borders alone; depth is a tool, not a requirement.
- **Sources**: https://atlassian.design/foundations/elevation, https://developer.android.com/develop/ui/compose/designsystems/material3

### 4.2 Pick one depth technique and pair it consistently
- **Principle**: Do not mix depth techniques on one surface, and pair each elevation's surface colour with its own shadow.
- **Why**: A raised surface with a sunken shadow, or a mix of bevels, glows and shadows, reads as noise.
- **Seen in**: Atlassian's rule that surface and shadow tokens come from the same level; Material's tonal and shadow elevation used together in a defined way; a desktop app that uses only borders and tone and no shadows at all.
- **Not when**: a game's diegetic UI may follow the world's lighting rather than a UI system, but it should still be consistent within itself.
- **Sources**: https://anthonyhobday.com/sideprojects/saferules/, https://atlassian.design/foundations/elevation, https://developer.android.com/develop/ui/compose/designsystems/material3

### 4.3 In dark themes, show depth with lighter surfaces
- **Principle**: In dark interfaces, higher surfaces get lighter rather than relying on shadows, which barely show.
- **Why**: A dark shadow on a dark background is nearly invisible, so the layering is lost.
- **Seen in**: Atlassian's dark mode, where higher elevations appear lighter; Material's tonal overlays in dark themes; Carbon's dark themes, which step one shade lighter per layer.
- **Not when**: overlays may keep a shadow alongside the lighter tone; check contrast on each level, since text that passes in light mode may fail in dark.
- **Sources**: https://atlassian.design/foundations/elevation, https://anthonyhobday.com/sideprojects/saferules/, https://developer.android.com/develop/ui/compose/designsystems/material3, https://carbondesignsystem.com/elements/color/overview/

### 4.4 Make interactive things look interactive
- **Principle**: Controls need signifiers, such as shape, contrast, underline, placement or action wording, that tell people they can be pressed.
- **Why**: Research on flat design found that when clickable elements lose their cues, people miss them or hunt for them, and efficiency drops over time.
- **Seen in**: a news site with underlined links in body text; a mobile app whose primary button has a filled shape and an action label; a game that marks interactive objects clearly, which game accessibility guidance calls out.
- **Not when**: well-known positions, such as a logo in the top corner, need fewer cues; do not add decorative effects that carry no information.
- **Sources**: https://www.nngroup.com/articles/flat-design/, https://gameaccessibilityguidelines.com/full-list/, https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html

### 4.5 Make every element earn its place
- **Principle**: Each element and effect should be deliberate and carry information or function; remove what competes with the content.
- **Why**: Every extra element dilutes the important ones; decoration that says nothing still costs attention.
- **Seen in**: a reading app that hides chrome while you read; a dashboard that removes gridlines end users do not need; a pixel-art game that avoids smooth gradients that clash with its limited palette.
- **Not when**: brand and mood are information too; a game world or a landing page can be rich, as long as each effect fits its context.
- **Sources**: https://anthonyhobday.com/sideprojects/saferules/, https://www.nngroup.com/articles/ten-usability-heuristics/, https://gdcvault.com/play/1020861/Don-t-Juice-It-or

### 4.6 Rank actions by emphasis
- **Principle**: Give each view one high-emphasis action and step the rest down to medium and low emphasis.
- **Why**: When every button is loud, none is; emphasis tells people what the expected next step is.
- **Seen in**: Material's range from floating action button to filled button to text button; Carbon's single primary colour with grey secondary actions; a game pause menu where "Resume" is emphasised and "Quit" is not.
- **Not when**: a choice between equal options, such as two plans, can use equal emphasis; destructive actions should not be the emphasised default.
- **Sources**: https://developer.android.com/develop/ui/compose/designsystems/material3, https://carbondesignsystem.com/elements/typography/overview/, https://www.nngroup.com/articles/confirmation-dialog/

## 5. Motion

### 5.1 Animate only with a purpose
- **Principle**: Use motion to give feedback, show a change of state, explain where something came from or went, or hint how to interact; leave everything else still.
- **Why**: Motion grabs attention automatically, so motion without a purpose distracts and can cause physical discomfort.
- **Seen in**: a list item that briefly changes colour when added; iOS Photos zooming between years, months and days to show where you are; a drag-and-drop table that previews a column's new position before you drop it.
- **Not when**: decorative loops beside content, many simultaneous animations, and flashing timers that push urgency all work against the end user. Keep routine motion quick and quiet and save more visible, expressive motion for significant moments, as Carbon's productive and expressive modes do.
- **Sources**: https://www.nngroup.com/articles/animation-purpose-ux/, https://emilkowal.ski/ui/great-animations, https://developer.apple.com/design/human-interface-guidelines/motion, https://carbondesignsystem.com/elements/motion/overview/

### 5.2 Keep durations short, and exits shorter than entrances
- **Principle**: Most UI motion belongs between about 100 and 400 milliseconds: small feedback near 100, a dialog entering around 200 to 300, longer only for large movements. Elements leaving can move faster than elements arriving.
- **Why**: Animations are far more often too slow than too fast, and slow motion reads as delay.
- **Seen in**: a toggle that switches in about 100ms; Material's fade pattern at 150ms in and 75ms out; Carbon's duration tokens running from 70ms for buttons to 400ms for large expansions.
- **Not when**: background dimming or very large travel on a big screen can take longer; anything at 500ms or more needs a strong reason.
- **Sources**: https://www.nngroup.com/articles/animation-duration/, https://emilkowal.ski/ui/7-practical-animation-tips, https://carbondesignsystem.com/elements/motion/overview/, https://raw.githubusercontent.com/material-components/material-components-android/master/docs/theming/Motion.md

### 5.3 The more often people see it, the less it should move
- **Principle**: Remove or shorten animation on actions people repeat many times a day, especially keyboard actions.
- **Why**: A delay that charms once becomes friction on the hundredth time.
- **Seen in**: a command launcher that opens with no animation; macOS context menus that appear at once; a list where the highlight jumps instantly with each arrow key.
- **Not when**: rare moments, such as a one-time success or a feedback form, can afford a little delight.
- **Sources**: https://emilkowal.ski/ui/you-dont-need-animations, https://rauno.me/craft/interaction-design, https://developer.apple.com/design/human-interface-guidelines/motion

### 5.4 Choose easing for the direction of travel
- **Principle**: Elements entering or responding to input should start fast and settle (ease-out); elements moving within the view use a standard curve; elements leaving for good use an exit curve. Do not grow things from nothing.
- **Why**: A fast start feels responsive, and an object that grows from zero size looks unnatural.
- **Seen in**: Carbon's separate standard, entrance and exit curves; a dropdown that scales in from 0.9 or more rather than from 0; a spring-based sheet in a phone app that follows the finger and settles.
- **Not when**: opacity-only fades for small overlays can be linear, as Material's fade pattern is.
- **Sources**: https://carbondesignsystem.com/elements/motion/overview/, https://emilkowal.ski/ui/7-practical-animation-tips, https://emilkowal.ski/ui/great-animations, https://raw.githubusercontent.com/material-components/material-components-android/master/docs/theming/Motion.md

### 5.5 Never make people wait for an animation
- **Principle**: Motion must be interruptible: input during an animation should redirect it, and nothing should block the next action until it finishes.
- **Why**: Blocking animations make the interface feel slow and ignore what the end user just asked for.
- **Seen in**: a page-curl in a reading app that can be stopped halfway; a sheet that reverses smoothly when dragged back mid-transition; a web dropdown whose CSS transition retargets when the pointer leaves early.
- **Not when**: a short, deliberate pause can protect a destructive gesture, such as waiting for the finger to lift before dismissing an app.
- **Sources**: https://rauno.me/craft/interaction-design, https://emilkowal.ski/ui/great-animations, https://vercel.com/design/guidelines, https://developer.apple.com/design/human-interface-guidelines/motion

### 5.6 Respect reduced-motion settings and offer alternatives
- **Principle**: When people ask for reduced motion, replace movement with fades or instant changes, turn off parallax, and let any motion that plays for more than five seconds be paused.
- **Why**: Motion triggers nausea and dizziness for some people, and others find it distracting.
- **Seen in**: a website that swaps a sliding page transition for a crossfade under `prefers-reduced-motion`; a phone app that follows the system Reduce Motion setting; a game with an option to turn off background movement.
- **Not when**: motion that is essential to the information, such as a progress animation, can stay, in a calmer form.
- **Sources**: https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html, https://vercel.com/design/guidelines, https://emilkowal.ski/ui/great-animations, https://gameaccessibilityguidelines.com/full-list/

### 5.7 Animate cheaply and keep the frame rate steady
- **Principle**: On the web, animate transform and opacity rather than layout properties, and name the properties you transition; in games and native apps, hold a steady frame rate.
- **Why**: Dropped frames make motion feel broken, which is worse than no motion.
- **Seen in**: a web app that moves panels with transforms instead of changing width; a list that is virtualised so scrolling stays smooth; a game that targets a consistent 30 to 60 frames per second and lets players trade visuals for battery.
- **Not when**: none; if a property cannot be animated smoothly, do not animate it.
- **Sources**: https://vercel.com/design/guidelines, https://emilkowal.ski/ui/great-animations, https://developer.apple.com/design/human-interface-guidelines/motion

## 6. Feedback and continuity

### 6.1 Give feedback on the element the action concerns
- **Principle**: Show the result of an action, and any status, on or next to the thing acted on, not in a distant banner.
- **Why**: People look where they acted; feedback elsewhere is missed or not connected to its cause.
- **Seen in**: a button that shows a spinner while keeping its label, then confirms in place; a mail app that shows an unread count on the mailbox itself; a form that puts each error beside its field.
- **Not when**: results that affect the whole page, or that the end user may have moved away from, also need a page-level summary or notification.
- **Sources**: https://developer.apple.com/design/human-interface-guidelines/feedback, https://vercel.com/design/guidelines, https://www.nngroup.com/articles/error-message-guidelines/, https://design-system.service.gov.uk/components/error-message/

### 6.2 Respond at the speed of the hand
- **Principle**: Direct manipulation should respond during the gesture, not after a threshold; a press should show at once.
- **Why**: Immediate response makes people feel in control and tells them the gesture is working.
- **Seen in**: a photo card that scales with a pinch as it happens; a button that shrinks slightly while pressed; a platform game whose character starts accelerating the moment the stick moves.
- **Not when**: destructive gestures can wait for release so people can change their mind.
- **Sources**: https://rauno.me/craft/interaction-design, https://emilkowal.ski/ui/7-practical-animation-tips, https://www.gamedeveloper.com/design/game-feel-the-secret-ingredient

### 6.3 Make motion match its meaning and direction
- **Principle**: The way something leaves should mirror the way it arrived, and motion, sound and haptics should mean the same thing every time.
- **Why**: Consistent direction teaches people how to dismiss and navigate without instructions; mismatched signals confuse cause and effect.
- **Seen in**: a sheet that slides up from the bottom and is dismissed by pulling down; a toast that swipes away in the direction it entered; a phone game that never uses the failure haptic for a level completion.
- **Not when**: a system's standard transitions already encode meaning; do not override them with custom ones that say something different.
- **Sources**: https://developer.apple.com/design/human-interface-guidelines/motion, https://www.nngroup.com/articles/animation-purpose-ux/, https://emilkowal.ski/ui/you-dont-need-animations, https://developer.apple.com/design/human-interface-guidelines/playing-haptics

### 6.4 Carry shared elements across screens
- **Principle**: When a screen opens from an element, such as a card, thumbnail or search field, carry that element into the new screen so people see the connection. Keep one spatial model, so moving deeper, stepping forward and going back each move in their own consistent direction.
- **Why**: Continuity tells people where the new content came from and where Back will return them.
- **Seen in**: Material's container transform, where a card expands into its detail screen; an Android shopping sample whose product image and title move from list to detail; a phone home screen where an app grows out of its icon; a booking flow that slides forward for the next step and back for the previous one.
- **Not when**: destinations with no relationship, such as switching bottom-navigation tabs, suit a simple fade through; frequent navigation and reduced-motion settings call for less.
- **Sources**: https://raw.githubusercontent.com/material-components/material-components-android/master/docs/theming/Motion.md, https://developer.android.com/develop/ui/compose/animation/shared-elements, https://rauno.me/craft/interaction-design, https://www.nngroup.com/articles/animation-purpose-ux/

### 6.5 Open menus, popovers and sheets near their trigger
- **Principle**: Place transient surfaces next to what opened them, point to or grow from that trigger, and do not cover it or the content people need while using them.
- **Why**: A surface that appears from its source keeps attention in one place and is quicker to reach.
- **Seen in**: an iPad popover whose arrow points at the button that opened it; a web dropdown whose scale origin is set at its trigger; a radial menu in a drawing app that opens around the pointer so every option is equally far away.
- **Not when**: on small screens a full sheet often works better than a popover; warnings belong in an alert, not a popover that can be dismissed by accident.
- **Sources**: https://developer.apple.com/design/human-interface-guidelines/popovers, https://emilkowal.ski/ui/7-practical-animation-tips, https://rauno.me/craft/interaction-design, https://lawsofux.com/fittss-law/, https://developer.apple.com/design/human-interface-guidelines/menus

### 6.6 Match the weight of feedback to what is at stake
- **Principle**: Passive status can wait to be looked at; confirmations are for significant completions; interruptions are for serious, unexpected consequences. Use several channels so feedback reaches people who are not looking.
- **Why**: Over-loud feedback trains people to ignore it; too-quiet feedback misses the moment that matters.
- **Seen in**: a payments app that confirms a completed payment but not every field change; a file manager that does not warn on delete because deletion is the expected result; a game that pairs a low-health warning with sound and controller vibration as well as a visual.
- **Not when**: success can usually be silent; failures need an explanation of why.
- **Sources**: https://developer.apple.com/design/human-interface-guidelines/feedback, https://www.nngroup.com/articles/error-message-guidelines/, https://carbondesignsystem.com/elements/motion/overview/

## 7. Usability principles

### 7.1 Visibility of system state
- **Principle**: Always show what the system is doing, what just happened and what state things are in, within a reasonable time.
- **Why**: People decide what to do next from the current state; hidden changes cost trust.
- **Seen in**: a shop that crosses out sold-out sizes; a smart speaker that lights up when listening; a free-shipping banner that shows how much more to spend.
- **Not when**: backstage details that do not affect the end user can stay hidden.
- **Sources**: https://www.nngroup.com/articles/visibility-system-status/, https://www.nngroup.com/articles/ten-usability-heuristics/

### 7.2 Match with the real world
- **Principle**: Use the end user's words, concepts and order, not internal jargon, and borrow metaphors people already know.
- **Why**: Familiar language and mappings need no learning.
- **Seen in**: a stove whose knobs are laid out like its burners; swiping to turn pages like a book; a government form whose error messages repeat the wording of the question.
- **Not when**: a metaphor that breaks down in use, or a skeuomorphic detail that adds no meaning, is worse than none.
- **Sources**: https://www.nngroup.com/articles/ten-usability-heuristics/, https://rauno.me/craft/interaction-design, https://design-system.service.gov.uk/components/error-message/

### 7.3 End user control, forgiveness and undo
- **Principle**: Give clear exits (Back, Cancel, Close) and let people undo; prefer undo over asking "Are you sure?".
- **Why**: People make mistakes and change their minds; without a way out they feel trapped, and frequent confirmations get clicked through without reading.
- **Seen in**: an email client with an undo snackbar after sending; a mobile overlay that closes on the browser's Back button; a social app whose Cancel offers to save a draft.
- **Not when**: for rare, severe, irreversible actions, a specific confirmation that names the consequence (for example "Delete 3 files") is right; an undo prompt that vanishes too fast is no undo at all.
- **Sources**: https://www.nngroup.com/articles/user-control-and-freedom/, https://www.nngroup.com/articles/confirmation-dialog/, https://vercel.com/design/guidelines <!-- vocab: allow -->

### 7.4 Consistency and standards
- **Principle**: Keep patterns the same inside the product and follow the platform's and the industry's conventions outside it.
- **Why**: People spend most of their time in other products and bring those expectations; matching them lets people focus on the task.
- **Seen in**: an office suite with one shared ribbon across its apps; a shop with search, account and cart in the usual top corner; a Shopify admin app built from Polaris so it behaves like the admin around it.
- **Not when**: departing from a convention is justified only when it is clearly better and tested; offer a way back to the familiar version during a redesign.
- **Sources**: https://www.nngroup.com/articles/consistency-and-standards/, https://lawsofux.com/jakobs-law/, https://shopify.dev/docs/apps/design

### 7.5 Error prevention
- **Principle**: Design out errors before they happen with constraints, good defaults, suggestions and forgiving input.
- **Why**: Preventing a slip costs less than recovering from it.
- **Seen in**: a flight date picker that will not allow a return before the departure; a snooze menu that offers "Tomorrow" instead of a free date field; a mail client that warns before sending a message that mentions an attachment but has none.
- **Not when**: constraints that block valid but unusual input, such as names with apostrophes, create errors instead of preventing them.
- **Sources**: https://www.nngroup.com/articles/slips/, https://www.nngroup.com/articles/error-message-guidelines/

### 7.6 Error recovery
- **Principle**: When an error happens, say what went wrong in plain words, near where it happened, with a way to fix it, and keep everything the end user entered.
- **Why**: Codes and blame leave people stuck; lost input makes them start again.
- **Seen in**: a maps app that explains it cannot route from a place to the same place; a government form that says "Enter a date after 31 August 2017" instead of "Invalid date"; a desktop app that keeps a failed upload in the queue with a retry action.
- **Not when**: eligibility or permission problems are not form errors; give them their own page with next steps.
- **Sources**: https://www.nngroup.com/articles/error-message-guidelines/, https://design-system.service.gov.uk/components/error-message/, https://developer.apple.com/design/human-interface-guidelines/feedback

### 7.7 Recognition over recall
- **Principle**: Show options, recent items and context so people choose rather than remember.
- **Why**: Recognising is easier than recalling from memory.
- **Seen in**: a formatting menu that lists "Strikethrough" so nobody has to know its shortcut; a shop home page that lists recently viewed items; a search box that suggests completions.
- **Not when**: experts benefit from shortcuts and commands as well, but those supplement visible options rather than replace them; icons without labels turn recognition back into recall.
- **Sources**: https://www.nngroup.com/articles/recognition-and-recall/, https://www.nngroup.com/articles/ten-usability-heuristics/

### 7.8 Progressive disclosure
- **Principle**: Show the core options first and move advanced or rare ones behind a clearly labelled control.
- **Why**: Novices make fewer mistakes, experts scan less, and what appears first signals what matters.
- **Seen in**: a print dialog with an "advanced options" control; a photo editor that shows basic adjustments and hides curves; a game settings menu with a short "graphics quality" choice and an expandable advanced panel.
- **Not when**: more than two levels of disclosure usually lose people; if something is needed often, it belongs on the first level. Step-by-step wizards fail when steps depend on each other.
- **Sources**: https://www.nngroup.com/articles/progressive-disclosure/, https://lawsofux.com/hicks-law/

### 7.9 Response-time limits
- **Principle**: Under about 0.1 seconds feels instant; up to about 1 second keeps the flow of thought; past about 10 seconds attention goes. Show progress for anything over about 1 second: a looping indicator for roughly 2 to 10 seconds, a percent-done indicator beyond that, and a skeleton only for full-page loads.
- **Why**: Without feedback, people cannot tell a slow system from a broken one.
- **Seen in**: a sort that applies instantly with no indicator; a comments panel that shows "Loading comments…" with a spinner; an export that shows "Updating record 3 of 50" with a progress bar.
- **Not when**: indicators for waits under about a second flash and distract; delay showing them briefly and keep them visible long enough not to flicker.
- **Sources**: https://www.nngroup.com/articles/response-times-3-important-limits/, https://www.nngroup.com/articles/progress-indicators/, https://www.nngroup.com/articles/skeleton-screens/, https://lawsofux.com/doherty-threshold/, https://vercel.com/design/guidelines

## 8. Forms and input

### 8.1 Keep labels visible; placeholders are not labels
- **Principle**: Every field has a visible label outside the input; hints that most people need sit beside the label, not inside the field.
- **Why**: Placeholder text vanishes when typing starts, often fails contrast, is skipped by some screen readers and can be mistaken for an entered value.
- **Seen in**: a government service with labels above inputs and short hint text; a sign-up form on mobile whose labels stay visible while the keyboard is open; a game's chat input that keeps its purpose readable.
- **Not when**: a single search field with a clear icon and context can manage without a separate visible label, but it still needs an accessible name.
- **Sources**: https://www.nngroup.com/articles/form-design-placeholders/, https://design-system.service.gov.uk/components/text-input/, https://vercel.com/design/guidelines

### 8.2 Ask for less
- **Principle**: Ask only for what you need, hide optional fields behind a choice, and never ask again for something already given.
- **Why**: The number of fields affects completion more than the number of steps, and re-entry is a burden and a barrier.
- **Seen in**: a checkout that uses one full-name field and hides "address line 2" behind a link; a checkout that defaults billing to the shipping address; a multi-step application that pre-fills answers given earlier.
- **Not when**: re-entry is right for security, such as confirming a new password, or when the earlier answer is no longer valid.
- **Sources**: https://baymard.com/blog/checkout-flow-average-form-fields, https://design-system.service.gov.uk/patterns/question-pages/, https://www.w3.org/WAI/WCAG22/Understanding/redundant-entry.html

### 8.3 Validate at the right moment
- **Principle**: Check a field when the end user leaves it, or once the input reaches its expected length, not on the first keystroke; clear the error on the keystroke that fixes it; check again on submit.
- **Why**: Early errors interrupt people who have not finished; errors that linger after a fix make people think the fix failed.
- **Seen in**: an email field that waits until focus leaves before flagging a typo; a password confirmation whose error clears the moment the two match; a submit button that stays enabled so validation can explain what is missing.
- **Not when**: inline validation does not replace checking on submit, and showing a tick for every valid field can be noise on short forms.
- **Sources**: https://baymard.com/blog/inline-form-validation, https://vercel.com/design/guidelines, https://www.nngroup.com/articles/error-message-guidelines/

### 8.4 Write errors that say what to do
- **Principle**: Put the error next to its field and in a summary at the top, in the same words; say what is wrong and how to fix it, specific to the case; keep the end user's input.
- **Why**: Generic messages such as "invalid" or "this field is required" leave people guessing.
- **Seen in**: "Enter a first name that is 35 characters or less" rather than "Invalid name"; a long web form that moves focus to the first error on submit; a desktop installer that names the folder it cannot write to.
- **Not when**: avoid "please", "sorry", "oops" and words like "illegal" or "forbidden" in error text.
- **Sources**: https://design-system.service.gov.uk/components/error-message/, https://www.nngroup.com/articles/error-message-guidelines/, https://vercel.com/design/guidelines

### 8.5 Use the right input type, keyboard, autofill and width
- **Principle**: Set the input's purpose so browsers can autofill it, choose the keyboard that fits the data, and size fields to the expected length of the answer.
- **Why**: Autofill and the right keyboard remove typing; field width hints at what is expected.
- **Seen in**: a postcode field that is narrow and marked for postal-code autofill; a whole-number field using a numeric keyboard rather than a number spinner; a mobile web form whose inputs are at least 16px so iOS does not zoom.
- **Not when**: numeric keyboards are wrong for reference numbers that contain letters or leading zeros.
- **Sources**: https://design-system.service.gov.uk/components/text-input/, https://vercel.com/design/guidelines

### 8.6 Never block paste or password managers
- **Principle**: Allow paste in every field, including passwords and codes, and mark up sign-in fields so password managers can fill them; offer a sign-in route that does not depend on memory or puzzles.
- **Why**: Blocking paste forces people to retype and remember, which fails people with cognitive disabilities and weakens security.
- **Seen in**: a banking web app that lets a password manager fill and submit; a one-time code field that accepts a pasted code; a game platform that offers device-confirmation sign-in on a TV.
- **Not when**: object-recognition checks are allowed at level AA, but tests that ask people to transcribe or calculate are not.
- **Sources**: https://www.w3.org/WAI/WCAG22/Understanding/accessible-authentication-minimum.html, https://vercel.com/design/guidelines

### 8.7 For long or unfamiliar forms, ask one thing at a time
- **Principle**: Split long or unfamiliar forms into pages that each ask one question, use the question as the page heading, and keep Back working.
- **Why**: One question per page keeps focus, makes errors easy to place, and works well with screen readers and small screens.
- **Seen in**: a government benefits application; a tax return flow on a phone; a game's character creator that steps through body, face and name.
- **Not when**: short forms that experts fill often, such as an address book entry, are faster on one page; group questions only when research shows it helps.
- **Sources**: https://design-system.service.gov.uk/patterns/question-pages/

## 9. Accessibility

### 9.1 Prefer native elements; ARIA is a promise
- **Principle**: Use native buttons, links, labels and tables first; when ARIA roles are needed, implement all the keyboard behaviour that role implies.
- **Why**: A wrong ARIA role misinforms screen-reader end users, and roles add no behaviour on their own.
- **Seen in**: a web app that uses a real link for navigation so open-in-new-tab works; a custom listbox that implements arrow-key behaviour to match its role; an icon-only toolbar button with a descriptive accessible name.
- **Not when**: none; test each pattern with the browsers and assistive technology people use.
- **Sources**: https://www.w3.org/WAI/ARIA/apg/practices/read-me-first/, https://vercel.com/design/guidelines

### 9.2 Make everything work from the keyboard
- **Principle**: Every action is reachable by keyboard in an order that follows the reading order; composite widgets take one tab stop and use arrow keys inside; shortcuts add to navigation rather than replace it.
- **Why**: Keyboard end users, switch end users and screen-reader end users depend on it, and power end users benefit.
- **Seen in**: a radio group where Tab enters once and arrows move between options; a spreadsheet grid with arrow-key navigation; a game menu fully navigable with a controller's directional pad.
- **Not when**: avoid shortcuts that collide with the operating system, browser or assistive technology.
- **Sources**: https://www.w3.org/WAI/ARIA/apg/practices/keyboard-interface/, https://vercel.com/design/guidelines

### 9.3 Keep focus visible and never hidden
- **Principle**: Focus has a clear indicator that stands out from other styling, has enough contrast, differs from the selected state, and is never covered by sticky headers, banners or panels.
- **Why**: Without a visible focus, keyboard end users cannot tell where they are.
- **Seen in**: a site whose sticky header uses scroll padding so focused items are not hidden beneath it; a design system with a 2px focus border that meets 3:1; a TV app whose focused tile grows and is outlined.
- **Not when**: a cookie banner may cover content only if it is modal or closes when focus leaves it.
- **Sources**: https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html, https://www.w3.org/WAI/ARIA/apg/practices/keyboard-interface/, https://carbondesignsystem.com/elements/color/overview/, https://atlassian.design/foundations/color

### 9.4 Move focus deliberately when things open and close
- **Principle**: When a dialog opens, focus moves into it; Tab stays inside; Escape closes it; on close, focus returns to what opened it, or to the next sensible place if that is gone.
- **Why**: Focus that falls to the top of the page strands keyboard and screen-reader end users.
- **Seen in**: a delete confirmation that puts focus on the least destructive button; a settings dialog that returns focus to its gear button; a list that moves focus to the next item after one is removed.
- **Not when**: long dialogs can focus their title first so people read before acting.
- **Sources**: https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/, https://www.w3.org/WAI/ARIA/apg/practices/keyboard-interface/

### 9.5 Make targets big enough, and offer alternatives to gestures
- **Principle**: Pointer targets are at least 24 by 24 CSS pixels or spaced so they do not crowd; touch targets are larger (Apple's default is 44 by 44 points). Every drag, swipe or pinch also has a simple tap or click alternative.
- **Why**: Small, close targets cause mis-taps, especially on the move, for older people and for people with tremors.
- **Seen in**: a phone app with full-row tap areas rather than tiny chevrons; a web range control that also accepts typed values; a mobile game with large, well-spaced virtual buttons.
- **Not when**: links inside a sentence and map pins are excepted, but surrounding controls are not.
- **Sources**: https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html, https://developer.apple.com/design/human-interface-guidelines/designing-for-games, https://www.nngroup.com/articles/touch-target-size/, https://vercel.com/design/guidelines, https://design-system.service.gov.uk/patterns/question-pages/

### 9.6 Announce changes and structure the page
- **Principle**: Use a real heading hierarchy and a skip link, give every icon-only control a name, and announce toasts and inline validation politely to assistive technology.
- **Why**: Screen-reader end users navigate by headings and cannot see changes that are only visual.
- **Seen in**: a web app that announces "Saved" through a polite live region; a documentation site with one main heading and nested sections; a video player whose icon buttons have names.
- **Not when**: do not announce every keystroke or animation; announcements should carry meaning.
- **Sources**: https://vercel.com/design/guidelines, https://design-system.service.gov.uk/patterns/question-pages/

## 10. Game UI and game feel

### 10.1 Build feel from input and response first
- **Principle**: Game feel is the felt sense of controlling something in real time; it comes from how input maps to response, the space the response happens in, and the polish on top. Prototype it early, not as late polish.
- **Why**: Players spend most of their time on the core verb; if moving or acting feels wrong, nothing on top fixes it.
- **Seen in**: Super Mario Bros., which feels fluid next to Donkey Kong partly because of gradual acceleration and variable jump height; Super Mario 64, built around how it feels to move Mario; a mobile puzzle game whose tiles snap with weight under the finger.
- **Not when**: turn-based and menu-driven games have feel too, but in their cursor, timing and sound rather than in physics.
- **Sources**: https://www.gamedeveloper.com/design/game-feel-the-secret-ingredient

### 10.2 Amplify response with motion and sound ("juice")
- **Principle**: Small extra responses to each action, such as squash and stretch, particles, screen shake, and sound, make interaction feel satisfying; a lot of output for a little input.
- **Why**: Live demonstrations show a plain game becoming more fun to play as these responses are added, even when the art stays crude.
- **Seen in**: Jonasson and Purho's Breakout clone, tuned live on stage with tweens and stretching; Nijman's shooter, where the screen kicks slightly away from the direction of fire; a casual phone game whose coins bounce and chime when collected.
- **Not when**: screen shake and flashing need an off switch for players who find them uncomfortable, and juice on a productivity app's routine actions becomes noise.
- **Sources**: https://gdcvault.com/play/1016487/Juice-It-or-Lose, https://www.gamedeveloper.com/design/video-is-your-game-juicy-enough-, https://www.gamedeveloper.com/design/vlambeer-co-founder-shares-advice-on-building-better-action-games, https://gameaccessibilityguidelines.com/full-list/

### 10.3 Make effects fit the world
- **Principle**: Every effect should match the material and fiction of the game; polish that contradicts the world breaks immersion.
- **Why**: Effects that ignore context remind players they are looking at effects.
- **Seen in**: the "Don't Juice It" talk's examples of what to avoid: gradients on a limited palette, dust clouds where there is no dust, bouncy tweens on hard rocks; a horror game whose menus share the world's grim tone; a cosy farming game whose UI sounds are soft.
- **Not when**: stylised, abstract games can use abstract effects freely, since their world is the abstraction.
- **Sources**: https://gdcvault.com/play/1020861/Don-t-Juice-It-or, https://www.gamedeveloper.com/design/game-feel-the-secret-ingredient

### 10.4 Decide deliberately where each piece of UI lives
- **Principle**: Game information can sit in an overlay HUD, in the world as an object the character sees, in the world's geometry without being part of the fiction, or in the fiction but drawn as an overlay. Choose per element, based on the game's fiction and how fast the player must read it.
- **Why**: The Chalmers and EA DICE study found that a fully in-world interface is not automatically more immersive; coherence between UI and game matters.
- **Seen in**: Dead Space and Far Cry 2, cited for in-world displays; Left 4 Dead's character outlines and Mirror's Edge's highlighted route, drawn in the world but outside the fiction; Grand Theft Auto IV's phone, part of the fiction but shown as an overlay; Killzone 2 showing low health with blood rather than a bar.
- **Not when**: competitive and fast games often need an overlay HUD because it is quickest to read; do not move vital information into the world just for style.
- **Sources**: https://odr.chalmers.se/items/d5fe6889-4cc6-49c2-ba56-0d759e2f37eb, https://publications.lib.chalmers.se/records/fulltext/111921.pdf

### 10.5 Test that signs are read as intended
- **Principle**: Icons, prompts and affordances must be understood the way the designer meant them; check with players, and remove false affordances.
- **Why**: Players act on what they think they see, and one misread icon can derail a mechanic.
- **Seen in**: Fortnite's trap icon, redrawn as a bear trap after testers read it as ammunition or trees; a mobile strategy game that labels resource icons on first sight; a web app whose new icon set is tested before launch.
- **Not when**: icons that are universal in the genre need less testing, but new players may still not know them.
- **Sources**: https://celiahodent.com/understanding-the-success-of-fortnite-ux/, https://celiahodent.com/gamers-brain-ux-onboarding/

### 10.6 Teach through play, a little at a time
- **Principle**: Teach a mechanic when the player can use it at once, introduce no more than about three new things together, repeat at spaced intervals in varied contexts, and explain why before how. Written tutorials are optional reference.
- **Why**: Active, in-context learning is remembered; text pop-ups are forgotten.
- **Seen in**: Zelda: Phantom Hourglass showing grapple poles before giving the grappling hook; Fortnite replacing a text-heavy loading screen with a simpler one about purpose; a productivity app that shows a tip the first time a feature is useful rather than in a long tour.
- **Not when**: experienced players should be able to skip teaching they do not need.
- **Sources**: https://celiahodent.com/gamers-brain-ux-onboarding/, https://developer.apple.com/design/human-interface-guidelines/designing-for-games, https://www.nngroup.com/articles/recognition-and-recall/

### 10.7 Make game text readable at a distance, and configurable
- **Principle**: Meet minimum text sizes for the platform, keep text readable over any background, and let players adjust size, contrast and subtitle presentation; include a plain sans-serif option.
- **Why**: Players sit far from TVs, play on small phones and in noisy rooms, and many have low vision; unreadable menus can stop them before play begins.
- **Seen in**: Xbox guidance of at least 26px at 1080p on console and 18px on PC; Fenyx Immortals Rising outlining prompt text so it reads over any scene; Gears 5 subtitles on a semi-opaque background.
- **Not when**: decorative title text is exempt from body sizes, but menus, HUD, chat and error dialogs are not.
- **Sources**: https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101, https://gameaccessibilityguidelines.com/full-list/, https://developer.apple.com/design/human-interface-guidelines/designing-for-games

### 10.8 Lower the player's workload and offer options
- **Principle**: Put the information players need at the moment of need, keep menus from covering the game, and offer remapping, difficulty choices and alternatives to colour.
- **Why**: Challenge should come from the game, not from fighting the interface, and players differ widely in ability and setup.
- **Seen in**: Fortnite's HUD showing key prompts and letting players pin crafting recipes; Fortnite's control remapping, subtitles and colour-blind mode; a mobile game whose layout can be resized and rearranged.
- **Not when**: hiding information can be part of the design, such as fog of war, but should be a deliberate rule rather than poor UI.
- **Sources**: https://celiahodent.com/understanding-the-success-of-fortnite-ux/, https://gameaccessibilityguidelines.com/full-list/, https://developer.apple.com/design/human-interface-guidelines/designing-for-games

## Sources

All fetched on 2026-11-30.

- https://practicaltypography.com/summary-of-key-rules.html — Butterick's Practical Typography: Summary of key rules
- https://practicaltypography.com/line-length.html — Butterick's Practical Typography: Line length
- https://anthonyhobday.com/sideprojects/saferules/ — Anthony Hobday: Visual design rules you can safely follow every time
- https://refactoringui.com/ — Refactoring UI (Adam Wathan and Steve Schoger), home page and free excerpt on borders
- https://www.refactoringui.com/previews/building-your-color-palette — Refactoring UI: Building your color palette
- https://developer.apple.com/design/human-interface-guidelines/typography — Apple Human Interface Guidelines: Typography
- https://developer.apple.com/design/human-interface-guidelines/color — Apple Human Interface Guidelines: Color
- https://developer.apple.com/design/human-interface-guidelines/layout — Apple Human Interface Guidelines: Layout
- https://developer.apple.com/design/human-interface-guidelines/motion — Apple Human Interface Guidelines: Motion
- https://developer.apple.com/design/human-interface-guidelines/feedback — Apple Human Interface Guidelines: Feedback
- https://developer.apple.com/design/human-interface-guidelines/popovers — Apple Human Interface Guidelines: Popovers
- https://developer.apple.com/design/human-interface-guidelines/menus — Apple Human Interface Guidelines: Menus
- https://developer.apple.com/design/human-interface-guidelines/playing-haptics — Apple Human Interface Guidelines: Playing haptics
- https://developer.apple.com/design/human-interface-guidelines/designing-for-games — Apple Human Interface Guidelines: Designing for games
- https://developer.android.com/develop/ui/compose/designsystems/material3 — Android Developers: Material Design 3 in Compose
- https://developer.android.com/develop/ui/compose/animation/shared-elements — Android Developers: Shared element transitions in Compose
- https://raw.githubusercontent.com/material-components/material-components-android/master/docs/theming/Motion.md — Material Components for Android: Motion
- https://design-system.service.gov.uk/styles/type-scale/ — GOV.UK Design System: Type scale
- https://design-system.service.gov.uk/styles/colour/ — GOV.UK Design System: Colour
- https://design-system.service.gov.uk/components/text-input/ — GOV.UK Design System: Text input
- https://design-system.service.gov.uk/components/error-message/ — GOV.UK Design System: Error message
- https://design-system.service.gov.uk/patterns/question-pages/ — GOV.UK Design System: Question pages
- https://carbondesignsystem.com/elements/typography/overview/ — IBM Carbon Design System: Typography
- https://carbondesignsystem.com/elements/color/overview/ — IBM Carbon Design System: Color
- https://carbondesignsystem.com/elements/motion/overview/ — IBM Carbon Design System: Motion
- https://atlassian.design/foundations/color — Atlassian Design System: Color
- https://atlassian.design/foundations/elevation — Atlassian Design System: Elevation
- https://atlassian.design/foundations/spacing — Atlassian Design System: Spacing
- https://shopify.dev/docs/apps/design — Shopify: App design guidelines
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html — WCAG 2.2 Understanding 1.4.3: Contrast (Minimum)
- https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html — WCAG 2.2 Understanding 1.4.11: Non-text Contrast
- https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html — WCAG 2.2 Understanding 1.4.1: Use of Color
- https://www.w3.org/WAI/WCAG22/Understanding/reflow.html — WCAG 2.2 Understanding 1.4.10: Reflow
- https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html — WCAG 2.2 Understanding 2.5.8: Target Size (Minimum)
- https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html — WCAG 2.2 Understanding 2.4.11: Focus Not Obscured (Minimum)
- https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html — WCAG 2.2 Understanding 2.3.3: Animation from Interactions
- https://www.w3.org/WAI/WCAG22/Understanding/redundant-entry.html — WCAG 2.2 Understanding 3.3.7: Redundant Entry
- https://www.w3.org/WAI/WCAG22/Understanding/accessible-authentication-minimum.html — WCAG 2.2 Understanding 3.3.8: Accessible Authentication (Minimum)
- https://www.w3.org/WAI/ARIA/apg/practices/read-me-first/ — WAI-ARIA Authoring Practices: Read Me First
- https://www.w3.org/WAI/ARIA/apg/practices/keyboard-interface/ — WAI-ARIA Authoring Practices: Developing a Keyboard Interface
- https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/ — WAI-ARIA Authoring Practices: Dialog (Modal) pattern
- https://www.nngroup.com/articles/ten-usability-heuristics/ — Nielsen Norman Group: 10 Usability Heuristics for User Interface Design <!-- vocab: allow -->
- https://www.nngroup.com/articles/visibility-system-status/ — Nielsen Norman Group: Visibility of System Status
- https://www.nngroup.com/articles/user-control-and-freedom/ — Nielsen Norman Group: User Control and Freedom <!-- vocab: allow -->
- https://www.nngroup.com/articles/consistency-and-standards/ — Nielsen Norman Group: Maintain Consistency and Adhere to Standards
- https://www.nngroup.com/articles/slips/ — Nielsen Norman Group: Preventing User Errors: Avoiding Unconscious Slips <!-- vocab: allow -->
- https://www.nngroup.com/articles/confirmation-dialog/ — Nielsen Norman Group: Confirmation Dialogs Can Prevent User Errors (If Not Overused) <!-- vocab: allow -->
- https://www.nngroup.com/articles/error-message-guidelines/ — Nielsen Norman Group: Error-Message Guidelines
- https://www.nngroup.com/articles/recognition-and-recall/ — Nielsen Norman Group: Memory Recognition and Recall in User Interfaces <!-- vocab: allow -->
- https://www.nngroup.com/articles/progressive-disclosure/ — Nielsen Norman Group: Progressive Disclosure
- https://www.nngroup.com/articles/response-times-3-important-limits/ — Nielsen Norman Group: Response Times: The 3 Important Limits
- https://www.nngroup.com/articles/progress-indicators/ — Nielsen Norman Group: Progress Indicators Make a Slow System Less Insufferable
- https://www.nngroup.com/articles/skeleton-screens/ — Nielsen Norman Group: Skeleton Screens 101
- https://www.nngroup.com/articles/visual-hierarchy-ux-definition/ — Nielsen Norman Group: Visual Hierarchy in UX: Definition
- https://www.nngroup.com/articles/flat-design/ — Nielsen Norman Group: Flat Design: Its Origins, Its Problems, and Why Flat 2.0 Is Better for Users <!-- vocab: allow -->
- https://www.nngroup.com/articles/form-design-placeholders/ — Nielsen Norman Group: Placeholders in Form Fields Are Harmful
- https://www.nngroup.com/articles/animation-purpose-ux/ — Nielsen Norman Group: The Role of Animation and Motion in UX
- https://www.nngroup.com/articles/animation-duration/ — Nielsen Norman Group: Executing UX Animations: Duration and Motion Characteristics
- https://www.nngroup.com/articles/touch-target-size/ — Nielsen Norman Group: Touch Targets on Touchscreens
- https://lawsofux.com/fittss-law/ — Laws of UX: Fitts's Law
- https://lawsofux.com/hicks-law/ — Laws of UX: Hick's Law
- https://lawsofux.com/jakobs-law/ — Laws of UX: Jakob's Law
- https://lawsofux.com/doherty-threshold/ — Laws of UX: Doherty Threshold
- https://lawsofux.com/law-of-proximity/ — Laws of UX: Law of Proximity
- https://baymard.com/blog/inline-form-validation — Baymard Institute: Usability Testing of Inline Form Validation
- https://baymard.com/blog/checkout-flow-average-form-fields — Baymard Institute: Checkout Optimization: 5 Ways to Minimize Form Fields in Checkout
- https://emilkowal.ski/ui/great-animations — Emil Kowalski: Great Animations
- https://emilkowal.ski/ui/7-practical-animation-tips — Emil Kowalski: 7 Practical Animation Tips
- https://emilkowal.ski/ui/you-dont-need-animations — Emil Kowalski: You Don't Need Animations
- https://rauno.me/craft/interaction-design — Rauno Freiberg: Invisible Details of Interaction Design
- https://vercel.com/design/guidelines — Vercel: Web Interface Guidelines
- https://www.gamedeveloper.com/design/game-feel-the-secret-ingredient — Steve Swink: Game Feel: The Secret Ingredient (Game Developer, 2007)
- https://gdcvault.com/play/1016487/Juice-It-or-Lose — GDC Vault: Juice It or Lose It (Martin Jonasson and Petri Purho, GDC Europe 2012)
- https://www.gamedeveloper.com/design/video-is-your-game-juicy-enough- — Game Developer: Video: Is your game 'juicy' enough? (2013)
- https://gdcvault.com/play/1020861/Don-t-Juice-It-or — GDC Vault: Don't Juice It or Lose It (Folmer Kelly, GDC Europe 2014)
- https://www.gamedeveloper.com/design/vlambeer-co-founder-shares-advice-on-building-better-action-games — Game Developer: Vlambeer co-founder shares advice on building better action games (on Jan Willem Nijman's "The Art of Screenshake", 2014)
- https://celiahodent.com/understanding-the-success-of-fortnite-ux/ — Celia Hodent: Understanding the Success of Fortnite: A UX and Psychology Perspective
- https://celiahodent.com/gamers-brain-ux-onboarding/ — Celia Hodent: The Gamer's Brain, Part 2: UX of Onboarding and Player Engagement (GDC16)
- https://odr.chalmers.se/items/d5fe6889-4cc6-49c2-ba56-0d759e2f37eb — Chalmers ODR: Beyond the HUD: User Interfaces for Increased Player Immersion in FPS Games (Fagerholt and Lorentzon, 2009), abstract <!-- vocab: allow -->
- https://publications.lib.chalmers.se/records/fulltext/111921.pdf — Beyond the HUD, full thesis text
- https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101 — Microsoft: Xbox Accessibility Guideline 101 (text display)
- https://gameaccessibilityguidelines.com/full-list/ — Game Accessibility Guidelines: Full list
