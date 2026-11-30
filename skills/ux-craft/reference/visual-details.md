# Visual details

Written against: shadcn/ui (CLI 4.23, Radix variant, Tailwind CSS v4.3), React 19.3, Next.js 16.4 App Router, Motion 14.14 (`motion/react`). Last checked: 2026-11-30.

The small rendering details that separate a crafted interface from a default one: how numbers, icons, corners, edges, shadows, line breaks and scroll edges are drawn. Each one is cheap to build and easy for a reviewer to check in a browser.

## Tabular numbers

**What and why.** Most interface fonts draw digits at different widths, so a value that changes (a timer, a price, a count) shifts the text around it on every update, and a column of figures does not line up. Tabular figures give every digit the same advance width, so changing numbers hold still and columns align by place value.

**Numbers.** `font-variant-numeric: tabular-nums` (Tailwind `tabular-nums`). Right-align numeric columns in tables. The font must ship the OpenType `tnum` feature; most interface fonts do.

**Not when.** Numbers inside running prose, where proportional figures read better. Large display numbers that never change, where tabular spacing can look gappy around a "1". Do not reach for a monospace font for the whole block just to align digits.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add button card
import { useEffect, useRef, useState } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"

function format(ms: number) {
  const totalSeconds = Math.floor(ms / 1000)
  const minutes = String(Math.floor(totalSeconds / 60)).padStart(2, "0")
  const seconds = String(totalSeconds % 60).padStart(2, "0")
  const hundredths = String(Math.floor((ms % 1000) / 10)).padStart(2, "0")
  return `${minutes}:${seconds}.${hundredths}`
}

export function Stopwatch() {
  const [running, setRunning] = useState(false)
  const [elapsed, setElapsed] = useState(0)
  const startRef = useRef(0)

  useEffect(() => {
    if (!running) return
    const id = setInterval(() => setElapsed(performance.now() - startRef.current), 31)
    return () => clearInterval(id)
  }, [running])

  function toggle() {
    if (!running) startRef.current = performance.now() - elapsed
    setRunning(!running)
  }

  return (
    <Card>
      <CardContent className="flex items-center gap-4">
        <output className="text-4xl font-semibold tabular-nums">{format(elapsed)}</output>
        <Button onClick={toggle}>{running ? "Stop" : "Start"}</Button>
        <Button variant="outline" disabled={running || elapsed === 0} onClick={() => setElapsed(0)}>
          Reset
        </Button>
      </CardContent>
    </Card>
  )
}
```

**HTML/CSS.**

```html
<p class="timer"><span class="num">00:00.00</span></p>
<table>
  <tr><td>Plan</td><td class="num">1,204.50</td></tr>
  <tr><td>Extra seats</td><td class="num">89.10</td></tr>
</table>
<style>
  .num { font-variant-numeric: tabular-nums; }
  td.num { text-align: right; }
</style>
```

**States.**
- Running: the digits change every frame and the buttons beside them do not move.
- Stopped, reset (Reset disabled at zero and while running).
- Values with many "1"s against many "8"s: same width.
- Each width from phone to desktop.

**Source.**
- docs/research/design-knowledge.md §1.6 Get the typographic details right
- https://developer.mozilla.org/en-US/docs/Web/CSS/font-variant-numeric
- https://tailwindcss.com/docs/font-variant-numeric
- https://vercel.com/design/guidelines

## Optical centering

**What and why.** An icon centred by its bounding box can look off-centre, because its visual mass is not in the middle of the box. A play triangle carries its weight on the flat side and a chevron on its open arms, so both look pushed away from the point. Nudging the glyph toward its point puts the perceived centre in the middle of the circle.

**Numbers.** Measured on Lucide's glyphs (24 unit box): the Play triangle's centroid sits about 1.7 units left of centre, and ChevronRight's about 1 unit left. That is roughly 1px at 16 to 24px icon size and 2px at 32 to 48px: shift toward the point by about 5 to 7% of the icon size. Check by eye at the final size, and only ever by 1 to 2px.

**Not when.** Symmetric glyphs (pause, stop, plus, close) need no nudge. Do not nudge icons that sit inline with text, where the text baseline is the reference. Icon sets differ: some already offset the play glyph inside its box, so measure the icon in use instead of copying a value.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add button
import { useState } from "react"
import { ChevronRight, Pause, Play } from "lucide-react"
import { Button } from "@/components/ui/button"

export function PlayerControls({ onNext }: { onNext: () => void }) {
  const [playing, setPlaying] = useState(false)

  return (
    <div className="flex items-center gap-2">
      <Button
        size="icon-lg"
        className="size-12 rounded-full"
        aria-label={playing ? "Pause" : "Play"}
        onClick={() => setPlaying(!playing)}
      >
        {playing ? (
          <Pause className="size-5" aria-hidden="true" />
        ) : (
          // The triangle's mass sits left of its box: nudge 1px toward the point.
          <Play className="size-5 translate-x-px" aria-hidden="true" />
        )}
      </Button>
      <Button variant="outline" size="icon" className="size-11 rounded-full" aria-label="Next track" onClick={onNext}>
        <ChevronRight className="size-4 translate-x-px" aria-hidden="true" />
      </Button>
    </div>
  )
}
```

**HTML/CSS.**

```html
<button class="round" aria-label="Play">
  <svg class="icon nudge-right" viewBox="0 0 24 24" aria-hidden="true">
    <path d="M6 4l14 8-14 8z" fill="currentColor" />
  </svg>
</button>
<style>
  .round { display: grid; place-items: center; width: 48px; height: 48px; border-radius: 50%; }
  .icon { width: 20px; height: 20px; }
  .nudge-right { transform: translateX(1px); }
</style>
```

**States.**
- Play (nudged) and pause (not nudged): toggling never makes the icon jump in a way the eye reads as a shift.
- Hover, pressed, focus-visible ring stays a circle around the button, not the icon.
- Hit area: 48px and 44px, both at least 44x44 on touch.

**Source.**
- docs/research/design-knowledge.md §3.4 Align everything to something
- https://vercel.com/design/guidelines
- https://lucide.dev/icons/play

## Concentric radius

**What and why.** When a rounded element sits inside another rounded element, the two curves only look parallel when the inner radius equals the outer radius minus the gap between them. With the same radius on both, the corners look pinched at the inside, which reads as careless.

**Numbers.** inner radius = outer radius − padding, floored at 0. Outer 24px with 8px padding gives 16px inside; outer 12px with 4px padding gives 8px. When the padding is larger than the outer radius, the inner element gets square corners (0), or a small fixed radius if the design system demands one.

**Not when.** Pills (fully rounded) are already concentric at any size: keep both `rounded-full`. Elements that are not nested (siblings in a grid) keep the system's own radius. Do not derive a radius from a gap so large that the outer shape no longer reads as a frame.

**shadcn.** The radius and padding live in two CSS variables, so the inner radius follows when the padding changes by width.

```tsx
// npx shadcn@latest add button
import { Button } from "@/components/ui/button"

export function MediaFrame({ src, title }: { src: string; title: string }) {
  return (
    <figure
      className="flex flex-col gap-(--pad) rounded-(--outer) border bg-card p-(--pad) text-card-foreground [--outer:1rem] [--pad:0.375rem] md:[--outer:1.5rem] md:[--pad:0.5rem]"
    >
      <img
        src={src}
        alt=""
        className="aspect-video w-full rounded-[max(0px,calc(var(--outer)-var(--pad)))] object-cover"
      />
      <figcaption className="flex items-center justify-between gap-2 px-2 pb-1">
        <span className="font-medium">{title}</span>
        <Button size="sm" className="rounded-[max(0px,calc(var(--outer)-var(--pad)))]">
          Open
        </Button>
      </figcaption>
    </figure>
  )
}
```

**HTML/CSS.**

```html
<figure class="frame">
  <img src="cover.jpg" alt="" />
</figure>
<style>
  .frame { --outer: 16px; --pad: 6px; border-radius: var(--outer); padding: var(--pad); }
  .frame > img { border-radius: max(0px, calc(var(--outer) - var(--pad))); width: 100%; }
  @media (min-width: 768px) { .frame { --outer: 24px; --pad: 8px; } }
</style>
```

**States.**
- Phone width (16px outer, 6px padding, 10px inner) and desktop (24, 8, 16): the curves stay parallel at both.
- Button hover, pressed and focus-visible: the focus ring follows the inner radius.
- Image still loading: the empty frame keeps its corners.

**Source.**
- https://vercel.com/design/guidelines
- https://developer.mozilla.org/en-US/docs/Web/CSS/max

## Alpha borders

**What and why.** A solid grey border is tuned for one background and turns muddy or invisible on another. A border drawn in the foreground colour at low opacity darkens (or, in dark mode, lightens) whatever sits behind it, so the same edge works on the page, on a card, on a tinted panel and on top of a photo. An inset alpha outline on images keeps a white-edged picture from bleeding into a white page.

**Numbers.** 1px. About 8 to 12% foreground opacity in light themes and 10 to 15% in dark themes; 15 to 20% on hover. shadcn's dark theme already sets `--border` to white at 10%.

**Not when.** A border that is the only thing showing where a control is (an input field, a checkbox) must reach 3:1 contrast against its background (WCAG 1.4.11), which a 10% alpha line does not: use `border-input` or a stronger value there. Do not stack an alpha border on a strong shadow and a contrasting background at once; one edge cue is usually enough.

**shadcn.**

```tsx
// npx shadcn@latest add avatar
import type { ReactNode } from "react"
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar"

type Member = { id: string; name: string; image?: string }

export function MemberStack({ members }: { members: Member[] }) {
  return (
    <ul className="flex -space-x-2">
      {members.map((member) => (
        <li key={member.id}>
          <Avatar className="size-9 ring-2 ring-background">
            <AvatarImage
              src={member.image}
              alt={member.name}
              className="rounded-full outline -outline-offset-1 outline-foreground/10"
            />
            <AvatarFallback className="text-xs">{member.name.slice(0, 2).toUpperCase()}</AvatarFallback>
          </Avatar>
        </li>
      ))}
    </ul>
  )
}

export function Panel({ children }: { children: ReactNode }) {
  return (
    <div className="rounded-xl border border-foreground/10 bg-muted/50 p-4 transition-colors hover:border-foreground/20">
      {children}
    </div>
  )
}
```

**HTML/CSS.**

```css
:root { --fg: oklch(0.15 0 0); }
.panel {
  border: 1px solid color-mix(in oklab, var(--fg) 10%, transparent);
}
.panel:hover { border-color: color-mix(in oklab, var(--fg) 20%, transparent); }
img.avatar { outline: 1px solid color-mix(in oklab, var(--fg) 10%, transparent); outline-offset: -1px; }
```

**States.**
- Light and dark theme.
- The panel on the page background, on a card, and on a tinted or image background: the edge stays visible and never looks grey-on-colour.
- Hover on the panel.
- Avatar with a white-edged photo, a dark photo, and the fallback initials.

**Source.**
- https://vercel.com/design/guidelines
- https://ui.shadcn.com/docs/theming
- https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html
- https://developer.mozilla.org/en-US/docs/Web/CSS/color_value/color-mix

## Layered shadows

**What and why.** Real objects cast a tight, dark contact shadow plus a wide, faint ambient one. A single hard shadow looks like a sticker; two or three soft layers at growing offsets and blurs read as depth. Raising elevation on hover by growing the layers tells the end user the surface responds.

**Numbers.** Rest: `0 1px 1px` at 6%, `0 2px 4px` at 6%, `0 6px 12px` at 4%. Raised: `0 1px 2px` at 8%, `0 6px 12px` at 8%, `0 16px 32px` at 6%. Each layer roughly doubles the previous offset and blur. Transition 150 to 200ms, `cubic-bezier(0.215, 0.61, 0.355, 1)` (ease-out); a lift of at most 2px.

**Not when.** Flat lists, table rows and anything inside a card (one level of elevation per stack). In dark themes shadows barely show: lean on a lighter surface and an alpha border instead. Do not animate `box-shadow` on dozens of elements at once on low-end devices.

**shadcn.** The shadow colour is a theme token, so the layers follow light and dark mode.

```css
/* app/globals.css, after shadcn's :root and .dark blocks */
:root { --shadow-color: var(--foreground); }
.dark { --shadow-color: oklch(0 0 0); }

@theme inline {
  --shadow-layered:
    0 1px 1px color-mix(in oklab, var(--shadow-color) 6%, transparent),
    0 2px 4px color-mix(in oklab, var(--shadow-color) 6%, transparent),
    0 6px 12px color-mix(in oklab, var(--shadow-color) 4%, transparent);
  --shadow-raised:
    0 1px 2px color-mix(in oklab, var(--shadow-color) 8%, transparent),
    0 6px 12px color-mix(in oklab, var(--shadow-color) 8%, transparent),
    0 16px 32px color-mix(in oklab, var(--shadow-color) 6%, transparent);
}
```

```tsx
// npx shadcn@latest add card
import Link from "next/link"
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"

export function LinkCard({ href, title, description }: { href: string; title: string; description: string }) {
  return (
    <Link href={href} className="group block rounded-xl outline-none focus-visible:ring-[3px] focus-visible:ring-ring/50">
      <Card className="border-foreground/10 shadow-layered ease-out group-hover:shadow-raised group-focus-visible:shadow-raised motion-safe:transition-[box-shadow,translate] motion-safe:duration-200 motion-safe:group-hover:-translate-y-0.5 group-active:translate-y-0 group-active:shadow-layered">
        <CardHeader>
          <CardTitle>{title}</CardTitle>
          <CardDescription>{description}</CardDescription>
        </CardHeader>
      </Card>
    </Link>
  )
}
```

**HTML/CSS.**

```css
.card {
  --shadow-color: oklch(0.15 0 0);
  box-shadow:
    0 1px 1px color-mix(in oklab, var(--shadow-color) 6%, transparent),
    0 2px 4px color-mix(in oklab, var(--shadow-color) 6%, transparent),
    0 6px 12px color-mix(in oklab, var(--shadow-color) 4%, transparent);
  transition: box-shadow 200ms cubic-bezier(0.215, 0.61, 0.355, 1), translate 200ms cubic-bezier(0.215, 0.61, 0.355, 1);
}
.card:hover {
  translate: 0 -2px;
  box-shadow:
    0 1px 2px color-mix(in oklab, var(--shadow-color) 8%, transparent),
    0 6px 12px color-mix(in oklab, var(--shadow-color) 8%, transparent),
    0 16px 32px color-mix(in oklab, var(--shadow-color) 6%, transparent);
}
@media (prefers-reduced-motion: reduce) {
  .card { transition: none; }
  .card:hover { translate: none; }
}
```

**States.**
- Rest, hover (raised and lifted 2px), pressed (back to rest), focus-visible (raised, with ring).
- Light and dark theme.
- Reduced motion: the shadow changes, nothing moves or animates.

**Source.**
- docs/research/design-knowledge.md §4.1 Use elevation to show layering, with a few fixed levels
- https://vercel.com/design/guidelines
- https://www.joshwcomeau.com/css/designing-shadows/
- https://tailwindcss.com/docs/box-shadow

## Balanced headlines and pretty body text

**What and why.** The browser's default line breaking fills each line greedily, so a two-line headline often ends with one lonely word, and a paragraph ends on an orphan. `text-wrap: balance` evens out line lengths in short blocks such as headings; `text-wrap: pretty` runs a slower algorithm on body text that avoids a single word on the last line.

**Numbers.** `balance` applies only to short blocks: six lines or fewer in Chromium and ten or fewer in Firefox; longer blocks wrap normally. Support (MDN browser-compat-data): `balance` in Chrome 114, Firefox 121, Safari 17.5; `pretty` in Chrome 117 and Safari 26, not yet in Firefox. Browsers without support ignore the declaration and show ordinary greedy wrapping, so both are safe progressive enhancements.

**Not when.** `balance` on long paragraphs (ignored past the line limit, and wasted work). Text the end user is editing, where `text-wrap: stable` keeps earlier lines from jumping. Balanced headings inside a narrow fixed-width box can leave a lot of empty space to the right; check that the box still reads as aligned. Do not rely on either to fix copy that is simply too long.

**shadcn.**

```tsx
// npx shadcn@latest add card
import { Card, CardContent, CardHeader } from "@/components/ui/card"

export function Announcement({ title, body }: { title: string; body: string }) {
  return (
    <Card className="max-w-prose">
      <CardHeader>
        <h2 className="text-2xl font-semibold tracking-tight text-balance md:text-3xl">{title}</h2>
      </CardHeader>
      <CardContent>
        <p className="leading-relaxed text-pretty text-muted-foreground">{body}</p>
      </CardContent>
    </Card>
  )
}
```

**HTML/CSS.**

```css
h1, h2, h3, .card-title { text-wrap: balance; }
p, li, figcaption { text-wrap: pretty; }
```

**States.**
- Each width from phone to desktop: no headline ends with one short word.
- A one-line title (unchanged) and a title long enough to pass the line limit (normal wrapping).
- Firefox (pretty unsupported) and an older browser: normal wrapping, nothing breaks.

**Source.**
- https://developer.mozilla.org/en-US/docs/Web/CSS/text-wrap
- https://tailwindcss.com/docs/text-wrap

## Masked scroll edges

**What and why.** A soft fade at the edge of a scroll area says "there is more this way" without a visible scrollbar or a hard cut. The fade has to be dynamic: it appears only on a side that has more content to scroll to, disappears when the end user reaches that end, and is absent when nothing overflows. A fade that is always there hides content that is actually the end of the list.

**Numbers.** Fade length 24 to 32px (`2rem`). The fade grows over the first 32px of scrolling and shrinks over the last 32px, so it tracks the scroll position instead of popping. In the fallback, a 150ms transition on the fade length. Support for `animation-timeline: scroll()`: Chrome 115, Safari 26, Firefox 159 (Baseline 2026); `@property` is needed to animate the fade lengths and is supported widely.

**Not when.** Short lists that never overflow (the component shows no fade there anyway). Fading toward a dark colour with a background gradient instead of a mask, which bands. Do not mask the scrollbar itself, and do not fade text the end user must read in full at rest, such as the last line of a dialog's terms; there the end must be reachable and readable.

**shadcn.** A wrapper around ScrollArea. In browsers with scroll-driven animations, CSS alone moves the mask stops with the scroll position, and an inactive timeline (no overflow) leaves both fades at 0. Elsewhere, a scroll listener and a ResizeObserver set data attributes.

```css
/* app/globals.css */
@property --fade-top { syntax: "<length>"; inherits: false; initial-value: 0px; }
@property --fade-bottom { syntax: "<length>"; inherits: false; initial-value: 0px; }
@keyframes fade-top { from { --fade-top: 0px; } to { --fade-top: 2rem; } }
@keyframes fade-bottom { from { --fade-bottom: 2rem; } to { --fade-bottom: 0px; } }

[data-fade-edges] > [data-slot="scroll-area-viewport"] {
  mask-image: linear-gradient(to bottom, transparent, black var(--fade-top), black calc(100% - var(--fade-bottom)), transparent);
}
@supports (animation-timeline: scroll()) {
  [data-fade-edges] > [data-slot="scroll-area-viewport"] {
    animation: fade-top linear both, fade-bottom linear both;
    animation-timeline: scroll(self), scroll(self);
    animation-range: 0 2rem, calc(100% - 2rem) 100%;
  }
}
@supports not (animation-timeline: scroll()) {
  [data-fade-edges] > [data-slot="scroll-area-viewport"] { transition: --fade-top 150ms, --fade-bottom 150ms; }
  [data-fade-edges][data-more-above="true"] > [data-slot="scroll-area-viewport"] { --fade-top: 2rem; }
  [data-fade-edges][data-more-below="true"] > [data-slot="scroll-area-viewport"] { --fade-bottom: 2rem; }
}
@media (prefers-reduced-motion: reduce) {
  [data-fade-edges] > [data-slot="scroll-area-viewport"] { transition: none; }
}
/* The mask would clip the viewport's own focus ring, so draw it on the root. */
[data-fade-edges]:has(> [data-slot="scroll-area-viewport"]:focus-visible) {
  outline: 2px solid var(--ring);
  outline-offset: 2px;
}
```

```tsx
"use client"
// npx shadcn@latest add scroll-area
import { useEffect, useRef, type ComponentProps } from "react"
import { ScrollArea } from "@/components/ui/scroll-area"

export function FadeScrollArea({ children, ...props }: Omit<ComponentProps<typeof ScrollArea>, "ref">) {
  const rootRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const root = rootRef.current
    if (!root || CSS.supports("animation-timeline: scroll()")) return
    const viewport = root.querySelector<HTMLElement>('[data-slot="scroll-area-viewport"]')
    if (!viewport) return

    const update = () => {
      const max = viewport.scrollHeight - viewport.clientHeight
      root.dataset.moreAbove = String(viewport.scrollTop > 1)
      root.dataset.moreBelow = String(viewport.scrollTop < max - 1)
    }
    update()
    viewport.addEventListener("scroll", update, { passive: true })
    const observer = new ResizeObserver(update)
    observer.observe(viewport)
    if (viewport.firstElementChild) observer.observe(viewport.firstElementChild)
    return () => {
      viewport.removeEventListener("scroll", update)
      observer.disconnect()
    }
  }, [])

  return (
    <ScrollArea ref={rootRef} data-fade-edges="" {...props}>
      {children}
    </ScrollArea>
  )
}

export function MessageList({ messages }: { messages: { id: string; text: string }[] }) {
  return (
    <FadeScrollArea className="h-72 rounded-md border">
      <ul className="flex flex-col gap-2 p-4">
        {messages.map((message) => (
          <li key={message.id} className="rounded-md bg-muted px-3 py-2 text-sm">{message.text}</li>
        ))}
      </ul>
    </FadeScrollArea>
  )
}
```

For a horizontal row, swap `to bottom` for `to right`, use `scroll(self inline)`, measure `scrollLeft` and `scrollWidth` in the fallback, and add `<ScrollBar orientation="horizontal" />`.

**HTML/CSS.**

```html
<ul class="fade-scroll">
  <li>Deploy finished</li>
  <li>Review requested</li>
  <li>Build failed on main</li>
  <li>Comment on the pricing page</li>
  <li>New sign-in from a new device</li>
  <li>Invoice paid</li>
</ul>
<style>
  @property --fade-top { syntax: "<length>"; inherits: false; initial-value: 0px; }
  @property --fade-bottom { syntax: "<length>"; inherits: false; initial-value: 0px; }
  @keyframes fade-top { from { --fade-top: 0px; } to { --fade-top: 2rem; } }
  @keyframes fade-bottom { from { --fade-bottom: 2rem; } to { --fade-bottom: 0px; } }

  .fade-scroll {
    max-height: 10rem;
    overflow-y: auto;
    mask-image: linear-gradient(to bottom, transparent, black var(--fade-top), black calc(100% - var(--fade-bottom)), transparent);
  }
  @supports (animation-timeline: scroll()) {
    .fade-scroll {
      animation: fade-top linear both, fade-bottom linear both;
      animation-timeline: scroll(self), scroll(self);
      animation-range: 0 2rem, calc(100% - 2rem) 100%;
    }
  }
  @supports not (animation-timeline: scroll()) {
    .fade-scroll { transition: --fade-top 150ms, --fade-bottom 150ms; }
    .fade-scroll[data-more-above="true"] { --fade-top: 2rem; }
    .fade-scroll[data-more-below="true"] { --fade-bottom: 2rem; }
  }
  @media (prefers-reduced-motion: reduce) {
    .fade-scroll { transition: none; }
  }
</style>
<script>
  if (!CSS.supports("animation-timeline: scroll()")) {
    for (const el of document.querySelectorAll(".fade-scroll")) {
      const update = () => {
        el.dataset.moreAbove = String(el.scrollTop > 1)
        el.dataset.moreBelow = String(el.scrollTop < el.scrollHeight - el.clientHeight - 1)
      }
      update()
      el.addEventListener("scroll", update, { passive: true })
      new ResizeObserver(update).observe(el)
    }
  }
</script>
```

**States.**
- Few items, no overflow: no fade on either side.
- At the top of a long list: bottom fade only. Scrolled into the middle: both. At the bottom: top fade only.
- A new item arrives (the list starts to overflow): the bottom fade appears without a reload.
- Resize to phone and desktop widths, which changes the overflow.
- Browser without scroll-driven animations: the fallback sets the same fades through data attributes.
- Reduced motion: the fade follows the scroll position with no added transition.
- Keyboard scrolling with the viewport focused: the focus ring is drawn on the root, outside the mask.

**Source.**
- https://developer.mozilla.org/en-US/docs/Web/CSS/animation-timeline/scroll
- https://developer.mozilla.org/en-US/docs/Web/CSS/animation-range
- https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_scroll-driven_animations
- https://developer.mozilla.org/en-US/docs/Web/CSS/mask-image
- https://developer.mozilla.org/en-US/docs/Web/CSS/@property
- https://ui.shadcn.com/docs/components/scroll-area
- https://vercel.com/design/guidelines
