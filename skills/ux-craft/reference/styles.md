# Styles

Written against: shadcn/ui (CLI 4.23, Radix variant, Tailwind CSS v4.3), React 19.3, Next.js 16.4 App Router, Motion 14.14 (`motion/react`). Last checked: 2026-11-30.

Named visual styles, each with what defines it, a theme as CSS variables a project can switch to without rewriting its components, a card and a button in the style, where it fits and where it does not, its accessibility traps with their fixes, and the patterns of the slop catalogue (`procedures/slop.md` in the plugin) it overlaps.

**Chosen, never defaulted.** Several of these styles are what generated interfaces fall into when nothing told them otherwise. A style is design only when the design brief or the design system's Direction chose it, recorded there as `Style: <name>`; then the patterns its entry lists as overlapping are recorded as chosen and are not flagged. Taken by default, the same look is what the catalogue reports. Never pick a style from this file for lack of an idea: start from the product's subject, its end users and the brief, and use an entry when they point to it.

**Using an entry.** The tokens are a starting point: the project's fixed values (brand colours, fonts it owns) replace the entry's, and every pair is measured again after a change. The contrast ratios in each token block were measured with the WCAG 2.x formula on the colours as written. Each entry's accessibility traps list where the style breaks and the fix that keeps it within WCAG; a chosen style keeps those fixes. On shadcn's Base UI variant, `asChild` becomes the `render` prop.

## Claymorphism

**What defines it.** Soft, inflated shapes that look moulded from clay: very large radii (a third of the element's height or more) and depth built from one large outer shadow plus two inner shadows, lighter top-left and darker bottom-right.
Colour is pastel surfaces with one or two saturated accents. Type is rounded and plain, so the forms stay friendly without looking childish.
No texture: the inner shadows carry the material. Motion is a soft squash on press, never a bounce loop.
It grew out of neumorphism, its shapes "inflated" into domes; Michał Malewicz of Hype4 wrote it up as a style and names Pitch as the first startup to use it widely.

**Tokens.**

```css
/* Claymorphism. Fonts: Google Fonts "Nunito" (heading) and "Nunito Sans" (body).
   Measured contrast (WCAG 2.x, oklch converted to sRGB):
   light: foreground on background 13.08:1, on card 14.30:1; primary-foreground on primary 5.86:1;
          muted-foreground on background 6.47:1, on card 7.08:1; ring on background 6.81:1; input on card 3.75:1
   dark:  foreground on background 14.31:1, on card 10.98:1; primary-foreground on primary 8.86:1;
          muted-foreground on background 8.00:1, on card 6.14:1; ring on card 6.85:1; input on card 3.36:1 */
:root {
  --radius: 1.75rem;
  --background: oklch(0.95 0.025 300); --foreground: oklch(0.27 0.05 285);
  --card: oklch(0.98 0.015 300); --card-foreground: oklch(0.27 0.05 285);
  --primary: oklch(0.52 0.19 20); --primary-foreground: oklch(0.99 0.01 20);
  --secondary: oklch(0.90 0.05 180); --secondary-foreground: oklch(0.27 0.05 285);
  --muted: oklch(0.92 0.03 300); --muted-foreground: oklch(0.45 0.05 285);
  --accent: oklch(0.90 0.06 90); --accent-foreground: oklch(0.27 0.05 285);
  --border: oklch(0.88 0.03 300); --input: oklch(0.60 0.05 285); --ring: oklch(0.45 0.16 285);
  --shadow-card: 16px 20px 40px oklch(0.55 0.08 300 / 0.30), inset -10px -10px 20px oklch(0.60 0.08 300 / 0.22), inset 10px 10px 20px oklch(1 0 0 / 0.85);
  --shadow-control: 6px 8px 16px oklch(0.52 0.19 20 / 0.35), inset -4px -4px 8px oklch(0.30 0.12 20 / 0.35), inset 4px 4px 8px oklch(1 0 0 / 0.35);
  --shadow-press: inset 6px 6px 12px oklch(0.30 0.12 20 / 0.40), inset -4px -4px 8px oklch(1 0 0 / 0.25);
  --border-width: 0px;
  --font-sans: "Nunito Sans", ui-sans-serif, system-ui, sans-serif;
  --font-heading: "Nunito", ui-rounded, ui-sans-serif, system-ui, sans-serif;
  --ease-style: cubic-bezier(0.34, 1.3, 0.64, 1); /* slight overshoot: the clay settles */
  --duration-style: 180ms;
}
.dark {
  /* Works only while surfaces stay well above black, or the inner shadows vanish. */
  --background: oklch(0.25 0.035 290); --foreground: oklch(0.96 0.01 300);
  --card: oklch(0.33 0.045 290); --card-foreground: oklch(0.96 0.01 300);
  --primary: oklch(0.80 0.12 20); --primary-foreground: oklch(0.22 0.05 20);
  --secondary: oklch(0.40 0.05 180); --secondary-foreground: oklch(0.96 0.01 300);
  --muted: oklch(0.30 0.04 290); --muted-foreground: oklch(0.78 0.03 290);
  --accent: oklch(0.42 0.06 90); --accent-foreground: oklch(0.96 0.01 300);
  --border: oklch(0.38 0.04 290); --input: oklch(0.62 0.04 290); --ring: oklch(0.82 0.11 285);
  --shadow-card: 16px 20px 40px oklch(0.10 0.02 290 / 0.60), inset -10px -10px 20px oklch(0.15 0.03 290 / 0.60), inset 10px 10px 20px oklch(1 0 0 / 0.12);
  --shadow-control: 6px 8px 16px oklch(0.10 0.02 290 / 0.60), inset -4px -4px 8px oklch(0.50 0.10 20 / 0.45), inset 4px 4px 8px oklch(1 0 0 / 0.40);
  --shadow-press: inset 6px 6px 12px oklch(0.50 0.10 20 / 0.55), inset -4px -4px 8px oklch(1 0 0 / 0.30);
}
```

**shadcn.**

```tsx
// npx shadcn@latest add card button
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

export function ClayCard() {
  return (
    <Card className="max-w-sm gap-4 rounded-(--radius) border-0 bg-card p-8 text-card-foreground shadow-(--shadow-card)">
      <CardHeader className="p-0">
        <CardTitle className="font-(family-name:--font-heading) text-2xl font-extrabold">
          Weekly plan ready
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-6 p-0">
        <p className="text-muted-foreground">Five sessions, each under twenty minutes.</p>
        <Button
          className="h-12 rounded-full px-7 text-base font-bold shadow-(--shadow-control)
            hover:bg-primary/90 active:scale-[0.96] active:shadow-(--shadow-press)
            focus-visible:outline-none focus-visible:ring-[3px] focus-visible:ring-ring
            focus-visible:ring-offset-2 focus-visible:ring-offset-card
            motion-safe:transition-[box-shadow,background-color,scale,translate]
            motion-safe:duration-(--duration-style) motion-safe:ease-(--ease-style)
            motion-reduce:transition-none motion-reduce:active:scale-100"
        >
          Start session
        </Button>
      </CardContent>
    </Card>
  )
}
```

**HTML/CSS.**

```html
<article class="clay">
  <h2>Weekly plan ready</h2>
  <p>Five sessions, each under twenty minutes.</p>
  <button type="button">Start session</button>
</article>
<style>
  .clay { max-width: 24rem; padding: 2rem; border-radius: var(--radius); background: var(--card);
          color: var(--card-foreground); box-shadow: var(--shadow-card); font-family: var(--font-sans); }
  .clay h2 { margin: 0 0 .5rem; font: 800 1.5rem/1.2 var(--font-heading); }
  .clay p { margin: 0 0 1.5rem; color: var(--muted-foreground); }
  .clay button { min-height: 48px; padding: 0 1.75rem; border: 0; border-radius: 999px;
                 background: var(--primary); color: var(--primary-foreground); font: 700 1rem var(--font-sans);
                 box-shadow: var(--shadow-control); cursor: pointer;
                 transition: transform var(--duration-style) var(--ease-style),
                             box-shadow var(--duration-style) var(--ease-style); }
  .clay button:hover { background: color-mix(in oklch, var(--primary) 90%, white); }
  .clay button:active { transform: scale(.96); box-shadow: var(--shadow-press); }
  .clay button:focus-visible { outline: 3px solid var(--ring); outline-offset: 3px; }
  @media (prefers-reduced-motion: reduce) {
    .clay button { transition: none; }
    .clay button:active { transform: none; }
  }
</style>
```

**Fits.**
- Consumer apps for learning, wellbeing, habits, kids and family, where warmth matters more than density.
- Onboarding, empty states and achievement moments inside a calmer product.
- Marketing pages and illustrations for playful brands.
- Touch-first screens with few, large controls.

**Not when.**
- Dense tools, tables and dashboards: every surface costs 20 to 40 px of shadow room and the depth turns into noise.
- Finance, legal, health records or anything where a toy-like feel undercuts trust.
- Interfaces with many nested layers: clay on clay loses the single light source.

**Accessibility traps.**
- Pastel primaries with white text: white on a pastel pink `oklch(0.75 0.12 20)` measures 2.34:1 → darken the fill to about L 0.52 (5.86:1 here) or put dark text on the pastel (WCAG 1.4.3).
- The card edge is a shadow only: card against page measures 1.09:1 → fine for decoration, but never let a shadow be the only boundary of a control; buttons get a filled colour that clears 3:1 against the card (5.73:1 light, 6.24:1 dark, WCAG 1.4.11).
- Focus lost in the soft shadows → a solid 3 px ring with a 2 to 3 px offset in `--ring` (6.81:1 light), never a glow (WCAG 2.4.7).
- Overshoot easing on every press reads as wobble → keep it under 200 ms and drop the scale with `prefers-reduced-motion` (WCAG 2.3.3 at AAA, ux-craft Animation shared rules).
- Rounded display faces at small sizes lose letter shapes → keep Nunito for 20 px and up; body text in the plainer Nunito Sans at 16 px or more.
- Dark mode with near-black surfaces hides the inner shadows → keep card lightness at 0.30 or above and lift higher surfaces lighter (design-knowledge §4.3).
- Large pills tempt tiny secondary actions → every target at least 24 x 24 px (WCAG 2.5.8), 44 px recommended.

**Overlaps in the slop catalogue.**
- `pill-everything`: one large radius on every element and pill buttons is the style's shape.
- `stock-shadow`: the same composite shadow on every card reads as one soft shadow everywhere.
- `box-everything`: content tends to sit in rounded clay boxes, sometimes boxes in boxes.
- `icon-tile`: clay icons in tinted rounded tiles above headings are a common pairing.

Chosen through the brief or the design system's Direction, these are recorded as chosen and not flagged; picked by default, they are reported.

**States.** default; hover (lighter fill); pressed (scale 0.96 and inner shadow); focus-visible (3 px ring with offset); reduced motion (no scale, no transition); dark theme.

**Source.**
- https://hype4.academy/articles/design/claymorphism-in-user-interfaces <!-- vocab: allow -->
- https://en.wikipedia.org/wiki/Neumorphism
- https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html
- https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html
- docs/research/design-knowledge.md §4.2 Pick one depth technique and pair it consistently
- docs/research/design-knowledge.md §2.1 Meet contrast minimums for text, controls and their states
- docs/research/design-knowledge.md §4.3 In dark themes, show depth with lighter surfaces

## Glassmorphism

**What defines it.** Translucent panels that blur what lies behind them, like frosted glass, over a colourful backdrop.
Depth comes from layers of different translucency, a 1 px light edge and a soft shadow. Type is a clean sans; the colour comes from the backdrop, the panels stay near white or near black.
Texture is the backdrop itself: soft gradients or a photo. Motion is slow and mostly about layers sliding over each other.
Precursors are Windows Aero (Vista, 2007) and macOS Big Sur (2020); Michał Malewicz named it in 2020, and Apple's and Microsoft's systems (Fluent "Acrylic") use it as a material.

**Tokens.**

```css
/* Glassmorphism. Fonts: Google Fonts "Manrope" (heading and body).
   Measured contrast (WCAG 2.x, oklch converted to sRGB):
   light: foreground on background 15.90:1, on glass over blue 12.30:1, over pink 12.32:1;
          primary-foreground on primary 6.83:1; muted-foreground on background 8.45:1,
          on glass over blue 6.54:1, over pink 6.55:1; ring on glass 6.76:1; input on glass 4.26:1
   dark:  foreground on background 17.55:1, on glass over violet 12.70:1, over teal 9.85:1;
          primary-foreground on primary 9.89:1; muted-foreground on background 10.97:1,
          on glass over teal 6.15:1; ring on glass 6.91:1; input on glass 4.33:1
   Card colours are translucent; contrast is measured against the card composited over the
   lightest and darkest backdrop stops. */
:root {
  --radius: 1.25rem;
  --background: oklch(0.97 0.01 250); --foreground: oklch(0.22 0.03 260);
  --card: oklch(0.99 0.005 250 / 0.62); --card-foreground: oklch(0.22 0.03 260);
  --popover: oklch(0.99 0.005 250); --popover-foreground: oklch(0.22 0.03 260); /* menus and dialogs stay opaque */
  --primary: oklch(0.47 0.17 260); --primary-foreground: oklch(0.99 0 0);
  --secondary: oklch(1 0 0 / 0.5); --secondary-foreground: oklch(0.22 0.03 260);
  --muted: oklch(1 0 0 / 0.4); --muted-foreground: oklch(0.40 0.03 260);
  --accent: oklch(1 0 0 / 0.6); --accent-foreground: oklch(0.22 0.03 260);
  --border: oklch(1 0 0 / 0.55); /* the light glass edge, decorative */
  --input: oklch(0.50 0.03 260); --ring: oklch(0.40 0.17 260);
  --texture: radial-gradient(60% 50% at 15% 20%, oklch(0.72 0.13 250), transparent 70%),
             radial-gradient(50% 60% at 85% 80%, oklch(0.74 0.13 340), transparent 70%),
             linear-gradient(135deg, oklch(0.72 0.13 250), oklch(0.74 0.13 340));
  --glass-blur: 24px;
  --shadow-card: 0 8px 32px oklch(0.25 0.05 265 / 0.18), inset 0 1px 0 oklch(1 0 0 / 0.6);
  --shadow-press: inset 0 2px 6px oklch(0.25 0.05 265 / 0.25); --border-width: 1px;
  --font-sans: "Manrope", ui-sans-serif, system-ui, sans-serif;
  --font-heading: "Manrope", ui-sans-serif, system-ui, sans-serif;
  --ease-style: cubic-bezier(0.23, 1, 0.32, 1); --duration-style: 220ms;
}
.dark {
  --background: oklch(0.17 0.03 265); --foreground: oklch(0.97 0.005 260);
  --card: oklch(0.22 0.03 265 / 0.6); --card-foreground: oklch(0.97 0.005 260);
  --popover: oklch(0.22 0.03 265); --popover-foreground: oklch(0.97 0.005 260);
  --primary: oklch(0.80 0.11 230); --primary-foreground: oklch(0.20 0.04 240);
  --secondary: oklch(1 0 0 / 0.08); --secondary-foreground: oklch(0.97 0.005 260);
  --muted: oklch(1 0 0 / 0.06); --muted-foreground: oklch(0.82 0.02 260);
  --accent: oklch(1 0 0 / 0.1); --accent-foreground: oklch(0.97 0.005 260);
  --border: oklch(1 0 0 / 0.14);
  --input: oklch(0.72 0.02 260); --ring: oklch(0.85 0.10 230);
  --texture: radial-gradient(60% 50% at 15% 20%, oklch(0.42 0.14 290), transparent 70%),
             radial-gradient(50% 60% at 85% 80%, oklch(0.55 0.10 200), transparent 70%),
             linear-gradient(135deg, oklch(0.42 0.14 290), oklch(0.55 0.10 200));
  --shadow-card: 0 8px 32px oklch(0 0 0 / 0.35), inset 0 1px 0 oklch(1 0 0 / 0.12);
  --shadow-press: inset 0 2px 6px oklch(0 0 0 / 0.4);
}
```

**shadcn.**

```tsx
// npx shadcn@latest add card button
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

export function GlassCard() {
  return (
    <div className="grid min-h-80 place-items-center bg-(image:--texture) p-6">
      <Card
        className="max-w-sm gap-3 rounded-(--radius) border-(length:--border-width) border-border bg-card
          p-6 text-card-foreground shadow-(--shadow-card) backdrop-blur-(--glass-blur) backdrop-saturate-150
          not-supports-[backdrop-filter:blur(1px)]:bg-background
          [@media(prefers-reduced-transparency:reduce)]:bg-background [@media(prefers-reduced-transparency:reduce)]:backdrop-blur-none"
      >
        <CardHeader className="p-0">
          <CardTitle className="font-(family-name:--font-heading) text-xl font-semibold">Storage at 82%</CardTitle>
        </CardHeader>
        <CardContent className="space-y-5 p-0">
          <p className="text-muted-foreground">Archive old projects to free about 4 GB.</p>
          <Button
            className="h-11 rounded-full px-6 hover:bg-primary/90 active:translate-y-px active:shadow-(--shadow-press)
              focus-visible:outline-none focus-visible:ring-[3px] focus-visible:ring-ring
              motion-safe:transition-[box-shadow,background-color,scale,translate] motion-safe:duration-(--duration-style)
              motion-safe:ease-(--ease-style) motion-reduce:transition-none motion-reduce:active:translate-y-0"
          >
            Review projects
          </Button>
        </CardContent>
      </Card>
    </div>
  )
}
```

**HTML/CSS.**

```html
<div class="scene">
  <article class="glass">
    <h2>Storage at 82%</h2>
    <p>Archive old projects to free about 4 GB.</p>
    <button type="button">Review projects</button>
  </article>
</div>
<style>
  .scene { display: grid; place-items: center; min-height: 20rem; padding: 1.5rem; background: var(--texture); }
  .glass { max-width: 24rem; padding: 1.5rem; border-radius: var(--radius); color: var(--card-foreground);
           background: var(--card); border: var(--border-width) solid var(--border); box-shadow: var(--shadow-card);
           -webkit-backdrop-filter: blur(var(--glass-blur)) saturate(1.5); backdrop-filter: blur(var(--glass-blur)) saturate(1.5);
           font-family: var(--font-sans); }
  @supports not (backdrop-filter: blur(1px)) { .glass { background: var(--background); } }
  .glass h2 { margin: 0 0 .5rem; font: 600 1.25rem/1.25 var(--font-heading); }
  .glass p { margin: 0 0 1.25rem; color: var(--muted-foreground); }
  .glass button { min-height: 44px; padding: 0 1.5rem; border: 0; border-radius: 999px; cursor: pointer;
                  background: var(--primary); color: var(--primary-foreground); font: 600 1rem var(--font-sans);
                  transition: transform var(--duration-style) var(--ease-style), box-shadow var(--duration-style); }
  .glass button:hover { background: color-mix(in oklch, var(--primary) 90%, black); }
  .glass button:active { transform: translateY(1px); box-shadow: var(--shadow-press); }
  .glass button:focus-visible { outline: 3px solid var(--ring); outline-offset: 2px; }
  @media (prefers-reduced-motion: reduce) { .glass button { transition: none; } .glass button:active { transform: none; } }
  @media (prefers-reduced-transparency: reduce) { .glass { background: var(--background); backdrop-filter: none; } }
</style>
```

**Fits.**
- Overlays that sit above rich content: media players, maps, photo viewers, video controls.
- Operating-system-like chrome: sidebars, toolbars and sheets over a wallpaper or canvas.
- Marketing and onboarding screens with a strong backdrop and little text.
- Used sparingly, one or two glass layers to show what sits above what.

**Not when.**
- Reading-heavy or form-heavy screens: every line of text sits on a background that changes.
- Dense data views, tables and dashboards, where glass on glass muddies grouping.
- Low-end devices and long lists: `backdrop-filter` over large areas costs frames on scroll.
- Products with a plain white or plain dark page: with nothing behind it, glass is just a grey card.

**Accessibility traps.**
- White text on thin glass over a light backdrop: 20% white glass over light blue measures 1.58:1 → raise the panel to 55 to 65% opacity with a blur of 20 px or more and dark text (12.30:1 here); measure against the lightest and darkest point behind the panel, not the average (WCAG 1.4.3, failure F83).
- Backdrops that move (video, parallax) change the contrast frame by frame → freeze or dim them under text, or make the panel opaque.
- No blur support or an end user who reduces transparency → fall back to the opaque `--background` under `@supports not (backdrop-filter: ...)` and `prefers-reduced-transparency`.
- The 1 px light edge is the only boundary of an input → give inputs `--input` (4.26:1 light, 4.33:1 dark on glass) and buttons a solid fill (WCAG 1.4.11).
- Translucent menus and dialogs over glass stack two blurs and lose text → `--popover` is opaque.
- Focus rings tinted to match the glass disappear → solid `--ring`, 3 px, measured at 6.76:1 and 6.91:1 on glass (WCAG 2.4.7).
- Dark glass over a saturated backdrop lets hue show through muted text → measured at 6.15:1 over teal; recheck when the backdrop changes.
- Pill buttons sized by text → at least 24 x 24 px (WCAG 2.5.8), 44 px recommended; the example uses 44 px.

**Overlaps in the slop catalogue.**
- `glass-cards`: frosted translucent panels as the surface are the style itself.
- `blur-orbs`: the coloured backdrop is usually large blurred shapes behind the content.
- `gradient-surface`: the backdrop and often the buttons are gradients.
- `violet-accent`: glass backdrops drift to violet and indigo unless the brand sets the hues.
- `low-contrast`: text over a changing translucent surface is where contrast fails first.
- `pill-everything`: pill buttons and large radii come with the look.

Chosen through the brief or the design system's Direction, these are recorded as chosen and not flagged; picked by default, they are reported.

**States.** default; hover (darker fill); pressed (1 px down, inner shadow); focus-visible (3 px ring); reduced motion (no movement, no transition); reduced transparency and no backdrop-filter (opaque card); dark theme.

**Source.**
- https://www.nngroup.com/articles/glassmorphism/
- https://en.wikipedia.org/wiki/Glassmorphism
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- docs/research/design-knowledge.md §2.1 Meet contrast minimums for text, controls and their states
- docs/research/design-knowledge.md §4.1 Use elevation to show layering, with a few fixed levels
- docs/research/design-knowledge.md §5.7 Animate cheaply and keep the frame rate steady

## Neumorphism

**What defines it.** "Soft UI": elements share the page's colour and seem pushed out of it or pressed into it, drawn only by a light shadow top-left and a dark shadow bottom-right.
Colour is a single light grey or tinted neutral with little or no accent; type is a quiet sans. Radii are medium, edges have no borders.
Depth is everything: raised for resting, inset for pressed or selected. Motion is the swap from raised to inset.
Jason Kelly named it in 2019 (neo plus skeuomorphism) after Alexander Plyuto's banking-app shot on Dribbble; use by designers fell by 2021, largely over contrast.

**Tokens.**

```css
/* Neumorphism. Fonts: Google Fonts "DM Sans" (heading and body).
   Measured contrast (WCAG 2.x, oklch converted to sRGB):
   light: foreground on background 10.76:1; primary-foreground on primary 6.43:1; muted-foreground on background 5.62:1;
          primary fill on background 5.23:1; ring 5.23:1; input border 3.38:1
   dark:  foreground on background 12.24:1; primary-foreground on primary 9.10:1; muted-foreground on background 6.80:1;
          primary fill on background 7.33:1; ring 7.33:1; input border 3.14:1
   Card = background. The signature (surface the same colour as the page, edges drawn by shadow)
   fails WCAG 1.4.11, so this theme keeps the look on cards and gives every control a visible edge or fill. */
:root {
  --radius: 1rem;
  --background: oklch(0.92 0.01 250); --foreground: oklch(0.30 0.02 255);
  --card: oklch(0.92 0.01 250); --card-foreground: oklch(0.30 0.02 255);
  --primary: oklch(0.48 0.15 255); --primary-foreground: oklch(0.99 0 0);
  --secondary: oklch(0.92 0.01 250); --secondary-foreground: oklch(0.30 0.02 255);
  --muted: oklch(0.89 0.01 250); --muted-foreground: oklch(0.46 0.02 255);
  --accent: oklch(0.89 0.02 250); --accent-foreground: oklch(0.30 0.02 255);
  --border: oklch(0.58 0.02 255); --input: oklch(0.58 0.02 255); --ring: oklch(0.48 0.15 255);
  --shadow-card: 8px 8px 16px oklch(0.76 0.02 255), -8px -8px 16px oklch(1 0 0);
  --shadow-control: 4px 4px 8px oklch(0.76 0.02 255), -4px -4px 8px oklch(1 0 0);
  --shadow-press: inset 4px 4px 8px oklch(0.36 0.12 255 / 0.55), inset -4px -4px 8px oklch(1 0 0 / 0.25);
  --border-width: 0px; /* cards; inputs use 1px var(--input) */
  --font-sans: "DM Sans", ui-sans-serif, system-ui, sans-serif;
  --font-heading: "DM Sans", ui-sans-serif, system-ui, sans-serif;
  --ease-style: cubic-bezier(0.23, 1, 0.32, 1); --duration-style: 150ms;
}
.dark {
  --background: oklch(0.28 0.01 255); --foreground: oklch(0.94 0.01 255);
  --card: oklch(0.28 0.01 255); --card-foreground: oklch(0.94 0.01 255);
  --primary: oklch(0.78 0.11 250); --primary-foreground: oklch(0.20 0.04 255);
  --secondary: oklch(0.28 0.01 255); --secondary-foreground: oklch(0.94 0.01 255);
  --muted: oklch(0.25 0.01 255); --muted-foreground: oklch(0.76 0.015 255);
  --accent: oklch(0.32 0.02 255); --accent-foreground: oklch(0.94 0.01 255);
  --border: oklch(0.56 0.015 255); --input: oklch(0.56 0.015 255); --ring: oklch(0.78 0.11 250);
  --shadow-card: 8px 8px 16px oklch(0.20 0.01 255), -8px -8px 16px oklch(0.36 0.01 255);
  --shadow-control: 4px 4px 8px oklch(0.20 0.01 255), -4px -4px 8px oklch(0.36 0.01 255);
  --shadow-press: inset 4px 4px 8px oklch(0.50 0.10 250 / 0.6), inset -4px -4px 8px oklch(1 0 0 / 0.2);
}
```

**shadcn.**

```tsx
// npx shadcn@latest add card button
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

export function SoftCard() {
  return (
    <Card className="max-w-sm gap-3 rounded-(--radius) border-0 bg-card p-7 text-card-foreground shadow-(--shadow-card)
      contrast-more:border contrast-more:border-border contrast-more:shadow-none">
      <CardHeader className="p-0">
        <CardTitle className="font-(family-name:--font-heading) text-xl font-semibold">Living room</CardTitle>
      </CardHeader>
      <CardContent className="space-y-5 p-0">
        <p className="text-muted-foreground">21 °C now, heating off until 18:00.</p>
        {/* A filled primary keeps the control visible: the raised shadow alone measures about 1.7:1. */}
        <Button
          className="h-11 rounded-(--radius) px-6 shadow-(--shadow-control) hover:bg-primary/90
            active:shadow-(--shadow-press) aria-pressed:shadow-(--shadow-press)
            focus-visible:outline-none focus-visible:ring-[3px] focus-visible:ring-ring
            focus-visible:ring-offset-4 focus-visible:ring-offset-card
            motion-safe:transition-[box-shadow,background-color] motion-safe:duration-(--duration-style)
            motion-safe:ease-(--ease-style) motion-reduce:transition-none"
        >
          Turn heating on
        </Button>
      </CardContent>
    </Card>
  )
}
```

**HTML/CSS.**

```html
<article class="soft">
  <h2>Living room</h2>
  <p>21 °C now, heating off until 18:00.</p>
  <button type="button">Turn heating on</button>
</article>
<style>
  .soft { max-width: 24rem; padding: 1.75rem; border-radius: var(--radius); background: var(--card);
          color: var(--card-foreground); box-shadow: var(--shadow-card); font-family: var(--font-sans); }
  .soft h2 { margin: 0 0 .5rem; font: 600 1.25rem/1.25 var(--font-heading); }
  .soft p { margin: 0 0 1.25rem; color: var(--muted-foreground); }
  .soft button { min-height: 44px; padding: 0 1.5rem; border: 0; border-radius: var(--radius); cursor: pointer;
                 background: var(--primary); color: var(--primary-foreground); font: 600 1rem var(--font-sans);
                 box-shadow: var(--shadow-control);
                 transition: box-shadow var(--duration-style) var(--ease-style), background-color var(--duration-style); }
  .soft button:hover { background: color-mix(in oklch, var(--primary) 90%, black); }
  .soft button:active, .soft button[aria-pressed="true"] { box-shadow: var(--shadow-press); }
  .soft button:focus-visible { outline: 3px solid var(--ring); outline-offset: 4px; }
  .soft input { border: 1px solid var(--input); }
  @media (prefers-reduced-motion: reduce) { .soft button { transition: none; } }
  @media (prefers-contrast: more) { .soft { box-shadow: none; border: 1px solid var(--border); } }
</style>
```

**Fits.**
- Small control surfaces with few elements: smart-home panels, media remotes, calculators, timers.
- Single-purpose kiosk or device screens where controls are large and few.
- Portfolio pieces and concept screens where the material is the point.

**Not when.**
- Forms, tables, lists and any screen with many controls: the controls do not stand out from the page.
- Products used by older end users or in bright light, where low-contrast edges disappear.
- Apps that need many states per control (hover, selected, disabled, error): raised and inset are only two.
- Brands with a strong colour: the style works on one neutral and fights saturated surfaces.

**Accessibility traps.**
- Controls drawn only by shadow: same-colour surface on the page measures 1.00:1, the dark shadow 1.69:1 and the white highlight 1.27:1 → give every control a filled colour or a 1 px border at 3:1 or more (5.23:1 and 3.38:1 here, WCAG 1.4.11).
- Pressed versus raised as the only sign of a toggle's state → add a label, icon or `aria-pressed` with a visible fill change (WCAG 1.4.1, design-knowledge §2.2).
- Disabled controls look like every other soft control → lower the fill and add a text cue; never rely on a lighter shadow.
- Light grey text on light grey to stay "soft" → muted text here measures 5.62:1; do not go above L 0.50 on this background (WCAG 1.4.3).
- Focus drawn as another shadow → solid 3 px `--ring` with a 4 px offset so it clears the outer shadow (WCAG 2.4.7).
- End users who ask for more contrast → `prefers-contrast: more` swaps shadows for a border.
- Dark form: the light shadow becomes a dim grey and edges vanish faster → dark border measures 3.14:1; keep it on every input.
- Small soft circles as buttons → at least 24 x 24 px (WCAG 2.5.8), 44 px recommended.

**Overlaps in the slop catalogue.**
- `low-contrast`: same-colour surfaces and soft grey text are where the style fails thresholds.
- `stock-shadow`: one paired shadow on every card and control is the style.
- `box-everything`: everything sits on its own raised or inset tile.
- `greyscale-collapse`: with one neutral, state and hierarchy can rest on a tint alone.

Chosen through the brief or the design system's Direction, these are recorded as chosen and not flagged; picked by default, they are reported.

**States.** default (raised); hover (darker fill); pressed and `aria-pressed` (inset); focus-visible (3 px ring, 4 px offset); reduced motion (no transition); more contrast (border instead of shadows); dark theme.

**Source.**
- https://en.wikipedia.org/wiki/Neumorphism
- https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- docs/research/design-knowledge.md §2.1 Meet contrast minimums for text, controls and their states
- docs/research/design-knowledge.md §4.4 Make interactive things look interactive
- docs/research/design-knowledge.md §2.2 Never let colour be the only signal

## Neo-Brutalism

**What defines it.** High contrast, blocky layout, thick black borders and hard offset shadows with no blur, on flat fields of two or three bold colours.
Type is loud for headlines (a heavy grotesque, sometimes quirky) and plain for body text. Corners are square or barely rounded.
No gradients and no soft depth: the shadow is a solid block offset by a few pixels. Motion is mechanical: on press the element shifts into its shadow.
It takes the rawness of brutalist web design and adds 1990s graphic colour and order; NN/g names Figma and Gumroad as products that use it.

**Tokens.**

```css
/* Neo-Brutalism. Fonts: Google Fonts "Archivo Black" (heading) and "Archivo" (body).
   Measured contrast (WCAG 2.x, oklch converted to sRGB):
   light: foreground on background 17.83:1, on card 19.41:1; primary-foreground on primary 13.12:1;
          muted-foreground on background 9.20:1; accent-foreground on accent 10.60:1;
          ring on background 7.33:1, ring on primary 5.39:1
   dark:  foreground on background 16.93:1, on card 14.67:1; primary-foreground on primary 13.12:1;
          muted-foreground on background 9.23:1; ring on background 10.13:1 */
:root {
  --radius: 0.25rem;
  --background: oklch(0.97 0.02 100); --foreground: oklch(0.16 0 0);
  --card: oklch(1 0 0); --card-foreground: oklch(0.16 0 0);
  --primary: oklch(0.87 0.17 95); --primary-foreground: oklch(0.16 0 0);
  --secondary: oklch(0.85 0.12 200); --secondary-foreground: oklch(0.16 0 0);
  --muted: oklch(0.93 0.02 100); --muted-foreground: oklch(0.38 0 0);
  --accent: oklch(0.82 0.11 350); --accent-foreground: oklch(0.16 0 0);
  --border: oklch(0.16 0 0); --input: oklch(0.16 0 0); --ring: oklch(0.45 0.22 265);
  --shadow-card: 6px 6px 0 0 var(--border);
  --shadow-control: 4px 4px 0 0 var(--border);
  --shadow-press: 0 0 0 0 var(--border); /* animatable "none" */
  --border-width: 2px;
  --font-sans: "Archivo", ui-sans-serif, system-ui, sans-serif;
  --font-heading: "Archivo Black", "Arial Black", ui-sans-serif, sans-serif;
  --ease-style: steps(2, end); /* mechanical, no glide */
  --duration-style: 80ms;
}
.dark {
  --background: oklch(0.19 0 0); --foreground: oklch(0.97 0 0);
  --card: oklch(0.25 0 0); --card-foreground: oklch(0.97 0 0);
  --primary: oklch(0.87 0.17 95); --primary-foreground: oklch(0.16 0 0);
  --secondary: oklch(0.85 0.12 200); --secondary-foreground: oklch(0.16 0 0);
  --muted: oklch(0.23 0 0); --muted-foreground: oklch(0.78 0 0);
  --accent: oklch(0.82 0.11 350); --accent-foreground: oklch(0.16 0 0);
  --border: oklch(0.97 0 0); --input: oklch(0.97 0 0); --ring: oklch(0.80 0.12 230);
}
```

**shadcn.**

```tsx
// npx shadcn@latest add card button
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

export function BlockCard() {
  return (
    <Card
      className="max-w-sm gap-3 rounded-(--radius) border-(length:--border-width) border-border bg-card p-6
        text-card-foreground shadow-(--shadow-card)"
    >
      <CardHeader className="p-0">
        <CardTitle className="font-(family-name:--font-heading) text-2xl uppercase">Invoice 0142 is due</CardTitle>
      </CardHeader>
      <CardContent className="space-y-5 p-0">
        <p className="text-muted-foreground">Due Friday. The client has opened it twice.</p>
        <Button
          className="h-11 rounded-(--radius) border-(length:--border-width) border-border px-5 font-bold
            text-primary-foreground shadow-(--shadow-control) hover:bg-accent hover:text-accent-foreground
            active:translate-x-1 active:translate-y-1 active:shadow-(--shadow-press)
            focus-visible:outline-none focus-visible:ring-[3px] focus-visible:ring-ring
            focus-visible:ring-offset-2 focus-visible:ring-offset-card
            motion-safe:transition-[box-shadow,scale,translate] motion-safe:duration-(--duration-style)
            motion-safe:ease-(--ease-style) motion-reduce:transition-none"
        >
          Send reminder
        </Button>
      </CardContent>
    </Card>
  )
}
```

**HTML/CSS.**

```html
<article class="block">
  <h2>Invoice 0142 is due</h2>
  <p>Due Friday. The client has opened it twice.</p>
  <button type="button">Send reminder</button>
</article>
<style>
  .block { max-width: 24rem; padding: 1.5rem; border: var(--border-width) solid var(--border);
           border-radius: var(--radius); background: var(--card); color: var(--card-foreground);
           box-shadow: var(--shadow-card); font-family: var(--font-sans); }
  .block h2 { margin: 0 0 .5rem; font: 1.5rem/1.15 var(--font-heading); text-transform: uppercase; }
  .block p { margin: 0 0 1.25rem; color: var(--muted-foreground); }
  .block button { min-height: 44px; padding: 0 1.25rem; cursor: pointer; font: 700 1rem var(--font-sans);
                  border: var(--border-width) solid var(--border); border-radius: var(--radius);
                  background: var(--primary); color: var(--primary-foreground); box-shadow: var(--shadow-control);
                  transition: transform var(--duration-style) var(--ease-style), box-shadow var(--duration-style) var(--ease-style); }
  .block button:hover { background: var(--accent); color: var(--accent-foreground); }
  .block button:active { transform: translate(4px, 4px); box-shadow: var(--shadow-press); }
  .block button:focus-visible { outline: 3px solid var(--ring); outline-offset: 3px; }
  @media (prefers-reduced-motion: reduce) { .block button { transition: none; } }
</style>
```

**Fits.**
- Products for creators, indie tools, portfolios and storefronts that want to be remembered.
- Landing and launch pages with few blocks and one clear action each.
- Internal tools and side projects where an honest, unpolished look suits the audience.
- Moments that need a loud signal: a banner, a pricing block, a call to action inside a quieter app.

**Not when.**
- Dense data, long forms and admin screens: thick borders and offset shadows double the visual weight of every row.
- Audiences that expect calm and trust first: healthcare, banking, legal, enterprise procurement.
- Long reading: loud headline faces and saturated fields tire the eye over many screens.
- Products with many nested components: borders on borders turn into a cage.

**Accessibility traps.**
- Bright pairs used as text and background: yellow on white measures 1.48:1 and yellow on cyan 1.02:1 → bold colours are fields only; text on them is near-black (13.12:1 on the yellow primary, WCAG 1.4.3).
- Quirky or condensed display faces in body text → keep Archivo Black for headings of 24 px and up and set body in Archivo at 16 px or more.
- All-caps headings that wrap to many lines read slowly → uppercase only on short headings, never on paragraphs or buttons longer than three words.
- Focus ring in black disappears into the black borders and shadows → a coloured ring (indigo at 7.33:1 light, light blue at 10.13:1 dark) with an offset (WCAG 2.4.7).
- Category shown only by field colour → add a label or icon (WCAG 1.4.1).
- Press shifts the button 4 px; repeated jumps can bother some end users → no transition under `prefers-reduced-motion`, and never animate the shift in a loop.
- Dark form inverts borders and shadows to white, which can glare → keep the card one step lighter than the page (L 0.25 on 0.19) and the shadow offset small.
- Blocky small buttons → at least 24 x 24 px (WCAG 2.5.8), 44 px recommended.

**Overlaps in the slop catalogue.**
- `hue-clash`: several saturated hues without a role is the style's failure mode.
- `box-everything`: everything bordered, often boxes within bordered boxes.
- `cream-paper`: a warm off-white page is the usual ground.
- `chip-overload`: bordered tags and stickers tend to pile up on items.
- `stat-banner`: big bordered numbers with small labels are a common block.
- `hard-shadow-kit`: one hard offset shadow and thick keylines on every box is the style itself.

Chosen through the brief or the design system's Direction, these are recorded as chosen and not flagged; picked by default, they are reported.

**States.** default; hover (accent fill); pressed (shifts 4 px into the shadow, shadow gone); focus-visible (coloured 3 px ring with offset); reduced motion (no transition); dark theme.

**Source.**
- https://www.nngroup.com/articles/neobrutalism/
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html
- docs/research/design-knowledge.md §2.1 Meet contrast minimums for text, controls and their states
- docs/research/design-knowledge.md §1.3 Build hierarchy with few typefaces and a small set of styles
- docs/research/design-knowledge.md §4.6 Rank actions by emphasis

## Cybercore

**What defines it.** A late-1990s and early-2000s picture of the computer future, as the net arrived: retrofuturism seen from the Y2K years, which is why the two names are often used for each other.
- **Type:** squared, wide display faces for headings, a technical sans for text, and a monospace face for labels and data.
- **Colour:** cyan and acid green lit on blue-black, with magenta kept for glitch offsets.
- **Shape and depth:** near-square corners and hairline frames like a heads-up display. Depth comes from a glow, never from a soft drop shadow.
- **Texture and motion:** scanlines, wireframe grids and glitch splits, borrowed from glitch art's use of data errors. Motion snaps in a few steps instead of easing.

**Tokens.**

```css
/* Cybercore. Fonts: "Orbitron" (heading), "Chakra Petch" (body) and "Share Tech Mono" (mono).
   Measured contrast (WCAG 2.x, oklch converted to sRGB): foreground on background 16.36:1,
   primary-foreground on primary 12.91:1, muted-foreground on background 9.45:1,
   muted-foreground on card 8.91:1, ring on background 14.77:1, ring on card 13.93:1,
   input border on background 3.73:1. Foreground on card under the scanlines 14.14:1.
   Single-theme (dark). The style is light emitted on black; on a light page the glow and the
   scanlines disappear. Put the same values under .dark if the project toggles themes. */
:root {
  --radius: 0.125rem;
  --background: oklch(0.14 0.02 230);
  --foreground: oklch(0.93 0.03 180);
  --card: oklch(0.18 0.025 225);
  --card-foreground: oklch(0.93 0.03 180);
  --primary: oklch(0.85 0.14 195);
  --primary-foreground: oklch(0.16 0.03 230);
  --secondary: oklch(0.26 0.03 220);
  --secondary-foreground: oklch(0.93 0.03 180);
  --muted: oklch(0.22 0.025 220);
  --muted-foreground: oklch(0.76 0.05 195);
  --accent: oklch(0.3 0.045 200);
  --accent-foreground: oklch(0.9 0.1 150);
  --destructive: oklch(0.7 0.19 25);
  --border: oklch(0.52 0.07 200);
  --input: oklch(0.52 0.07 200);
  --ring: oklch(0.88 0.2 145);

  --shadow-card: 0 0 0 1px oklch(0.52 0.07 200), 0 0 20px -6px oklch(0.85 0.14 195 / 0.45);
  --shadow-press: inset 0 0 0 2px oklch(0.88 0.2 145);
  --border-width: 1px;
  --font-sans: "Chakra Petch", ui-sans-serif, system-ui, sans-serif;
  --font-heading: "Orbitron", "Chakra Petch", ui-sans-serif, sans-serif;
  --font-mono: "Share Tech Mono", ui-monospace, monospace;
  --ease-style: steps(3, end);
  --duration-style: 150ms;
  --texture-scanlines: repeating-linear-gradient(0deg, oklch(1 0 0 / 0.04) 0 1px, transparent 1px 3px);
  --glitch-split: 2px 0 oklch(0.65 0.25 340), -2px 0 oklch(0.88 0.2 145);
}
```

**shadcn.**

```tsx
// npx shadcn@latest add card button
import { Button } from "@/components/ui/button"
import { Card, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"

export function NodeCard({ onConnect }: { onConnect: () => void }) {
  return (
    <Card className="max-w-sm rounded-[var(--radius)] border-0 bg-card bg-[image:var(--texture-scanlines)] shadow-[var(--shadow-card)]">
      <CardHeader>
        <p className="font-[family-name:var(--font-mono)] text-xs text-muted-foreground">node 07 / idle</p>
        <CardTitle className="font-[family-name:var(--font-heading)] text-xl tracking-wide [text-shadow:var(--glitch-split)] motion-reduce:[text-shadow:none]">
          Relay offline
        </CardTitle>
        <CardDescription className="text-base text-muted-foreground">
          The relay stopped answering 4 minutes ago. Reconnect to resume the sync.
        </CardDescription>
      </CardHeader>
      <CardFooter>
        <Button
          onClick={onConnect}
          className="h-11 rounded-[var(--radius)] border border-primary bg-transparent px-5 font-[family-name:var(--font-mono)] text-primary
            hover:bg-primary hover:text-primary-foreground
            active:shadow-[var(--shadow-press)]
            focus-visible:ring-0 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring
            motion-safe:transition-colors motion-safe:duration-[var(--duration-style)] motion-safe:ease-[var(--ease-style)]"
        >
          Reconnect
        </Button>
      </CardFooter>
    </Card>
  )
}
```

**HTML/CSS.**

```html
<article class="cy-card">
  <p class="cy-label">node 07 / idle</p>
  <h2>Relay offline</h2>
  <p class="cy-text">The relay stopped answering 4 minutes ago. Reconnect to resume the sync.</p>
  <button type="button" class="cy-btn">Reconnect</button>
</article>
<style>
  .cy-card { max-width: 24rem; padding: 24px; border-radius: var(--radius); color: var(--card-foreground);
             background: var(--texture-scanlines), var(--card); box-shadow: var(--shadow-card);
             font-family: var(--font-sans); }
  .cy-label { margin: 0; font: 0.75rem/1.4 var(--font-mono); color: var(--muted-foreground); }
  .cy-card h2 { margin: 4px 0 8px; font: 700 1.25rem/1.3 var(--font-heading); letter-spacing: 0.04em;
                text-shadow: var(--glitch-split); }
  .cy-text { margin: 0 0 20px; color: var(--muted-foreground); line-height: 1.5; }
  .cy-btn { min-height: 44px; padding: 0 20px; border: var(--border-width) solid var(--primary);
            border-radius: var(--radius); background: transparent; color: var(--primary);
            font: 1rem var(--font-mono); cursor: pointer;
            transition: background-color var(--duration-style) var(--ease-style),
                        color var(--duration-style) var(--ease-style); }
  .cy-btn:hover { background: var(--primary); color: var(--primary-foreground); }
  .cy-btn:active { box-shadow: var(--shadow-press); }
  .cy-btn:focus-visible { outline: 2px solid var(--ring); outline-offset: 2px; }
  @media (prefers-reduced-motion: reduce) {
    .cy-btn { transition: none; }
    .cy-card h2 { text-shadow: none; }
  }
</style>
```

**Fits.**
- Developer tools, network and device monitors, terminals, security and infrastructure consoles where the data is the product.
- Music, club and fashion releases, game launches, and fan or community sites for an audience that knows the look.
- Short campaign pages and event microsites where one screen carries the mood.

**Not when.**
- Long reading: wide display faces and monospace body text slow reading of anything past a paragraph.
- Health, finance, government or any service where end users need calm and trust more than atmosphere.
- Dense forms and data entry for a general audience: hairline frames on black make field edges hard to find.
- Older and low-vision end users, who lose thin cyan strokes and small mono text on black first.

**Accessibility traps.**
- Pure green or cyan at full chroma on black looks bright but thin strokes vanish → keep body text at the light, low-chroma foreground (16.36:1) and use the saturated cyan only for controls and large text (1.4.3, 4.5:1).
- Glitch animation that flickers the whole card or swaps colours fast → no flashing above 3 per second, no saturated red flashes (2.3.1); the split here is static, and it is removed under reduced motion (2.3.3).
- Chromatic split on small text doubles the edges → only on headings at 20 px or more, never on body or labels.
- Scanlines behind text → keep their alpha at 4% or below; measured foreground on the lined card 14.14:1, muted text 8.17:1.
- Hairline borders on black drop below 3:1 → input borders measured 3.73:1 (1.4.11); do not dim them for mood.
- Glow as the focus indicator is diffuse and has no clear edge → a solid 2 px acid-green outline, 14.77:1 on the page (2.4.7, 2.4.13).
- Status shown only as green or magenta → add a word or an icon with a label (1.4.1).
- Monospace label text at 12 px → keep it to metadata and never smaller than 12 px; set anything end users must read at 16 px.
- Targets: 44 px high buttons; never under 24 px (2.5.8).

**Overlaps in the slop catalogue.**
- `neon-glow`: the card shadow is a coloured glow with no offset on a dark page.
- `acid-accent`: one saturated acid green or cyan on near-black is the palette.
- `mono-costume`: monospace on labels that are not code is part of the look.
- `eyebrow-label`: the small mono label above the heading.
- `shimmer-bounce`: glitch effects used as decoration rather than to show a state.
- `audience-mismatch`: the look reads as hostile to end users who did not come for it.

Chosen through the brief or the design system's Direction, these are recorded as chosen and not flagged; picked by default, they are reported.

**States.** rest; hover (fills with cyan in three steps); press (inset green frame); focus-visible (2 px green outline, offset 2 px); reduced motion (no colour transition, no glitch split); text at 200% zoom.

**Source.**
- https://en.wikipedia.org/wiki/Y2K_aesthetic (names cybercore as a synonym for the original retrofuturistic Y2K look)
- https://en.wikipedia.org/wiki/Glitch_art (glitches used for aesthetic purposes; data manipulation and distortion)
- https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html
- docs/research/design-knowledge.md §2.1 Meet contrast minimums for text, controls and their states
- docs/research/design-knowledge.md §4.3 In dark themes, show depth with lighter surfaces
- docs/research/design-knowledge.md §5.6 Respect reduced-motion settings and offer alternatives

## Cyberpunk

**What defines it.** The science fiction of the 1980s, "high tech, low life", from Gibson's *Neuromancer* (1984) and Scott's *Blade Runner* (1982), and the dense night cities they drew on.
- **Type:** condensed, angular sans faces, set in caps for headings.
- **Colour:** a near-black ground with one hard signal colour, most often warning yellow, plus cyan and magenta for secondary signals.
- **Shape and depth:** square edges with cut corners like stamped metal. Flat, layered panels, with no soft shadows.
- **Texture and motion:** hazard stripes, panel seams and numbers printed on parts. Motion is fast and mechanical: snaps and short slides.

**Tokens.**

```css
/* Cyberpunk. Fonts: "Oxanium" (heading) and "Rajdhani" (body).
   Measured contrast (WCAG 2.x, oklch converted to sRGB): foreground on background
   17.42:1, primary-foreground on primary 16.11:1, muted-foreground on background 8.73:1,
   muted-foreground on card 8.16:1, ring on background 13.70:1, ring on card 12.81:1,
   input border on background 3.35:1, destructive on background 5.55:1.
   Single-theme (dark). The cut-corner yellow-on-black panels lose their meaning on white,
   and yellow text on white cannot reach 3:1. Put the same values under .dark if the project
   toggles themes. */
:root {
  --radius: 0rem;
  --background: oklch(0.13 0.01 260);
  --foreground: oklch(0.95 0.02 100);
  --card: oklch(0.18 0.015 260);
  --card-foreground: oklch(0.95 0.02 100);
  --primary: oklch(0.92 0.19 105);
  --primary-foreground: oklch(0.13 0.01 260);
  --secondary: oklch(0.25 0.02 260);
  --secondary-foreground: oklch(0.95 0.02 100);
  --muted: oklch(0.21 0.015 260);
  --muted-foreground: oklch(0.74 0.02 260);
  --accent: oklch(0.28 0.04 200);
  --accent-foreground: oklch(0.86 0.11 195);
  --destructive: oklch(0.65 0.23 20);
  --border: oklch(0.5 0.03 260);
  --input: oklch(0.5 0.03 260);
  --ring: oklch(0.86 0.11 195);

  --shadow-card: none;
  --shadow-press: none;
  --border-width: 1px;
  --font-sans: "Rajdhani", ui-sans-serif, system-ui, sans-serif;
  --font-heading: "Oxanium", "Rajdhani", ui-sans-serif, sans-serif;
  --ease-style: cubic-bezier(0.7, 0, 0.3, 1);
  --duration-style: 120ms;
  --cut: 14px;
  --clip-corner: polygon(0 0, calc(100% - var(--cut)) 0, 100% var(--cut), 100% 100%, var(--cut) 100%, 0 calc(100% - var(--cut)));
  --texture-hazard: repeating-linear-gradient(-45deg, oklch(0.92 0.19 105) 0 6px, oklch(0.13 0.01 260) 6px 12px);
}
```

**shadcn.**

```tsx
// npx shadcn@latest add card button
import { Button } from "@/components/ui/button"
import { Card, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"

export function ContractCard({ onAccept }: { onAccept: () => void }) {
  return (
    // The clip is on the card only: clip-path would cut off the button's focus outline.
    <Card className="max-w-sm rounded-none border-0 bg-card pt-0 [clip-path:var(--clip-corner)]">
      <div aria-hidden="true" className="h-2 bg-[image:var(--texture-hazard)]" />
      <CardHeader>
        <CardTitle className="font-[family-name:var(--font-heading)] text-2xl uppercase">Night shift open</CardTitle>
        <CardDescription className="font-[family-name:var(--font-sans)] text-base text-muted-foreground">
          Three deliveries across the east district before 04:00. Pay on completion.
        </CardDescription>
      </CardHeader>
      <CardFooter>
        <Button
          onClick={onAccept}
          className="h-11 rounded-none bg-transparent bg-[image:linear-gradient(135deg,transparent_10px,var(--primary)_10px)] px-6
            font-[family-name:var(--font-heading)] uppercase text-primary-foreground
            hover:bg-transparent hover:bg-[image:linear-gradient(135deg,transparent_10px,var(--accent-foreground)_10px)]
            active:translate-x-0.5
            focus-visible:ring-0 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring
            motion-safe:transition-transform motion-safe:duration-[var(--duration-style)] motion-safe:ease-[var(--ease-style)]
            motion-reduce:active:translate-x-0"
        >
          Accept job
        </Button>
      </CardFooter>
    </Card>
  )
}
```

**HTML/CSS.**

```html
<article class="cp-card">
  <div class="cp-stripe" aria-hidden="true"></div>
  <h2>Night shift open</h2>
  <p>Three deliveries across the east district before 04:00. Pay on completion.</p>
  <button type="button" class="cp-btn">Accept job</button>
</article>
<style>
  .cp-card { max-width: 24rem; padding: 0 24px 24px; background: var(--card); color: var(--card-foreground);
             clip-path: var(--clip-corner); font-family: var(--font-sans); }
  .cp-stripe { height: 8px; margin: 0 -24px 20px; background: var(--texture-hazard); }
  .cp-card h2 { margin: 0 0 8px; font: 700 1.5rem/1.2 var(--font-heading); text-transform: uppercase; }
  .cp-card p { margin: 0 0 20px; color: var(--muted-foreground); font-size: 1rem; line-height: 1.5; }
  .cp-btn { min-height: 44px; padding: 0 24px; border: 0; border-radius: 0; cursor: pointer;
            background: linear-gradient(135deg, transparent 10px, var(--primary) 10px);
            color: var(--primary-foreground); font: 700 1rem var(--font-heading); text-transform: uppercase;
            transition: transform var(--duration-style) var(--ease-style); }
  .cp-btn:hover { background: linear-gradient(135deg, transparent 10px, var(--accent-foreground) 10px); }
  .cp-btn:active { transform: translateX(2px); }
  .cp-btn:focus-visible { outline: 2px solid var(--ring); outline-offset: 2px; }
  @media (prefers-reduced-motion: reduce) {
    .cp-btn { transition: none; }
    .cp-btn:active { transform: none; }
  }
</style>
```

**Fits.**
- Games, game companions, mod tools and launchers, and esports overlays.
- Tools that should feel industrial: logistics boards, fleet and drone control, maker and hardware dashboards.
- Music, streetwear and event campaigns aimed at an audience raised on the genre.

**Not when.**
- Products for children, care, wellbeing or grief: the look carries menace and decay on purpose.
- Long reading and help content: condensed caps headings and narrow faces slow reading.
- Dense enterprise tables: cut corners and stripes compete with the data, and yellow used everywhere stops meaning "act here".
- Brands that need warmth or quiet trust.

**Accessibility traps.**
- Cyan focus ring on a yellow button measured 1.18:1 → put the ring outside the button with a 2 px offset so it sits on the dark page (13.70:1); never draw it inset on the yellow (2.4.7, 2.4.13).
- `clip-path` on a control clips its own outline and shadow, so focus disappears → cut the button's corner with a background gradient instead, and clip only non-focusable panels with enough padding (2.4.7).
- Yellow as the only signal of what to press, and red or yellow as the only signal of danger → add a label or icon with text (1.4.1).
- Condensed caps headings hurt legibility at small sizes → caps for headings 20 px and up only; body in sentence case at 16 px.
- Flickering neon signs or strobing warnings → no more than 3 flashes per second and no saturated red flashes (2.3.1).
- Hazard stripes behind text cut through letters → stripes are decoration in their own strip, never behind text.
- The red destructive colour sits close to magenta accents → measured 5.55:1 on the page; pair it with the word "Delete" or "Cancel job", not colour alone.
- Targets: 44 px high buttons; never under 24 px (2.5.8).

**Overlaps in the slop catalogue.**
- `acid-accent`: one saturated yellow signal on near-black.
- `idle-decoration`: hazard stripes and cut corners on screens whose subject has nothing industrial about it.
- `audience-mismatch`: the dystopian tone sits badly with general consumer audiences.
- `neon-glow`: likely when cyan or magenta glow is added for the night-city feel.

Chosen through the brief or the design system's Direction, these are recorded as chosen and not flagged; picked by default, they are reported.

**States.** rest; hover (yellow to cyan); press (2 px nudge sideways); focus-visible (2 px cyan outline on the dark page, offset 2 px); reduced motion (no nudge, no transition); text at 200% zoom.

**Source.**
- https://en.wikipedia.org/wiki/Cyberpunk (origins in Bethke, Gibson's *Neuromancer* and *Blade Runner*; "high tech" with "lowlife")
- https://www.w3.org/WAI/WCAG22/Understanding/focus-appearance.html
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- docs/research/design-knowledge.md §2.2 Never let colour be the only signal
- docs/research/design-knowledge.md §9.3 Keep focus visible and never hidden
- docs/research/design-knowledge.md §4.6 Rank actions by emphasis

## Synthwave

**What defines it.** The look of the synthwave music scene of the late 2000s, a reverent remake of the 1980s that draws on *Blade Runner*, 8- and 16-bit games and VHS-era television. The "outrun" branch takes its name from the 1986 arcade game *Out Run*.
- **Type:** wide, rounded sci-fi display faces for headings, a clean geometric sans for text.
- **Colour:** magenta and hot pink against deep violet, cyan for a second signal, and a sunset band from amber through pink to purple.
- **Shape and depth:** soft corners. Depth comes from a coloured glow and a perspective grid that runs to the horizon.
- **Texture and motion:** gridlines, VHS tracking lines and chrome lettering. Motion is slow and cruising: long eases and gentle glows.

**Tokens.**

```css
/* Synthwave. Fonts: "Audiowide" (heading) and "Exo 2" (body).
   Measured contrast (WCAG 2.x, oklch converted to sRGB): foreground on
   background 16.58:1, primary-foreground on primary 5.59:1, muted-foreground on background
   9.45:1, muted-foreground on card 8.62:1, ring on background 13.60:1, ring on card 12.40:1,
   input border on background 3.46:1 and on the card 3.15:1. Foreground over a grid line on the card 11.05:1.
   Single-theme (dark). The style is night driving: neon and sunset need a dark violet ground,
   and on a light page magenta glow turns into a pink smear. Put the same values under .dark
   if the project toggles themes. */
:root {
  --radius: 0.5rem;
  --background: oklch(0.17 0.06 295);
  --foreground: oklch(0.95 0.02 320);
  --card: oklch(0.22 0.07 295);
  --card-foreground: oklch(0.95 0.02 320);
  --primary: oklch(0.66 0.25 355);
  --primary-foreground: oklch(0.15 0.05 295);
  --secondary: oklch(0.3 0.08 295);
  --secondary-foreground: oklch(0.95 0.02 320);
  --muted: oklch(0.25 0.07 295);
  --muted-foreground: oklch(0.78 0.06 310);
  --accent: oklch(0.32 0.1 300);
  --accent-foreground: oklch(0.87 0.12 200);
  --destructive: oklch(0.72 0.17 30);
  --border: oklch(0.5 0.12 310);
  --input: oklch(0.53 0.12 310);
  --ring: oklch(0.87 0.12 200);

  --shadow-card: 0 0 0 1px oklch(0.5 0.12 310), 0 16px 40px -16px oklch(0.66 0.25 355 / 0.55);
  --shadow-press: 0 0 0 1px oklch(0.66 0.25 355), 0 0 12px -2px oklch(0.66 0.25 355 / 0.6);
  --border-width: 1px;
  --font-sans: "Exo 2", ui-sans-serif, system-ui, sans-serif;
  --font-heading: "Audiowide", "Exo 2", ui-sans-serif, sans-serif;
  --ease-style: cubic-bezier(0.22, 1, 0.36, 1);
  --duration-style: 240ms;
  --gradient-sunset: linear-gradient(180deg, oklch(0.82 0.15 75), oklch(0.66 0.25 355) 55%, oklch(0.45 0.2 300));
  --texture-grid: linear-gradient(oklch(0.66 0.25 355 / 0.25) 1px, transparent 1px),
                  linear-gradient(90deg, oklch(0.66 0.25 355 / 0.25) 1px, transparent 1px);
  --texture-grid-size: 32px 32px;
}
```

**shadcn.**

```tsx
// npx shadcn@latest add card button
import { Button } from "@/components/ui/button"
import { Card, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"

export function MixtapeCard({ onPlay }: { onPlay: () => void }) {
  return (
    <Card className="max-w-sm overflow-hidden rounded-[var(--radius)] border-0 bg-card pt-0 shadow-[var(--shadow-card)]">
      <div aria-hidden="true" className="h-24 bg-[image:var(--gradient-sunset)]" />
      <CardHeader>
        <CardTitle className="font-[family-name:var(--font-heading)] text-2xl">Coastline at 2 AM</CardTitle>
        <CardDescription className="font-[family-name:var(--font-sans)] text-base text-muted-foreground">
          Twelve tracks, 48 minutes. Recorded on analog synths and mixed to tape.
        </CardDescription>
      </CardHeader>
      <CardFooter className="bg-[image:var(--texture-grid)] bg-[size:var(--texture-grid-size)] pt-6">
        <Button
          onClick={onPlay}
          className="h-11 rounded-[var(--radius)] px-6 font-[family-name:var(--font-heading)]
            hover:bg-primary hover:shadow-[var(--shadow-press)]
            active:scale-[0.97]
            focus-visible:ring-0 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring
            motion-safe:transition-[box-shadow,scale,translate] motion-safe:duration-[var(--duration-style)] motion-safe:ease-[var(--ease-style)]
            motion-reduce:active:scale-100"
        >
          Play the tape
        </Button>
      </CardFooter>
    </Card>
  )
}
```

**HTML/CSS.**

```html
<article class="sw-card">
  <div class="sw-sun" aria-hidden="true"></div>
  <div class="sw-body">
    <h2>Coastline at 2 AM</h2>
    <p>Twelve tracks, 48 minutes. Recorded on analog synths and mixed to tape.</p>
    <button type="button" class="sw-btn">Play the tape</button>
  </div>
</article>
<style>
  .sw-card { max-width: 24rem; overflow: hidden; border-radius: var(--radius); background: var(--card);
             color: var(--card-foreground); box-shadow: var(--shadow-card); font-family: var(--font-sans); }
  .sw-sun { height: 96px; background: var(--gradient-sunset); }
  .sw-body { padding: 20px 24px 24px; background-image: var(--texture-grid); background-size: var(--texture-grid-size); }
  .sw-card h2 { margin: 0 0 8px; font: 1.5rem/1.25 var(--font-heading); }
  .sw-card p { margin: 0 0 20px; color: var(--muted-foreground); line-height: 1.5; }
  .sw-btn { min-height: 44px; padding: 0 24px; border: 0; border-radius: var(--radius); cursor: pointer;
            background: var(--primary); color: var(--primary-foreground); font: 1rem var(--font-heading);
            transition: transform var(--duration-style) var(--ease-style), box-shadow var(--duration-style) var(--ease-style); }
  .sw-btn:hover { box-shadow: var(--shadow-press); }
  .sw-btn:active { transform: scale(0.97); }
  .sw-btn:focus-visible { outline: 2px solid var(--ring); outline-offset: 2px; }
  @media (prefers-reduced-motion: reduce) {
    .sw-btn { transition: none; }
    .sw-btn:active { transform: none; }
  }
</style>
```

**Fits.**
- Music players, playlists, radio and podcast pages, album and tour sites.
- Retro and arcade games, racing games, and their storefront and launcher pages.
- Night-time and leisure products: event listings, nightlife guides, creative coding showcases.

**Not when.**
- Work tools used all day: saturated magenta and grids tire the eye over hours.
- Anything where the 1980s nostalgia has no link to the subject, such as banking, legal or medical products.
- Data-dense screens: grid textures compete with tables and charts.
- Print, or bright outdoor use on phones, where the dark violet ground washes out.

**Accessibility traps.**
- White text on the magenta button, the scene's usual pairing, measured 3.54:1 and fails for normal text → dark violet text on magenta, measured 5.59:1 (1.4.3).
- Text set on the sunset gradient: the amber top against the light foreground measured 1.37:1 → keep the sunset as a picture band with no text, or put text on a solid panel over it.
- Gradient or chrome-filled headings change contrast along each letter → set headings in solid foreground; check the worst point if a gradient is chosen.
- Grid lines behind text → 25% magenta lines; measured foreground 11.05:1 and muted text 6.30:1 on a line; keep lines out of dense text areas.
- VHS tracking flicker, neon buzz and pulsing glows → no more than 3 flashes per second (2.3.1), and stop looping effects after 5 seconds or give a pause control (2.2.2); none under reduced motion (2.3.3).
- Wide display faces at small sizes → display face for headings 20 px and up only.
- Magenta glow as focus is blurry → a solid 2 px cyan outline, 13.60:1 on the page (2.4.7).
- Targets: 44 px high buttons; never under 24 px (2.5.8).

**Overlaps in the slop catalogue.**
- `neon-glow`: magenta glow with no offset on a dark page is the button's hover.
- `gradient-surface`: the sunset band is a gradient surface.
- `gradient-text`: likely when chrome or sunset headings are added.
- `violet-accent`: the violet ground and purple end of the sunset sit in the violet band.
- `hue-clash`: magenta, cyan, amber and violet together risk hues without roles.

Chosen through the brief or the design system's Direction, these are recorded as chosen and not flagged; picked by default, they are reported.

**States.** rest; hover (magenta glow); press (scale to 97%); focus-visible (2 px cyan outline, offset 2 px); reduced motion (no scale, no transition); text at 200% zoom.

**Source.**
- https://en.wikipedia.org/wiki/Synthwave (mid-to-late 2000s origin; *Blade Runner*, 8- and 16-bit games; outrun's "magenta neon" and "gridlines")
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html
- docs/research/design-knowledge.md §2.1 Meet contrast minimums for text, controls and their states
- docs/research/design-knowledge.md §5.3 The more often people see it, the less it should move

## Y2K Aesthetic

**What defines it.** The optimistic consumer future of the late 1990s and early 2000s, named for the year-2000 computer scare, and spread by Y2K futurism in graphic design.
- **Type:** wide, extended display faces and rounded sans faces.
- **Colour:** icy blues, silver, sleek white and metallic chrome, with hot pink, lime or orange for accents.
- **Shape:** soft "blobject" shapes and large rounded corners, from the products of the time with translucent plastic cases in bright colours.
- **Depth:** glossy highlights, bevels and inner shine, so controls look like moulded plastic.
- **Texture and motion:** chrome gradients and translucency. Motion is springy and light.

**Tokens.**

```css
/* Y2K Aesthetic. Fonts: "Michroma" (heading) and "Nunito" (body).
   Measured contrast (WCAG 2.x, oklch converted to sRGB):
   light: foreground on background 15.47:1, primary-foreground on primary 5.74:1,
   muted-foreground on background 6.08:1, muted-foreground on card 6.63:1, ring on background
   3.92:1, ring on card 4.27:1, input border on background 3.51:1; white on primary under the
   gloss where the label sits (10% white) 4.74:1.
   dark: foreground on background 16.30:1, primary-foreground on primary 9.66:1,
   muted-foreground on background 8.79:1, muted-foreground on card 7.91:1, ring on background
   9.50:1, ring on card 8.54:1, input border on background 3.89:1.
   Light and dark. */
:root {
  --radius: 1.25rem;
  --background: oklch(0.96 0.015 240);
  --foreground: oklch(0.22 0.04 260);
  --card: oklch(0.99 0.005 240);
  --card-foreground: oklch(0.22 0.04 260);
  --primary: oklch(0.52 0.2 262);
  --primary-foreground: oklch(1 0 0);
  --secondary: oklch(0.9 0.04 330);
  --secondary-foreground: oklch(0.3 0.08 340);
  --muted: oklch(0.92 0.02 240);
  --muted-foreground: oklch(0.47 0.04 255);
  --accent: oklch(0.9 0.05 200);
  --accent-foreground: oklch(0.3 0.05 230);
  --destructive: oklch(0.55 0.21 25);
  --border: oklch(0.82 0.03 240);
  --input: oklch(0.6 0.04 250);
  --ring: oklch(0.6 0.2 330);

  --shadow-card: inset 0 1px 0 oklch(1 0 0 / 0.9), 0 10px 28px -12px oklch(0.5 0.15 260 / 0.35);
  --shadow-press: inset 0 2px 6px oklch(0.3 0.1 260 / 0.35);
  --border-width: 1px;
  --font-sans: "Nunito", ui-rounded, system-ui, sans-serif;
  --font-heading: "Michroma", "Nunito", ui-sans-serif, sans-serif;
  --ease-style: cubic-bezier(0.34, 1.56, 0.64, 1);
  --duration-style: 200ms;
  --gloss: linear-gradient(180deg, oklch(1 0 0 / 0.3), oklch(1 0 0 / 0) 50%);
  --chrome: linear-gradient(180deg, oklch(0.98 0 0), oklch(0.82 0.01 250) 48%, oklch(0.7 0.02 250) 52%, oklch(0.94 0.01 250));
}
.dark {
  --background: oklch(0.18 0.04 260);
  --foreground: oklch(0.95 0.01 240);
  --card: oklch(0.23 0.05 260);
  --card-foreground: oklch(0.95 0.01 240);
  --primary: oklch(0.78 0.13 230);
  --primary-foreground: oklch(0.18 0.04 260);
  --secondary: oklch(0.32 0.08 330);
  --secondary-foreground: oklch(0.92 0.05 340);
  --muted: oklch(0.27 0.04 260);
  --muted-foreground: oklch(0.76 0.03 250);
  --accent: oklch(0.3 0.05 220);
  --accent-foreground: oklch(0.9 0.05 200);
  --destructive: oklch(0.7 0.19 25);
  --border: oklch(0.4 0.05 260);
  --input: oklch(0.55 0.05 255);
  --ring: oklch(0.8 0.14 330);
  --shadow-card: inset 0 1px 0 oklch(1 0 0 / 0.12), 0 10px 28px -12px oklch(0 0 0 / 0.6);
  --gloss: linear-gradient(180deg, oklch(1 0 0 / 0.18), oklch(1 0 0 / 0) 50%);
}
```

**shadcn.**

```tsx
// npx shadcn@latest add card button
import { Button } from "@/components/ui/button"
import { Card, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"

export function ThemePackCard({ onInstall }: { onInstall: () => void }) {
  return (
    <Card className="max-w-sm rounded-[var(--radius)] border bg-card pt-0 shadow-[var(--shadow-card)]">
      <div aria-hidden="true" className="h-3 rounded-t-[var(--radius)] bg-[image:var(--chrome)]" />
      <CardHeader>
        <CardTitle className="font-[family-name:var(--font-heading)] text-xl">Frost skin pack</CardTitle>
        <CardDescription className="font-[family-name:var(--font-sans)] text-base text-muted-foreground">
          Six desktop skins in ice blue and silver, with matching cursors and sounds.
        </CardDescription>
      </CardHeader>
      <CardFooter>
        <Button
          onClick={onInstall}
          className="h-11 rounded-full bg-primary bg-[image:var(--gloss)] px-6 font-[family-name:var(--font-sans)] font-bold
            hover:-translate-y-px hover:bg-primary
            active:translate-y-0 active:shadow-[var(--shadow-press)]
            focus-visible:ring-0 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring
            motion-safe:transition-[background-color,scale,translate] motion-safe:duration-[var(--duration-style)] motion-safe:ease-[var(--ease-style)]
            motion-reduce:hover:translate-y-0"
        >
          Install pack
        </Button>
      </CardFooter>
    </Card>
  )
}
```

**HTML/CSS.**

```html
<article class="y2k-card">
  <div class="y2k-chrome" aria-hidden="true"></div>
  <h2>Frost skin pack</h2>
  <p>Six desktop skins in ice blue and silver, with matching cursors and sounds.</p>
  <button type="button" class="y2k-btn">Install pack</button>
</article>
<style>
  .y2k-card { max-width: 24rem; padding: 0 24px 24px; overflow: hidden; border-radius: var(--radius);
              border: var(--border-width) solid var(--border); background: var(--card);
              color: var(--card-foreground); box-shadow: var(--shadow-card); font-family: var(--font-sans); }
  .y2k-chrome { height: 12px; margin: 0 -24px 20px; background: var(--chrome); }
  .y2k-card h2 { margin: 0 0 8px; font: 1.25rem/1.3 var(--font-heading); }
  .y2k-card p { margin: 0 0 20px; color: var(--muted-foreground); line-height: 1.5; }
  .y2k-btn { min-height: 44px; padding: 0 24px; border: 0; border-radius: 999px; cursor: pointer;
             background: var(--gloss), var(--primary); color: var(--primary-foreground); font: 700 1rem var(--font-sans);
             transition: transform var(--duration-style) var(--ease-style); }
  .y2k-btn:hover { transform: translateY(-1px); }
  .y2k-btn:active { transform: none; box-shadow: var(--shadow-press); }
  .y2k-btn:focus-visible { outline: 2px solid var(--ring); outline-offset: 2px; }
  @media (prefers-reduced-motion: reduce) {
    .y2k-btn { transition: none; }
    .y2k-btn:hover { transform: none; }
  }
</style>
```

**Fits.**
- Consumer apps with a playful, youthful audience: music, fashion, beauty, social and messaging.
- Personalisation products: themes, skins, wallpapers, avatars and stickers.
- Gadget and accessory launches, and nostalgia products for people who grew up with the era.

**Not when.**
- Serious or regulated services, where gloss reads as unserious.
- Dense dashboards and admin tools: bevels, chrome bars and large radii use space and add visual noise to every row.
- Products whose audience has no tie to the era and no taste for its gloss.
- Brands built on calm restraint or editorial type.

**Accessibility traps.**
- White text on chrome or silver, a common pairing in the era, measured 1.74:1 on the mid silver → dark foreground on chrome (6.50:1 on the darkest stop), or keep chrome purely decorative (1.4.3).
- Gloss highlight behind button text lowers contrast: at 20% white over the primary it measured 3.90:1 → keep the gloss at 30% at the top edge fading to 0 by the middle, where the label sits (4.74:1 at 10%).
- Translucent plastic panels change contrast with whatever scrolls behind them → solid card colour behind text; translucency only on decorative layers.
- Pink focus ring on the light page measured 3.92:1, near the floor → do not lighten it; it must stay at 3:1 or more against background and card (2.4.7, 2.4.13).
- Extended display faces lose legibility below 20 px → headings only; body in the rounded sans at 16 px.
- Bouncy overshoot easing on every hover → keep the overshoot to small moves, and remove movement under reduced motion (2.3.3).
- Pink and blue as the only difference between selected and unselected → add a check, weight or label (1.4.1).
- Dark mode: chrome gradients look grey and muddy on dark grounds → swap the chrome bar for a lighter surface step or a thin light border in `.dark`.
- Targets: 44 px high pills; never under 24 px (2.5.8).

**Overlaps in the slop catalogue.**
- `pill-everything`: pill buttons and a large radius on the cards.
- `gradient-surface`: gloss and chrome gradients on buttons and bars.
- `glass-cards`: likely when the translucent plastic is turned into frosted panels.
- `hover-lift`: the button rises on hover.
- `stock-shadow`: the same soft shadow under every card.

Chosen through the brief or the design system's Direction, these are recorded as chosen and not flagged; picked by default, they are reported.

**States.** rest; hover (rises 1 px); press (pressed-in inner shadow); focus-visible (2 px pink outline, offset 2 px); reduced motion (no rise, no transition); dark mode; text at 200% zoom.

**Source.**
- https://en.wikipedia.org/wiki/Y2K_aesthetic (late 1990s and early 2000s; translucent casings, chrome and sleek whites, blobject design, rounded fonts, hot pink and lime)
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- https://www.w3.org/WAI/WCAG22/Understanding/focus-appearance.html
- docs/research/design-knowledge.md §4.4 Make interactive things look interactive
- docs/research/design-knowledge.md §2.6 Design every colour for light, dark and high-contrast settings

## Pixel Art

**What defines it.** Images built from pixels placed one at a time and left visible, from the low-resolution graphics of 8-bit and 16-bit computers, arcade machines and consoles of the late 1970s to the 1990s, and older crafts such as mosaic and cross-stitch.
- **Type:** bitmap-style faces, a blocky display face for headings and a more readable pixel sans for text.
- **Colour:** a small fixed palette, with dithered checkerboards standing in for extra shades.
- **Shape:** square corners, or corners stepped one pixel at a time. Everything snaps to a pixel grid, here 4 px.
- **Depth:** solid dark outlines and hard offset shadows with no blur.
- **Motion:** in frames. Moves step instead of ease.

**Tokens.**

```css
/* Pixel Art. Fonts: "Press Start 2P" (heading) and "Pixelify Sans" (body).
   Measured contrast (WCAG 2.x, oklch converted to sRGB):
   light: foreground on background 15.68:1, primary-foreground on primary 5.63:1,
   muted-foreground on background 6.44:1, muted-foreground on card 7.45:1, ring on background
   5.45:1, ring on card 6.31:1, border on background 15.68:1; muted text over the dither 6.32:1.
   dark: foreground on background 15.68:1, primary-foreground on primary 10.30:1,
   muted-foreground on background 9.06:1, muted-foreground on card 7.79:1, ring on background
   10.63:1, ring on card 9.14:1, border on background 8.15:1.
   Light and dark. */
:root {
  --radius: 0rem;
  --pixel: 4px;
  --background: oklch(0.95 0.01 260);
  --foreground: oklch(0.2 0.03 270);
  --card: oklch(1 0 0);
  --card-foreground: oklch(0.2 0.03 270);
  --primary: oklch(0.5 0.15 145);
  --primary-foreground: oklch(1 0 0);
  --secondary: oklch(0.88 0.1 95);
  --secondary-foreground: oklch(0.25 0.05 80);
  --muted: oklch(0.9 0.01 260);
  --muted-foreground: oklch(0.45 0.03 265);
  --accent: oklch(0.88 0.06 230);
  --accent-foreground: oklch(0.25 0.06 260);
  --destructive: oklch(0.52 0.2 25);
  --border: oklch(0.2 0.03 270);
  --input: oklch(0.2 0.03 270);
  --ring: oklch(0.5 0.2 265);

  --shadow-card: var(--pixel) var(--pixel) 0 0 oklch(0.2 0.03 270);
  --shadow-press: none;
  --border-width: 4px;
  --font-sans: "Pixelify Sans", ui-sans-serif, system-ui, sans-serif;
  --font-heading: "Press Start 2P", "Pixelify Sans", ui-monospace, monospace;
  --ease-style: steps(2, end);
  --duration-style: 100ms;
  --texture-dither: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='4' height='4' shape-rendering='crispEdges'%3E%3Crect width='2' height='2' fill='%2324273a' fill-opacity='.08'/%3E%3Crect x='2' y='2' width='2' height='2' fill='%2324273a' fill-opacity='.08'/%3E%3C/svg%3E");
}
.dark {
  --background: oklch(0.2 0.03 270);
  --foreground: oklch(0.95 0.01 260);
  --card: oklch(0.26 0.04 270);
  --card-foreground: oklch(0.95 0.01 260);
  --primary: oklch(0.8 0.17 145);
  --primary-foreground: oklch(0.2 0.03 270);
  --secondary: oklch(0.4 0.08 95);
  --secondary-foreground: oklch(0.95 0.05 95);
  --muted: oklch(0.3 0.03 270);
  --muted-foreground: oklch(0.78 0.03 265);
  --accent: oklch(0.34 0.06 240);
  --accent-foreground: oklch(0.92 0.04 230);
  --destructive: oklch(0.7 0.19 25);
  --border: oklch(0.75 0.03 265);
  --input: oklch(0.75 0.03 265);
  --ring: oklch(0.82 0.11 230);
  --shadow-card: var(--pixel) var(--pixel) 0 0 oklch(0.08 0.01 270);
}
```

**shadcn.**

```tsx
// npx shadcn@latest add card button
import { Button } from "@/components/ui/button"
import { Card, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"

export function QuestCard({ onStart }: { onStart: () => void }) {
  return (
    <Card className="max-w-sm gap-4 rounded-none border-4 border-border bg-card bg-[image:var(--texture-dither)] shadow-[var(--shadow-card)]">
      <CardHeader>
        <CardTitle className="font-[family-name:var(--font-heading)] text-base leading-relaxed">Level 3: The cave</CardTitle>
        <CardDescription className="font-[family-name:var(--font-sans)] text-lg text-muted-foreground">
          Find the three keys before the torch runs out. Best time so far: 4:12.
        </CardDescription>
      </CardHeader>
      <CardFooter>
        <Button
          onClick={onStart}
          className="h-12 rounded-none border-4 border-border px-5 font-[family-name:var(--font-heading)] text-sm
            shadow-[var(--shadow-card)] hover:bg-primary hover:brightness-110
            active:translate-x-1 active:translate-y-1 active:shadow-none
            focus-visible:ring-0 focus-visible:outline-4 focus-visible:outline-offset-4 focus-visible:outline-ring
            motion-safe:transition-[box-shadow,scale,translate] motion-safe:duration-[var(--duration-style)] motion-safe:ease-[var(--ease-style)]
            motion-reduce:transition-none"
        >
          Start level
        </Button>
      </CardFooter>
    </Card>
  )
}
```

**HTML/CSS.**

```html
<article class="px-card">
  <h2>Level 3: The cave</h2>
  <p>Find the three keys before the torch runs out. Best time so far: 4:12.</p>
  <button type="button" class="px-btn">Start level</button>
</article>
<style>
  .px-card { max-width: 24rem; padding: 20px; border: var(--border-width) solid var(--border);
             background: var(--texture-dither), var(--card); color: var(--card-foreground);
             box-shadow: var(--shadow-card); font-family: var(--font-sans); }
  .px-card h2 { margin: 0 0 12px; font: 1rem/1.6 var(--font-heading); }
  .px-card p { margin: 0 0 20px; color: var(--muted-foreground); font-size: 1.125rem; line-height: 1.5; }
  .px-card img { image-rendering: pixelated; }
  .px-btn { min-height: 48px; padding: 0 20px; border: var(--border-width) solid var(--border); border-radius: 0;
            background: var(--primary); color: var(--primary-foreground); font: 0.875rem var(--font-heading);
            box-shadow: var(--shadow-card); cursor: pointer;
            transition: transform var(--duration-style) var(--ease-style), box-shadow var(--duration-style) var(--ease-style); }
  .px-btn:hover { filter: brightness(1.1); }
  .px-btn:active { transform: translate(var(--pixel), var(--pixel)); box-shadow: var(--shadow-press); }
  .px-btn:focus-visible { outline: 4px solid var(--ring); outline-offset: 4px; }
  @media (prefers-reduced-motion: reduce) {
    .px-btn { transition: none; }
  }
</style>
```

**Fits.**
- Indie and retro games, game jams, level editors and launchers.
- Learning and coding products for children and beginners, where blocky shapes read as friendly.
- Small creative tools: sprite editors, chiptune trackers, habit and streak trackers with a playful tone.
- Seasonal or event skins on a product with a more neutral default.

**Not when.**
- Long reading, documentation and legal text: bitmap faces at body size slow reading.
- Data-heavy screens: 4 px outlines and offset shadows double the visual weight of every row.
- Products that need fine detail, photography or precise charts, which fight the pixel grid.
- Audiences who read it as childish where the stakes are adult (finance, health, employment).

**Accessibility traps.**
- Blocky display faces at small sizes are hard to read → the display face only on headings and buttons at 14 px or more with line height 1.6; body in a readable pixel sans at 18 px, or a system sans when the text runs long.
- Bitmap faces scaled to sizes that are not whole multiples of their grid turn blurry and uneven → use sizes that are multiples of the face's design size, and `image-rendering: pixelated` on sprites so they scale without smoothing.
- Light text on the secondary yellow is unreadable: yellow on white measured 1.43:1 → dark text on yellow (12.68:1); never yellow as text on light (1.4.3).
- Dithering behind text adds noise → keep it at 8% so muted text stays at 6.32:1, and leave it out of dense text areas.
- Stepped, flashing sprite animations and "damage" blinks → no more than 3 flashes per second (2.3.1); press moves are instant under reduced motion.
- A focus ring the same colour as the outline vanishes → a 4 px blue ring offset 4 px, 5.45:1 on the page (2.4.7, 2.4.13).
- Colour-only states in a small palette → add a shape, icon or word to each state (1.4.1).
- Dark mode: pure black outlines disappear on dark grounds → outlines switch to a light grey in `.dark` (8.15:1).
- Targets: 48 px high buttons on the pixel grid; never under 24 px (2.5.8).

**Overlaps in the slop catalogue.**
- `mono-costume`: pixel display faces are monospaced and often spread onto text that is not code.
- `tiny-text`: bitmap faces tempt small sizes to look authentic.
- `audience-mismatch`: the playful look on products with adult stakes.
- `hard-shadow-kit`: solid outlines and hard offset shadows on every box are part of the style.

Chosen through the brief or the design system's Direction, these are recorded as chosen and not flagged; picked by default, they are reported.

**States.** rest; hover (10% brighter); press (moves 4 px into its shadow, shadow removed); focus-visible (4 px blue outline, offset 4 px); reduced motion (instant press); dark mode; text at 200% zoom.

**Source.**
- https://en.wikipedia.org/wiki/Pixel_art (pixels as the only building block; 8- and 16-bit roots; low colour counts and dithering)
- https://developer.mozilla.org/en-US/docs/Web/CSS/image-rendering (`pixelated` and `crisp-edges` scaling)
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- docs/research/design-knowledge.md §10.7 Make game text readable at a distance, and configurable
- docs/research/design-knowledge.md §10.3 Make effects fit the world
- docs/research/design-knowledge.md §1.1 Size body text for the reading distance and the platform

## Scrapbook

**What defines it.** A page of kept things: paper cards laid on a grainy kraft or cream ground, held by strips of tape, set slightly off-square.
- Type: a handwritten face for headings and short notes, over a plain rounded sans for reading.
- Colour: warm paper neutrals, with one or two stationery colours (tape red, pencil blue, highlighter yellow).
- Shape and depth: small radii, thin pencil borders and a short hard shadow, as if each card sits on the page. Texture is paper grain.
- Motion: small and physical. A card lifts a little on hover and settles on press.
- Origin: the hobby of keeping photos, ephemera and journal notes in an album, from commonplace books through the 1980s craft industry to digital scrapbooking.

**Tokens.**

```css
/* Scrapbook. Fonts: Google Fonts Caveat 600/700 for headings, Nunito 400/600 for text.
   Measured contrast (WCAG 2.x, oklch converted to sRGB):
   light  foreground/background 12.72:1, primary-foreground/primary 6.30:1,
          muted-foreground/background 6.31:1 (5.58:1 on muted), ring/background 6.23:1, input/card 4.78:1
   dark   foreground/background 12.71:1, primary-foreground/primary 6.96:1,
          muted-foreground/background 7.55:1, ring/background 7.68:1, input/card 3.09:1 */
:root {
  --radius: 0.25rem;
  --background: oklch(0.94 0.03 80);
  --foreground: oklch(0.27 0.03 50);
  --card: oklch(0.99 0.008 95);
  --card-foreground: oklch(0.27 0.03 50);
  --popover: oklch(0.99 0.008 95);
  --popover-foreground: oklch(0.27 0.03 50);
  --primary: oklch(0.5 0.15 25);
  --primary-foreground: oklch(0.99 0.008 95);
  --secondary: oklch(0.86 0.06 200);
  --secondary-foreground: oklch(0.27 0.03 50);
  --muted: oklch(0.9 0.035 80);
  --muted-foreground: oklch(0.45 0.04 55);
  --accent: oklch(0.9 0.1 95);
  --accent-foreground: oklch(0.27 0.03 50);
  --border: oklch(0.55 0.05 60);
  --input: oklch(0.55 0.05 60);
  --ring: oklch(0.45 0.12 250);
  --shadow-card: 2px 3px 0 oklch(0.27 0.03 50 / 0.18), 0 10px 18px -10px oklch(0.27 0.03 50 / 0.35);
  --shadow-press: 1px 1px 0 oklch(0.27 0.03 50 / 0.2);
  --border-width: 1px;
  --font-sans: "Nunito", ui-rounded, system-ui, sans-serif;
  --font-heading: "Caveat", "Segoe Print", cursive;
  --ease-style: cubic-bezier(0.2, 0.8, 0.3, 1);
  --duration-style: 160ms;
  --texture-paper: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='2'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='.06'/%3E%3C/svg%3E");
  --texture-tape: linear-gradient(90deg, oklch(0.9 0.1 95 / 0.75), oklch(0.93 0.08 95 / 0.6));
}
.dark {
  --background: oklch(0.27 0.025 55);
  --foreground: oklch(0.94 0.02 85);
  --card: oklch(0.33 0.025 60);
  --card-foreground: oklch(0.94 0.02 85);
  --popover: oklch(0.33 0.025 60);
  --popover-foreground: oklch(0.94 0.02 85);
  --primary: oklch(0.72 0.13 30);
  --primary-foreground: oklch(0.2 0.03 40);
  --secondary: oklch(0.45 0.05 200);
  --secondary-foreground: oklch(0.94 0.02 85);
  --muted: oklch(0.32 0.02 60);
  --muted-foreground: oklch(0.78 0.03 75);
  --accent: oklch(0.5 0.08 90);
  --accent-foreground: oklch(0.97 0.02 90);
  --border: oklch(0.6 0.04 70);
  --input: oklch(0.6 0.04 70);
  --ring: oklch(0.78 0.11 240);
  --shadow-card: 2px 3px 0 oklch(0 0 0 / 0.35), 0 10px 18px -10px oklch(0 0 0 / 0.6);
  --texture-tape: linear-gradient(90deg, oklch(0.6 0.08 90 / 0.7), oklch(0.65 0.07 90 / 0.55));
}
```

**shadcn.**

```tsx
// npx shadcn@latest add card button
import { Button } from "@/components/ui/button"
import { Card, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"

export function ScrapbookCard() {
  return (
    <div className="bg-background bg-(image:--texture-paper) p-8 font-(family-name:--font-sans)">
      <Card className="relative max-w-sm -rotate-1 rounded-(--radius) border-(length:--border-width) border-border shadow-(--shadow-card)">
        <span
          aria-hidden="true"
          className="absolute -top-3 left-1/2 h-6 w-24 -translate-x-1/2 rotate-2 bg-(image:--texture-tape)"
        />
        <CardHeader>
          <CardTitle className="font-(family-name:--font-heading) text-3xl font-bold leading-tight">
            Day three at the lake
          </CardTitle>
          <CardDescription className="text-base text-muted-foreground">
            Twelve photos and a ticket stub, added this morning.
          </CardDescription>
        </CardHeader>
        <CardFooter>
          <Button
            className="min-h-11 rounded-(--radius) border-(length:--border-width) border-foreground px-5 shadow-(--shadow-card)
              transition-[translate,box-shadow] duration-(--duration-style) ease-(--ease-style)
              hover:-translate-y-0.5 active:translate-y-0.5 active:shadow-(--shadow-press)
              focus-visible:ring-[3px] focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-card
              motion-reduce:transition-none motion-reduce:hover:translate-y-0 motion-reduce:active:translate-y-0"
          >
            Open the page
          </Button>
        </CardFooter>
      </Card>
    </div>
  )
}
```

**HTML/CSS.**

```html
<main class="page">
  <article class="card">
    <span class="tape" aria-hidden="true"></span>
    <h2>Day three at the lake</h2>
    <p>Twelve photos and a ticket stub, added this morning.</p>
    <button type="button">Open the page</button>
  </article>
</main>
<style>
  /* Uses the tokens above. */
  .page { background: var(--texture-paper), var(--background); padding: 2rem; font-family: var(--font-sans); color: var(--foreground); }
  .card { position: relative; max-width: 24rem; padding: 1.5rem; transform: rotate(-1deg);
    background: var(--card); color: var(--card-foreground); border: var(--border-width) solid var(--border);
    border-radius: var(--radius); box-shadow: var(--shadow-card); }
  .tape { position: absolute; top: -0.75rem; left: 50%; width: 6rem; height: 1.5rem;
    transform: translateX(-50%) rotate(2deg); background: var(--texture-tape); }
  h2 { font-family: var(--font-heading); font-size: 1.875rem; line-height: 1.15; margin: 0 0 0.5rem; }
  p { color: var(--muted-foreground); margin: 0 0 1.25rem; }
  button { min-height: 44px; padding: 0 1.25rem; font: 600 1rem var(--font-sans);
    background: var(--primary); color: var(--primary-foreground);
    border: var(--border-width) solid var(--foreground); border-radius: var(--radius);
    box-shadow: var(--shadow-card); cursor: pointer;
    transition: translate var(--duration-style) var(--ease-style), box-shadow var(--duration-style) var(--ease-style); }
  button:hover { translate: 0 -2px; }
  button:active { translate: 0 2px; box-shadow: var(--shadow-press); }
  button:focus-visible { outline: 3px solid var(--ring); outline-offset: 2px; }
  @media (prefers-reduced-motion: reduce) {
    button { transition: none; }
    button:hover, button:active { translate: none; }
  }
</style>
```

**Fits.**
- Personal archives: photo journals, trip logs, family recipe collections, memory books.
- Craft, hobby and education products for a casual audience, where warmth matters more than speed.
- Moments of looking back: a year in review, a finished project gallery, a gift page.

**Not when.**
- Dense data, tables and forms people fill in every day: the tilt, tape and handwriting slow scanning.
- Finance, health records, legal and anything where the look must say exact and official.
- Long reading: the handwritten face tires the eye after a line or two.

**Accessibility traps.**
- Handwritten faces on running text → keep Caveat to headings of 24 px and up and short notes; body and labels stay in the sans at 16 px or more.
- Paper grain behind text lowers contrast (1.4.3, failure F83) → keep the grain on the page ground at 6% opacity and put text on the solid card; measured muted text on muted ground is 5.58:1.
- Tape-red as a button fill at its signature lightness (oklch 0.6) measures 4.17:1 with white text → darkened to oklch 0.5 for 6.30:1 (1.4.3).
- Rotated cards and rotated text blur on low-density screens → no more than 1 to 2 degrees, and never rotate form fields or long text.
- Tape strips and stickers that carry meaning (a red tape for "favourite") → pair the colour with a word or icon (1.4.1).
- Focus hidden by the hard shadow → a 3 px ring with 2 px offset, measured 6.23:1 light and 7.68:1 dark (2.4.7, 1.4.11).
- Small sticker-like controls → 44 px targets, never under 24 px (2.5.8).
- Dark mode: tape and stickers glow on a dark board → lower tape opacity and lightness in `.dark`.

**Overlaps in the slop catalogue.**
- `cream-paper`: the warm off-white or kraft page is the style's ground.
- `accent-word`: handwritten notes beside a headline set one word apart in another face.
- `hover-lift`: the lifting card on hover is part of the paper feel.
- `idle-decoration`: tape, stickers and doodles easily stop serving the content.
- `quilt`: grain, tape, tilt, stamps and photos can compete with no single memorable thing.
- `fake-mock`: a hand-drawn product mock fits the look and can stand in for the real product.
- `hard-shadow-kit`: a short hard shadow on each card is how the style sets cards on the page.

Chosen through the brief or the design system's Direction, these are recorded as chosen and not flagged; picked by default, they are reported.

**States.** rest (tilted card, tape); hover (button lifts 2 px); pressed (button settles, shadow shrinks); focus-visible (3 px ring, offset from the card); reduced motion (no movement, colour and shadow only); light and dark.

**Source.**
- https://en.wikipedia.org/wiki/Scrapbooking
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html
- docs/research/design-knowledge.md §1.3 Build hierarchy with few typefaces and a small set of styles
- docs/research/design-knowledge.md §4.5 Make every element earn its place

## Conceptual Sketch

**What defines it.** The interface drawn as if still on the drafting table: graphite lines, wobbly hand-drawn boxes, graph-paper ground.
- Type: a hand-lettered face for headings and labels, a highly legible sans for text.
- Colour: near-monochrome graphite on white, with one blue-pencil colour for actions. The dark form is a blueprint: white lines on deep blue.
- Shape and depth: uneven radii so no corner matches, 2 px pencil strokes, no soft shadows; depth is a slight offset second stroke.
- Motion: quick and plain, as a pencil moves. Press shifts the box by 1 px.
- Origin: the sketch, a rapid freehand drawing not meant as finished work, as used in architecture and industrial design concept boards, and low-fidelity paper prototypes in UX.

**Tokens.**

```css
/* Conceptual Sketch. Fonts: Google Fonts Kalam 400/700 for headings, Atkinson Hyperlegible 400/700 for text.
   Measured contrast (WCAG 2.x, oklch converted to sRGB):
   light  foreground/background 15.11:1, primary-foreground/primary 7.32:1,
          muted-foreground/background 6.44:1, ring/background 7.12:1, border/background 8.70:1
   dark (blueprint) foreground/background 11.26:1, primary-foreground/primary 12.58:1,
          muted-foreground/background 7.78:1, ring/background 8.58:1, border/background 6.59:1 */
:root {
  --radius: 0.5rem;
  --radius-sketch: 255px 15px 225px 15px / 15px 225px 15px 255px;
  --background: oklch(0.98 0.004 250);
  --foreground: oklch(0.25 0.01 260);
  --card: oklch(1 0 0);
  --card-foreground: oklch(0.25 0.01 260);
  --popover: oklch(1 0 0);
  --popover-foreground: oklch(0.25 0.01 260);
  --primary: oklch(0.45 0.15 255);
  --primary-foreground: oklch(0.99 0 0);
  --secondary: oklch(0.93 0.01 250);
  --secondary-foreground: oklch(0.25 0.01 260);
  --muted: oklch(0.95 0.005 250);
  --muted-foreground: oklch(0.47 0.01 260);
  --accent: oklch(0.93 0.04 250);
  --accent-foreground: oklch(0.25 0.01 260);
  --border: oklch(0.4 0.01 260);
  --input: oklch(0.4 0.01 260);
  --ring: oklch(0.45 0.15 255);
  --shadow-card: 3px 3px 0 -1px var(--card), 3px 3px 0 0 var(--border);
  --shadow-press: none;
  --border-width: 2px;
  --font-sans: "Atkinson Hyperlegible", system-ui, sans-serif;
  --font-heading: "Kalam", "Segoe Print", cursive;
  --ease-style: cubic-bezier(0.3, 0, 0.2, 1);
  --duration-style: 120ms;
  --grid-line: oklch(0.9 0.03 250);
  --texture-grid: linear-gradient(var(--grid-line) 1px, transparent 1px),
    linear-gradient(90deg, var(--grid-line) 1px, transparent 1px);
}
.dark {
  --background: oklch(0.33 0.09 255);
  --foreground: oklch(0.97 0.01 250);
  --card: oklch(0.37 0.09 255);
  --card-foreground: oklch(0.97 0.01 250);
  --popover: oklch(0.37 0.09 255);
  --popover-foreground: oklch(0.97 0.01 250);
  --primary: oklch(0.97 0.01 250);
  --primary-foreground: oklch(0.3 0.09 255);
  --secondary: oklch(0.42 0.08 255);
  --secondary-foreground: oklch(0.97 0.01 250);
  --muted: oklch(0.38 0.08 255);
  --muted-foreground: oklch(0.85 0.03 250);
  --accent: oklch(0.45 0.09 255);
  --accent-foreground: oklch(0.97 0.01 250);
  --border: oklch(0.8 0.04 250);
  --input: oklch(0.8 0.04 250);
  --ring: oklch(0.88 0.12 95);
  --grid-line: oklch(0.45 0.08 255);
}
```

**shadcn.**

```tsx
// npx shadcn@latest add card button
import { Button } from "@/components/ui/button"
import { Card, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"

export function SketchCard() {
  return (
    <div className="bg-background bg-(image:--texture-grid) bg-size-[24px_24px] p-8 font-(family-name:--font-sans)">
      <Card className="max-w-sm rounded-(--radius-sketch) border-(length:--border-width) border-border shadow-(--shadow-card)">
        <CardHeader>
          <CardTitle className="font-(family-name:--font-heading) text-2xl font-bold">
            Shelf unit, option B
          </CardTitle>
          <CardDescription className="text-base text-muted-foreground">
            Three bays, one fixed shelf. Rough sizes only.
          </CardDescription>
        </CardHeader>
        <CardFooter>
          <Button
            className="min-h-11 rounded-(--radius-sketch) border-(length:--border-width) border-foreground px-5
              font-(family-name:--font-heading) text-base shadow-(--shadow-card)
              transition-[translate,box-shadow] duration-(--duration-style) ease-(--ease-style)
              hover:bg-primary/90 active:translate-x-px active:translate-y-px active:shadow-(--shadow-press)
              focus-visible:ring-[3px] focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-card
              motion-reduce:transition-none motion-reduce:active:translate-x-0 motion-reduce:active:translate-y-0"
          >
            Mark up this sketch
          </Button>
        </CardFooter>
      </Card>
    </div>
  )
}
```

**HTML/CSS.**

```html
<main class="page">
  <article class="card">
    <h2>Shelf unit, option B</h2>
    <p>Three bays, one fixed shelf. Rough sizes only.</p>
    <button type="button">Mark up this sketch</button>
  </article>
</main>
<style>
  /* Uses the tokens above. */
  .page { background: var(--texture-grid), var(--background); background-size: 24px 24px, 24px 24px, auto;
    padding: 2rem; font-family: var(--font-sans); color: var(--foreground); }
  .card { max-width: 24rem; padding: 1.5rem; background: var(--card); color: var(--card-foreground);
    border: var(--border-width) solid var(--border); border-radius: var(--radius-sketch); box-shadow: var(--shadow-card); }
  h2 { font: 700 1.5rem/1.2 var(--font-heading); margin: 0 0 0.5rem; }
  p { color: var(--muted-foreground); margin: 0 0 1.25rem; }
  button { min-height: 44px; padding: 0 1.25rem; font: 700 1rem var(--font-heading);
    background: var(--primary); color: var(--primary-foreground);
    border: var(--border-width) solid var(--foreground); border-radius: var(--radius-sketch);
    box-shadow: var(--shadow-card); cursor: pointer;
    transition: translate var(--duration-style) var(--ease-style), box-shadow var(--duration-style) var(--ease-style); }
  button:hover { background: color-mix(in oklch, var(--primary) 90%, var(--background)); }
  button:active { translate: 1px 1px; box-shadow: var(--shadow-press); }
  button:focus-visible { outline: 3px solid var(--ring); outline-offset: 2px; }
  @media (prefers-reduced-motion: reduce) {
    button { transition: none; }
    button:active { translate: none; }
  }
</style>
```

**Fits.**
- Early-stage tools: whiteboards, wireframing, brainstorming and planning boards, where the look says "this can still change".
- Design, architecture and maker products whose audience works from sketches.
- Onboarding or empty states that invite people to draw, plan or start something.

**Not when.**
- A product's finished screens shown to buyers: a sketchy look reads as unfinished, and NN/g notes people treat rough work as not ready to ship.
- Dense operational screens: wobbly boxes make alignment and scanning harder.
- Anywhere precision is the promise: measurement, finance, medical.

**Accessibility traps.**
- Hand-lettered faces on body text and form labels → Kalam only on headings and buttons at 16 px bold or larger; text in Atkinson Hyperlegible.
- Graph-paper lines behind text (1.4.3, failure F83) → text sits on the solid card; on the grid itself the line colour still leaves 11.9:1 light and 6.83:1 dark.
- Thin pencil strokes as the only control boundary → 2 px borders at 8.70:1 light and 6.59:1 dark, over the 3:1 of 1.4.11.
- Uneven radii make the focus outline hard to read on some corners → a 3 px ring with 2 px offset; in blueprint dark the ring is pencil yellow at 8.58:1 against the blue (2.4.7).
- Grey-only states (sketched vs inked) → add a word or icon, not just line weight or colour (1.4.1).
- Targets drawn small to look like doodles → 44 px recommended, 24 px minimum (2.5.8).
- Dark blueprint: pure white lines on saturated blue can vibrate → foreground at oklch 0.97 with low chroma, not pure white.

**Overlaps in the slop catalogue.**
- `fake-mock`: the style invites a hand-drawn mock in place of the real product.
- `accent-word`: a scribbled word or circle around one word of a headline.
- `idle-decoration`: arrows, scribbles and doodles that point at nothing.
- `audience-mismatch`: a sketch look on a finished product can read as unready to its buyers.

Chosen through the brief or the design system's Direction, these are recorded as chosen and not flagged; picked by default, they are reported.

**States.** rest (wobbly card, offset stroke); hover (button fill lightens); pressed (button moves 1 px into its stroke, offset gone); focus-visible (3 px ring, yellow in blueprint dark); reduced motion (no shift); light and blueprint dark.

**Source.**
- https://en.wikipedia.org/wiki/Sketch_(drawing)
- https://www.nngroup.com/articles/ux-prototype-hi-lo-fidelity/
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- docs/research/design-knowledge.md §4.4 Make interactive things look interactive
- docs/research/design-knowledge.md §1.3 Build hierarchy with few typefaces and a small set of styles

## Surrealism

**What defines it.** Ordinary things in impossible places, set down calmly as if nothing were strange: a door in the sky, a clock that sags, an arch opening onto a horizon.
- Type: a high-contrast serif display face with quiet, classical text type, which keeps the strangeness in the images and not the letters.
- Colour: a clear daytime sky blue fading to sand, with deep ultramarine and one ochre or vermilion. The dark form is a night sky with a gold primary.
- Shape and depth: arches, long soft shadows cast as if by a low sun, rounded cards like windows. Texture is the sky gradient.
- Motion: slow and floating. Objects drift a few pixels; nothing snaps.
- Origin: the Surrealist movement launched by André Breton's 1924 manifesto in Paris, drawing on dreams and the unconscious; Dalí's melting forms and Magritte's calm juxtapositions are the usual visual reference.

**Tokens.**

```css
/* Surrealism. Fonts: Google Fonts DM Serif Display 400 for headings, Lora 400/600 for text.
   Measured contrast (WCAG 2.x, oklch converted to sRGB):
   light  foreground/background 13.14:1, primary-foreground/primary 7.87:1,
          muted-foreground/background 6.34:1, ring/background 5.33:1, input/card 4.40:1,
          foreground on sky gradient 11.27:1 (top) to 10.38:1 (bottom)
   dark   foreground/background 15.25:1, primary-foreground/primary 9.59:1,
          muted-foreground/background 8.50:1, ring/background 7.75:1, input/background 3.74:1 */
:root {
  --radius: 1rem;
  --radius-arch: 999px 999px var(--radius) var(--radius);
  --background: oklch(0.93 0.035 230);
  --foreground: oklch(0.25 0.05 260);
  --card: oklch(0.97 0.015 85);
  --card-foreground: oklch(0.25 0.05 260);
  --popover: oklch(0.97 0.015 85);
  --popover-foreground: oklch(0.25 0.05 260);
  --primary: oklch(0.42 0.12 260);
  --primary-foreground: oklch(0.97 0.015 85);
  --secondary: oklch(0.85 0.08 75);
  --secondary-foreground: oklch(0.25 0.05 260);
  --muted: oklch(0.89 0.03 230);
  --muted-foreground: oklch(0.44 0.05 250);
  --accent: oklch(0.82 0.1 70);
  --accent-foreground: oklch(0.25 0.05 260);
  --border: oklch(0.55 0.06 240);
  --input: oklch(0.55 0.06 240);
  --ring: oklch(0.5 0.16 30);
  --shadow-card: 24px 28px 40px -18px oklch(0.25 0.05 260 / 0.35);
  --shadow-press: 8px 10px 18px -10px oklch(0.25 0.05 260 / 0.35);
  --border-width: 1px;
  --font-sans: "Lora", Georgia, serif;
  --font-heading: "DM Serif Display", "Times New Roman", serif;
  --ease-style: cubic-bezier(0.45, 0, 0.55, 1);
  --duration-style: 600ms;
  --texture-sky: linear-gradient(180deg, oklch(0.88 0.05 235), oklch(0.86 0.05 60));
}
.dark {
  --background: oklch(0.2 0.05 270);
  --foreground: oklch(0.94 0.03 85);
  --card: oklch(0.26 0.05 270);
  --card-foreground: oklch(0.94 0.03 85);
  --popover: oklch(0.26 0.05 270);
  --popover-foreground: oklch(0.94 0.03 85);
  --primary: oklch(0.8 0.12 75);
  --primary-foreground: oklch(0.2 0.05 270);
  --secondary: oklch(0.33 0.06 270);
  --secondary-foreground: oklch(0.94 0.03 85);
  --muted: oklch(0.27 0.05 270);
  --muted-foreground: oklch(0.76 0.04 250);
  --accent: oklch(0.36 0.07 280);
  --accent-foreground: oklch(0.94 0.03 85);
  --border: oklch(0.55 0.06 260);
  --input: oklch(0.55 0.06 260);
  --ring: oklch(0.75 0.14 35);
  --shadow-card: 24px 28px 40px -18px oklch(0 0 0 / 0.6);
  --texture-sky: linear-gradient(180deg, oklch(0.16 0.05 275), oklch(0.3 0.07 300));
}
```

**shadcn.**

```tsx
// npx shadcn@latest add card button
import { Button } from "@/components/ui/button"
import { Card, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"

export function SurrealCard() {
  return (
    <div className="bg-(image:--texture-sky) p-10 font-(family-name:--font-sans)">
      <Card className="max-w-sm overflow-hidden rounded-(--radius-arch) border-(length:--border-width) border-border pt-16 shadow-(--shadow-card)">
        <CardHeader className="text-center">
          <CardTitle className="font-(family-name:--font-heading) text-4xl font-normal leading-tight">
            The door in the sky
          </CardTitle>
          <CardDescription className="text-base text-muted-foreground">
            An evening of short films, every Thursday in March.
          </CardDescription>
        </CardHeader>
        <CardFooter className="justify-center">
          <Button
            className="min-h-11 rounded-full px-6 shadow-(--shadow-press)
              transition-[translate,box-shadow] duration-(--duration-style) ease-(--ease-style)
              hover:-translate-y-1 hover:shadow-(--shadow-card) active:translate-y-0 active:shadow-(--shadow-press) active:duration-100
              focus-visible:ring-[3px] focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-card
              motion-reduce:transition-none motion-reduce:hover:translate-y-0"
          >
            See the programme
          </Button>
        </CardFooter>
      </Card>
    </div>
  )
}
```

**HTML/CSS.**

```html
<main class="sky">
  <article class="card">
    <h2>The door in the sky</h2>
    <p>An evening of short films, every Thursday in March.</p>
    <button type="button">See the programme</button>
  </article>
</main>
<style>
  /* Uses the tokens above. */
  .sky { background: var(--texture-sky); padding: 2.5rem; font-family: var(--font-sans); color: var(--foreground); }
  .card { max-width: 24rem; padding: 4rem 1.5rem 1.5rem; text-align: center;
    background: var(--card); color: var(--card-foreground); border: var(--border-width) solid var(--border);
    border-radius: var(--radius-arch); box-shadow: var(--shadow-card); }
  h2 { font: 400 2.25rem/1.15 var(--font-heading); margin: 0 0 0.5rem; }
  p { color: var(--muted-foreground); margin: 0 0 1.5rem; }
  button { min-height: 44px; padding: 0 1.5rem; font: 600 1rem var(--font-sans);
    background: var(--primary); color: var(--primary-foreground); border: 0; border-radius: 999px;
    box-shadow: var(--shadow-press); cursor: pointer;
    transition: translate var(--duration-style) var(--ease-style), box-shadow var(--duration-style) var(--ease-style); }
  button:hover { translate: 0 -4px; box-shadow: var(--shadow-card); }
  button:active { translate: 0 0; box-shadow: var(--shadow-press); transition-duration: 100ms; }
  button:focus-visible { outline: 3px solid var(--ring); outline-offset: 2px; }
  @media (prefers-reduced-motion: reduce) {
    button { transition: none; }
    button:hover { translate: none; }
  }
</style>
```

**Fits.**
- Arts, culture and entertainment: galleries, festivals, film, music releases, theatre.
- Editorial features and campaign pages that want one strong, strange image to be remembered.
- Brand moments for products whose subject is dreams, sleep, imagination or story.

**Not when.**
- Tools and forms people use every day: the slow float and strange imagery get in the way after the first visit.
- Anywhere trust depends on plainness: banking, health, government services.
- Dense listings: the arch cards and long shadows need room, and a grid of them loses the calm.

**Accessibility traps.**
- Text over the sky gradient or a dream image (1.4.3, failure F83) → measure at both ends of the gradient (11.27:1 and 10.38:1 here) and put text over photos on a solid card.
- Slow floating or drifting objects that loop → stop after 5 seconds or give a pause control (2.2.2), and remove them under reduced motion (2.3.3).
- Parallax and large drifting layers trigger motion sickness → no parallax under `prefers-reduced-motion`; keep drift under 8 px.
- 600 ms hover ease makes press feel late → press uses 100 ms, only the hover float is slow (5.2 in the knowledge base).
- Display serif at small sizes loses its hairlines → DM Serif Display at 28 px and up only; text in Lora at 16 px or more.
- Ochre on sky at its signature lightness measures 1.85:1 → ochre stays a fill behind dark text, never a text colour on the sky.
- Images that carry the meaning (a melting clock for "late") → give each a text alternative and a written label (1.1.1, 1.4.1).
- Dark night sky: gold focus ring on gold button disappears → the ring is vermilion, offset 2 px against the card, 7.75:1 on the background.

**Overlaps in the slop catalogue.**
- `gradient-surface`: the sky gradient behind everything.
- `blur-orbs`: floating suns, moons and soft shapes behind content.
- `reveal-everything`: objects that drift in as the page scrolls.
- `scroll-hijack`: scroll-driven dream sequences that take over scrolling.
- `idle-decoration`: strange objects added for strangeness, unrelated to the subject.

Chosen through the brief or the design system's Direction, these are recorded as chosen and not flagged; picked by default, they are reported.

**States.** rest (arch card on the sky); hover (button floats up 4 px over 600 ms); pressed (settles in 100 ms, shadow shortens); focus-visible (3 px vermilion ring, 2 px offset); reduced motion (no float, shadow only); day and night themes.

**Source.**
- https://en.wikipedia.org/wiki/Surrealism
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html
- docs/research/design-knowledge.md §5.6 Respect reduced-motion settings and offer alternatives
- docs/research/design-knowledge.md §3.3 Give each screen one focal point and order by importance

## Ethereal

**What defines it.** Light, air and quiet: pale pastel washes that dissolve into one another, a lot of space, and surfaces that seem to float.
- Type: a fine, high-contrast serif for headings and an open sans for text, both set with generous line height.
- Colour: high-value, low-chroma pastels (lavender, blush, mist blue) on a near-white ground. The dark form is a moonlit violet-grey.
- Shape and depth: large radii, hairline borders, wide soft shadows tinted with the hue. Texture is a radial pastel mist.
- Motion: slow fades and gentle eases, around 400 ms; no bounce.
- Origin: the pastel colour family, long described as soothing, and the soft-gradient look of wellness and calm-tech products; Figma's gradient library names "ethereal" as light, airy and dreamlike.

**Tokens.**

```css
/* Ethereal. Fonts: Google Fonts Cormorant Garamond 500/600 for headings, Nunito Sans 400/600 for text.
   Measured contrast (WCAG 2.x, oklch converted to sRGB):
   light  foreground/background 12.92:1, primary-foreground/primary 6.66:1,
          muted-foreground/background 6.20:1, ring/background 4.75:1, input/background 3.46:1,
          foreground on mist 11.28:1, muted-foreground on mist 5.41:1
   dark   foreground/background 14.54:1, primary-foreground/primary 9.77:1,
          muted-foreground/background 8.05:1, ring/background 8.49:1, input/background 4.03:1
   --border is a decorative hairline (1.36:1 light); every control edge uses --input. */
:root {
  --radius: 1.5rem;
  --background: oklch(0.98 0.012 300);
  --foreground: oklch(0.3 0.03 290);
  --card: oklch(0.995 0.006 300);
  --card-foreground: oklch(0.3 0.03 290);
  --popover: oklch(0.995 0.006 300);
  --popover-foreground: oklch(0.3 0.03 290);
  --primary: oklch(0.48 0.09 300);
  --primary-foreground: oklch(0.995 0.006 300);
  --secondary: oklch(0.94 0.03 200);
  --secondary-foreground: oklch(0.3 0.03 290);
  --muted: oklch(0.95 0.015 300);
  --muted-foreground: oklch(0.48 0.03 290);
  --accent: oklch(0.94 0.035 350);
  --accent-foreground: oklch(0.3 0.03 290);
  --border: oklch(0.88 0.02 300);
  --input: oklch(0.62 0.03 295);
  --ring: oklch(0.55 0.1 300);
  --shadow-card: 0 24px 60px -24px oklch(0.48 0.09 300 / 0.25), 0 2px 6px oklch(0.48 0.09 300 / 0.06);
  --shadow-press: 0 8px 20px -12px oklch(0.48 0.09 300 / 0.3);
  --border-width: 1px;
  --font-sans: "Nunito Sans", system-ui, sans-serif;
  --font-heading: "Cormorant Garamond", Garamond, "Times New Roman", serif;
  --ease-style: cubic-bezier(0.4, 0, 0.2, 1);
  --duration-style: 400ms;
  --texture-mist: radial-gradient(60% 50% at 20% 10%, oklch(0.94 0.04 350), transparent),
    radial-gradient(50% 50% at 85% 30%, oklch(0.94 0.04 220), transparent);
}
.dark {
  --background: oklch(0.22 0.03 290);
  --foreground: oklch(0.94 0.015 300);
  --card: oklch(0.26 0.03 290);
  --card-foreground: oklch(0.94 0.015 300);
  --popover: oklch(0.26 0.03 290);
  --popover-foreground: oklch(0.94 0.015 300);
  --primary: oklch(0.82 0.07 300);
  --primary-foreground: oklch(0.22 0.03 290);
  --secondary: oklch(0.32 0.03 220);
  --secondary-foreground: oklch(0.94 0.015 300);
  --muted: oklch(0.28 0.025 290);
  --muted-foreground: oklch(0.76 0.025 295);
  --accent: oklch(0.33 0.04 340);
  --accent-foreground: oklch(0.94 0.015 300);
  --border: oklch(0.36 0.03 290);
  --input: oklch(0.58 0.03 295);
  --ring: oklch(0.78 0.08 300);
  --shadow-card: 0 24px 60px -24px oklch(0 0 0 / 0.5);
  --texture-mist: radial-gradient(60% 50% at 20% 10%, oklch(0.3 0.04 340), transparent),
    radial-gradient(50% 50% at 85% 30%, oklch(0.3 0.04 230), transparent);
}
```

**shadcn.**

```tsx
// npx shadcn@latest add card button
import { Button } from "@/components/ui/button"
import { Card, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"

export function EtherealCard() {
  return (
    <div className="bg-background bg-(image:--texture-mist) p-10 font-(family-name:--font-sans)">
      <Card className="max-w-sm rounded-(--radius) border-(length:--border-width) border-border shadow-(--shadow-card)">
        <CardHeader className="gap-2">
          <CardTitle className="font-(family-name:--font-heading) text-4xl font-semibold leading-tight">
            A slower morning
          </CardTitle>
          <CardDescription className="text-base leading-relaxed text-muted-foreground">
            Ten minutes of guided breathing before the day starts.
          </CardDescription>
        </CardHeader>
        <CardFooter>
          <Button
            className="min-h-11 rounded-full px-6 shadow-(--shadow-press)
              transition-[background-color,box-shadow] duration-(--duration-style) ease-(--ease-style)
              hover:bg-primary/90 hover:shadow-(--shadow-card) active:bg-primary active:shadow-none active:duration-100
              focus-visible:ring-[3px] focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-card
              motion-reduce:transition-none"
          >
            Begin the session
          </Button>
        </CardFooter>
      </Card>
    </div>
  )
}
```

**HTML/CSS.**

```html
<main class="mist">
  <article class="card">
    <h2>A slower morning</h2>
    <p>Ten minutes of guided breathing before the day starts.</p>
    <button type="button">Begin the session</button>
  </article>
</main>
<style>
  /* Uses the tokens above. */
  .mist { background: var(--texture-mist), var(--background); padding: 2.5rem; font-family: var(--font-sans); color: var(--foreground); }
  .card { max-width: 24rem; padding: 2rem; background: var(--card); color: var(--card-foreground);
    border: var(--border-width) solid var(--border); border-radius: var(--radius); box-shadow: var(--shadow-card); }
  h2 { font: 600 2.25rem/1.15 var(--font-heading); margin: 0 0 0.5rem; }
  p { color: var(--muted-foreground); line-height: 1.65; margin: 0 0 1.5rem; }
  button { min-height: 44px; padding: 0 1.5rem; font: 600 1rem var(--font-sans);
    background: var(--primary); color: var(--primary-foreground); border: 0; border-radius: 999px;
    box-shadow: var(--shadow-press); cursor: pointer;
    transition: background-color var(--duration-style) var(--ease-style), box-shadow var(--duration-style) var(--ease-style); }
  button:hover { background: color-mix(in oklch, var(--primary) 90%, var(--background)); box-shadow: var(--shadow-card); }
  button:active { background: var(--primary); box-shadow: none; transition-duration: 100ms; }
  button:focus-visible { outline: 3px solid var(--ring); outline-offset: 2px; }
  @media (prefers-reduced-motion: reduce) {
    button { transition: none; }
  }
</style>
```

**Fits.**
- Wellness, meditation, sleep and mindfulness products.
- Beauty, bridal, fragrance and spa brands; portfolio pages for soft-focus photography.
- Quiet moments in any product: a calm landing after a stressful task, a breathing pause.

**Not when.**
- Data-dense tools and dashboards: pale fills and hairlines cannot carry many levels of hierarchy.
- Urgent or high-stakes flows (alerts, payments, errors): the style has no loud register for warnings.
- Audiences with low vision or older readers, unless contrast is set well above the style's habit.

**Accessibility traps.**
- The signature pale text: lavender at oklch 0.72 on the page measures 2.36:1 → text stays at oklch 0.3 (12.92:1) and muted text at 0.48 (6.20:1), above 4.5:1 (1.4.3).
- Hairline borders as the only edge of an input (1.36:1) → inputs use `--input` at 3.46:1 light and 4.03:1 dark (1.4.11).
- Thin display weights → Cormorant at 600, 28 px and larger; never the 300 weight for headings or any text under 24 px.
- Pastel fills as status (blush for error, mint for success) → add an icon and a word; pastels are close in luminance (1.4.1).
- Translucent or blurred panels over the mist shift contrast across the panel → solid cards; if glass is chosen, measure the worst point (NN/g).
- Focus ring lost on the pale ground → 3 px ring offset 2 px, 4.75:1 against the background (2.4.7).
- Slow 400 ms transitions on press feel unresponsive → press resolves in 100 ms; only hover is slow.
- Dark moonlit theme: wide soft shadows vanish → separate surfaces by a lighter card (oklch 0.26 on 0.22), not shadow.

**Overlaps in the slop catalogue.**
- `violet-accent`: the lavender primary sits in the violet band.
- `gradient-surface`: pastel washes behind everything.
- `blur-orbs`: the mist is large blurred colour behind content.
- `glass-cards`: frosted translucent panels are a common ethereal surface.
- `pill-everything`: large radii and pill buttons throughout.
- `low-contrast`: the style's habit of pale text over pale grounds.

Chosen through the brief or the design system's Direction, these are recorded as chosen and not flagged; picked by default, they are reported.

**States.** rest (card on mist); hover (fill lightens, shadow widens over 400 ms); pressed (shadow gone in 100 ms); focus-visible (3 px ring, 2 px offset); reduced motion (instant changes); light and moonlit dark.

**Source.**
- https://en.wikipedia.org/wiki/Pastel_(color)
- https://www.figma.com/gradients/ethereal/
- https://www.nngroup.com/articles/glassmorphism/
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- docs/research/design-knowledge.md §2.1 Meet contrast minimums for text, controls and their states
- docs/research/design-knowledge.md §5.2 Keep durations short, and exits shorter than entrances

## Bento Grid

**What defines it.** A layout more than a surface: content split into rectangular tiles of different sizes on one grid, like the compartments of a Japanese bento box, where a larger tile means more important.
Tiles share one radius, one gap and one background; colour and imagery live inside a tile, not around it. Type is a neutral sans with large numbers or short headings per tile.
Depth is minimal: tone and a hairline border separate tiles. Motion is limited to a tile's own content.
Apple's product pages and keynote slides made it popular; Microsoft's Metro tiles (Windows Phone 7, 2010) used a similar grid earlier. CSS Grid made it simple to build.

**Tokens.**

```css
/* Bento Grid. Fonts: Google Fonts "Geist" (heading and body).
   Measured contrast (WCAG 2.x, oklch converted to sRGB):
   light: foreground on background 16.36:1, on card 18.10:1; primary-foreground on primary 6.31:1;
          muted-foreground on background 5.91:1, on card 6.54:1; ring on card 6.50:1; input on card 3.64:1
   dark:  foreground on background 17.51:1, on card 15.77:1; primary-foreground on primary 9.87:1;
          muted-foreground on card 7.14:1; ring on card 9.36:1; input on card 3.22:1
   Tile against page is 1.11:1 (decorative grouping; the gap and border do the separating). */
:root {
  --radius: 1.5rem;
  --background: oklch(0.965 0.003 260); --foreground: oklch(0.20 0.01 260);
  --card: oklch(1 0 0); --card-foreground: oklch(0.20 0.01 260);
  --primary: oklch(0.46 0.12 165); --primary-foreground: oklch(0.99 0 0);
  --secondary: oklch(0.95 0.005 260); --secondary-foreground: oklch(0.20 0.01 260);
  --muted: oklch(0.95 0.005 260); --muted-foreground: oklch(0.48 0.01 260);
  --accent: oklch(0.94 0.03 165); --accent-foreground: oklch(0.20 0.01 260);
  --border: oklch(0.20 0.01 260 / 0.08);
  --input: oklch(0.62 0.01 260); --ring: oklch(0.46 0.12 165);
  --bento-gap: 0.75rem;
  --shadow-card: 0 1px 2px oklch(0 0 0 / 0.04);
  --shadow-press: none; --border-width: 1px;
  --font-sans: "Geist", ui-sans-serif, system-ui, sans-serif;
  --font-heading: "Geist", ui-sans-serif, system-ui, sans-serif;
  --ease-style: cubic-bezier(0.23, 1, 0.32, 1); --duration-style: 160ms;
}
.dark {
  --background: oklch(0.15 0.005 260); --foreground: oklch(0.96 0.003 260);
  --card: oklch(0.21 0.008 260); --card-foreground: oklch(0.96 0.003 260);
  --primary: oklch(0.78 0.13 165); --primary-foreground: oklch(0.18 0.03 165);
  --secondary: oklch(0.25 0.008 260); --secondary-foreground: oklch(0.96 0.003 260);
  --muted: oklch(0.25 0.008 260); --muted-foreground: oklch(0.72 0.01 260);
  --accent: oklch(0.28 0.04 165); --accent-foreground: oklch(0.96 0.003 260);
  --border: oklch(1 0 0 / 0.08);
  --input: oklch(0.52 0.01 260); --ring: oklch(0.78 0.13 165);
  --shadow-card: none;
}
```

**shadcn.**

```tsx
// npx shadcn@latest add card button
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

const tile = "rounded-(--radius) border-(length:--border-width) border-border bg-card text-card-foreground shadow-(--shadow-card)"

export function BentoOverview() {
  return (
    <section className="grid grid-cols-1 gap-(--bento-gap) sm:grid-cols-3 sm:grid-rows-2" aria-label="This month">
      <Card className={`${tile} gap-3 p-6 sm:col-span-2 sm:row-span-2`}>
        <CardHeader className="p-0">
          <CardTitle className="font-(family-name:--font-heading) text-2xl font-semibold">3 orders need packing</CardTitle>
        </CardHeader>
        <CardContent className="space-y-5 p-0">
          <p className="text-muted-foreground">The oldest was placed on Monday.</p>
          <Button
            className="h-11 px-5 hover:bg-primary/90 active:scale-[0.97] focus-visible:outline-none
              focus-visible:ring-[3px] focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-card
              motion-safe:transition-[background-color,scale,translate] motion-safe:duration-(--duration-style)
              motion-safe:ease-(--ease-style) motion-reduce:transition-none motion-reduce:active:scale-100"
          >
            Open packing list
          </Button>
        </CardContent>
      </Card>
      <div className={`${tile} p-5`}>
        <p className="text-sm text-muted-foreground">Revenue</p>
        <p className="text-3xl font-semibold tabular-nums">1,284</p>
      </div>
      <div className={`${tile} p-5`}>
        <p className="text-sm text-muted-foreground">Returns</p>
        <p className="text-3xl font-semibold tabular-nums">2</p>
      </div>
    </section>
  )
}
```

**HTML/CSS.**

```html
<section class="bento" aria-label="This month">
  <article class="tile big">
    <h2>3 orders need packing</h2>
    <p>The oldest was placed on Monday.</p>
    <button type="button">Open packing list</button>
  </article>
  <div class="tile"><p>Revenue</p><strong>1,284</strong></div>
  <div class="tile"><p>Returns</p><strong>2</strong></div>
</section>
<style>
  .bento { display: grid; gap: var(--bento-gap); grid-template-columns: 1fr; font-family: var(--font-sans); }
  @media (min-width: 640px) { .bento { grid-template-columns: repeat(3, 1fr); } .big { grid-column: span 2; grid-row: span 2; } }
  .tile { padding: 1.25rem; border-radius: var(--radius); border: var(--border-width) solid var(--border);
          background: var(--card); color: var(--card-foreground); box-shadow: var(--shadow-card); }
  .tile p { margin: 0 0 .25rem; color: var(--muted-foreground); }
  .tile strong { font-size: 1.875rem; font-variant-numeric: tabular-nums; }
  .big h2 { margin: 0 0 .5rem; font: 600 1.5rem/1.2 var(--font-heading); }
  .big button { min-height: 44px; margin-top: 1rem; padding: 0 1.25rem; border: 0; cursor: pointer;
                border-radius: calc(var(--radius) - 0.75rem); background: var(--primary); color: var(--primary-foreground);
                font: 500 1rem var(--font-sans); transition: transform var(--duration-style) var(--ease-style); }
  .big button:hover { background: color-mix(in oklch, var(--primary) 90%, black); }
  .big button:active { transform: scale(.97); }
  .big button:focus-visible { outline: 3px solid var(--ring); outline-offset: 2px; }
  @media (prefers-reduced-motion: reduce) { .big button { transition: none; } .big button:active { transform: none; } }
</style>
```

**Fits.**
- Overview screens where items differ in importance: a home dashboard, a product summary, a profile.
- Feature and spec pages where each tile holds one fact, image or demo.
- Portfolios and link pages with a small number of mixed items.
- Responsive layouts: the tiles reflow to one column on phones.

**Not when.**
- Content with no real hierarchy: equal items in unequal tiles invent importance.
- Sequential content such as steps, articles or timelines, where reading order matters more than weight.
- Long lists, tables and anything that grows: tiles have fixed proportions and overflow badly.
- An app screen with one job: a grid of tiles adds dashboard furniture around a single task.

**Accessibility traps.**
- Visual order differs from DOM order once tiles span rows → keep the source order the reading order; do not reorder with `grid-row` or `order` for meaning (WCAG 1.3.2, 2.4.3).
- Muted labels on white tiles fade on a light page → measured 6.54:1 here; do not go lighter than L 0.55 on white (WCAG 1.4.3).
- Text laid over a photo tile → add a solid scrim or move text out of the image; measure against the lightest pixel behind it (WCAG 1.4.3, failure F83).
- Tiles that are whole links with nested buttons → one action per tile, or the tile is not a link; the focus ring wraps the tile with a 2 px offset (WCAG 2.4.7).
- Autoplaying video or looping animation in a tile → pause control and no autoplay under `prefers-reduced-motion`; never flash more than three times a second (WCAG 2.2.2, 2.3.1).
- Status carried by a tile's tint alone → add a word or icon (WCAG 1.4.1).
- Dark mode: tiles one step lighter than the page (L 0.21 on 0.15) carry the grouping; shadows are dropped (design-knowledge §4.3).
- Small corner actions on tiles → at least 24 x 24 px (WCAG 2.5.8), 44 px recommended.

**Overlaps in the slop catalogue.**
- `bento-grid`: a grid of unequal tiles is the style itself.
- `box-everything`: every piece of content sits in a rounded tile.
- `stat-banner`: tiles of big numbers with small labels are the common filler.
- `icon-tile`: tiles often get an icon in a tinted square above the heading.
- `dashboard-chrome`: a bento grid on a screen with one job adds furniture it does not need.

Chosen through the brief or the design system's Direction, these are recorded as chosen and not flagged; picked by default, they are reported.

**States.** default; hover (darker fill); pressed (scale 0.97); focus-visible (3 px ring with offset); reduced motion (no scale, no transition); phone width (one column) and desktop (3 columns, featured tile 2 x 2); dark theme.

**Source.**
- https://webdesignerdepot.com/what-is-the-bento-ui-trend-and-how-can-you-get-started
- https://en.wikipedia.org/wiki/Metro_(design_language)
- https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html
- docs/research/design-knowledge.md §3.3 Give each screen one focal point and order by importance
- docs/research/design-knowledge.md §3.1 Group by proximity
- docs/research/design-knowledge.md §3.5 Lay out for the space available, not the device

## Editorial Design

**What defines it.** The look of a magazine or newspaper spread brought to the screen: a serif display face for headlines over a quiet text face, set to a column grid with real measure limits.
Colour is ink on paper, near black on near white, with one strong signal colour (often a red) kept for actions and rules.
Shape is square: no rounded corners, no shadows. Thin horizontal rules, column gutters and white space separate content.
Texture comes from type itself: size contrast, pull quotes, captions and real photography. Motion is minimal and quick.
It comes from print page layout and art direction in magazines and newspapers, where an art director arranges type, images and space into one page.

**Tokens.**

```css
/* Editorial Design. Fonts: "Newsreader" (heading) and "Source Sans 3" (body).
   Measured contrast (WCAG 2.x, oklch converted to sRGB):
   light: foreground on background 18.02:1, primary-foreground on primary 5.82:1,
          muted-foreground on background 6.55:1 (on muted 5.91:1), ring on background 5.82:1,
          primary-foreground on the 90% hover fill 5.05:1 (dark 5.59:1)
   dark:  foreground on background 16.04:1, primary-foreground on primary 6.68:1,
          muted-foreground on background 7.70:1 (on muted 6.62:1), ring on background 6.68:1 */
:root {
  --radius: 0rem;
  --background: oklch(0.985 0.002 90); --foreground: oklch(0.18 0.005 60);
  --card: oklch(0.985 0.002 90); --card-foreground: oklch(0.18 0.005 60);
  --popover: oklch(0.985 0.002 90); --popover-foreground: oklch(0.18 0.005 60);
  --primary: oklch(0.52 0.19 27); --primary-foreground: oklch(0.985 0.002 90);
  --secondary: oklch(0.95 0.004 80); --secondary-foreground: oklch(0.18 0.005 60);
  --muted: oklch(0.95 0.004 80); --muted-foreground: oklch(0.47 0.008 60);
  --accent: oklch(0.95 0.004 80); --accent-foreground: oklch(0.18 0.005 60);
  --border: oklch(0.18 0.005 60); --input: oklch(0.47 0.008 60); --ring: oklch(0.52 0.19 27);
  --shadow-card: none;
  --shadow-press: none; --border-width: 1px;
  --font-sans: "Source Sans 3", "Segoe UI", system-ui, sans-serif;
  --font-heading: "Newsreader", Georgia, "Times New Roman", serif;
  --ease-style: cubic-bezier(0.2, 0, 0, 1); --duration-style: 150ms;
}
.dark {
  --background: oklch(0.17 0.004 60); --foreground: oklch(0.94 0.004 90);
  --card: oklch(0.17 0.004 60); --card-foreground: oklch(0.94 0.004 90);
  --popover: oklch(0.17 0.004 60); --popover-foreground: oklch(0.94 0.004 90);
  --primary: oklch(0.7 0.16 27); --primary-foreground: oklch(0.17 0.004 60);
  --secondary: oklch(0.24 0.004 60); --secondary-foreground: oklch(0.94 0.004 90);
  --muted: oklch(0.24 0.004 60); --muted-foreground: oklch(0.72 0.008 60);
  --accent: oklch(0.24 0.004 60); --accent-foreground: oklch(0.94 0.004 90);
  --border: oklch(0.94 0.004 90); --input: oklch(0.72 0.008 60); --ring: oklch(0.7 0.16 27);
}
```

**shadcn.**

```tsx
// npx shadcn@latest add card button
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"

export function StoryCard() {
  return (
    <Card className="gap-4 rounded-none border-x-0 border-b-0 border-t-(length:--border-width) border-foreground bg-card py-5 shadow-none">
      <CardHeader className="px-0">
        <CardTitle className="font-(family-name:--font-heading) text-3xl leading-tight font-semibold text-balance">
          The river towns that rebuilt their own bridges
        </CardTitle>
      </CardHeader>
      <CardContent className="px-0">
        <p className="max-w-[60ch] font-(family-name:--font-sans) text-base leading-relaxed text-muted-foreground">
          Six councils, one shared engineer and a budget set by public vote.
        </p>
      </CardContent>
      <CardFooter className="px-0">
        <Button
          className="h-11 rounded-none px-5 font-(family-name:--font-sans) font-semibold
            hover:bg-primary/90 active:translate-y-px
            focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background
            motion-safe:transition-[background-color,scale,translate] motion-safe:duration-(--duration-style) motion-safe:ease-(--ease-style)
            motion-reduce:transition-none motion-reduce:active:translate-y-0"
        >
          Read the story
        </Button>
      </CardFooter>
    </Card>
  )
}
```

**HTML/CSS.**

```html
<article class="story">
  <h2>The river towns that rebuilt their own bridges</h2>
  <p>Six councils, one shared engineer and a budget set by public vote.</p>
  <button type="button">Read the story</button>
</article>
<style>
  .story { border-top: var(--border-width) solid var(--foreground); padding: 20px 0; background: var(--card); color: var(--card-foreground); }
  .story h2 { font: 600 1.875rem/1.2 var(--font-heading); text-wrap: balance; margin: 0 0 12px; }
  .story p { font: 400 1rem/1.65 var(--font-sans); color: var(--muted-foreground); max-width: 60ch; margin: 0 0 16px; }
  .story button {
    min-height: 44px; padding: 0 20px; border: 0; border-radius: var(--radius);
    background: var(--primary); color: var(--primary-foreground); font: 600 1rem var(--font-sans);
    cursor: pointer; transition: background-color var(--duration-style) var(--ease-style), transform var(--duration-style) var(--ease-style);
  }
  .story button:hover { background: color-mix(in oklch, var(--primary) 90%, var(--background)); }
  .story button:active { transform: translateY(1px); }
  .story button:focus-visible { outline: 2px solid var(--ring); outline-offset: 2px; }
  @media (prefers-reduced-motion: reduce) {
    .story button { transition: none; }
    .story button:active { transform: none; }
  }
</style>
```

**Fits.**
- Publications, long-form reading, journals, newsletters, documentation with an essay voice.
- Products whose content is the point: recipes, reviews, research summaries, case studies.
- Landing pages for a single story or report, where one strong headline leads.

**Not when.**
- Dense task screens (tables, settings, admin): serif display headlines waste vertical space and the column grid fights data layouts.
- Products with little real writing or photography: the style relies on content and looks empty with placeholder copy.
- Small screens where every heading becomes three lines; scale the display size down hard below 640 px.

**Accessibility traps.**
- Display serif at small sizes loses its hairlines → keep the heading face at 24 px and above and set captions and labels in the text face (WCAG 1.4.3 notes thin strokes read fainter).
- Long measure in wide layouts → cap running text at 60 to 75 characters (`max-w-[60ch]`); WCAG 1.4.8 asks for 80 or fewer.
- Red used alone for "breaking" or "new" items → add a word or icon; colour cannot be the only signal (WCAG 1.4.1).
- shadcn's default focus ring at 50% alpha falls under 3:1 on paper white → use the full `--ring` (5.82:1) with a 2 px offset (WCAG 1.4.11, 2.4.7).
- Text links in grey captions → underline them; grey alone at 6.55:1 is readable but does not read as a link.
- Dark mode with a pure white body serif glows → foreground is 0.94 lightness, not 1.0, and the dark primary is lightened to 0.70 to keep 6.68:1.
- Text-only "Read more" buttons in a column → keep targets 44 px tall; 24 px is the WCAG 2.5.8 floor.

**Overlaps in the slop catalogue.**
- `accent-word`: editorial headlines often set one word in italic or the accent colour.
- `eyebrow-label`: section kickers above headlines are a print convention and the same pattern on screen.
- `template-punctuation`: bylines joined with middle dots and "Read more" arrows.
- `ordinal-numbering`: numbered features and lists styled as large ordinals on content that is not a sequence.
- `text-wall`: long-form pages with no pull quote, image or subhead to break a screen of text.

Chosen through the brief or the design system's Direction, these are recorded as chosen and not flagged; picked by default, they are reported.

**States.** default; hover (fill at 90%); pressed (1 px down); focus-visible (2 px ring with 2 px offset); reduced motion (no movement, no transition); light and dark; phone width (full-width column) and desktop (running text capped at 60ch).

**Source.**
- https://en.wikipedia.org/wiki/Page_layout
- https://en.wikipedia.org/wiki/Pull_quote
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- docs/research/design-knowledge.md §1.2 Keep running text to a readable line length
- docs/research/design-knowledge.md §1.3 Build hierarchy with few typefaces and a small set of styles
- docs/research/design-knowledge.md §3.3 Give each screen one focal point and order by importance

## Swiss Design

**What defines it.** The International Typographic Style: a neo-grotesque sans (Helvetica, Akzidenz-Grotesk, Univers class) set flush left, ragged right, on a strict modular grid with asymmetric layouts.
Colour is black and white with one signal red, used in flat fields. Shape is rectangular: no radius, no shadow, heavy rules.
Hierarchy comes from size, weight and position on the grid, not ornament. Objective photography replaces illustration.
Motion, where any, is short and linear in feel, like a slide on a grid.
It comes from Switzerland in the 1930s to 1950s (Ernst Keller, Max Bill, Josef Müller-Brockmann), built on 1920s modernist typography.

**Tokens.**

```css
/* Swiss Design. Fonts: "Helvetica Neue" (heading and body).
   Measured contrast (WCAG 2.x, oklch converted to sRGB):
   light: foreground on background 19.79:1, primary-foreground on primary 5.20:1,
          muted-foreground on background 7.44:1 (on muted 6.62:1), ring on background 19.79:1
   dark:  foreground on background 18.68:1, primary-foreground on primary 5.20:1,
          muted-foreground on background 7.98:1 (on muted 6.98:1), ring on background 18.68:1
   The red on the dark background is 3.80:1: fine for fills and large type, not for body text. */
:root {
  --radius: 0rem;
  --background: oklch(1 0 0); --foreground: oklch(0.145 0 0);
  --card: oklch(1 0 0); --card-foreground: oklch(0.145 0 0);
  --popover: oklch(1 0 0); --popover-foreground: oklch(0.145 0 0);
  --primary: oklch(0.56 0.22 28); --primary-foreground: oklch(1 0 0);
  --secondary: oklch(0.145 0 0); --secondary-foreground: oklch(1 0 0);
  --muted: oklch(0.96 0 0); --muted-foreground: oklch(0.45 0 0);
  --accent: oklch(0.96 0 0); --accent-foreground: oklch(0.145 0 0);
  --border: oklch(0.145 0 0); --input: oklch(0.145 0 0); --ring: oklch(0.145 0 0);
  --shadow-card: none;
  --shadow-press: none; --border-width: 2px;
  --font-sans: "Helvetica Neue", Helvetica, Arial, sans-serif;
  --font-heading: "Helvetica Neue", Helvetica, Arial, sans-serif;
  --ease-style: cubic-bezier(0.4, 0, 0.2, 1); --duration-style: 120ms;
}
.dark {
  --background: oklch(0.145 0 0); --foreground: oklch(0.98 0 0);
  --card: oklch(0.145 0 0); --card-foreground: oklch(0.98 0 0);
  --popover: oklch(0.145 0 0); --popover-foreground: oklch(0.98 0 0);
  --primary: oklch(0.56 0.22 28); --primary-foreground: oklch(1 0 0);
  --secondary: oklch(0.98 0 0); --secondary-foreground: oklch(0.145 0 0);
  --muted: oklch(0.22 0 0); --muted-foreground: oklch(0.72 0 0);
  --accent: oklch(0.22 0 0); --accent-foreground: oklch(0.98 0 0);
  --border: oklch(0.98 0 0); --input: oklch(0.98 0 0); --ring: oklch(0.98 0 0);
}
```

**shadcn.**

```tsx
// npx shadcn@latest add card button
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"

export function ScheduleCard() {
  return (
    <Card className="grid grid-cols-4 gap-x-4 gap-y-3 rounded-none border-0 border-t-(length:--border-width) border-foreground bg-card py-4 shadow-none">
      <CardHeader className="col-span-4 px-0 sm:col-span-3 sm:col-start-2">
        <CardTitle className="font-(family-name:--font-heading) text-4xl leading-none font-bold tracking-tight">
          Platform changes from 4 May
        </CardTitle>
      </CardHeader>
      <CardContent className="col-span-4 px-0 sm:col-span-2 sm:col-start-2">
        <p className="text-base leading-snug text-muted-foreground">
          Trains to the north leave from platform 7 while track work runs.
        </p>
      </CardContent>
      <CardFooter className="col-span-4 px-0 sm:col-span-3 sm:col-start-2">
        <Button
          className="h-11 rounded-none px-5 text-base font-bold
            hover:bg-foreground hover:text-background active:bg-primary active:text-primary-foreground
            focus-visible:outline-solid focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring focus-visible:ring-0
            motion-safe:transition-colors motion-safe:duration-(--duration-style) motion-safe:ease-(--ease-style)
            motion-reduce:transition-none"
        >
          See the timetable
        </Button>
      </CardFooter>
    </Card>
  )
}
```

**HTML/CSS.**

```html
<section class="notice">
  <h2>Platform changes from 4 May</h2>
  <p>Trains to the north leave from platform 7 while track work runs.</p>
  <button type="button">See the timetable</button>
</section>
<style>
  .notice {
    display: grid; grid-template-columns: repeat(4, 1fr); column-gap: 16px; row-gap: 12px;
    border-top: var(--border-width) solid var(--foreground); padding: 16px 0;
    background: var(--card); color: var(--card-foreground); font-family: var(--font-sans);
  }
  .notice > * { grid-column: 1 / -1; margin: 0; text-align: left; }
  @media (min-width: 640px) { .notice > * { grid-column: 2 / -1; } .notice p { grid-column: 2 / 4; } }
  .notice h2 { font: 700 2.25rem/1 var(--font-heading); letter-spacing: -0.02em; }
  .notice p { font-size: 1rem; line-height: 1.375; color: var(--muted-foreground); }
  .notice button {
    justify-self: start; min-height: 44px; padding: 0 20px; border: 0; border-radius: var(--radius);
    background: var(--primary); color: var(--primary-foreground); font: 700 1rem var(--font-sans); cursor: pointer;
    transition: background-color var(--duration-style) var(--ease-style), color var(--duration-style) var(--ease-style);
  }
  .notice button:hover { background: var(--foreground); color: var(--background); }
  .notice button:active { background: var(--primary); color: var(--primary-foreground); }
  .notice button:focus-visible { outline: 2px solid var(--ring); outline-offset: 2px; }
  @media (prefers-reduced-motion: reduce) { .notice button { transition: none; } }
</style>
```

**Fits.**
- Wayfinding, transit, timetables, public information, signage-like status screens.
- Developer tools, dashboards and data products where structure must read at a glance.
- Cultural institutions, events and posters, where a grid and large type carry the page.

**Not when.**
- Products that need warmth or reassurance (care, grief, children): the rigour reads as cold.
- Content without a clear structure: the grid exposes it and the page looks unfinished.
- Brands that already use a framework's default sans: a system Helvetica stack beside it looks like no choice was made.

**Accessibility traps.**
- Light weights of neo-grotesques at small sizes thin out → body at 400 weight and 16 px minimum; avoid 300 weight under 24 px (WCAG 1.4.3 on thin strokes).
- Red signal colour on the dark background is 3.80:1 → use it as a fill behind white text (5.20:1) or for type at 24 px and above, never for body text (WCAG 1.4.3).
- Ragged right with tight leading in long passages → keep line height at 1.375 to 1.5 for body text, 1.0 only for display (WCAG 1.4.12 must survive 1.5).
- Red alone marking a changed or late item → pair with a word or symbol (WCAG 1.4.1).
- Hover inverts to black, so focus cannot also be black on black → the focus outline sits 2 px outside the button in `--ring` (19.79:1 on the page) (WCAG 2.4.7, 1.4.11).
- Heavy 2 px rules everywhere become noise → keep rules for section starts and let the grid's space do the rest.
- Compact grid cells shrink controls → keep buttons 44 px tall; 24 px is the WCAG 2.5.8 floor.

**Overlaps in the slop catalogue.**
- `stock-display-face`: a Helvetica or close neo-grotesque is near a framework's default sans unless sized and set with intent.
- `eyebrow-label`: small bold or caps labels above headings are a Swiss poster habit.
- `ordinal-numbering`: large set numbers on a grid are a signature of the style.
- `stat-banner`: oversized numbers with small labels are how the style shows figures.
- `median-look`: a plain black and white grid without the content's own structure reads like any product.

Chosen through the brief or the design system's Direction, these are recorded as chosen and not flagged; picked by default, they are reported.

**States.** default; hover (inverted, foreground fill); pressed (red fill); focus-visible (2 px outline with 2 px offset); reduced motion (no transition); light and dark; phone width (one column) and desktop (offset grid).

**Source.**
- https://en.wikipedia.org/wiki/International_Typographic_Style
- https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- docs/research/design-knowledge.md §3.4 Align everything to something
- docs/research/design-knowledge.md §3.2 Take spacing from a scale
- docs/research/design-knowledge.md §1.3 Build hierarchy with few typefaces and a small set of styles

## Minimalism

**What defines it.** Everything that does not support the end user's task is removed: few elements, generous empty space, a limited or single-hue palette, flat surfaces and hierarchy carried by type size and weight.
Type is one family in two or three sizes; colour is near-black on white with at most one accent. Borders are hairlines, shadows absent.
No texture. Motion is short opacity and position changes only where state changes.
It comes from post-war minimal art, Bauhaus and Mies van der Rohe's "less is more"; on the web it spread as a reaction to the cluttered sites of the 2000s.

**Tokens.**

```css
/* Minimalism. Fonts: Google Fonts "Instrument Sans" (heading), system stack (body).
   Measured contrast (WCAG 2.x, oklch converted to sRGB):
   light: foreground on background 18.81:1; primary-foreground on primary 18.81:1;
          muted-foreground on background 6.00:1; input border on background 3.64:1; ring 18.81:1
   dark:  foreground on background 16.77:1; primary-foreground on primary 16.77:1;
          muted-foreground on background 7.26:1; input border on background 3.38:1; ring 16.77:1 */
:root {
  --radius: 0.25rem;
  --background: oklch(1 0 0); --foreground: oklch(0.18 0 0);
  --card: oklch(1 0 0); --card-foreground: oklch(0.18 0 0);
  --primary: oklch(0.18 0 0); --primary-foreground: oklch(1 0 0);
  --secondary: oklch(0.97 0 0); --secondary-foreground: oklch(0.18 0 0);
  --muted: oklch(0.97 0 0); --muted-foreground: oklch(0.50 0 0);
  --accent: oklch(0.97 0 0); --accent-foreground: oklch(0.18 0 0);
  --border: oklch(0.91 0 0); /* hairline divider, decorative */
  --input: oklch(0.62 0 0); --ring: oklch(0.18 0 0);
  --shadow-card: none;
  --shadow-press: none; --border-width: 1px;
  --font-sans: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  --font-heading: "Instrument Sans", ui-sans-serif, system-ui, sans-serif;
  --ease-style: cubic-bezier(0.23, 1, 0.32, 1); --duration-style: 120ms;
}
.dark {
  --background: oklch(0.16 0 0); --foreground: oklch(0.95 0 0);
  --card: oklch(0.16 0 0); --card-foreground: oklch(0.95 0 0);
  --primary: oklch(0.95 0 0); --primary-foreground: oklch(0.16 0 0);
  --secondary: oklch(0.21 0 0); --secondary-foreground: oklch(0.95 0 0);
  --muted: oklch(0.21 0 0); --muted-foreground: oklch(0.70 0 0);
  --accent: oklch(0.21 0 0); --accent-foreground: oklch(0.95 0 0);
  --border: oklch(0.26 0 0); --input: oklch(0.51 0 0); --ring: oklch(0.95 0 0);
}
```

**shadcn.**

```tsx
// npx shadcn@latest add card button
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

export function PlainCard() {
  return (
    <Card className="max-w-md gap-2 rounded-none border-0 border-t-(length:--border-width) border-border bg-card px-0 py-8 text-card-foreground shadow-none">
      <CardHeader className="p-0">
        <CardTitle className="font-(family-name:--font-heading) text-3xl font-medium tracking-tight text-balance">
          Your draft is saved
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-8 p-0">
        <p className="max-w-[60ch] text-muted-foreground">Publish it now or keep editing; nothing is public yet.</p>
        <Button
          className="h-11 rounded-(--radius) px-5 font-medium hover:bg-primary/85 active:bg-primary/75
            focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2
            focus-visible:ring-offset-background motion-safe:transition-colors
            motion-safe:duration-(--duration-style) motion-reduce:transition-none"
        >
          Publish
        </Button>
      </CardContent>
    </Card>
  )
}
```

**HTML/CSS.**

```html
<article class="plain">
  <h2>Your draft is saved</h2>
  <p>Publish it now or keep editing; nothing is public yet.</p>
  <button type="button">Publish</button>
</article>
<style>
  .plain { max-width: 28rem; padding: 2rem 0; border-top: var(--border-width) solid var(--border);
           background: var(--card); color: var(--card-foreground); font-family: var(--font-sans); }
  .plain h2 { margin: 0 0 .5rem; font: 500 1.875rem/1.15 var(--font-heading); letter-spacing: -0.02em; text-wrap: balance; }
  .plain p { margin: 0 0 2rem; max-width: 60ch; color: var(--muted-foreground); }
  .plain button { min-height: 44px; padding: 0 1.25rem; border: 0; border-radius: var(--radius); cursor: pointer;
                  background: var(--primary); color: var(--primary-foreground); font: 500 1rem var(--font-sans);
                  transition: background-color var(--duration-style) var(--ease-style); }
  .plain button:hover { background: color-mix(in oklch, var(--primary) 85%, var(--background)); }
  .plain button:active { background: color-mix(in oklch, var(--primary) 75%, var(--background)); }
  .plain button:focus-visible { outline: 2px solid var(--ring); outline-offset: 2px; }
  @media (prefers-reduced-motion: reduce) { .plain button { transition: none; } }
</style>
```

**Fits.**
- Reading and writing products, documentation, editors and settings, where content is the interface.
- Tools used all day, where restraint keeps attention on the work.
- Portfolios, galleries and shops where the photography carries the colour.
- Products with a small, clear set of tasks per screen.

**Not when.**
- Screens whose end users need many options in view at once: hiding features to look clean makes the task harder.
- Audiences new to the product who need signifiers: flat, unlabelled controls go unnoticed.
- Brands that need warmth or play: near-black on white can read as cold or generic.
- As a shortcut: stripping a cluttered screen of decoration without fixing its structure leaves the clutter.

**Accessibility traps.**
- Pale grey secondary text to look light: `oklch(0.70 0 0)` on white measures 2.67:1 → keep muted text at L 0.50 or darker on white (6.00:1 here, WCAG 1.4.3).
- Hairline input borders at L 0.91 measure 1.31:1 → inputs use `--input` (3.64:1 light, 3.38:1 dark, WCAG 1.4.11); hairlines stay for dividers only.
- Controls without signifiers (text-only buttons, icon-only actions) → filled or outlined buttons and underlined links in body text (design-knowledge §4.4); icon-only actions get a visible label or at least an accessible name.
- Focus ring removed because it "breaks the calm" → 2 px ring at 18.81:1 with a 2 px offset (WCAG 2.4.7).
- Hierarchy by weight alone in thin weights → heading at least 1.5 times body size; avoid weights under 400 for text under 20 px.
- One-hue palettes signal state by shade alone → add text or an icon for errors, selection and status (WCAG 1.4.1).
- Large empty margins shrink tap areas on phones → targets at least 24 x 24 px (WCAG 2.5.8), 44 px recommended.
- Dark form at pure black with pure white text glares → background L 0.16 and text L 0.95 (16.77:1).

**Overlaps in the slop catalogue.**
- `median-look`: near-black on white with a default sans is the look most likely to belong to any product.
- `stock-display-face`: the system stack as the only face matches the framework default; a chosen heading face avoids it.
- `no-images`: a minimal page often carries no real picture of the product.
- `same-rhythm`: generous, uniform spacing can give every section the same height.
- `greyscale-collapse`: hierarchy on a single hue rests on small shade steps that blur together.
- `fallback-sans`: the style's heading face is one of the sans faces generators fall back on.

Chosen through the brief or the design system's Direction, these are recorded as chosen and not flagged; picked by default, they are reported.

**States.** default; hover (lighter fill); pressed (lighter still, no movement); focus-visible (2 px ring with offset); reduced motion (no colour transition); dark theme.

**Source.**
- https://www.nngroup.com/articles/characteristics-minimalism/
- https://www.nngroup.com/articles/roots-minimalism-web-design/
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- docs/research/design-knowledge.md §4.5 Make every element earn its place
- docs/research/design-knowledge.md §4.4 Make interactive things look interactive
- docs/research/design-knowledge.md §1.3 Build hierarchy with few typefaces and a small set of styles

## Maximalism

**What defines it.** More is more: saturated colours side by side, patterns on patterns, big type, thick outlines and layered objects.
- Type: a heavy display face at very large sizes, with a sturdy grotesque for text. Mixing faces is part of the look.
- Colour: several saturated hues at once (hot pink, acid green, teal, sunflower) on a bright ground, outlined in near-black. The dark form keeps the saturation on deep plum.
- Shape and depth: 3 px outlines, hard offset shadows with no blur, mixed radii. Texture is stripes and dots.
- Motion: springy and quick, with a small overshoot; things wobble back into place.
- Origin: a reaction against minimalism in art, interiors and fashion, built on excess, bold colour, intricate pattern and eclectic pairings.

**Tokens.**

```css
/* Maximalism. Fonts: Google Fonts Abril Fatface 400 for headings, Work Sans 500/700 for text.
   Measured contrast (WCAG 2.x, oklch converted to sRGB):
   light  foreground/background 15.88:1, primary-foreground/primary 6.41:1,
          muted-foreground/background 7.62:1, ring/background 6.84:1, border/background 15.88:1
   dark   foreground/background 16.38:1, primary-foreground/primary 7.57:1,
          muted-foreground/background 10.56:1, ring/background 11.62:1, border/background 16.38:1 */
:root {
  --radius: 0.75rem;
  --background: oklch(0.95 0.06 100);
  --foreground: oklch(0.2 0.05 300);
  --card: oklch(0.99 0.02 100);
  --card-foreground: oklch(0.2 0.05 300);
  --popover: oklch(0.99 0.02 100);
  --popover-foreground: oklch(0.2 0.05 300);
  --primary: oklch(0.5 0.22 350);
  --primary-foreground: oklch(0.99 0.02 100);
  --secondary: oklch(0.8 0.13 190);
  --secondary-foreground: oklch(0.2 0.05 300);
  --muted: oklch(0.9 0.07 100);
  --muted-foreground: oklch(0.42 0.08 310);
  --accent: oklch(0.85 0.16 130);
  --accent-foreground: oklch(0.2 0.05 300);
  --border: oklch(0.2 0.05 300);
  --input: oklch(0.2 0.05 300);
  --ring: oklch(0.45 0.2 265);
  --shadow-card: 8px 8px 0 var(--border);
  --shadow-press: 2px 2px 0 var(--border);
  --border-width: 3px;
  --font-sans: "Work Sans", system-ui, sans-serif;
  --font-heading: "Abril Fatface", "Didot", "Bodoni MT", serif;
  --ease-style: cubic-bezier(0.34, 1.56, 0.64, 1);
  --duration-style: 220ms;
  --texture-stripes: repeating-linear-gradient(45deg, var(--accent) 0 14px, var(--secondary) 14px 28px);
  --texture-dots: radial-gradient(var(--primary) 2px, transparent 2.5px);
}
.dark {
  --background: oklch(0.2 0.06 300);
  --foreground: oklch(0.96 0.04 100);
  --card: oklch(0.26 0.08 300);
  --card-foreground: oklch(0.96 0.04 100);
  --popover: oklch(0.26 0.08 300);
  --popover-foreground: oklch(0.96 0.04 100);
  --primary: oklch(0.75 0.18 350);
  --primary-foreground: oklch(0.2 0.06 300);
  --secondary: oklch(0.4 0.09 190);
  --secondary-foreground: oklch(0.96 0.04 100);
  --muted: oklch(0.28 0.06 300);
  --muted-foreground: oklch(0.82 0.07 100);
  --accent: oklch(0.85 0.18 130);
  --accent-foreground: oklch(0.2 0.06 300);
  --border: oklch(0.96 0.04 100);
  --input: oklch(0.96 0.04 100);
  --ring: oklch(0.85 0.16 95);
}
```

**shadcn.**

```tsx
// npx shadcn@latest add card button
import { Button } from "@/components/ui/button"
import { Card, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"

export function MaximalCard() {
  return (
    <div className="bg-(image:--texture-stripes) p-10 font-(family-name:--font-sans)">
      <Card className="max-w-sm rounded-(--radius) border-(length:--border-width) border-border shadow-(--shadow-card)">
        <CardHeader>
          <CardTitle className="font-(family-name:--font-heading) text-5xl font-normal leading-none">
            Print sale
          </CardTitle>
          <CardDescription className="text-lg font-medium text-muted-foreground">
            Forty posters from the spring studio show, framed or rolled.
          </CardDescription>
        </CardHeader>
        <CardFooter>
          <Button
            className="min-h-12 rounded-none border-(length:--border-width) border-border px-6 text-base font-bold shadow-(--shadow-card)
              transition-[translate,box-shadow,rotate] duration-(--duration-style) ease-(--ease-style)
              hover:-translate-y-1 hover:-rotate-2 active:translate-x-1.5 active:translate-y-1.5 active:rotate-0 active:shadow-(--shadow-press)
              focus-visible:ring-4 focus-visible:ring-ring focus-visible:ring-offset-4 focus-visible:ring-offset-card
              motion-reduce:transition-none motion-reduce:hover:translate-y-0 motion-reduce:hover:rotate-0"
          >
            Browse the prints
          </Button>
        </CardFooter>
      </Card>
    </div>
  )
}
```

**HTML/CSS.**

```html
<main class="stripes">
  <article class="card">
    <h2>Print sale</h2>
    <p>Forty posters from the spring studio show, framed or rolled.</p>
    <button type="button">Browse the prints</button>
  </article>
</main>
<style>
  /* Uses the tokens above. */
  .stripes { background: var(--texture-stripes); padding: 2.5rem; font-family: var(--font-sans); }
  .card { max-width: 24rem; padding: 1.75rem; background: var(--card); color: var(--card-foreground);
    border: var(--border-width) solid var(--border); border-radius: var(--radius); box-shadow: var(--shadow-card); }
  h2 { font: 400 3rem/1 var(--font-heading); margin: 0 0 0.75rem; }
  p { font-size: 1.125rem; font-weight: 500; color: var(--muted-foreground); margin: 0 0 1.5rem; }
  button { min-height: 48px; padding: 0 1.5rem; font: 700 1rem var(--font-sans);
    background: var(--primary); color: var(--primary-foreground);
    border: var(--border-width) solid var(--border); border-radius: 0; box-shadow: var(--shadow-card); cursor: pointer;
    transition: translate var(--duration-style) var(--ease-style), rotate var(--duration-style) var(--ease-style),
      box-shadow var(--duration-style) var(--ease-style); }
  button:hover { translate: 0 -4px; rotate: -2deg; }
  button:active { translate: 6px 6px; rotate: 0deg; box-shadow: var(--shadow-press); }
  button:focus-visible { outline: 4px solid var(--ring); outline-offset: 4px; }
  @media (prefers-reduced-motion: reduce) {
    button { transition: none; }
    button:hover { translate: none; rotate: none; }
  }
</style>
```

**Fits.**
- Fashion, music, art prints, events, food and drink brands that want to be loud and remembered.
- Young, culture-aware audiences browsing for fun rather than to finish a task.
- Campaigns, launches, posters and one-off celebration pages.

**Not when.**
- Work tools, forms and any screen where people scan and decide: every pattern competes with the content.
- Readers with attention or sensory sensitivity, or anyone in a stressful moment.
- Dense catalogues: pattern plus product photos plus outlines become noise; keep pattern to the frame.

**Accessibility traps.**
- Saturated pairs that clash in luminance: hot pink on teal measures 3.72:1 → never set text on a hue-on-hue pair; text sits on the card or on a fill measured at 4.5:1 or more (1.4.3).
- The signature hot pink (oklch 0.62) with white text measures 4.06:1 → darkened to oklch 0.5 for 6.41:1.
- Striped or dotted texture behind text (failure F83) and stripes that shimmer when scrolled → texture only on the frame around solid cards; no animated patterns.
- Fast colour cycling or blinking patterns → never more than three flashes in any second (2.3.1); prefer none.
- Wobble and overshoot on every hover → keep the springy ease to buttons, remove under reduced motion (2.3.3).
- Heavy display face at text sizes → Abril Fatface at 32 px and up only; text in Work Sans 500 at 16 px or more.
- Colour as the only meaning in a many-colour palette → each category also gets a label or a pattern (1.4.1).
- Focus lost among outlines and shadows → a 4 px ring in a hue not used elsewhere, offset 4 px, 6.84:1 light and 11.62:1 dark (2.4.7).
- Dark theme: neon-like pink and green on plum glow and smear → keep large saturated fills to small areas; outlines turn light.

**Overlaps in the slop catalogue.**
- `hue-clash`: many saturated hues, intended, but they still need roles.
- `quilt`: many effects competing is the risk built into the style.
- `hover-lift`: buttons and cards lift and tilt on hover.
- `shimmer-bounce`: springy overshoot and bouncing elements as decoration.
- `accent-word`: one headline word in another face or colour is a common move.
- `gradient-surface`: stripes and colour blocks behind content.
- `hard-shadow-kit`: outlines and hard offset shadows on most boxes are a common treatment.

Chosen through the brief or the design system's Direction, these are recorded as chosen and not flagged; picked by default, they are reported.

**States.** rest (outlined card, hard shadow); hover (button lifts 4 px and tilts 2 degrees with overshoot); pressed (button drops onto its shadow); focus-visible (4 px ring, 4 px offset); reduced motion (no lift or tilt); light and dark.

**Source.**
- https://en.wikipedia.org/wiki/Maximalism
- https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- docs/research/design-knowledge.md §2.4 Keep each colour's meaning consistent and reserve signal colours
- docs/research/design-knowledge.md §4.5 Make every element earn its place

## Luxury Typography

**What defines it.** Type does the work: a high-contrast Didone display face (Bodoni and Didot class, hairline serifs, vertical stress) set large, with generous tracking on small capitals and a light geometric sans for text.
Colour is near black and ivory, sometimes with one muted gold used sparingly. Shape is square and thin: hairline rules, no radius, no shadow.
Space is generous, with few elements per screen and wide margins. Motion is slow and soft: long fades, no bounce.
It comes from late 18th century Didone printing (Firmin Didot, Giambattista Bodoni) as carried into fashion magazines and luxury branding, where coated paper keeps the hairlines crisp.

**Tokens.**

```css
/* Luxury Typography. Fonts: "Bodoni Moda" (heading) and "Jost" (body).
   Measured contrast (WCAG 2.x, oklch converted to sRGB):
   light: foreground on background 18.06:1, primary-foreground on primary 18.06:1,
          muted-foreground on background 6.09:1 (on muted 5.49:1), ring (gold) on background 5.18:1
   dark:  foreground on background 16.37:1, primary-foreground on primary 9.97:1,
          muted-foreground on background 7.53:1 (on muted 6.78:1), ring on background 9.97:1
   The light gold is darkened to 0.52 lightness so it passes as text and focus colour. */
:root {
  --radius: 0rem;
  --background: oklch(0.975 0.006 85); --foreground: oklch(0.16 0.004 80);
  --card: oklch(1 0 0); --card-foreground: oklch(0.16 0.004 80);
  --popover: oklch(1 0 0); --popover-foreground: oklch(0.16 0.004 80);
  --primary: oklch(0.16 0.004 80); --primary-foreground: oklch(0.975 0.006 85);
  --secondary: oklch(0.94 0.008 85); --secondary-foreground: oklch(0.16 0.004 80);
  --muted: oklch(0.94 0.008 85); --muted-foreground: oklch(0.48 0.012 80);
  --accent: oklch(0.52 0.09 80); --accent-foreground: oklch(0.975 0.006 85);
  --border: oklch(0.85 0.01 85); --input: oklch(0.48 0.012 80); --ring: oklch(0.52 0.09 80);
  --shadow-card: none;
  --shadow-press: none; --border-width: 1px;
  --font-sans: "Jost", "Futura", "Century Gothic", sans-serif;
  --font-heading: "Bodoni Moda", "Didot", "Bodoni 72", Georgia, serif;
  --ease-style: cubic-bezier(0.25, 0.1, 0.25, 1); --duration-style: 400ms;
}
.dark {
  --background: oklch(0.13 0.003 80); --foreground: oklch(0.93 0.012 85);
  --card: oklch(0.16 0.003 80); --card-foreground: oklch(0.93 0.012 85);
  --popover: oklch(0.16 0.003 80); --popover-foreground: oklch(0.93 0.012 85);
  --primary: oklch(0.78 0.11 82); --primary-foreground: oklch(0.13 0.003 80);
  --secondary: oklch(0.2 0.004 80); --secondary-foreground: oklch(0.93 0.012 85);
  --muted: oklch(0.2 0.004 80); --muted-foreground: oklch(0.7 0.012 85);
  --accent: oklch(0.78 0.11 82); --accent-foreground: oklch(0.13 0.003 80);
  --border: oklch(0.3 0.006 80); --input: oklch(0.7 0.012 85); --ring: oklch(0.78 0.11 82);
}
```

**shadcn.**

```tsx
// npx shadcn@latest add card button
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"

export function CollectionCard() {
  return (
    <Card className="items-center gap-6 rounded-none border-(length:--border-width) border-border bg-card px-8 py-12 text-center shadow-none">
      <CardHeader className="w-full px-0">
        <CardTitle className="font-(family-name:--font-heading) text-5xl leading-[1.05] font-normal text-balance">
          The Winter Collection
        </CardTitle>
      </CardHeader>
      <CardContent className="px-0">
        <p className="mx-auto max-w-[44ch] font-(family-name:--font-sans) text-base leading-relaxed text-muted-foreground">
          Wool and cashmere pieces, cut and finished by hand in small runs.
        </p>
      </CardContent>
      <CardFooter className="px-0">
        <Button
          className="h-11 rounded-none px-8 font-(family-name:--font-sans) text-sm font-medium tracking-[0.12em] uppercase
            hover:bg-transparent hover:text-foreground hover:ring-1 hover:ring-foreground active:opacity-80
            focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-4 focus-visible:ring-offset-card
            motion-safe:transition-colors motion-safe:duration-(--duration-style) motion-safe:ease-(--ease-style)
            motion-reduce:transition-none"
        >
          View the collection
        </Button>
      </CardFooter>
    </Card>
  )
}
```

**HTML/CSS.**

```html
<section class="collection">
  <h2>The Winter Collection</h2>
  <p>Wool and cashmere pieces, cut and finished by hand in small runs.</p>
  <button type="button">View the collection</button>
</section>
<style>
  .collection {
    display: grid; justify-items: center; gap: 24px; padding: 48px 32px; text-align: center;
    border: var(--border-width) solid var(--border); background: var(--card); color: var(--card-foreground);
  }
  .collection h2 { font: 400 3rem/1.05 var(--font-heading); text-wrap: balance; margin: 0; }
  .collection p { font: 400 1rem/1.65 var(--font-sans); color: var(--muted-foreground); max-width: 44ch; margin: 0; }
  .collection button {
    min-height: 44px; padding: 0 32px; border: var(--border-width) solid var(--primary); border-radius: var(--radius);
    background: var(--primary); color: var(--primary-foreground); cursor: pointer;
    font: 500 0.875rem var(--font-sans); letter-spacing: 0.12em; text-transform: uppercase;
    transition: background-color var(--duration-style) var(--ease-style), color var(--duration-style) var(--ease-style);
  }
  .collection button:hover { background: transparent; color: var(--foreground); border-color: var(--foreground); }
  .collection button:active { opacity: 0.8; }
  .collection button:focus-visible { outline: 2px solid var(--ring); outline-offset: 4px; }
  @media (prefers-reduced-motion: reduce) { .collection button { transition: none; } }
</style>
```

**Fits.**
- Fashion, jewellery, hospitality, fine food and drink, galleries, premium editorial.
- Marketing pages, lookbooks and invitations where one message per screen is the goal.
- Moments that should feel slow and considered: a launch, a reservation confirmation.

**Not when.**
- Task-heavy screens (checkout forms, account settings, tables): Didone display faces cannot be set small, and wide spacing pushes fields below the fold.
- Audiences who scan for price and specification first; the style hides them behind restraint.
- Low-resolution screens, where hairline serifs break up or vanish.

**Accessibility traps.**
- Didone hairlines vanish below display size and "dazzle" in running text → use the display face only at 32 px and above, set body in the sans at 16 px or more (WCAG 1.4.3 notes thin strokes render fainter).
- Signature light gold on ivory fails as text → gold darkened to 0.52 lightness (5.18:1); in dark mode the gold is the fill behind near-black text (9.97:1).
- Tracked uppercase labels at 12 px are hard to read → keep them at 14 px minimum and short; never set sentences in tracked caps.
- Hairline input borders at 1.2:1 hide the field → `--input` is the muted foreground (well over 3:1) (WCAG 1.4.11).
- Slow 400 ms fades on every hover feel unresponsive → keep long durations for entrances; hover and press under 200 ms in product screens, and none under reduced motion (WCAG 2.3.3).
- Focus ring the same colour as a black button disappears → ring in gold with a 4 px offset (5.57:1 on the white card, 9.62:1 on the dark card) (WCAG 2.4.7, 1.4.11).
- Generous spacing tempts small hit areas on text links → 44 px tall buttons; 24 px is the WCAG 2.5.8 floor.

**Overlaps in the slop catalogue.**
- `cream-paper`: the ivory page is a warm off-white default surface.
- `eyebrow-label`: tracked small capitals above headings are a signature of the style.
- `accent-word`: one headline word in italic Didone is a common luxury move.
- `tiny-text`: small tracked caps for labels and navigation.
- `low-contrast`: grey hairline text on ivory is how the style often whispers.

Chosen through the brief or the design system's Direction, these are recorded as chosen and not flagged; picked by default, they are reported.

**States.** default; hover (transparent fill, 1 px foreground outline); pressed (80% opacity); focus-visible (2 px ring with 4 px offset); reduced motion (no transition); light and dark; phone width (full-width column) and desktop (centred text capped at 44ch).

**Source.**
- https://en.wikipedia.org/wiki/Didone_(typography)
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html
- docs/research/design-knowledge.md §1.5 Tune line spacing and tracking to size and length
- docs/research/design-knowledge.md §1.3 Build hierarchy with few typefaces and a small set of styles
- docs/research/design-knowledge.md §2.1 Meet contrast minimums for text, controls and their states

## Bohemian

**What defines it.** Warm, collected and handmade: earth colours, woven and printed textiles, plants, a mix of things gathered over time.
- Type: a soft, characterful serif for headings with a friendly humanist sans for text.
- Colour: sand and clay neutrals, terracotta as the action colour, with mustard and sage beside it. The dark form is a lamp-lit room in deep umber.
- Shape and depth: generous rounded corners and arches, low warm shadows, thin borders like stitching. Texture is a faint woven crosshatch.
- Motion: relaxed and short, around 250 ms; nothing springy.
- Origin: the bohemian artists and writers of 19th-century Paris, by way of the late-1960s hippie look and the 2000s boho-chic revival in fashion and interiors.

**Tokens.**

```css
/* Bohemian. Fonts: Google Fonts Fraunces 600 for headings, Karla 400/600 for text.
   Measured contrast (WCAG 2.x, oklch converted to sRGB):
   light  foreground/background 12.74:1, primary-foreground/primary 5.97:1,
          muted-foreground/background 6.23:1, ring/background 6.18:1, input/background 3.45:1,
          foreground on weave line 10.24:1
   dark   foreground/background 13.44:1, primary-foreground/primary 6.74:1,
          muted-foreground/background 7.95:1, ring/background 8.56:1, input/background 3.82:1
   --border is a decorative stitch line (1.62:1 light); control edges use --input. */
:root {
  --radius: 1rem;
  --background: oklch(0.95 0.025 75);
  --foreground: oklch(0.28 0.04 45);
  --card: oklch(0.98 0.015 80);
  --card-foreground: oklch(0.28 0.04 45);
  --popover: oklch(0.98 0.015 80);
  --popover-foreground: oklch(0.28 0.04 45);
  --primary: oklch(0.5 0.12 40);
  --primary-foreground: oklch(0.98 0.015 80);
  --secondary: oklch(0.85 0.05 130);
  --secondary-foreground: oklch(0.28 0.04 45);
  --muted: oklch(0.91 0.03 75);
  --muted-foreground: oklch(0.46 0.04 50);
  --accent: oklch(0.84 0.1 85);
  --accent-foreground: oklch(0.28 0.04 45);
  --border: oklch(0.8 0.04 65);
  --input: oklch(0.6 0.05 55);
  --ring: oklch(0.45 0.08 150);
  --shadow-card: 0 6px 16px -8px oklch(0.4 0.08 45 / 0.3);
  --shadow-press: 0 2px 6px -3px oklch(0.4 0.08 45 / 0.35);
  --border-width: 1px;
  --font-sans: "Karla", "Gill Sans", system-ui, sans-serif;
  --font-heading: "Fraunces", Georgia, serif;
  --ease-style: cubic-bezier(0.25, 0.1, 0.25, 1);
  --duration-style: 250ms;
  --weave-line: oklch(0.88 0.04 70);
  --texture-weave: repeating-linear-gradient(45deg, var(--weave-line) 0 1px, transparent 1px 9px),
    repeating-linear-gradient(-45deg, var(--weave-line) 0 1px, transparent 1px 9px);
}
.dark {
  --background: oklch(0.24 0.025 45);
  --foreground: oklch(0.93 0.025 75);
  --card: oklch(0.29 0.03 45);
  --card-foreground: oklch(0.93 0.025 75);
  --popover: oklch(0.29 0.03 45);
  --popover-foreground: oklch(0.93 0.025 75);
  --primary: oklch(0.72 0.12 45);
  --primary-foreground: oklch(0.22 0.03 45);
  --secondary: oklch(0.38 0.04 130);
  --secondary-foreground: oklch(0.93 0.025 75);
  --muted: oklch(0.3 0.025 45);
  --muted-foreground: oklch(0.77 0.03 70);
  --accent: oklch(0.45 0.07 80);
  --accent-foreground: oklch(0.96 0.02 80);
  --border: oklch(0.4 0.03 50);
  --input: oklch(0.58 0.04 55);
  --ring: oklch(0.78 0.1 140);
  --shadow-card: 0 6px 16px -8px oklch(0 0 0 / 0.5);
  --weave-line: oklch(0.29 0.03 45);
}
```

**shadcn.**

```tsx
// npx shadcn@latest add card button
import { Button } from "@/components/ui/button"
import { Card, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"

export function BohemianCard() {
  return (
    <div className="bg-background bg-(image:--texture-weave) p-8 font-(family-name:--font-sans)">
      <Card className="max-w-sm rounded-(--radius) border-(length:--border-width) border-dashed border-border shadow-(--shadow-card)">
        <CardHeader>
          <CardTitle className="font-(family-name:--font-heading) text-3xl font-semibold leading-tight">
            Indigo cushion covers
          </CardTitle>
          <CardDescription className="text-base text-muted-foreground">
            Hand-dyed cotton, each one a little different. Ships in a week.
          </CardDescription>
        </CardHeader>
        <CardFooter>
          <Button
            className="min-h-11 rounded-full px-6 shadow-(--shadow-press)
              transition-[background-color,box-shadow,scale] duration-(--duration-style) ease-(--ease-style)
              hover:bg-primary/90 hover:shadow-(--shadow-card) active:scale-[0.97] active:shadow-(--shadow-press)
              focus-visible:ring-[3px] focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-card
              motion-reduce:transition-none motion-reduce:active:scale-100"
          >
            See the colours
          </Button>
        </CardFooter>
      </Card>
    </div>
  )
}
```

**HTML/CSS.**

```html
<main class="weave">
  <article class="card">
    <h2>Indigo cushion covers</h2>
    <p>Hand-dyed cotton, each one a little different. Ships in a week.</p>
    <button type="button">See the colours</button>
  </article>
</main>
<style>
  /* Uses the tokens above. */
  .weave { background: var(--texture-weave), var(--background); padding: 2rem; font-family: var(--font-sans); color: var(--foreground); }
  .card { max-width: 24rem; padding: 1.5rem; background: var(--card); color: var(--card-foreground);
    border: var(--border-width) dashed var(--border); border-radius: var(--radius); box-shadow: var(--shadow-card); }
  h2 { font: 600 1.875rem/1.2 var(--font-heading); margin: 0 0 0.5rem; }
  p { color: var(--muted-foreground); line-height: 1.6; margin: 0 0 1.25rem; }
  button { min-height: 44px; padding: 0 1.5rem; font: 600 1rem var(--font-sans);
    background: var(--primary); color: var(--primary-foreground); border: 0; border-radius: 999px;
    box-shadow: var(--shadow-press); cursor: pointer;
    transition: background-color var(--duration-style) var(--ease-style), box-shadow var(--duration-style) var(--ease-style),
      scale var(--duration-style) var(--ease-style); }
  button:hover { background: color-mix(in oklch, var(--primary) 90%, var(--background)); box-shadow: var(--shadow-card); }
  button:active { scale: 0.97; box-shadow: var(--shadow-press); }
  button:focus-visible { outline: 3px solid var(--ring); outline-offset: 2px; }
  @media (prefers-reduced-motion: reduce) {
    button { transition: none; }
    button:active { scale: none; }
  }
</style>
```

**Fits.**
- Handmade goods, home and interior shops, plant stores, ceramics and textile makers.
- Travel, retreats, cafés, small hospitality and lifestyle publications.
- Personal sites and communities around craft, yoga, music festivals or slow living.

**Not when.**
- Enterprise, developer and finance tools, where the warmth reads as off-topic.
- Products that need a crisp, technical or clinical promise.
- Interfaces with many status colours: terracotta, mustard and sage sit close to error, warning and success.

**Accessibility traps.**
- Terracotta at its signature lightness (oklch 0.62) with cream text measures 3.62:1 → darkened to oklch 0.5 for 5.97:1 (1.4.3).
- Stitch-like dashed borders as the only edge of an input (1.62:1) → inputs use `--input` at 3.45:1 light and 3.82:1 dark (1.4.11).
- Woven or printed textile texture behind text (failure F83) → texture on the page ground only, lines at 10.24:1 against text, cards solid.
- Terracotta, mustard and sage used as error, warning and success → pair each with an icon and a word, and keep a true red for errors (1.4.1).
- Soft serif with optical swashes at small sizes → Fraunces at 20 px and up; text in Karla at 16 px or more.
- Focus ring lost in warm tones → a sage ring offset 2 px, 6.18:1 light and 8.56:1 dark (2.4.7).
- Pill buttons sized from their text → 44 px height, 24 px minimum (2.5.8).
- Dark theme: warm shadows disappear on umber → use a lighter card surface to separate layers, not shadow.

**Overlaps in the slop catalogue.**
- `cream-paper`: the warm off-white ground is the style's base.
- `terracotta-accent`: the action colour is a warm orange-brown.
- `pill-everything`: rounded pills and arches on most controls.
- `idle-decoration`: leaves, suns and macramé motifs added without a subject.
- `fallback-serif`: the style's heading face is one of the serifs generators fall back on.

Chosen through the brief or the design system's Direction, these are recorded as chosen and not flagged; picked by default, they are reported.

**States.** rest (dashed stitch card on the weave); hover (fill lightens, shadow grows); pressed (scales to 0.97); focus-visible (3 px sage ring, 2 px offset); reduced motion (no scale); light and dark.

**Source.**
- https://en.wikipedia.org/wiki/Bohemianism
- https://en.wikipedia.org/wiki/Boho-chic
- https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html
- docs/research/design-knowledge.md §2.2 Never let colour be the only signal
- docs/research/design-knowledge.md §2.4 Keep each colour's meaning consistent and reserve signal colours

## Victorian

**What defines it.** Abundant, mixed display type: fat faces and slab serifs with heavy verticals, often several faces on one poster, over a bookish text serif.
Colour is deep and saturated: oxblood, bottle green, ochre gold, on cream stock. Shape uses framed panels, double rules and ornamental borders.
Texture is pattern: repeating wallpaper-like motifs, engraved lines, fleurons. Depth is drawn (inset frames, embossing) rather than cast as soft shadows.
Motion is not part of the source; keep it minimal.
It comes from British decorative arts of 1837 to 1901 (a "grand excess of ornament", eclectic Gothic and Rococo revivals) and from early 19th century display printing, where fat faces and wood type made posters loud.

**Tokens.**

```css
/* Victorian. Fonts: "Abril Fatface" (heading) and "Libre Caslon Text" (body).
   Measured contrast (WCAG 2.x, oklch converted to sRGB):
   light: foreground on background 15.08:1 (on card 16.23:1), primary-foreground on primary 8.51:1,
          muted-foreground on background 6.53:1 (on muted 5.61:1), ring on background 8.31:1,
          accent-foreground on accent 9.07:1, gold ornament on background 5.28:1
   dark:  foreground on background 14.16:1, primary-foreground on primary 8.87:1,
          muted-foreground on background 8.06:1 (on muted 6.68:1), ring on background 8.87:1
   The signature ochre gold (0.55 lightness) measured 4.26:1 on cream; darkened to 0.50. */
:root {
  --radius: 0.125rem;
  --background: oklch(0.95 0.025 85); --foreground: oklch(0.22 0.03 30);
  --card: oklch(0.975 0.018 85); --card-foreground: oklch(0.22 0.03 30);
  --popover: oklch(0.975 0.018 85); --popover-foreground: oklch(0.22 0.03 30);
  --primary: oklch(0.4 0.13 22); --primary-foreground: oklch(0.95 0.025 85);
  --secondary: oklch(0.9 0.03 85); --secondary-foreground: oklch(0.22 0.03 30);
  --muted: oklch(0.9 0.03 85); --muted-foreground: oklch(0.45 0.04 40);
  --accent: oklch(0.36 0.07 160); --accent-foreground: oklch(0.95 0.025 85);
  --border: oklch(0.5 0.1 75); --input: oklch(0.45 0.04 40); --ring: oklch(0.38 0.08 160);
  --gold: oklch(0.5 0.1 75);
  --shadow-card: inset 0 0 0 4px var(--card), inset 0 0 0 5px var(--gold);
  --shadow-press: inset 0 2px 0 oklch(0.22 0.03 30 / 0.35); --border-width: 3px;
  --font-sans: "Libre Caslon Text", Georgia, "Times New Roman", serif;
  --font-heading: "Abril Fatface", "Bodoni 72", Georgia, serif;
  --ease-style: ease-out; --duration-style: 120ms;
  --texture-ornament: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16'%3E%3Cpath d='M8 1L15 8L8 15L1 8Z' fill='none' stroke='%23845a0f' stroke-width='1'/%3E%3Ccircle cx='8' cy='8' r='1.5' fill='%237f1f26'/%3E%3C/svg%3E");
}
.dark {
  --background: oklch(0.2 0.035 160); --foreground: oklch(0.92 0.03 85);
  --card: oklch(0.23 0.035 160); --card-foreground: oklch(0.92 0.03 85);
  --popover: oklch(0.23 0.035 160); --popover-foreground: oklch(0.92 0.03 85);
  --primary: oklch(0.78 0.12 80); --primary-foreground: oklch(0.2 0.035 160);
  --secondary: oklch(0.27 0.035 160); --secondary-foreground: oklch(0.92 0.03 85);
  --muted: oklch(0.27 0.035 160); --muted-foreground: oklch(0.75 0.03 85);
  --accent: oklch(0.4 0.13 22); --accent-foreground: oklch(0.95 0.025 85);
  --border: oklch(0.78 0.12 80); --input: oklch(0.75 0.03 85); --ring: oklch(0.78 0.12 80);
  --gold: oklch(0.78 0.12 80);
}
```

**shadcn.**

```tsx
// npx shadcn@latest add card button
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"

export function ExhibitionCard() {
  return (
    <Card className="gap-4 rounded-(--radius) border-(length:--border-width) border-double border-border bg-card p-6 text-center shadow-(--shadow-card)">
      <div aria-hidden="true" className="h-4 bg-(image:--texture-ornament) bg-repeat-x" />
      <CardHeader className="px-0">
        <CardTitle className="font-(family-name:--font-heading) text-4xl leading-tight font-normal text-primary">
          The Botanical Prints Room
        </CardTitle>
      </CardHeader>
      <CardContent className="px-0">
        <p className="mx-auto max-w-[52ch] font-(family-name:--font-sans) text-base leading-relaxed text-muted-foreground">
          Hand-coloured plates of ferns and orchids, shown together for one season.
        </p>
      </CardContent>
      <CardFooter className="justify-center px-0">
        <Button
          className="h-11 rounded-(--radius) border-2 border-primary px-6 font-(family-name:--font-sans) font-bold
            hover:bg-accent hover:text-accent-foreground hover:border-accent active:shadow-(--shadow-press)
            focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-card
            motion-safe:transition-colors motion-safe:duration-(--duration-style) motion-safe:ease-(--ease-style)
            motion-reduce:transition-none"
        >
          Plan your visit
        </Button>
      </CardFooter>
    </Card>
  )
}
```

**HTML/CSS.**

```html
<section class="exhibit">
  <div class="ornament" aria-hidden="true"></div>
  <h2>The Botanical Prints Room</h2>
  <p>Hand-coloured plates of ferns and orchids, shown together for one season.</p>
  <button type="button">Plan your visit</button>
</section>
<style>
  .exhibit {
    padding: 24px; text-align: center; border: var(--border-width) double var(--border); border-radius: var(--radius);
    background: var(--card); color: var(--card-foreground); box-shadow: var(--shadow-card);
  }
  .exhibit .ornament { height: 16px; background: var(--texture-ornament) repeat-x; margin-bottom: 16px; }
  .exhibit h2 { font: 400 2.25rem/1.2 var(--font-heading); color: var(--primary); margin: 0 0 12px; }
  .exhibit p { font: 400 1rem/1.65 var(--font-sans); color: var(--muted-foreground); max-width: 52ch; margin: 0 auto 16px; }
  .exhibit button {
    min-height: 44px; padding: 0 24px; border: 2px solid var(--primary); border-radius: var(--radius);
    background: var(--primary); color: var(--primary-foreground); font: 700 1rem var(--font-sans); cursor: pointer;
    transition: background-color var(--duration-style) var(--ease-style), border-color var(--duration-style) var(--ease-style);
  }
  .exhibit button:hover { background: var(--accent); border-color: var(--accent); color: var(--accent-foreground); }
  .exhibit button:active { box-shadow: var(--shadow-press); }
  .exhibit button:focus-visible { outline: 2px solid var(--ring); outline-offset: 2px; }
  @media (prefers-reduced-motion: reduce) { .exhibit button { transition: none; } }
</style>
```

**Fits.**
- Museums, archives, heritage sites, antique and rare book dealers, period theatre and events.
- Craft food and drink labels, barbers, tea rooms: products whose story is about age and craft.
- Games, puzzles and fiction set in the period, where the frame is part of the world.

**Not when.**
- Any dense or repeated task (dashboards, forms, inboxes): ornament competes with content on every screen.
- Audiences who need plain, fast reading (public services, health, finance): mixed display faces slow scanning.
- Small screens, where borders, frames and ornament take a large share of 360 px.

**Accessibility traps.**
- Fat face counters close up at small sizes → use the display face at 28 px and above, never for labels, buttons or body (WCAG 1.4.3 on unusual features).
- Signature ochre gold on cream measured 4.26:1 → darkened to 0.50 lightness (5.28:1), and used for ornament and borders, not running text.
- Pattern behind text cuts legibility → the ornament sits in its own band; never put `--texture-ornament` under words (WCAG 1.4.3 counts the background behind the glyphs).
- Red and green as the only difference between states fails for red-green colour blindness → pair with words or icons (WCAG 1.4.1).
- Double borders read as a focus ring → focus is a separate 2 px green ring with a 2 px offset (8.31:1) (WCAG 2.4.7, 1.4.11).
- Dark parlour mode with saturated red text on green fails → in dark mode text stays cream and red appears only as a fill behind cream (8.51:1).
- Ornate controls shrink to fit frames → buttons stay 44 px tall; 24 px is the WCAG 2.5.8 floor.

**Overlaps in the slop catalogue.**
- `cream-paper`: the cream stock background is a warm off-white default surface.
- `idle-decoration`: fleurons and pattern bands serve the direction only when the subject is period or craft.
- `template-punctuation`: ornamental separators between items are the print habit carried over.
- `accent-word`: mixing faces within one headline is a Victorian poster convention.
- `hue-clash`: oxblood, green and gold together read as unrelated hues unless each has a role.
- `audience-mismatch`: the style suits a heritage subject and fights most others.

Chosen through the brief or the design system's Direction, these are recorded as chosen and not flagged; picked by default, they are reported.

**States.** default; hover (green accent fill and border); pressed (inset shadow); focus-visible (2 px ring with 2 px offset); reduced motion (no transition); light and dark; phone width (full-width column) and desktop (centred text capped at 52ch).

**Source.**
- https://en.wikipedia.org/wiki/Victorian_decorative_arts
- https://en.wikipedia.org/wiki/Fat_face
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- docs/research/design-knowledge.md §4.5 Make every element earn its place
- docs/research/design-knowledge.md §2.2 Never let colour be the only signal
- docs/research/design-knowledge.md §1.3 Build hierarchy with few typefaces and a small set of styles

## Wabi-Sabi

**What defines it.** Quiet and imperfect: a soft Mincho-style serif for headings and a plain gothic sans for text, with generous space and few elements.
Colour is muted and earthy: ash, clay, undyed linen, charcoal, with low saturation and no bright signal hue. Shape is slightly irregular: uneven radii, hand-cut edges, asymmetric placement.
Texture is a faint grain, like washi paper or unglazed clay. Depth is low and soft. Motion is slow and calm, with no bounce.
It comes from the Japanese aesthetic of wabi (subdued, austere beauty) and sabi (rustic patina), rooted in Buddhist teaching on impermanence: asymmetry, roughness, simplicity and accepted wear.

**Tokens.**

```css
/* Wabi-Sabi. Fonts: "Shippori Mincho" (heading) and "Zen Kaku Gothic New" (body).
   Measured contrast (WCAG 2.x, oklch converted to sRGB):
   light: foreground on background 11.46:1, primary-foreground on primary 7.64:1,
          muted-foreground on background 5.51:1 (on muted 4.87:1, on card 5.93:1), ring on background 7.20:1,
          input on background 3.32:1, primary-foreground on the 90% hover fill 5.91:1 (dark 6.63:1)
   dark:  foreground on background 12.53:1, primary-foreground on primary 7.81:1,
          muted-foreground on background 6.32:1 (on muted 5.10:1), ring on background 7.81:1, input 3.47:1 (3.20:1 on the card)
   Muted foreground first tried at 0.50 lightness measured 4.47:1 on muted; lowered to 0.48. */
:root {
  --radius: 0.5rem;
  --radius-irregular: 14px 9px 16px 11px;
  --background: oklch(0.94 0.012 75); --foreground: oklch(0.3 0.015 60);
  --card: oklch(0.965 0.01 75); --card-foreground: oklch(0.3 0.015 60);
  --popover: oklch(0.965 0.01 75); --popover-foreground: oklch(0.3 0.015 60);
  --primary: oklch(0.42 0.045 50); --primary-foreground: oklch(0.96 0.01 75);
  --secondary: oklch(0.9 0.014 70); --secondary-foreground: oklch(0.3 0.015 60);
  --muted: oklch(0.9 0.014 70); --muted-foreground: oklch(0.48 0.02 60);
  --accent: oklch(0.9 0.014 70); --accent-foreground: oklch(0.3 0.015 60);
  --border: oklch(0.82 0.015 70); --input: oklch(0.6 0.02 60); --ring: oklch(0.42 0.045 50);
  --shadow-card: 0 1px 2px oklch(0.3 0.015 60 / 0.06), 0 6px 18px -8px oklch(0.3 0.015 60 / 0.12);
  --shadow-press: inset 0 1px 3px oklch(0.3 0.015 60 / 0.2); --border-width: 1px;
  --font-sans: "Zen Kaku Gothic New", "Hiragino Sans", system-ui, sans-serif;
  --font-heading: "Shippori Mincho", "Hiragino Mincho ProN", Georgia, serif;
  --ease-style: cubic-bezier(0.33, 0, 0.2, 1); --duration-style: 320ms;
  --texture-grain: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.05'/%3E%3C/svg%3E");
}
.dark {
  /* dark input on background 3.47:1 and on the card 3.20:1 */
  --background: oklch(0.23 0.008 60); --foreground: oklch(0.9 0.012 75);
  --card: oklch(0.26 0.009 60); --card-foreground: oklch(0.9 0.012 75);
  --popover: oklch(0.26 0.009 60); --popover-foreground: oklch(0.9 0.012 75);
  --primary: oklch(0.76 0.04 60); --primary-foreground: oklch(0.23 0.008 60);
  --secondary: oklch(0.3 0.01 60); --secondary-foreground: oklch(0.9 0.012 75);
  --muted: oklch(0.3 0.01 60); --muted-foreground: oklch(0.7 0.015 70);
  --accent: oklch(0.3 0.01 60); --accent-foreground: oklch(0.9 0.012 75);
  --border: oklch(0.34 0.01 60); --input: oklch(0.55 0.012 60); --ring: oklch(0.76 0.04 60);
  --shadow-card: 0 1px 2px oklch(0 0 0 / 0.3);
}
```

**shadcn.**

```tsx
// npx shadcn@latest add card button
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"

export function RetreatCard() {
  return (
    <Card className="gap-5 rounded-(--radius-irregular) border-(length:--border-width) border-border bg-card bg-(image:--texture-grain) px-7 py-9 shadow-(--shadow-card)">
      <CardHeader className="px-0">
        <CardTitle className="font-(family-name:--font-heading) text-3xl leading-snug font-medium">
          Autumn at the mountain house
        </CardTitle>
      </CardHeader>
      <CardContent className="px-0">
        <p className="max-w-[46ch] font-(family-name:--font-sans) text-base leading-loose text-muted-foreground">
          Three quiet days of walking, cooking over charcoal and repairing old bowls.
        </p>
      </CardContent>
      <CardFooter className="px-0">
        <Button
          className="h-11 rounded-[10px_7px_11px_8px] px-6 font-(family-name:--font-sans) font-medium
            hover:bg-primary/90 active:shadow-(--shadow-press)
            focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-card
            motion-safe:transition-[background-color,box-shadow] motion-safe:duration-(--duration-style) motion-safe:ease-(--ease-style)
            motion-reduce:transition-none"
        >
          Reserve a place
        </Button>
      </CardFooter>
    </Card>
  )
}
```

**HTML/CSS.**

```html
<section class="retreat">
  <h2>Autumn at the mountain house</h2>
  <p>Three quiet days of walking, cooking over charcoal and repairing old bowls.</p>
  <button type="button">Reserve a place</button>
</section>
<style>
  .retreat {
    padding: 36px 28px; border: var(--border-width) solid var(--border); border-radius: var(--radius-irregular);
    background: var(--texture-grain), var(--card); color: var(--card-foreground); box-shadow: var(--shadow-card);
  }
  .retreat h2 { font: 500 1.875rem/1.375 var(--font-heading); margin: 0 0 16px; }
  .retreat p { font: 400 1rem/2 var(--font-sans); color: var(--muted-foreground); max-width: 46ch; margin: 0 0 20px; }
  .retreat button {
    min-height: 44px; padding: 0 24px; border: 0; border-radius: 10px 7px 11px 8px;
    background: var(--primary); color: var(--primary-foreground); font: 500 1rem var(--font-sans); cursor: pointer;
    transition: background-color var(--duration-style) var(--ease-style), box-shadow var(--duration-style) var(--ease-style);
  }
  .retreat button:hover { background: color-mix(in oklch, var(--primary) 90%, var(--background)); }
  .retreat button:active { box-shadow: var(--shadow-press); }
  .retreat button:focus-visible { outline: 2px solid var(--ring); outline-offset: 2px; }
  @media (prefers-reduced-motion: reduce) { .retreat button { transition: none; } }
</style>
```

**Fits.**
- Ceramics, tea, woodwork, slow travel, retreats, wellness and meditation products.
- Journaling, reading and reflection apps where calm is the point.
- Small studios and makers whose product is handmade and visibly imperfect.

**Not when.**
- Urgent or high-stakes flows (alerts, payments, health warnings): muted colour has no signal hue to say "act now".
- Dense data, where low saturation flattens categories and status.
- Products that need to look precise and engineered; irregular corners read as careless there.

**Accessibility traps.**
- Earthy palettes slide into grey on beige → muted foreground lowered from 0.50 to 0.48 lightness to keep 4.87:1 on the muted surface (WCAG 1.4.3).
- Pale borders (1.47:1) cannot define a field → `--input` is 3.32:1 light and 3.47:1 dark on the page, 3.20:1 dark on the card (WCAG 1.4.11).
- Grain texture behind text lowers contrast where it darkens → keep grain opacity at 0.05 or less and re-measure text on the darkest pixel of the texture.
- No signal hue for errors and success → use a word and an icon, plus a reserved status colour that meets 4.5:1 (WCAG 1.4.1).
- Thin Mincho strokes at small sizes fade → use the heading face at 24 px and above, body in the gothic sans at 16 px minimum.
- Slow 320 ms transitions on hover feel sluggish over many controls → keep them to a few calm surfaces and remove under reduced motion (WCAG 2.3.3).
- Soft focus states that match the calm → the ring is a solid 2 px primary at 7.20:1 with offset, never a faint glow (WCAG 2.4.7, 1.4.11).
- Dark charcoal mode with low-contrast clay text → dark foreground at 0.90 lightness (12.53:1); button text 44 px tall targets, 24 px being the WCAG 2.5.8 floor.

**Overlaps in the slop catalogue.**
- `cream-paper`: the linen background is a warm off-white default surface.
- `terracotta-accent`: the clay primary sits in the warm orange-brown band.
- `low-contrast`: muted earth on beige is the style's pull toward faint text.
- `idle-decoration`: grain and uneven corners serve the direction only when the subject is handmade or calm.
- `stock-shadow`: one soft diffuse shadow on every card is close to the style's low depth.

Chosen through the brief or the design system's Direction, these are recorded as chosen and not flagged; picked by default, they are reported.

**States.** default; hover (fill at 90%); pressed (inset shadow); focus-visible (2 px ring with 2 px offset); reduced motion (no transition); light and dark; phone width (full-width column) and desktop (running text capped at 46ch).

**Source.**
- https://en.wikipedia.org/wiki/Wabi-sabi
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html
- docs/research/design-knowledge.md §2.5 Let neutrals carry most of the interface
- docs/research/design-knowledge.md §4.2 Pick one depth technique and pair it consistently
- docs/research/design-knowledge.md §5.1 Animate only with a purpose
