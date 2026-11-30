# Animation

Written against: shadcn/ui (CLI 4.23, Radix variant, Tailwind CSS v4.3), React 19.3, Next.js 16.4 App Router, Motion 14.14 (`motion/react`). Last checked: 2026-11-30.

Disney's twelve principles of animation, translated from character animation to interface motion, plus fading and screen-to-screen continuity. The first two sections set how much motion a product gets and the rules every animation follows; the rest are the techniques. The examples use shadcn's Radix variant; on the Base UI variant, `asChild` becomes the `render` prop and the `data-[state=open]`/`data-[state=closed]` selectors become `data-open`/`data-closed`.

## Expressive or restrained

The product's feel, set in the design brief, decides how much expressive motion it gets. Read the feel before picking any technique below.

| Feel | Expressive motion (squash and stretch, exaggeration, anticipation, celebrations) | Typical spring |
|---|---|---|
| Games, playful consumer products | Welcome on most direct interactions | `bounce` 0.3 to 0.5 |
| Consumer products in general | On moments of achievement and a few signature interactions | `bounce` 0.15 to 0.3 |
| Tools end users work in all day (dashboards, editors, admin, developer tools) | Almost none; at most one moment of achievement | `bounce` 0 |

Two kinds of motion never depend on the feel:

- **Motion that explains a state change** is always wanted: where a panel came from, what was added or removed, which element became the next screen. Without it the end user has to work out what changed.
- **Motion that only decorates** follows the feel. When in doubt, leave it out.

Celebrations stay rare in every feel: a completed purchase, a payment, a first milestone. A celebration that plays on routine actions stops meaning anything by the third time.

## Shared rules for every animation

**What and why.** Four rules keep motion fast and comfortable. Animate only `transform` and `opacity`, which the browser can composite without recalculating layout or repainting, so motion stays at the display's frame rate. Make every animation interruptible, so a second click reverses it from where it is instead of waiting for it to finish. Do not animate actions the end user repeats many times or starts from the keyboard. Honour `prefers-reduced-motion`.

**Numbers.**
- Durations: 100 ms for small feedback (a toggle, a checkbox), 200 to 300 ms for menus, dialogs and panels, up to 400 ms for large moves across a wide screen. Above 500 ms feels like a drag.
- Exits run about two thirds of the enter duration.
- Default curves (Material 3 tokens): enter `cubic-bezier(0.05, 0.7, 0.1, 1)`, exit `cubic-bezier(0.3, 0, 0.8, 0.15)`, move on screen `cubic-bezier(0.2, 0, 0, 1)`.
- Default Motion spring: `{ type: "spring", visualDuration: 0.25, bounce: 0 }`.
- Reduced motion: replace movement with an opacity change of 150 ms or less, or with no animation.

**Not when.** Do not animate `width`, `height`, `top`, `left`, `margin` or `padding` directly; use Motion's `layout` prop, which animates size changes through transforms. Do not animate command palette opening, keyboard shortcuts, list navigation with arrow keys, or anything triggered dozens of times a session.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add button
import { useEffect, useState } from "react"
import { motion, useReducedMotion } from "motion/react"
import { Button } from "@/components/ui/button"

const SPRING = { type: "spring", visualDuration: 0.25, bounce: 0 } as const

export function SidePanel() {
  const [open, setOpen] = useState(false)
  const [instant, setInstant] = useState(false)
  const reduce = useReducedMotion()

  useEffect(() => {
    function onKey(event: KeyboardEvent) {
      if (event.key === "\\" && (event.metaKey || event.ctrlKey)) {
        event.preventDefault()
        setInstant(true) // keyboard shortcut: no animation
        setOpen((value) => !value)
      }
    }
    window.addEventListener("keydown", onKey)
    return () => window.removeEventListener("keydown", onKey)
  }, [])

  return (
    <div className="relative h-72 overflow-hidden rounded-lg border border-border">
      <Button
        className="m-4"
        aria-expanded={open}
        aria-controls="side-panel"
        onClick={() => {
          setInstant(false)
          setOpen((value) => !value)
        }}
      >
        {open ? "Close panel" : "Open panel"}
      </Button>
      <motion.aside
        id="side-panel"
        inert={!open}
        initial={false}
        animate={reduce ? { opacity: open ? 1 : 0 } : { x: open ? "0%" : "-100%" }}
        transition={instant ? { duration: 0 } : reduce ? { duration: 0.15 } : SPRING}
        className="absolute inset-y-0 left-0 w-64 border-r border-border bg-background p-4 text-sm"
      >
        Filters
      </motion.aside>
    </div>
  )
}
```

Clicking the button twice quickly reverses the spring from its current position, because Motion retargets a running animation. The keyboard shortcut toggles the panel with no motion.

**HTML/CSS.**

```html
<button aria-expanded="false" aria-controls="panel" id="toggle">Open panel</button>
<aside id="panel" class="panel" inert>Filters</aside>
<style>
  .panel {
    position: absolute; inset-block: 0; inset-inline-start: 0; width: 16rem;
    transform: translateX(-100%);
    transition: transform 250ms cubic-bezier(0.3, 0, 0.8, 0.15);
  }
  .panel.open {
    transform: translateX(0);
    transition-timing-function: cubic-bezier(0.05, 0.7, 0.1, 1);
  }
  @media (prefers-reduced-motion: reduce) {
    .panel { transform: none; opacity: 0; transition: opacity 150ms linear; }
    .panel.open { opacity: 1; }
  }
</style>
<script>
  const button = document.getElementById("toggle")
  const panel = document.getElementById("panel")
  button.addEventListener("click", () => {
    const open = panel.classList.toggle("open")
    panel.inert = !open
    button.setAttribute("aria-expanded", String(open))
  })
</script>
```

Use CSS transitions, not `@keyframes`, for state changes: a transition retargets from its current value when the class flips mid-way, a keyframe animation restarts.

**States.**
- Open and closed by click; click twice quickly (reverses mid-way).
- Open and closed by the keyboard shortcut (no motion).
- focus-visible on the toggle; closed panel not reachable by Tab.
- Reduced motion: opacity only.

**Source.**
- docs/research/design-knowledge.md §5.6 Respect reduced-motion settings and offer alternatives
- docs/research/design-knowledge.md §5.5 Never make people wait for an animation
- docs/research/design-knowledge.md §5.3 The more often people see it, the less it should move
- docs/research/design-knowledge.md §5.7 Animate cheaply and keep the frame rate steady
- https://emilkowal.ski/ui/great-animations
- https://www.nngroup.com/articles/animation-duration/
- https://m3.material.io/styles/motion/easing-and-duration/tokens-specs
- https://motion.dev/docs/react-accessibility
- https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html

## Squash and stretch

**What and why.** An element that deforms under force reads as soft and physical: it flattens when pressed and overshoots slightly as it springs back. In interfaces this turns a press into a felt event, and it tells the end user that the element is the thing they acted on.

**Numbers.**
- Keep the volume roughly constant: `scaleX × scaleY ≈ 1` (1.12 × 0.88 = 0.99).
- Expressive: up to 12% deformation, spring `bounce` 0.4 to 0.5. Consumer: 5 to 8%. Restrained: no deformation; use a uniform `scale: 0.97` on press.
- Press response under 100 ms.

**Not when.** Text-heavy elements (the glyphs distort), large surfaces, and tools used all day. Never on keyboard activation of a frequently used control.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add button
import { useState } from "react"
import { motion, useReducedMotion } from "motion/react"
import { HeartIcon } from "lucide-react"
import { Button } from "@/components/ui/button"

export function LikeButton() {
  const [liked, setLiked] = useState(false)
  const reduce = useReducedMotion()

  return (
    // transition-colors replaces the Button's transition-all so CSS does not fight Motion's transform
    <Button asChild variant="ghost" size="icon" className="size-11 transition-colors">
      <motion.button
        type="button"
        aria-pressed={liked}
        aria-label="Like"
        onClick={() => setLiked((value) => !value)}
        whileTap={reduce ? undefined : { scaleX: 1.12, scaleY: 0.88 }}
        transition={{ type: "spring", visualDuration: 0.25, bounce: 0.5 }}
      >
        <HeartIcon className={liked ? "fill-primary text-primary" : "text-muted-foreground"} />
      </motion.button>
    </Button>
  )
}
```

**HTML/CSS.**

```html
<button class="squash" aria-pressed="false" aria-label="Like">&#9829;</button>
<style>
  .squash {
    min-width: 44px; min-height: 44px;
    transition: transform 300ms cubic-bezier(0.34, 1.56, 0.64, 1); /* overshoot on release */
  }
  .squash:active {
    transform: scale(1.12, 0.88);
    transition-duration: 80ms;
    transition-timing-function: ease-out;
  }
  @media (prefers-reduced-motion: reduce) {
    .squash, .squash:active { transform: none; transition: none; }
  }
</style>
```

**States.**
- Hover, pressed (squashed), released (overshoot, then rest).
- focus-visible ring; activation with Space and Enter.
- Liked and not liked (`aria-pressed`).
- Reduced motion: no deformation.

**Source.**
- docs/research/design-knowledge.md §6.2 Respond at the speed of the hand
- https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation
- https://motion.dev/docs/react-gestures
- https://motion.dev/docs/react-transitions

## Anticipation

**What and why.** A small wind-up in the opposite direction before the main move prepares the eye for what is about to happen. A send icon that pulls back a few pixels before it flies forward reads as "this is leaving", where a plain move reads as a glitch.

**Numbers.**
- Wind-up: 3 to 6 px or 2 to 5% scale, against the direction of the main move.
- Wind-up takes 20 to 30% of the total; the total stays at 300 to 400 ms.
- Main move uses the exit curve `cubic-bezier(0.3, 0, 0.8, 0.15)`.

**Not when.** Anything the end user waits on: a wind-up adds latency before the result. Skip it in restrained products, and never put it on navigation or on frequent actions.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add button
import { useState } from "react"
import { motion, useReducedMotion } from "motion/react"
import { SendIcon } from "lucide-react"
import { Button } from "@/components/ui/button"

type Status = "idle" | "sending" | "error"

export function SendButton({ onSend }: { onSend: () => Promise<void> }) {
  const [status, setStatus] = useState<Status>("idle")
  const reduce = useReducedMotion()

  async function handleClick() {
    setStatus("sending")
    try {
      await onSend()
      setStatus("idle")
    } catch {
      setStatus("error")
    }
  }

  const flying = status === "sending" && !reduce

  return (
    <Button onClick={handleClick} disabled={status === "sending"} className="overflow-hidden">
      <motion.span
        aria-hidden
        className="inline-flex"
        animate={
          flying
            ? { x: [0, -4, 28], opacity: [1, 1, 0], transition: { duration: 0.35, times: [0, 0.25, 1], ease: [0.3, 0, 0.8, 0.15] } }
            : { x: 0, opacity: 1, transition: { duration: 0 } }
        }
      >
        <SendIcon />
      </motion.span>
      <span aria-live="polite">{status === "sending" ? "Sending…" : status === "error" ? "Retry" : "Send"}</span>
    </Button>
  )
}
```

**HTML/CSS.**

```html
<button class="send" type="button"><span class="icon" aria-hidden="true">&#10148;</span> Send</button>
<style>
  .send { overflow: hidden; min-height: 44px; }
  .send[data-sending] .icon { display: inline-block; animation: fly 350ms both; }
  @keyframes fly {
    0%   { transform: translateX(0); animation-timing-function: ease-out; }
    25%  { transform: translateX(-4px); animation-timing-function: cubic-bezier(0.3, 0, 0.8, 0.15); }
    100% { transform: translateX(28px); opacity: 0; }
  }
  @media (prefers-reduced-motion: reduce) {
    .send[data-sending] .icon { animation: none; }
  }
</style>
```

**States.**
- Idle, sending (wind-up then fly out, button disabled), error (label "Retry"), back to idle.
- focus-visible.
- Reduced motion: icon stays, label changes.

**Source.**
- https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation
- https://motion.dev/docs/react-transitions

## Staging

**What and why.** Staging presents one idea at a time so the eye knows where to look. In an interface, only the element that matters moves, and everything else stays still or steps back: a dialog scales in while the page behind it dims and stops moving.

**Numbers.**
- One focal motion at a time; secondary elements either still or a plain fade.
- Backdrop: fade 150 to 200 ms; content: scale from 0.95 to 0.96 plus fade, 200 ms in, 150 ms out.
- Never scale from 0: start at 0.9 or higher.

**Not when.** Do not dim or blur the page for a non-blocking surface (a popover, a toast). Do not stage several things at once with staggered entrances that make the end user wait for the last one.

**shadcn.** The shadcn Dialog already stages: its overlay fades and its content fades and zooms from 95%. Tune it rather than rebuild it: a shorter exit, and no zoom under reduced motion.

```tsx
"use client"
// npx shadcn@latest add dialog button
import { Button } from "@/components/ui/button"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
  DialogClose,
} from "@/components/ui/dialog"

export function ArchiveDialog({ onConfirm }: { onConfirm: () => void }) {
  return (
    <Dialog>
      <DialogTrigger asChild>
        <Button variant="outline">Archive project</Button>
      </DialogTrigger>
      <DialogContent className="data-[state=closed]:duration-150 data-[state=open]:ease-[cubic-bezier(0.05,0.7,0.1,1)] data-[state=closed]:ease-[cubic-bezier(0.3,0,0.8,0.15)] motion-reduce:data-[state=open]:zoom-in-100 motion-reduce:data-[state=closed]:zoom-out-100">
        <DialogHeader>
          <DialogTitle>Archive this project?</DialogTitle>
          <DialogDescription>It leaves the project list. You can restore it from Archived.</DialogDescription>
        </DialogHeader>
        <DialogFooter>
          <DialogClose asChild>
            <Button variant="outline">Cancel</Button>
          </DialogClose>
          <DialogClose asChild>
            <Button onClick={onConfirm}>Archive</Button>
          </DialogClose>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
```

**HTML/CSS.**

```html
<button onclick="document.getElementById('d').showModal()">Archive project</button>
<dialog id="d">
  <h2>Archive this project?</h2>
  <form method="dialog"><button>Cancel</button> <button value="ok">Archive</button></form>
</dialog>
<style>
  dialog { opacity: 0; transform: scale(0.96);
    transition: opacity 150ms, transform 150ms cubic-bezier(0.3, 0, 0.8, 0.15), overlay 150ms allow-discrete, display 150ms allow-discrete; }
  dialog[open] { opacity: 1; transform: scale(1);
    transition-duration: 200ms; transition-timing-function: cubic-bezier(0.05, 0.7, 0.1, 1); }
  @starting-style { dialog[open] { opacity: 0; transform: scale(0.96); } }
  dialog::backdrop { background: rgb(0 0 0 / 0.5); }
  @media (prefers-reduced-motion: reduce) { dialog, dialog[open] { transform: none; } }
</style>
```

**States.**
- Closed, opening, open, closing (Escape, Cancel, overlay click).
- Focus moves into the dialog and returns to the trigger on close.
- Reduced motion: fade only.

**Source.**
- docs/research/design-knowledge.md §5.1 Animate only with a purpose
- https://ui.shadcn.com/docs/components/radix/dialog
- https://developer.mozilla.org/en-US/docs/Web/CSS/@starting-style
- https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation

## Straight ahead and pose to pose

**What and why.** Pose to pose defines the key states and lets the engine fill the frames between them; straight ahead computes each frame from the last. In interfaces, state changes are pose to pose (declare `open` and `closed`, let a spring connect them), and direct manipulation is straight ahead (the element follows the finger frame by frame, then settles into the nearest pose on release).

**Numbers.**
- Release threshold: commit when the drag passes about 40% of the element's width or the release velocity exceeds about 500 px/s.
- Settle with a spring: `visualDuration` 0.3, `bounce` 0 (restrained) to 0.2 (expressive).

**Not when.** Do not make a gesture the only way to perform an action: always provide a button. Do not hand-write frame loops for plain state changes; declare the poses.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add button
import { useRef } from "react"
import { animate, motion, useMotionValue, useReducedMotion, type PanInfo } from "motion/react"
import { Button } from "@/components/ui/button"

const SETTLE = { type: "spring", visualDuration: 0.3, bounce: 0 } as const

export function SwipeRow({ label, onArchive }: { label: string; onArchive: () => void }) {
  const x = useMotionValue(0)
  const rowRef = useRef<HTMLDivElement>(null)
  const reduce = useReducedMotion()

  async function settle(archive: boolean) {
    const width = rowRef.current?.offsetWidth ?? 0
    await animate(x, archive ? -width : 0, reduce ? { duration: 0 } : SETTLE)
    if (archive) onArchive()
  }

  function handleDragEnd(_event: MouseEvent | TouchEvent | PointerEvent, info: PanInfo) {
    const width = rowRef.current?.offsetWidth ?? 1
    void settle(info.offset.x < -width * 0.4 || info.velocity.x < -500)
  }

  return (
    <div ref={rowRef} className="relative overflow-hidden rounded-md border border-border bg-muted">
      <span className="absolute inset-y-0 right-4 flex items-center text-sm text-muted-foreground">Archive</span>
      <motion.div
        style={{ x }}
        drag={reduce ? false : "x"}
        dragMomentum={false}
        onDragEnd={handleDragEnd}
        className="relative flex items-center justify-between gap-2 bg-background p-3 touch-pan-y"
      >
        <span className="truncate">{label}</span>
        <Button variant="ghost" size="sm" onClick={() => void settle(true)}>
          Archive
        </Button>
      </motion.div>
    </div>
  )
}
```

**HTML/CSS.** React only for the drag; the pose-to-pose half is any CSS transition between two classes.

**States.**
- Resting, dragging (follows the pointer), released short (springs back), released past the threshold or fast (slides out), archived.
- Archive button by click and keyboard.
- Vertical scrolling on touch still works (`touch-pan-y`).
- Reduced motion: no drag; the button archives instantly.

**Source.**
- docs/research/design-knowledge.md §6.2 Respond at the speed of the hand
- https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation
- https://motion.dev/docs/react-gestures
- https://motion.dev/docs/react-transitions

## Slow in and slow out

**What and why.** Real objects accelerate and decelerate; linear motion looks mechanical. Elements entering decelerate into place (ease-out), elements leaving accelerate away (ease-in), and elements moving on screen ease both ways.

**Numbers.**
- Enter: `cubic-bezier(0.05, 0.7, 0.1, 1)`.
- Exit: `cubic-bezier(0.3, 0, 0.8, 0.15)`.
- Move on screen: `cubic-bezier(0.2, 0, 0, 1)`.
- Linear only for continuous motion with no start or end: a spinner, a progress bar's indeterminate stripe, a marquee.

**Not when.** Do not use `ease-in` on an entrance: the element starts slowly and feels late. Do not use the browser default `ease` for everything.

**shadcn.** Define the curves once as theme tokens; Tailwind v4 turns each `--ease-*` into an `ease-*` utility.

```css
/* app/globals.css */
@theme {
  --ease-enter: cubic-bezier(0.05, 0.7, 0.1, 1);
  --ease-exit: cubic-bezier(0.3, 0, 0.8, 0.15);
  --ease-move: cubic-bezier(0.2, 0, 0, 1);
}
```

```tsx
"use client"
// npx shadcn@latest add button
import { useState } from "react"
import { Button } from "@/components/ui/button"
import { cn } from "@/lib/utils"

export function Notice() {
  const [shown, setShown] = useState(false)
  return (
    <div className="space-y-3">
      <Button variant="outline" aria-expanded={shown} onClick={() => setShown((value) => !value)}>
        {shown ? "Hide tips" : "Show tips"}
      </Button>
      <div
        inert={!shown}
        className={cn(
          "rounded-md border border-border bg-card p-4 text-sm text-card-foreground transition-[opacity,translate]",
          shown
            ? "translate-y-0 opacity-100 duration-300 ease-enter"
            : "-translate-y-2 opacity-0 duration-200 ease-exit",
          "motion-reduce:translate-y-0"
        )}
      >
        Drag a file onto the page to upload it.
      </div>
    </div>
  )
}
```

**HTML/CSS.**

```css
:root {
  --ease-enter: cubic-bezier(0.05, 0.7, 0.1, 1);
  --ease-exit: cubic-bezier(0.3, 0, 0.8, 0.15);
}
.tip { opacity: 0; transform: translateY(-8px);
  transition: opacity 200ms var(--ease-exit), transform 200ms var(--ease-exit); }
.tip.shown { opacity: 1; transform: none;
  transition-duration: 300ms; transition-timing-function: var(--ease-enter); }
@media (prefers-reduced-motion: reduce) { .tip { transform: none; } }
```

**States.**
- Hidden, showing (decelerates in), shown, hiding (accelerates out), toggled mid-way.
- Hidden content not focusable.
- Reduced motion: opacity only.

**Source.**
- docs/research/design-knowledge.md §5.4 Choose easing for the direction of travel
- https://m3.material.io/styles/motion/easing-and-duration/tokens-specs
- https://tailwindcss.com/docs/transition-timing-function
- https://emilkowal.ski/ui/great-animations

## Arcs

**What and why.** Thrown objects travel in curves, not straight lines. An element that moves a long way across the screen (an item flying into a cart, a file into a folder) reads as natural on an arc and as robotic on a straight diagonal.

**Numbers.**
- Arc strength 0.3 to 0.5 of the travel distance; peak at 0.4 to 0.5 of the path.
- Duration 400 to 600 ms for a cross-screen flight; the destination reacts when it lands (a 100 to 150 ms bump).

**Not when.** Short moves (under about 100 px), layout reflow, and anything in a restrained tool beyond a single signature moment.

**shadcn.** Motion's `arc()` path bends the straight line between the start and end `x`/`y`. Create it once, outside the component.

```tsx
"use client"
// npx shadcn@latest add button badge
import { useRef, useState } from "react"
import { AnimatePresence, arc, motion, useReducedMotion } from "motion/react"
import { ShoppingCartIcon } from "lucide-react"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"

const FLIGHT = arc({ strength: 0.4, peak: 0.4 })

type Flight = { id: number; left: number; top: number; dx: number; dy: number }

export function AddToCart() {
  const [count, setCount] = useState(0)
  const [flights, setFlights] = useState<Flight[]>([])
  const cartRef = useRef<HTMLSpanElement>(null)
  const reduce = useReducedMotion()

  function add(event: React.MouseEvent<HTMLButtonElement>) {
    const from = event.currentTarget.getBoundingClientRect()
    const to = cartRef.current?.getBoundingClientRect()
    if (reduce || !to) return setCount((value) => value + 1)
    const left = from.left + from.width / 2
    const top = from.top + from.height / 2
    const flight = { id: Date.now(), left, top, dx: to.left + to.width / 2 - left, dy: to.top + to.height / 2 - top }
    setFlights((list) => [...list, flight])
  }

  return (
    <div className="flex items-center justify-between gap-4">
      <Button onClick={add}>Add to cart</Button>
      <span ref={cartRef} className="relative inline-flex size-11 items-center justify-center" aria-live="polite">
        <ShoppingCartIcon aria-label="Cart" className="size-5" />
        <motion.span key={count} initial={{ scale: reduce ? 1 : 1.3 }} animate={{ scale: 1 }} className="absolute -top-1 -right-1">
          <Badge>{count}</Badge>
        </motion.span>
      </span>
      <AnimatePresence>
        {flights.map((f) => (
          <motion.span
            key={f.id}
            aria-hidden
            className="pointer-events-none fixed z-50 size-3 rounded-full bg-primary"
            style={{ left: f.left - 6, top: f.top - 6 }}
            initial={{ x: 0, y: 0 }}
            animate={{ x: f.dx, y: f.dy }}
            exit={{ opacity: 0, transition: { duration: 0.1 } }}
            transition={{ duration: 0.5, ease: [0.2, 0, 0, 1], path: FLIGHT }}
            onAnimationComplete={() => {
              setFlights((list) => list.filter((item) => item.id !== f.id))
              setCount((value) => value + 1)
            }}
          />
        ))}
      </AnimatePresence>
    </div>
  )
}
```

**HTML/CSS.** Split the move into two axes with different curves: horizontal travel eases out, vertical travel eases in, and the sum is a curve.

```css
.flyer { position: fixed; animation: fly-x 500ms cubic-bezier(0, 0, 0.4, 1) forwards; }
.flyer > span { display: block; animation: fly-y 500ms cubic-bezier(0.6, 0, 1, 1) forwards; }
@keyframes fly-x { to { transform: translateX(var(--dx)); } }
@keyframes fly-y { to { transform: translateY(var(--dy)); } }
@media (prefers-reduced-motion: reduce) { .flyer, .flyer > span { animation: none; display: none; } }
```

**States.**
- Idle, one flight, several flights at once (rapid clicks), landing (badge bump, count updates).
- Cart at any position (page scrolled, narrow width where the cart wraps).
- Reduced motion: count updates with no flight.

**Source.**
- https://motion.dev/docs/react-layout-animations
- https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation

## Secondary action

**What and why.** A secondary action supports the main one without competing with it. In interfaces the clearest case is a celebration on a completed purchase or payment: the main action is the confirmation itself, and a short burst of confetti or fireworks around it marks the moment.

**Numbers.**
- At most once per real achievement: a purchase, a payment, a first milestone. Never on routine saves.
- Burst 800 to 1200 ms, 12 to 30 particles, travel 60 to 120 px; the confirmation text is readable from the first frame and never waits on the burst.
- Particles use theme tokens (`bg-primary`, `bg-chart-1` to `bg-chart-5`).

**Not when.** Restrained products get none or one; no celebration on errors, routine actions or anything repeated. Never block input or cover the next step.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add card
import { motion, useReducedMotion } from "motion/react"
import { CircleCheckIcon } from "lucide-react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"

const COLORS = ["bg-primary", "bg-chart-1", "bg-chart-2", "bg-chart-3", "bg-chart-4", "bg-chart-5"]
const PARTICLES = Array.from({ length: 18 }, (_, i) => {
  const angle = (i / 18) * Math.PI * 2
  const distance = 70 + (i % 3) * 20
  return { x: Math.cos(angle) * distance, y: Math.sin(angle) * distance, color: COLORS[i % COLORS.length] }
})

export function PaymentReceived({ amount }: { amount: string }) {
  const reduce = useReducedMotion()
  return (
    <Card className="relative overflow-visible text-center">
      <CardHeader className="items-center">
        <div className="relative mx-auto">
          <CircleCheckIcon className="size-10 text-primary" aria-hidden />
          {!reduce &&
            PARTICLES.map((p, i) => (
              <motion.span
                key={i}
                aria-hidden
                className={`pointer-events-none absolute top-1/2 left-1/2 size-2 rounded-full ${p.color}`}
                initial={{ x: 0, y: 0, scale: 0, opacity: 1 }}
                animate={{ x: p.x, y: [0, p.y, p.y + 24], scale: [0, 1, 0.6], opacity: [1, 1, 0] }}
                transition={{ duration: 1, ease: [0.05, 0.7, 0.1, 1], times: [0, 0.6, 1] }}
              />
            ))}
        </div>
        <CardTitle role="status">Payment received</CardTitle>
        <CardDescription>{amount} has been paid. A receipt is on its way to your inbox.</CardDescription>
      </CardHeader>
      <CardContent className="text-sm text-muted-foreground">You can close this page.</CardContent>
    </Card>
  )
}
```

Mount this component once, when the payment succeeds; it does not replay on re-render.

**HTML/CSS.**

```html
<div class="burst" aria-hidden="true"><i style="--a:0deg"></i><i style="--a:60deg"></i><i style="--a:120deg"></i><i style="--a:180deg"></i><i style="--a:240deg"></i><i style="--a:300deg"></i></div>
<style>
  .burst { position: relative; }
  .burst i { position: absolute; width: 8px; height: 8px; border-radius: 50%; background: currentColor;
    animation: pop 1s cubic-bezier(0.05, 0.7, 0.1, 1) both; }
  @keyframes pop {
    from { transform: rotate(var(--a)) translateX(0) scale(0); opacity: 1; }
    to   { transform: rotate(var(--a)) translateX(90px) scale(0.6); opacity: 0; }
  }
  @media (prefers-reduced-motion: reduce) { .burst { display: none; } }
</style>
```

**States.**
- Success shown with the burst; text readable during the burst.
- Re-render does not replay it; a second, unrelated success does not trigger it.
- Each width (particles may cross the card edge, never the viewport).
- Reduced motion: no particles, same text.

**Source.**
- docs/research/design-knowledge.md §6.6 Match the weight of feedback to what is at stake
- https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation
- https://www.nngroup.com/articles/animation-purpose-ux/
- https://ui.shadcn.com/docs/theming

## Timing

**What and why.** Timing sets weight and responsiveness: short durations feel light and immediate, long ones feel heavy and slow. Interface motion should feel snappy, finishing before the end user has to wait for it, with size and distance setting the duration.

**Numbers.**

| Motion | Duration |
|---|---|
| Press, toggle, checkbox | 100 ms |
| Hover, tooltip | 100 to 150 ms |
| Dropdown, popover | 150 ms in, 100 ms out |
| Dialog, sheet, panel | 200 to 300 ms in, 150 to 200 ms out |
| Cross-screen move | up to 400 ms |

Frequent animations get the short end. 250 ms against 300 ms is a visible difference; test both.

**Not when.** Do not slow motion down to make it noticeable; if it must be noticed, it is probably decoration. Do not use one duration for every element regardless of size.

**shadcn.** shadcn menus animate with tw-animate-css, which reads Tailwind's `duration-*` and `ease-*` utilities, so the timing is tuned with classes. Radix sets the transform origin to the trigger, which the shadcn content already uses. Under reduced motion the zoom goes back to 100 % and the 8 px slide that the content adds for each side goes to 0 (the `!` beats the `data-[side=*]` classes on every side), so only the fade remains.

```tsx
"use client"
// npx shadcn@latest add dropdown-menu button
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"

export function RowMenu() {
  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button variant="outline">Actions</Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent
        align="start"
        className="data-[state=open]:duration-150 data-[state=closed]:duration-100 data-[state=open]:ease-[cubic-bezier(0.05,0.7,0.1,1)] motion-reduce:data-[state=open]:zoom-in-100 motion-reduce:data-[state=closed]:zoom-out-100 motion-reduce:slide-in-from-top-0! motion-reduce:slide-in-from-left-0!"
      >
        <DropdownMenuItem>Rename</DropdownMenuItem>
        <DropdownMenuItem>Duplicate</DropdownMenuItem>
        <DropdownMenuItem variant="destructive">Delete</DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  )
}
```

**HTML/CSS.**

```css
:root { --dur-press: 100ms; --dur-menu-in: 150ms; --dur-menu-out: 100ms; --dur-panel-in: 250ms; --dur-panel-out: 175ms; }
.menu { transform-origin: var(--origin, top left); opacity: 0; transform: scale(0.95);
  transition: opacity var(--dur-menu-out), transform var(--dur-menu-out); }
.menu.open { opacity: 1; transform: none; transition-duration: var(--dur-menu-in); }
@media (prefers-reduced-motion: reduce) { .menu, .menu.open { transform: none; } }
```

**States.**
- Opening and closing by click and by keyboard (Enter, Escape).
- Opening near each edge (the origin follows the side Radix chose).
- Reduced motion: fade only.

**Source.**
- docs/research/design-knowledge.md §5.2 Keep durations short, and exits shorter than entrances
- https://www.nngroup.com/articles/animation-duration/
- https://ui.shadcn.com/docs/components/radix/dropdown-menu
- https://www.radix-ui.com/primitives/docs/components/dropdown-menu
- https://emilkowal.ski/ui/great-animations

## Exaggeration

**What and why.** Exaggeration pushes a motion past realism so its meaning cannot be missed. Exaggerated feedback makes an outcome unmistakable: a password field that shakes on a wrong entry says "no" faster than the error text alone.

**Numbers.**
- Shake: 6 to 8 px amplitude, 3 to 4 decaying cycles, 350 to 400 ms. Restrained products: 3 to 4 px, or no shake.
- Success bump: scale to 1.05 to 1.1 and back, 200 ms.
- The text message always carries the meaning; motion only adds emphasis.

**Not when.** Do not exaggerate routine feedback, do not shake on every keystroke of live validation, and never use motion as the only error signal.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add button field input
import { useState } from "react"
import { useAnimate, useReducedMotion } from "motion/react"
import { Button } from "@/components/ui/button"
import { Field, FieldError, FieldLabel } from "@/components/ui/field"
import { Input } from "@/components/ui/input"

export function UnlockForm({ check }: { check: (code: string) => Promise<boolean> }) {
  const [scope, animate] = useAnimate<HTMLDivElement>()
  const [error, setError] = useState<string | null>(null)
  const [pending, setPending] = useState(false)
  const reduce = useReducedMotion()

  async function onSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const code = String(new FormData(event.currentTarget).get("code") ?? "")
    setPending(true)
    let ok: boolean
    try {
      ok = await check(code)
    } catch {
      setError("Could not check the code. Try again.")
      return
    } finally {
      setPending(false)
    }
    if (ok) return setError(null)
    setError("That code is not right. Check the latest email and try again.")
    if (!reduce) await animate(scope.current, { x: [0, -8, 8, -6, 6, -3, 3, 0] }, { duration: 0.4 })
  }

  return (
    <form onSubmit={onSubmit} className="space-y-4">
      <div ref={scope}>
        <Field data-invalid={error ? true : undefined}>
          <FieldLabel htmlFor="code">Access code</FieldLabel>
          <Input id="code" name="code" autoComplete="one-time-code" aria-invalid={error ? true : undefined} required />
          <FieldError>{error}</FieldError>
        </Field>
      </div>
      <Button type="submit" disabled={pending}>{pending ? "Checking…" : "Unlock"}</Button>
    </form>
  )
}
```

**HTML/CSS.**

```css
.field.shake { animation: shake 400ms ease-out; }
@keyframes shake {
  15% { transform: translateX(-8px); } 30% { transform: translateX(8px); }
  45% { transform: translateX(-6px); } 60% { transform: translateX(6px); }
  75% { transform: translateX(-3px); } 90% { transform: translateX(3px); }
}
@media (prefers-reduced-motion: reduce) { .field.shake { animation: none; } }
```

Remove the class on `animationend` so the next wrong entry shakes again.

**States.**
- Empty, typing, checking (button disabled), wrong (shake plus message, `aria-invalid`), wrong again (shakes again), right, check failed (message, button back to Unlock).
- Error announced by screen readers (`FieldError` renders `role="alert"`).
- Reduced motion: message and red border only.

**Source.**
- https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation
- https://motion.dev/docs/react-use-animate
- https://ui.shadcn.com/docs/components/radix/field
- https://www.nngroup.com/articles/error-message-guidelines/

## Solid drawing

**What and why.** Solid drawing gives a figure believable volume and weight. In interfaces it means that anything shown turning or in 3D (a flipping card, a tilting tile, a rotating cube) uses real perspective, so the far edge shrinks and the near edge grows; a flat `scaleX` squeeze reads as a cheap trick.

**Numbers.**
- `perspective` 800 to 1200 px for cards; under 500 px distorts strongly.
- Flip 180° in 400 to 600 ms with a spring of `bounce` 0 to 0.2.
- Hover tilt at most ±8 to 10°.
- Hide the back of each face with `backface-visibility: hidden`.

**Not when.** Text the end user must read during the rotation, dense data, and tools used all day. A flip that hides information the end user needs to compare side by side is the wrong pattern.

**shadcn.** Tailwind v4 ships the 3D utilities: `perspective-distant` (1200 px), `transform-3d`, `backface-hidden`, `rotate-y-180`.

```tsx
"use client"
// npx shadcn@latest add button card
import { useState } from "react"
import { motion, useReducedMotion } from "motion/react"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"

export function FlipCard({ front, back }: { front: string; back: string }) {
  const [flipped, setFlipped] = useState(false)
  const reduce = useReducedMotion()

  return (
    <div className="space-y-3">
      <div className="perspective-distant">
        <motion.div
          className="relative h-48 transform-3d"
          initial={false}
          animate={reduce ? { rotateY: 0 } : { rotateY: flipped ? 180 : 0 }}
          transition={{ type: "spring", visualDuration: 0.5, bounce: 0.15 }}
        >
          <Card aria-hidden={flipped} className={`absolute inset-0 backface-hidden ${reduce && flipped ? "opacity-0" : ""} transition-opacity`}>
            <CardContent className="flex h-full items-center justify-center text-lg">{front}</CardContent>
          </Card>
          <Card
            aria-hidden={!flipped}
            className={`absolute inset-0 backface-hidden ${reduce ? (flipped ? "" : "opacity-0") : "rotate-y-180"} transition-opacity`}
          >
            <CardContent className="flex h-full items-center justify-center text-lg">{back}</CardContent>
          </Card>
        </motion.div>
      </div>
      <Button variant="outline" aria-pressed={flipped} onClick={() => setFlipped((value) => !value)}>
        {flipped ? "Show question" : "Show answer"}
      </Button>
    </div>
  )
}
```

**HTML/CSS.**

```html
<div class="scene"><div class="card" id="card"><div class="face">Question</div><div class="face back">Answer</div></div></div>
<style>
  .scene { perspective: 1200px; }
  .card { position: relative; height: 12rem; transform-style: preserve-3d;
    transition: transform 500ms cubic-bezier(0.2, 0, 0, 1); }
  .card.flipped { transform: rotateY(180deg); }
  .face { position: absolute; inset: 0; backface-visibility: hidden; }
  .back { transform: rotateY(180deg); }
  @media (prefers-reduced-motion: reduce) {
    .card, .card.flipped { transform: none; }
    .back { transform: none; opacity: 0; transition: opacity 150ms; }
    .card.flipped .back { opacity: 1; }
  }
</style>
```

**States.**
- Front, flipping, back, flipped twice quickly (reverses mid-way).
- The hidden face is `aria-hidden`; the button label states which side shows next.
- Reduced motion: crossfade, no rotation.
- Narrow widths (perspective still looks right at small card sizes).

**Source.**
- https://developer.mozilla.org/en-US/docs/Web/CSS/perspective
- https://tailwindcss.com/docs/perspective
- https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation

## Appeal

**What and why.** Appeal is the quality that makes a character pleasant to watch. In an interface it comes from consistency: one small motion vocabulary (a few durations, curves and springs) used everywhere, so the product moves like one thing rather than a collection of borrowed effects.

**Numbers.**
- At most 3 durations, 3 curves and 2 springs per product (a calm one and, only for expressive feels, a lively one).
- Every animation in the code base uses a token, not an inline value.

**Not when.** Do not mix libraries' default springs and CSS defaults on one screen. Do not add a new curve for one component.

**shadcn.** Put the tokens in one module and set the default transition and reduced-motion behaviour once at the root with `MotionConfig`.

```tsx
// lib/motion.ts
export const duration = { fast: 0.1, base: 0.2, slow: 0.3 } as const
export const ease = {
  enter: [0.05, 0.7, 0.1, 1],
  exit: [0.3, 0, 0.8, 0.15],
  move: [0.2, 0, 0, 1],
} as const
export const spring = {
  calm: { type: "spring", visualDuration: 0.25, bounce: 0 },
  lively: { type: "spring", visualDuration: 0.3, bounce: 0.3 },
} as const
```

```tsx
// app/providers.tsx
"use client"
import { MotionConfig } from "motion/react"
import { spring } from "@/lib/motion"

export function Providers({ children }: { children: React.ReactNode }) {
  // reducedMotion="user" turns off transform and layout animations when the OS asks, and keeps opacity and colour
  return (
    <MotionConfig reducedMotion="user" transition={spring.calm}>
      {children}
    </MotionConfig>
  )
}
```

Wrap `{children}` in `app/layout.tsx` with `<Providers>`.

**HTML/CSS.**

```css
:root {
  --dur-fast: 100ms; --dur-base: 200ms; --dur-slow: 300ms;
  --ease-enter: cubic-bezier(0.05, 0.7, 0.1, 1);
  --ease-exit: cubic-bezier(0.3, 0, 0.8, 0.15);
  --ease-move: cubic-bezier(0.2, 0, 0, 1);
}
@media (prefers-reduced-motion: reduce) {
  :root { --dur-fast: 0ms; --dur-base: 0ms; --dur-slow: 0ms; }
}
```

**States.**
- Every animated component on a screen, side by side: same feel.
- Reduced motion set in the OS: transforms off everywhere, fades kept.

**Source.**
- docs/research/design-knowledge.md §6.3 Make motion match its meaning and direction
- https://motion.dev/docs/react-motion-config
- https://motion.dev/docs/react-accessibility
- https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation

## Fade in and fade out

**What and why.** A fade changes what is shown without implying movement or direction. It is the right transition for swapping content in place (loading to results, one tab's content to another) and the safe fallback for every other animation when reduced motion is on.

**Numbers.**
- In 150 to 200 ms, out 100 to 150 ms.
- Swapping content: fade the old out, then the new in (`mode="wait"`), or crossfade when both share a box.
- A 4 to 8 px rise with the fade is fine for entrances; drop it under reduced motion.

**Not when.** Do not fade between screens that have a spatial relation (drill-in, back): use continuity instead. Do not fade text the end user is reading on every keystroke (live search results update in place).

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add skeleton empty
import { AnimatePresence, motion, useReducedMotion } from "motion/react"
import { SearchXIcon } from "lucide-react"
import { Empty, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from "@/components/ui/empty"
import { Skeleton } from "@/components/ui/skeleton"

type State = { status: "loading" } | { status: "done"; items: string[] }

export function Results({ state }: { state: State }) {
  const reduce = useReducedMotion()
  const key = state.status === "loading" ? "loading" : state.items.length ? "list" : "empty"

  return (
    <div aria-busy={state.status === "loading"}>
      <AnimatePresence mode="wait" initial={false}>
        <motion.div
          key={key}
          initial={{ opacity: 0, y: reduce ? 0 : 4 }}
          animate={{ opacity: 1, y: 0, transition: { duration: 0.18, ease: [0.05, 0.7, 0.1, 1] } }}
          exit={{ opacity: 0, transition: { duration: 0.12, ease: [0.3, 0, 0.8, 0.15] } }}
        >
          {state.status === "loading" ? (
            <div className="space-y-2">
              <Skeleton className="h-5 w-3/4" />
              <Skeleton className="h-5 w-1/2" />
            </div>
          ) : state.items.length ? (
            <ul className="space-y-1">{state.items.map((item) => <li key={item}>{item}</li>)}</ul>
          ) : (
            <Empty>
              <EmptyHeader>
                <EmptyMedia variant="icon"><SearchXIcon /></EmptyMedia>
                <EmptyTitle>No matches</EmptyTitle>
                <EmptyDescription>Try a shorter search or another spelling.</EmptyDescription>
              </EmptyHeader>
            </Empty>
          )}
        </motion.div>
      </AnimatePresence>
    </div>
  )
}
```

**HTML/CSS.**

```css
.swap { transition: opacity 120ms cubic-bezier(0.3, 0, 0.8, 0.15); }
.swap[data-state="in"] { opacity: 1; transition-duration: 180ms; transition-timing-function: cubic-bezier(0.05, 0.7, 0.1, 1); }
.swap[data-state="out"] { opacity: 0; }
@starting-style { .swap[data-state="in"] { opacity: 0; } }
```

**States.**
- Loading, results, empty; switching between each pair; the first render does not animate (`initial={false}`).
- Fast toggling (the newest state wins).
- Reduced motion: opacity only.

**Source.**
- docs/research/design-knowledge.md §5.6 Respect reduced-motion settings and offer alternatives
- https://motion.dev/docs/react-animate-presence
- https://ui.shadcn.com/docs/components/radix/empty
- https://www.nngroup.com/articles/animation-duration/

## Screen-to-screen continuity

**What and why.** When an element appears on two screens (a thumbnail and its detail view, a list row and its edit panel), it should morph from one to the other instead of vanishing and reappearing. The end user sees one object move and knows where they are; a hard cut makes them scan the new screen to find what they clicked.

**Numbers.**
- Morph 300 to 400 ms; spring `visualDuration` 0.35, `bounce` 0 to 0.15.
- Surrounding content fades (150 ms) while the shared element morphs; only the shared element moves.
- Forward navigation slides content about 60 px toward the start side; back slides it the other way.

**Not when.** Unrelated screens (fade or cut instead), elements the end user clicks rapidly during the transition, and large lists where many shared elements would morph at once.

**shadcn.** Within one page or component tree, give both elements the same Motion `layoutId`; `AnimatePresence` lets the detail morph back on close.

```tsx
"use client"
// npx shadcn@latest add card button
import { useState } from "react"
import { AnimatePresence, motion, useReducedMotion } from "motion/react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

type Item = { id: string; title: string; body: string }

export function Gallery({ items }: { items: Item[] }) {
  const [openId, setOpenId] = useState<string | null>(null)
  const reduce = useReducedMotion()
  const open = items.find((item) => item.id === openId)
  const transition = reduce ? { duration: 0 } : { type: "spring" as const, visualDuration: 0.35, bounce: 0.1 }

  return (
    <div className="relative">
      <ul className="grid grid-cols-2 gap-3 sm:grid-cols-3">
        {items.map((item) => (
          <li key={item.id}>
            <motion.button layoutId={`card-${item.id}`} transition={transition} onClick={() => setOpenId(item.id)} className="w-full rounded-lg border border-border bg-card p-4 text-left focus-visible:ring-[3px] focus-visible:ring-ring/50 focus-visible:outline-none">
              <motion.span layoutId={`title-${item.id}`} transition={transition} className="block font-medium">{item.title}</motion.span>
            </motion.button>
          </li>
        ))}
      </ul>
      <AnimatePresence>
        {open && (
          <motion.div layoutId={`card-${open.id}`} transition={transition} className="absolute inset-0 z-10">
            <Card className="h-full">
              <CardHeader>
                <CardTitle><motion.span layoutId={`title-${open.id}`} transition={transition} className="block">{open.title}</motion.span></CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>{open.body}</motion.p>
                <Button variant="outline" onClick={() => setOpenId(null)} autoFocus>Back to all</Button>
              </CardContent>
            </Card>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
```

**HTML/CSS.** Same-document: wrap the DOM change in `document.startViewTransition()` and give the shared element the same `view-transition-name` on both states. Across page loads (multi-page sites, same origin): opt in on both pages.

```css
@view-transition { navigation: auto; }
.thumb[data-id="42"], .hero { view-transition-name: photo-42; }
::view-transition-group(photo-42) { animation-duration: 350ms; animation-timing-function: cubic-bezier(0.2, 0, 0, 1); }
@media (prefers-reduced-motion: reduce) {
  ::view-transition-group(*), ::view-transition-old(*), ::view-transition-new(*) { animation-duration: 0s !important; }
}
```

Support (MDN browser data, checked 2026-11-30): `document.startViewTransition()` in Chrome 111, Safari 18, Firefox 144; cross-document `@view-transition` in Chrome 126, Safari 18.2, Firefox 162. Without support the page changes with no animation.

**Next.js.** For route changes, use React's `<ViewTransition>` with the same `name` on both pages. Current support, from the Next.js 16.4 docs:

- `ViewTransition` and `addTransitionType` are exported from `react` in React 19.3.
- View transitions work in the App Router with no configuration. The `experimental.viewTransition` flag (added in 15.2) was removed in 16.3; on 15.2 to 16.2 the flag is required. Remove it when upgrading.
- Route navigations are transitions, so a named `<ViewTransition>` animates on `<Link>` and `router.push`. A plain `setState` does not trigger one; wrap it in `startTransition`.
- `<Link transitionTypes={["nav-forward"]}>` (since 16.2) tags a navigation so `<ViewTransition enter={{ "nav-forward": "..." }}>` can pick a directional animation. Browser back and swipe navigations carry no type.
- The morph plays only when the destination renders in the same commit (a prefetched page). If the destination suspends into a fallback first, the content plays its enter animation instead.
- Transition types and `view-transition-class` need Chromium 125+, Safari 18.2+ or Firefox 144+ (147+ for types); elsewhere the app works and does not animate.

```tsx
// components/photo-grid.tsx
import { ViewTransition } from "react"
import Image from "next/image"
import Link from "next/link"

type Photo = { id: string; src: string; title: string }

export function PhotoGrid({ photos }: { photos: Photo[] }) {
  return (
    <ul className="grid grid-cols-2 gap-3 sm:grid-cols-3">
      {photos.map((photo) => (
        <li key={photo.id}>
          <Link href={`/photos/${photo.id}`} transitionTypes={["nav-forward"]} className="block rounded-lg focus-visible:ring-[3px] focus-visible:ring-ring/50 focus-visible:outline-none">
            <ViewTransition name={`photo-${photo.id}`}>
              <Image src={photo.src} alt={photo.title} width={400} height={300} sizes="(min-width: 640px) 33vw, 50vw" className="rounded-lg" />
            </ViewTransition>
          </Link>
        </li>
      ))}
    </ul>
  )
}
```

```tsx
// app/photos/[id]/page.tsx
import { ViewTransition } from "react"
import Image from "next/image"
import Link from "next/link"
import { getPhoto } from "@/lib/photos"

export default async function PhotoPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params
  const photo = await getPhoto(id)
  return (
    <main className="space-y-4">
      <Link href="/photos" transitionTypes={["nav-back"]} className="text-sm text-muted-foreground hover:text-foreground">Back to photos</Link>
      <ViewTransition name={`photo-${photo.id}`}>
        <div className="relative aspect-[3/2]">
          <Image src={photo.src} alt={photo.title} fill sizes="100vw" className="rounded-lg object-cover" />
        </div>
      </ViewTransition>
      <h1 className="text-2xl font-semibold">{photo.title}</h1>
    </main>
  )
}
```

```css
/* app/globals.css */
::view-transition { pointer-events: none; } /* clicks during a transition reach the live page */
::view-transition-group(*) { animation-duration: 350ms; animation-timing-function: cubic-bezier(0.2, 0, 0, 1); }
@media (prefers-reduced-motion: reduce) {
  ::view-transition-old(*), ::view-transition-new(*), ::view-transition-group(*) {
    animation-duration: 0s !important;
    animation-delay: 0s !important;
  }
}
```

`getPhoto` stands for the project's own data function.

**States.**
- Grid to detail and back by click; by keyboard (focus lands on the detail page's first element).
- Browser back button and swipe (morph plays, directional slide does not).
- Detail page not prefetched (enter animation instead of morph).
- Opening a second item quickly while the first morph runs.
- A browser without View Transitions (instant change, no error).
- Reduced motion: no morph.
- Each width (the grid changes columns; the morph still finds its target).

**Source.**
- docs/research/design-knowledge.md §6.4 Carry shared elements across screens
- https://motion.dev/docs/react-layout-animations
- https://react.dev/reference/react/ViewTransition
- https://react.dev/reference/react/addTransitionType
- https://nextjs.org/docs/app/guides/view-transitions
- https://nextjs.org/docs/app/api-reference/components/link
- https://developer.mozilla.org/en-US/docs/Web/API/View_Transition_API
- https://developer.mozilla.org/en-US/docs/Web/CSS/@view-transition
