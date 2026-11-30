# Feedback

Written against: shadcn/ui (CLI 4.23, Radix variant, Tailwind CSS v4.3), React 19.3, Next.js 16.4 App Router, Motion 14.14 (`motion/react`). Last checked: 2026-11-30.

Feedback means the end user never has to guess what the interface is doing: whether a press landed, whether a request is running, what a menu belongs to, whether an action can be taken back. The examples use shadcn's Radix variant; on the Base UI variant, `asChild` becomes the `render` prop and Radix's `--radix-*-transform-origin` variables become `--transform-origin`.

## Typing and progress indicators

**What and why.** When a reply or a job takes longer than a moment, show that something is happening and who is doing it: "Ada is typing", "Generating a reply", "Uploading 3 of 8". Without it, silence reads as a crash and the end user sends the message again or leaves. A short show-delay keeps fast responses from flashing an indicator.

**Numbers.**
- Under 100 ms the result feels instant: show nothing. Around 1 s the flow of thought holds; past 1 s show an indicator; past 10 s show progress with an estimate or a step count (NN/g response-time limits).
- Show-delay 150 to 300 ms; once shown, keep it visible at least 300 to 500 ms so it never flickers.
- Typing dots: three 6 px dots, a 1 s cycle, staggered by 150 ms.

**Not when.** Not for actions that finish under about 300 ms. Not as an endless loop when the system knows the progress: a determinate bar beats a spinner. Never a fake "typing" delay added to a reply that is already ready.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add spinner button
import { useEffect, useState } from "react"
import { Spinner } from "@/components/ui/spinner"
import { Button } from "@/components/ui/button"

type ReplyStatus = "idle" | "waiting" | "streaming" | "failed"

function useShowAfter(active: boolean, delayMs: number) {
  const [shown, setShown] = useState(false)
  useEffect(() => {
    if (!active) return
    const id = setTimeout(() => setShown(true), delayMs)
    return () => {
      clearTimeout(id)
      setShown(false)
    }
  }, [active, delayMs])
  return active && shown
}

export function ReplyStatusLine({
  status,
  name,
  onRetry,
}: {
  status: ReplyStatus
  name: string
  onRetry: () => void
}) {
  const waiting = useShowAfter(status === "waiting", 200)

  return (
    <div aria-live="polite" className="flex min-h-8 items-center gap-2 text-sm text-muted-foreground">
      {waiting && (
        <>
          <span className="flex items-center gap-1" aria-hidden="true">
            {[0, 150, 300].map((delay) => (
              <span
                key={delay}
                style={{ animationDelay: `${delay}ms` }}
                className="size-1.5 rounded-full bg-muted-foreground motion-safe:animate-bounce"
              />
            ))}
          </span>
          <span>{name} is typing</span>
        </>
      )}
      {status === "streaming" && (
        <>
          <Spinner className="size-3.5" />
          <span>{name} is replying</span>
        </>
      )}
      {status === "failed" && (
        <span className="flex items-center gap-2 text-destructive">
          The reply did not arrive.
          <Button size="sm" variant="outline" onClick={onRetry}>
            Retry
          </Button>
        </span>
      )}
    </div>
  )
}
```

**HTML/CSS.**

```html
<div class="typing" aria-live="polite">
  <span class="dots" aria-hidden="true"><i></i><i></i><i></i></span>
  <span>Ada is typing</span>
</div>
<style>
  .typing { display: flex; align-items: center; gap: 8px; min-height: 32px; }
  .dots { display: flex; gap: 4px; }
  .dots i { width: 6px; height: 6px; border-radius: 50%; background: currentColor; opacity: .4;
            animation: blink 1s infinite ease-in-out; }
  .dots i:nth-child(2) { animation-delay: 150ms; }
  .dots i:nth-child(3) { animation-delay: 300ms; }
  @keyframes blink { 50% { opacity: 1; transform: translateY(-2px); } }
  @media (prefers-reduced-motion: reduce) { .dots i { animation: none; opacity: .7; } }
</style>
```

**States.** idle (nothing shown, line height reserved so the layout does not jump); waiting under 200 ms (nothing); waiting over 200 ms (dots and the name); streaming (spinner and "replying"); failed (message and Retry); reduced motion (static dots); a screen reader announces each status change once.

**Source.**
- docs/research/design-knowledge.md §7.9 Response-time limits
- docs/research/design-knowledge.md §7.1 Visibility of system state
- https://www.nngroup.com/articles/response-times-3-important-limits/
- https://www.nngroup.com/articles/progress-indicators/
- https://vercel.com/design/guidelines
- https://ui.shadcn.com/docs/components/radix/spinner

## Tactile press

**What and why.** A control that shrinks slightly while pressed confirms the press before any result arrives. On Android, a short vibration adds a physical confirmation for moments that matter: a toggle, a completed payment, a drag that snapped into place.

**Numbers.**
- Scale to 0.97 on press (0.95 to 0.98 works); 100 to 160 ms with the strong ease-out `cubic-bezier(0.23, 1, 0.32, 1)`.
- Vibration: one pulse of 10 to 15 ms for a confirmation; `[30, 50, 30]` at most for an error.
- Support: `navigator.vibrate` works in Chromium browsers on Android. Safari on macOS and iOS has no such API. Firefox for Android returns `true` but does not vibrate. Calls only work after the end user has tapped or clicked the page (sticky activation), and return `false` otherwise.

**Not when.** No vibration on every tap, on scroll, or for anything the end user did not just do. No scale on text links, on large surfaces such as cards (the motion reads as wobble), or on buttons that open a menu (`aria-haspopup`). Haptics never carry meaning on their own, since most devices cannot produce them.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add button
import { useState } from "react"
import { CheckIcon } from "lucide-react"
import { Button } from "@/components/ui/button"
import { cn } from "@/lib/utils"

export function haptic(pattern: number | number[] = 10) {
  if (typeof navigator === "undefined" || !("vibrate" in navigator)) return false
  return navigator.vibrate(pattern)
}

export function PressableSave({ onSave }: { onSave: () => Promise<void> }) {
  const [state, setState] = useState<"idle" | "saving" | "saved" | "error">("idle")

  async function handleClick() {
    setState("saving")
    try {
      await onSave()
      setState("saved")
      haptic(12)
    } catch {
      setState("error")
      haptic([30, 50, 30])
    }
  }

  return (
    <Button
      onClick={handleClick}
      disabled={state === "saving"}
      className={cn(
        "min-h-11 transition-transform duration-150 ease-[cubic-bezier(0.23,1,0.32,1)]",
        "motion-safe:active:scale-[0.97]",
        state === "error" && "text-destructive"
      )}
    >
      {state === "saved" && <CheckIcon aria-hidden="true" />}
      {state === "saving" ? "Saving" : state === "saved" ? "Saved" : state === "error" ? "Retry save" : "Save"}
    </Button>
  )
}
```

**HTML/CSS.**

```html
<button class="press" type="button" id="save">Save</button>
<style>
  .press { min-height: 44px; transition: transform 150ms cubic-bezier(0.23, 1, 0.32, 1); }
  @media (prefers-reduced-motion: no-preference) { .press:active { transform: scale(0.97); } }
</style>
<script>
  document.getElementById("save").addEventListener("click", () => {
    if ("vibrate" in navigator) navigator.vibrate(12);
  });
</script>
```

**States.** hover; pressed (scaled); released (springs back with ease-out); focus-visible; saving (disabled); saved (icon, one pulse on Android); error (destructive text, double pulse on Android); reduced motion (no scale); iOS and desktop (no vibration, nothing breaks).

**Source.**
- docs/research/design-knowledge.md §6.2 Respond at the speed of the hand
- https://developer.mozilla.org/en-US/docs/Web/API/Navigator/vibrate
- https://github.com/mdn/browser-compat-data/blob/main/api/Navigator.json
- https://emilkowal.ski/ui/7-practical-animation-tips
- https://github.com/emilkowalski/skills

## Dimmed backdrop behind modals

**What and why.** A modal blocks the page, and the backdrop says so: the dimmed page is visibly out of reach, and the dialog is the only lit surface. shadcn's Dialog, AlertDialog and Sheet render the backdrop for you as `DialogOverlay` (and the same overlay in the other two); tune its strength in your copy of the component instead of adding another layer.

**Numbers.**
- Current shadcn (new styles): `bg-black/10` with `backdrop-blur-xs` where supported. The older new-york style used `bg-black/50`.
- Dim more (40 to 60 % black) for a task that needs full attention, a busy or colourful page behind, and dark themes, where 10 % black barely shows.
- Dim less (10 to 20 %) when the end user needs to read the page behind the dialog, for small confirmations, and for side sheets.
- Fade 150 to 200 ms on open, about 100 ms on close.

**Not when.** No backdrop for non-modal surfaces (popover, dropdown, tooltip, toast): dimming says "the page is blocked", which they are not. Do not stack a second overlay for nested dialogs; replace the content instead. Heavy blur on a large page is costly on low-end phones.

**shadcn.** Edit the overlay in `components/ui/dialog.tsx` (and the matching ones in `alert-dialog.tsx` and `sheet.tsx`):

```tsx
"use client"
// npx shadcn@latest add dialog
// components/ui/dialog.tsx: only DialogOverlay changes; the rest of the file stays as the CLI wrote it.
import * as React from "react"
import { Dialog as DialogPrimitive } from "radix-ui"
import { cn } from "@/lib/utils"

function DialogOverlay({
  className,
  ...props
}: React.ComponentProps<typeof DialogPrimitive.Overlay>) {
  return (
    <DialogPrimitive.Overlay
      data-slot="dialog-overlay"
      className={cn(
        "fixed inset-0 z-50 bg-black/40 dark:bg-black/60",
        "supports-backdrop-filter:backdrop-blur-xs",
        "duration-200 data-[state=open]:animate-in data-[state=open]:fade-in-0",
        "data-[state=closed]:animate-out data-[state=closed]:fade-out-0 data-[state=closed]:duration-100",
        "motion-reduce:animate-none!",
        className
      )}
      {...props}
    />
  )
}

export { DialogOverlay }
```

**HTML/CSS.**

```html
<dialog id="d"><p>Edit profile</p><form method="dialog"><button>Close</button></form></dialog>
<button type="button" onclick="document.getElementById('d').showModal()">Edit</button>
<style>
  /* Closed: transparent. The discrete display and overlay transitions keep the dialog in the top layer while it fades out. */
  dialog, dialog::backdrop { opacity: 0; transition: opacity 100ms ease-in, display 100ms allow-discrete, overlay 100ms allow-discrete; }
  dialog[open], dialog[open]::backdrop { opacity: 1; transition-duration: 200ms; transition-timing-function: ease-out; }
  /* The values the open state starts from, so the fade in runs on the first frame. */
  @starting-style { dialog[open], dialog[open]::backdrop { opacity: 0; } }
  dialog::backdrop { background: rgb(0 0 0 / .4); }
  @media (prefers-color-scheme: dark) { dialog::backdrop { background: rgb(0 0 0 / .6); } }
  @supports (backdrop-filter: blur(4px)) { dialog::backdrop { backdrop-filter: blur(4px); } }
  @media (prefers-reduced-motion: reduce) { dialog, dialog::backdrop { transition: none; } }
</style>
```

**States.** open (backdrop fades in with the dialog); closing (fades out faster); light and dark theme; busy page behind; reduced motion (appears without a fade); Escape closes Dialog and Sheet, and the backdrop click closes them too.

**Source.**
- https://ui.shadcn.com/docs/components/radix/dialog
- https://www.radix-ui.com/primitives/docs/components/dialog
- https://developer.mozilla.org/en-US/docs/Web/CSS/::backdrop
- https://www.nngroup.com/articles/modal-nonmodal-dialog/

## Origin-aware popovers and menus

**What and why.** A popover, menu or tooltip should grow out of the control that opened it, not out of its own centre. The motion ties the surface to its trigger, so the end user sees at once what it belongs to. Radix computes the right origin for every side and alignment and exposes it as a CSS variable on the content: `--radix-popover-content-transform-origin`, `--radix-dropdown-menu-content-transform-origin`, `--radix-tooltip-content-transform-origin`, `--radix-hover-card-content-transform-origin` (and the same for ContextMenu, Menubar and Select).

**Numbers.** Scale from 0.95 with a fade; 150 to 200 ms in, 100 to 150 ms out; strong ease-out `cubic-bezier(0.23, 1, 0.32, 1)`; slide 8 px away from the side it opens on (shadcn's `slide-in-from-top-2` and siblings).

**Not when.** Not for centred modals: a dialog has no anchor and scales from its own centre. Not for content that replaces the page, such as a full-screen sheet on mobile. Keep the scale subtle: from 0 or 0.5 looks like a zoom effect, not an origin.

**shadcn.** Current shadcn already writes `origin-(--radix-*-content-transform-origin)` into `components/ui/popover.tsx`, `dropdown-menu.tsx`, `tooltip.tsx` and `hover-card.tsx`. Check that your copies have it; on an older copy, add it through `className` as below.

```tsx
"use client"
// npx shadcn@latest add dropdown-menu button
import { MoreHorizontalIcon } from "lucide-react"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"

export function MessageMenu({
  onReply,
  onCopy,
  onDelete,
}: {
  onReply: () => void
  onCopy: () => void
  onDelete: () => void
}) {
  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button variant="ghost" size="icon" aria-label="Message actions" className="size-11 md:size-8">
          <MoreHorizontalIcon aria-hidden="true" />
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent
        align="end"
        sideOffset={4}
        className="origin-(--radix-dropdown-menu-content-transform-origin) duration-150 ease-[cubic-bezier(0.23,1,0.32,1)] motion-reduce:animate-none!"
      >
        <DropdownMenuItem onSelect={onReply}>Reply</DropdownMenuItem>
        <DropdownMenuItem onSelect={onCopy}>Copy text</DropdownMenuItem>
        <DropdownMenuSeparator />
        <DropdownMenuItem variant="destructive" onSelect={onDelete}>
          Delete message
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  )
}
```

For a Popover use `origin-(--radix-popover-content-transform-origin)`; for a Tooltip, `origin-(--radix-tooltip-content-transform-origin)`.

**HTML/CSS.**

```html
<div class="anchor">
  <button id="t" type="button" aria-expanded="false" aria-controls="m">Actions</button>
  <div id="m" class="menu" hidden>Reply</div>
</div>
<style>
  .anchor { position: relative; display: inline-block; }
  .menu { position: absolute; right: 0; top: calc(100% + 4px); transform-origin: top right;
    transition: transform 150ms cubic-bezier(0.23, 1, 0.32, 1), opacity 150ms; }
  .menu[data-side="top"] { top: auto; bottom: calc(100% + 4px); transform-origin: bottom right; }
  /* The values the menu starts from on the first frame it is shown. */
  @starting-style { .menu:not([hidden]) { transform: scale(0.95); opacity: 0; } }
  @media (prefers-reduced-motion: reduce) { .menu { transition: none; } }
</style>
<script>
  const t = document.getElementById("t"), m = document.getElementById("m");
  t.addEventListener("click", () => {
    const open = m.hidden;
    m.hidden = !open; t.setAttribute("aria-expanded", String(open));
    if (open) {
      // Flip above when there is no room below. Set before the first paint, so the scale grows from the right edge.
      const room = m.offsetHeight + 4, r = t.getBoundingClientRect();
      m.dataset.side = innerHeight - r.bottom < room && r.top > room ? "top" : "bottom";
    }
  });
</script>
```

**States.** opens below (grows down from the trigger); flips above near the bottom of the viewport (grows up); aligned start and end; closing; reduced motion (appears without scale); keyboard open with Enter, Space and arrow keys; focus returns to the trigger on close.

**Source.**
- docs/research/design-knowledge.md §6.5 Open menus, popovers and sheets near their trigger
- https://www.radix-ui.com/primitives/docs/components/popover
- https://www.radix-ui.com/primitives/docs/components/dropdown-menu
- https://www.radix-ui.com/primitives/docs/components/tooltip
- https://ui.shadcn.com/docs/components/radix/dropdown-menu
- https://emilkowal.ski/ui/7-practical-animation-tips

## The strong ease-out curve

**What and why.** Interface motion should start fast and settle slowly: the end user sees a response the moment they act, and the element lands softly. CSS's built-in `ease-out` is too weak to feel this way; a stronger curve does. When an element already on screen moves or morphs from one place to another, an ease-in-out reads as natural acceleration and braking.

**Numbers.**
- Strong ease-out (enter, exit, press, hover): `cubic-bezier(0.23, 1, 0.32, 1)`.
- Strong ease-in-out (on-screen movement, a tab indicator sliding, a list reordering): `cubic-bezier(0.77, 0, 0.175, 1)`.
- Durations: press 100 to 160 ms; tooltip and small popover 125 to 200 ms; dropdown 150 to 250 ms; modal and drawer 200 to 500 ms; keep most interface motion under 300 ms.
- Never ease-in for interface motion: it delays the start, the moment the end user is watching.

**Not when.** No animation on actions repeated many times a day from the keyboard (a command palette, list navigation). Do not apply one curve to everything; pick by what changes. Springs (Motion) suit drag and gestures, where the motion must keep the finger's velocity.

**shadcn.** Register the curves once in `app/globals.css`, then use them as `ease-out-strong` and `ease-in-out-strong`:

```css
@theme {
  --ease-out-strong: cubic-bezier(0.23, 1, 0.32, 1);
  --ease-in-out-strong: cubic-bezier(0.77, 0, 0.175, 1);
}
```

```tsx
"use client"
// npx shadcn@latest add button
import { useState } from "react"
import { AnimatePresence, motion, useReducedMotion } from "motion/react"
import { Button } from "@/components/ui/button"

const easeOut = [0.23, 1, 0.32, 1] as const
const easeInOut = [0.77, 0, 0.175, 1] as const
const tabs = ["Day", "Week", "Month"] as const

export function RangeSwitch() {
  const [active, setActive] = useState<(typeof tabs)[number]>("Week")
  const [showHint, setShowHint] = useState(true)
  const reduce = useReducedMotion()

  return (
    <div className="flex flex-col gap-2">
      <div role="group" aria-label="Range" className="relative flex rounded-lg bg-muted p-1">
        {tabs.map((tab) => (
          <button
            key={tab}
            aria-pressed={active === tab}
            onClick={() => setActive(tab)}
            className="relative min-h-11 flex-1 rounded-md px-3 text-sm outline-none focus-visible:ring-3 focus-visible:ring-ring/50 md:min-h-8"
          >
            {active === tab && (
              <motion.span
                layoutId="range-pill"
                className="absolute inset-0 rounded-md bg-background shadow-sm"
                transition={{ duration: reduce ? 0 : 0.3, ease: easeInOut }}
              />
            )}
            <span className="relative">{tab}</span>
          </button>
        ))}
      </div>
      <AnimatePresence>
        {showHint && (
          <motion.p
            initial={{ opacity: 0, y: reduce ? 0 : -4 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, transition: { duration: reduce ? 0 : 0.12 } }}
            transition={{ duration: reduce ? 0 : 0.2, ease: easeOut }}
            className="flex items-center gap-2 text-sm text-muted-foreground"
          >
            Totals follow the range you pick.
            <Button variant="link" size="sm" onClick={() => setShowHint(false)}>
              Got it
            </Button>
          </motion.p>
        )}
      </AnimatePresence>
    </div>
  )
}
```

**HTML/CSS.**

```css
:root {
  --ease-out-strong: cubic-bezier(0.23, 1, 0.32, 1);
  --ease-in-out-strong: cubic-bezier(0.77, 0, 0.175, 1);
}
.toast-enter { animation: rise 200ms var(--ease-out-strong); }
.indicator { transition: transform 300ms var(--ease-in-out-strong); }
@keyframes rise { from { opacity: 0; transform: translateY(8px); } }
@media (prefers-reduced-motion: reduce) {
  .toast-enter { animation: none; }
  .indicator { transition: none; }
}
```

**States.** tab change (pill slides with ease-in-out); hint enters (ease-out) and exits (shorter); rapid clicks between tabs (no queueing, the pill retargets); keyboard focus-visible; reduced motion (instant changes).

**Source.**
- docs/research/design-knowledge.md §5.4 Choose easing for the direction of travel
- https://github.com/emilkowalski/skills
- https://emilkowal.ski/ui/7-practical-animation-tips
- https://emilkowal.ski/ui/great-animations
- https://motion.dev/docs/react-use-reduced-motion
- https://tailwindcss.com/docs/transition-timing-function

## Optimistic updates

**What and why.** When an action almost always succeeds (send a message, like, rename, reorder), show the result at once and confirm it in the background. React's `useOptimistic` shows a temporary state while an Action runs and drops it when the Action ends, so a failure rolls back on its own; the code only has to tell the end user what happened and offer a retry.

**Numbers.** The optimistic state renders in the same frame as the input (under 100 ms). Mark pending items subtly (for example 70 % opacity or a small "Sending" label). The failure toast stays until dismissed or at least 6 s, and carries a Retry action.

**Not when.** Not for payments, irreversible actions, or anything that often fails validation on the server (a username that may be taken). Not when the server decides the result (a price, a generated ID the end user must copy). Never hide the failure: a silent rollback looks like data loss.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add button input sonner
import { startTransition, useOptimistic, useState } from "react"
import { toast } from "sonner"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { cn } from "@/lib/utils"

type Message = { id: string; text: string; pending?: boolean }

export function MessageThread({
  initial,
  send,
}: {
  initial: Message[]
  send: (text: string) => Promise<Message>
}) {
  const [messages, setMessages] = useState(initial)
  const [shown, addOptimistic] = useOptimistic(
    messages,
    (state: Message[], draft: Message) => state.concat(draft)
  )

  async function sendText(text: string) {
    addOptimistic({ id: crypto.randomUUID(), text, pending: true })
    try {
      const saved = await send(text)
      startTransition(() => setMessages((current) => current.concat(saved)))
    } catch {
      toast.error("Message not sent", {
        description: text,
        duration: Infinity,
        action: { label: "Retry", onClick: () => startTransition(() => sendText(text)) },
      })
    }
  }

  async function formAction(formData: FormData) {
    const text = String(formData.get("text") ?? "").trim()
    if (text) await sendText(text)
  }

  return (
    <div className="flex flex-col gap-3">
      <ul className="flex flex-col gap-2" aria-live="polite">
        {shown.map((m) => (
          <li key={m.id} className={cn("rounded-lg bg-muted px-3 py-2 text-sm", m.pending && "opacity-70")}>
            {m.text}
            {m.pending && <span className="ml-2 text-xs text-muted-foreground">Sending</span>}
          </li>
        ))}
      </ul>
      <form action={formAction} className="flex gap-2">
        <Input name="text" aria-label="Message" autoComplete="off" placeholder="Write a message…" />
        <Button type="submit">Send</Button>
      </form>
    </div>
  )
}
```

The `<Toaster />` from `@/components/ui/sonner` must be mounted once in the root layout.

**HTML/CSS.** React only.

**Next.js.** `send` can be a Server Function passed from a Server Component. Keep it in its own file:

```ts
"use server"
import { revalidatePath } from "next/cache"

export async function sendMessage(text: string) {
  if (text.length > 2000) throw new Error("Too long")
  const saved = { id: crypto.randomUUID(), text }
  revalidatePath("/chat")
  return saved
}
```

Then render `<MessageThread initial={messages} send={sendMessage} />` from the page.

**States.** idle; pending (item shown at once, dimmed, "Sending"); confirmed (dims off, server ID replaces the temporary one); failed (item disappears, error toast with the text and Retry); retry pending; several sends in a row on a slow connection (all show, in order).

**Source.**
- docs/research/design-knowledge.md §7.9 Response-time limits
- https://react.dev/reference/react/useOptimistic
- https://react.dev/reference/react-dom/components/form
- https://vercel.com/design/guidelines
- https://ui.shadcn.com/docs/components/radix/sonner

## Skeletons shaped like the content

**What and why.** While content loads, show grey blocks in the exact shape and size of what is coming: the avatar circle, the title line, the two lines of text. The end user reads the layout before the data arrives, and nothing jumps when it does. A generic spinner in the middle of a blank area says only "wait".

**Numbers.**
- Same box sizes as the loaded content, so layout shift stays at 0.
- Show after 150 to 300 ms; keep at least 300 to 500 ms once shown.
- Vary line widths (100 %, 80 %, 60 %) so it reads as text, not a table of bars.
- shadcn's `Skeleton` pulses with `animate-pulse` (2 s cycle).

**Not when.** Not for loads under about 300 ms (a flash of grey is worse than nothing). Not when the shape is unknown, and not for a whole page of skeletons that will turn into an empty state; show the empty state instead. Not for actions (saving, sending): those use a pending state on the control.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add skeleton avatar
import { Skeleton } from "@/components/ui/skeleton"
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar"

type Member = { id: string; name: string; email: string; image?: string }

function MemberRowSkeleton() {
  return (
    <li className="flex h-14 items-center gap-3">
      <Skeleton className="size-10 rounded-full motion-reduce:animate-none" />
      <div className="flex flex-1 flex-col gap-1.5">
        <Skeleton className="h-4 w-2/5 motion-reduce:animate-none" />
        <Skeleton className="h-3.5 w-3/5 motion-reduce:animate-none" />
      </div>
    </li>
  )
}

export function MemberList({ members }: { members: Member[] | null }) {
  const loading = members === null
  return (
    <ul
      aria-busy={loading}
      aria-label={loading ? "Loading members" : "Members"}
      className="flex flex-col divide-y divide-border"
    >
      {loading
        ? [0, 1, 2, 3].map((i) => <MemberRowSkeleton key={i} />)
        : members.map((m) => (
            <li key={m.id} className="flex h-14 items-center gap-3">
              <Avatar className="size-10">
                {m.image && <AvatarImage src={m.image} alt="" />}
                <AvatarFallback>{m.name.slice(0, 1)}</AvatarFallback>
              </Avatar>
              <div className="flex min-w-0 flex-1 flex-col">
                <span className="truncate text-sm font-medium">{m.name}</span>
                <span className="truncate text-sm text-muted-foreground">{m.email}</span>
              </div>
            </li>
          ))}
    </ul>
  )
}
```

**HTML/CSS.**

```html
<li class="row" aria-hidden="true"><span class="sk circle"></span><span class="lines"><span class="sk w40"></span><span class="sk w60"></span></span></li>
<style>
  .row { display: flex; align-items: center; gap: 12px; height: 56px; }
  .lines { display: flex; flex: 1; flex-direction: column; gap: 6px; }
  .sk { display: block; height: 14px; border-radius: 6px; background: var(--muted); animation: pulse 2s ease-in-out infinite; }
  .circle { width: 40px; height: 40px; border-radius: 50%; }
  .w40 { width: 40%; height: 16px; } .w60 { width: 60%; }
  @keyframes pulse { 50% { opacity: .5; } }
  @media (prefers-reduced-motion: reduce) { .sk { animation: none; } }
</style>
```

**Next.js.** A `loading.tsx` next to `page.tsx` is the route's Suspense fallback; render the same skeleton there, or wrap only the slow part in `<Suspense fallback={<MemberList members={null} />}>` so the rest of the page streams first.

**States.** loading (skeleton rows, `aria-busy`, a screen-reader label); loaded (rows replace skeletons with no shift); loaded but empty (the empty state, not skeletons); slow network; reduced motion (static blocks); narrow width (lines truncate, heights unchanged).

**Source.**
- docs/research/design-knowledge.md §7.9 Response-time limits
- https://www.nngroup.com/articles/skeleton-screens/
- https://ui.shadcn.com/docs/components/radix/skeleton
- https://vercel.com/design/guidelines
- https://nextjs.org/docs/app/api-reference/file-conventions/loading

## Designed empty states

**What and why.** An empty list is a screen in its own right. It says why it is empty and what to do next, with one primary action. The causes differ, so the screens differ: first use (nothing created yet), no results (a search or filter excluded everything), cleared (all done), and failed to load (an error, not emptiness).

**Numbers.** One heading, one sentence, at most one primary and one secondary action. Content centred in the area the list would fill, with the action reachable without scrolling on a phone.

**Not when.** Do not show an empty state while data is still loading. Do not use a cheerful illustration for an error. Do not fill it with marketing copy or several competing buttons.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add empty button
import { FolderPlusIcon, SearchXIcon } from "lucide-react"
import { Button } from "@/components/ui/button"
import {
  Empty,
  EmptyContent,
  EmptyDescription,
  EmptyHeader,
  EmptyMedia,
  EmptyTitle,
} from "@/components/ui/empty"

type Reason = { kind: "first-use" } | { kind: "no-results"; query: string }

export function ProjectsEmpty({
  reason,
  onCreate,
  onClearSearch,
}: {
  reason: Reason
  onCreate: () => void
  onClearSearch: () => void
}) {
  const noResults = reason.kind === "no-results"
  return (
    <Empty className="border border-dashed border-border">
      <EmptyHeader>
        <EmptyMedia variant="icon">
          {noResults ? <SearchXIcon aria-hidden="true" /> : <FolderPlusIcon aria-hidden="true" />}
        </EmptyMedia>
        <EmptyTitle>{noResults ? `No projects match “${reason.query}”` : "No projects yet"}</EmptyTitle>
        <EmptyDescription>
          {noResults
            ? "Check the spelling or search for part of the name."
            : "Projects hold your boards and files. Create one to get started."}
        </EmptyDescription>
      </EmptyHeader>
      <EmptyContent>
        {noResults ? (
          <Button variant="outline" onClick={onClearSearch}>
            Clear search
          </Button>
        ) : (
          <Button onClick={onCreate}>Create project</Button>
        )}
      </EmptyContent>
    </Empty>
  )
}
```

**HTML/CSS.**

```html
<section class="empty" aria-labelledby="empty-title">
  <h2 id="empty-title">No projects yet</h2>
  <p>Projects hold your boards and files. Create one to get started.</p>
  <button type="button">Create project</button>
</section>
<style>
  .empty { display: grid; place-items: center; gap: 8px; min-height: 240px; padding: 24px; text-align: center;
           border: 1px dashed var(--border); border-radius: 12px; }
  .empty p { max-width: 36ch; color: var(--muted-foreground); }
</style>
```

**States.** first use; no results for a search (query echoed back, clear action); no results for filters; all done; load failed (error message and retry, never this component); narrow width (text wraps, button full width if needed); keyboard reaches the action.

**Source.**
- docs/research/design-knowledge.md §3.7 Design for real content at its extremes
- https://www.nngroup.com/articles/empty-state-interface-design/
- https://ui.shadcn.com/docs/components/radix/empty

## Visible focus

**What and why.** Keyboard and switch-access end users steer by the focus indicator; without it they are lost. Show a clear ring on `:focus-visible` (keyboard focus), not on every mouse click, and make sure sticky headers and footers never cover the focused element.

**Numbers.**
- WCAG 2.4.7 Focus Visible (AA): an indicator must exist. WCAG 2.4.11 Focus Not Obscured (AA): the focused element is not fully hidden by other content.
- WCAG 2.4.13 Focus Appearance (AAA) as the target: an outline at least 2 px thick around the element, with 3:1 contrast between focused and unfocused pixels.
- shadcn's ring: `focus-visible:ring-3 focus-visible:ring-ring/50` plus `focus-visible:border-ring`.
- `scroll-margin` at least the height of the sticky header (for example 64 px).

**Not when.** Never `outline-none` without a replacement. Do not show the ring on mouse click (`:focus`); do not animate the ring in a way that delays it.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add card
import Link from "next/link"
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"

type Doc = { id: string; title: string; updated: string }

export function DocGrid({ docs }: { docs: Doc[] }) {
  return (
    <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
      {docs.map((doc) => (
        <li key={doc.id}>
          <Link
            href={`/docs/${doc.id}`}
            className="block scroll-mt-20 rounded-xl outline-none focus-visible:ring-3 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background"
          >
            <Card className="h-full transition-colors hover:bg-muted/50">
              <CardHeader>
                <CardTitle>{doc.title}</CardTitle>
                <CardDescription>Updated {doc.updated}</CardDescription>
              </CardHeader>
            </Card>
          </Link>
        </li>
      ))}
    </ul>
  )
}
```

**HTML/CSS.**

```css
:where(a, button, input, select, textarea, [tabindex]):focus { outline: none; }
:where(a, button, input, select, textarea, [tabindex]):focus-visible {
  outline: 2px solid var(--ring);
  outline-offset: 2px;
}
:where(a, button, input, select, textarea, [tabindex]) { scroll-margin-block: 80px; }
```

**States.** mouse click (no ring); Tab (ring); Shift+Tab; focus under a sticky header (scrolls clear of it); light and dark theme (ring contrast at least 3:1 on both); high-contrast mode (outline still drawn).

**Source.**
- docs/research/design-knowledge.md §9.3 Keep focus visible and never hidden
- https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html
- https://www.w3.org/WAI/WCAG22/Understanding/focus-appearance.html
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Selectors/:focus-visible
- https://vercel.com/design/guidelines

## Contextual help

**What and why.** An info icon beside a field, setting, number or column explains it in place, so the end user does not leave the task to look it up. It opens on hover after a short delay, opens at once when moving from one icon to the next, opens on tap on touch screens, and opens on keyboard focus. A plain sentence goes in a Tooltip; anything with a link, a button or more than a line or two goes in a HoverCard or Popover the end user can move into and read.

**Numbers.**
- Radix defaults: Tooltip `delayDuration` 700 ms, provider `skipDelayDuration` 300 ms. shadcn's `TooltipProvider` sets `delayDuration` to 0, so set it yourself: 300 to 500 ms delay, 300 ms skip window.
- HoverCard: `openDelay` 700 ms and `closeDelay` 300 ms by default; 400 ms and 200 ms suit help content.
- Icon 16 to 20 px, hit area at least 44 by 44 px on touch (24 by 24 px minimum per WCAG 2.5.8).
- Tooltip text: one sentence, at most about 80 characters, `max-w-64`.

**Not when.** Information needed to finish the task (a format rule, a required value, a consequence) is never only in a tooltip: it goes in help text that is always visible. No tooltip that repeats the visible label. No tooltip on a disabled control without a wrapper (it receives no events). Radix Tooltip ignores touch and closes on click, so a plain shadcn Tooltip never opens on a phone; the example below handles that.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add tooltip popover button
import { useState } from "react"
import { InfoIcon } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover"
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from "@/components/ui/tooltip"

const iconButton =
  "relative inline-flex size-5 items-center justify-center rounded-full text-muted-foreground outline-none hover:text-foreground focus-visible:ring-3 focus-visible:ring-ring/50 after:absolute after:-inset-3 after:content-['']"

export function InfoTip({ label, text }: { label: string; text: string }) {
  const [open, setOpen] = useState(false)
  return (
    <Tooltip open={open} onOpenChange={setOpen}>
      <TooltipTrigger asChild>
        <button
          type="button"
          aria-label={label}
          className={iconButton}
          onClick={(event) => {
            event.preventDefault() // skips Radix's close-on-click, so a tap opens it
            setOpen(true)
          }}
        >
          <InfoIcon className="size-4" aria-hidden="true" />
        </button>
      </TooltipTrigger>
      <TooltipContent className="max-w-64">{text}</TooltipContent>
    </Tooltip>
  )
}

export function InfoPopover({ label, title, body, href }: { label: string; title: string; body: string; href: string }) {
  return (
    <Popover>
      <PopoverTrigger asChild>
        <button type="button" aria-label={label} className={iconButton}>
          <InfoIcon className="size-4" aria-hidden="true" />
        </button>
      </PopoverTrigger>
      <PopoverContent className="w-72 text-sm">
        <p className="font-medium">{title}</p>
        <p className="text-muted-foreground">{body}</p>
        <Button asChild variant="link" className="h-auto p-0">
          <a href={href}>Read the full guide</a>
        </Button>
      </PopoverContent>
    </Popover>
  )
}

export function BillingHelp() {
  return (
    <TooltipProvider delayDuration={400} skipDelayDuration={300}>
      <dl className="grid grid-cols-[auto_1fr] items-center gap-x-2 gap-y-3 text-sm">
        <dt className="flex items-center gap-1">Seats <InfoTip label="About seats" text="Each active member uses one seat." /></dt>
        <dd className="tabular-nums">12</dd>
        <dt className="flex items-center gap-1">Proration <InfoPopover label="About proration" title="How proration works" body="Changes mid-cycle are charged for the days left in the cycle." href="/help/proration" /></dt>
        <dd>On</dd>
      </dl>
    </TooltipProvider>
  )
}
```

For richer help that should open on hover with a mouse, `HoverCard` (with `openDelay={400}` and `closeDelay={200}`) works too, but Radix HoverCard also ignores touch, so pair it with a Popover on touch screens or use a Popover alone.

**HTML/CSS.**

```html
<span class="tip">
  <button type="button" aria-describedby="seats-tip" aria-label="About seats">i</button>
  <span role="tooltip" id="seats-tip">Each active member uses one seat.</span>
</span>
<style>
  .tip { position: relative; }
  .tip button { width: 20px; height: 20px; border-radius: 50%; position: relative; }
  .tip button::after { content: ""; position: absolute; inset: -12px; }
  [role="tooltip"] { position: absolute; bottom: calc(100% + 6px); left: 50%; translate: -50% 0; max-width: 16rem;
                     opacity: 0; pointer-events: none; transition: opacity 150ms ease-out 0ms; }
  .tip:hover [role="tooltip"] { opacity: 1; transition-delay: 400ms; }
  .tip:focus-within [role="tooltip"], .tip.open [role="tooltip"] { opacity: 1; transition-delay: 0ms; }
  @media (prefers-reduced-motion: reduce) { [role="tooltip"] { transition: none; } }
</style>
<script>
  document.querySelectorAll(".tip button").forEach((b) =>
    b.addEventListener("click", () => b.parentElement.classList.toggle("open")));
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") document.querySelectorAll(".tip.open").forEach((t) => t.classList.remove("open"));
  });
</script>
```

**States.** hover (opens after 400 ms); moving to the next icon within 300 ms (opens at once); pointer leaves (closes); keyboard focus (opens at once); Escape (closes, WCAG 1.4.13); tap on touch (opens; tap elsewhere closes); popover with a link (focus moves into it, Escape returns focus to the icon); near a viewport edge (flips side); reduced motion (no animation).

**Source.**
- https://www.radix-ui.com/primitives/docs/components/tooltip
- https://www.radix-ui.com/primitives/docs/components/hover-card
- https://ui.shadcn.com/docs/components/radix/tooltip
- https://www.nngroup.com/articles/tooltip-guidelines/
- https://www.w3.org/WAI/WCAG22/Understanding/content-on-hover-or-focus.html
- https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html

## Destructive actions, tier 1: reversible, with undo

**What and why.** When an action can be taken back (archive, move to trash, hide, remove from a list), do it at once and offer Undo in a toast. No modal: a confirmation on every routine action trains the end user to click through it, while Undo protects against the mistake without slowing the common case.

**Numbers.** The undo toast stays 6 to 8 s (Sonner's default is 4 s, too short to read and react); Sonner pauses the timer while the pointer is over the toasts and while the tab is hidden. The item leaves the list at once; Undo restores it in the same position. Alt+T moves focus to the toasts (Sonner's default hotkey).

**Not when.** Not when the action cannot be reversed, or when its effect leaves the product before Undo could stop it (an email that is already sent, a payment): use tier 2 or 3. Not for bulk actions over many items where restoring is unreliable.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add button sonner
import { useState } from "react"
import { toast } from "sonner"
import { Button } from "@/components/ui/button"

type Item = { id: string; title: string; order: number } // order: a stable sort key, such as the position or creation time

function insertInOrder(list: Item[], item: Item) {
  if (list.some((i) => i.id === item.id)) return list
  const at = list.findIndex((i) => i.order > item.order)
  return at === -1 ? [...list, item] : list.toSpliced(at, 0, item)
}

export function ArchivableList({
  initial,
  archive,
  unarchive,
}: {
  initial: Item[]
  archive: (id: string) => Promise<void>
  unarchive: (id: string) => Promise<void>
}) {
  const [items, setItems] = useState(initial)

  async function undo(item: Item) {
    setItems((current) => insertInOrder(current, item))
    try {
      await unarchive(item.id)
    } catch {
      setItems((current) => current.filter((i) => i.id !== item.id))
      toast.error(`Could not restore “${item.title}”. It is still archived.`)
    }
  }

  async function handleArchive(item: Item) {
    setItems((current) => current.filter((i) => i.id !== item.id))
    try {
      await archive(item.id)
      toast(`Archived “${item.title}”`, {
        duration: 7000,
        action: { label: "Undo", onClick: () => void undo(item) },
      })
    } catch {
      setItems((current) => insertInOrder(current, item))
      toast.error(`Could not archive “${item.title}”`)
    }
  }

  return (
    <ul className="flex flex-col divide-y divide-border">
      {items.map((item) => (
        <li key={item.id} className="flex min-h-12 items-center justify-between gap-2">
          <span className="truncate text-sm">{item.title}</span>
          <Button variant="ghost" size="sm" className="min-h-11 md:min-h-8" onClick={() => handleArchive(item)}>
            Archive
          </Button>
        </li>
      ))}
    </ul>
  )
}
```

`Array.prototype.toSpliced` needs the `ES2023` or `esnext` lib in `tsconfig.json`; the `tsconfig.json` that create-next-app writes lists `esnext`.

**HTML/CSS.** React only (the toast and undo logic are script; any toast library with an action button works the same way).

**States.** idle; archived (item gone, toast with Undo); hover over the toast (timer paused); Undo (item back in its place by sort key, even after other items were archived; toast closes); undo failed (item removed again, error toast); toast expired (archive stays); archive failed (item back, error toast); keyboard (Alt+T focuses the toast, Tab reaches Undo).

**Source.**
- docs/research/design-knowledge.md §7.3 End user control, forgiveness and undo
- https://www.nngroup.com/articles/confirmation-dialog/
- https://sonner.emilkowal.ski/toast
- https://ui.shadcn.com/docs/components/radix/sonner
- https://vercel.com/design/guidelines

## Destructive actions, tier 2: confirm in an AlertDialog

**What and why.** For actions that destroy something recoverable, or that interrupt the end user (log out, delete an item that can be restored, discard a draft, leave a team), ask once in an AlertDialog. The dialog names what will happen; cancel and confirm sit on opposite sides so a click aimed at one never lands on the other; the confirm button names the action and its object and looks destructive; focus starts on Cancel so Enter does not confirm; Escape and a click on the backdrop cancel.

**Numbers.** Title as a question that names the action ("Discard this draft?"); description of one or two sentences on the consequence; confirm label of two to four words (verb plus object). Buttons at least 44 px tall on touch. Footer: buttons at opposite ends from `sm` up, stacked full width below it.

**Not when.** Not for reversible actions (tier 1). Not for permanent loss of something large (tier 3). Never "OK", "Yes" or "Continue" as the confirm label, and never "Are you sure?" with no consequence stated.

**shadcn.** Radix AlertDialog already moves focus to Cancel on open and closes on Escape. It deliberately ignores clicks on the backdrop; React events from the portal bubble to their React parent, so a wrapper can catch a click on the overlay and cancel.

```tsx
"use client"
// npx shadcn@latest add alert-dialog button
import { useState, type MouseEvent } from "react"
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog"
import { Button } from "@/components/ui/button"

export function LeaveTeam({ team, leave }: { team: string; leave: () => Promise<void> }) {
  const [open, setOpen] = useState(false)
  const [working, setWorking] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function confirm(event: MouseEvent) {
    event.preventDefault() // keep the dialog open while working
    setWorking(true)
    setError(null)
    try {
      await leave()
      setOpen(false)
    } catch {
      setError("Could not leave the team. Try again.")
    } finally {
      setWorking(false)
    }
  }

  return (
    <div
      className="contents"
      onClick={(event) => {
        const target = event.target
        if (!working && target instanceof HTMLElement && target.dataset.slot === "alert-dialog-overlay") setOpen(false)
      }}
    >
      <AlertDialog open={open} onOpenChange={(next) => !working && setOpen(next)}>
        <AlertDialogTrigger asChild>
          <Button variant="outline">Leave team</Button>
        </AlertDialogTrigger>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Leave {team}?</AlertDialogTitle>
            <AlertDialogDescription>
              You lose access to its projects. An admin can invite you back.
            </AlertDialogDescription>
          </AlertDialogHeader>
          {error && <p role="alert" className="text-sm text-destructive">{error}</p>}
          <AlertDialogFooter className="sm:justify-between">
            <AlertDialogCancel disabled={working}>Stay in team</AlertDialogCancel>
            <AlertDialogAction variant="destructive" disabled={working} onClick={confirm}>
              {working ? "Leaving…" : `Leave ${team}`}
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  )
}
```

**HTML/CSS.**

```html
<button type="button" data-opens="leave">Leave team</button>

<dialog id="leave" role="alertdialog" aria-labelledby="leave-t" aria-describedby="leave-d">
  <h2 id="leave-t">Leave Design?</h2>
  <p id="leave-d">You lose access to its projects. An admin can invite you back.</p>
  <form method="dialog" class="footer">
    <button value="cancel" autofocus>Stay in team</button>
    <button value="confirm" class="destructive">Leave Design</button>
  </form>
</dialog>
<style>
  .footer { display: flex; justify-content: space-between; gap: 8px; }
  .footer button { min-height: 44px; }
  .destructive { background: var(--destructive); color: var(--primary-foreground); }
</style>
<script>
  const d = document.getElementById("leave");
  // A dialog keeps its last returnValue, so an Escape after an earlier confirm would read "confirm": clear it each time it opens.
  document.querySelectorAll('[data-opens="leave"]').forEach((b) => b.addEventListener("click", () => { d.returnValue = ""; d.showModal(); }));
  // A click on the dialog's own padding also targets the dialog, so cancel only when it lands outside its box.
  d.addEventListener("click", (e) => {
    if (e.target !== d) return;
    const r = d.getBoundingClientRect();
    const inside = e.clientX >= r.left && e.clientX <= r.right && e.clientY >= r.top && e.clientY <= r.bottom;
    if (!inside) d.close("cancel");
  });
  d.addEventListener("close", () => { if (d.returnValue === "confirm") { /* call the server */ } });
</script>
```

**States.** idle (trigger); open (focus on Cancel, Enter cancels); Tab to confirm; Escape (closes); backdrop click (closes); working (both buttons disabled, label "Leaving…", Escape and backdrop ignored); failed (inline error, dialog stays open); done (dialog closes, focus returns to the trigger or the next page); phone width (buttons stacked, full width).

**Source.**
- docs/research/design-knowledge.md §7.3 End user control, forgiveness and undo
- docs/research/design-knowledge.md §9.4 Move focus deliberately when things open and close
- https://www.radix-ui.com/primitives/docs/components/alert-dialog
- https://ui.shadcn.com/docs/components/radix/alert-dialog
- https://www.w3.org/WAI/ARIA/apg/patterns/alertdialog/
- https://www.nngroup.com/articles/confirmation-dialog/
- https://react.dev/reference/react-dom/createPortal

## Destructive actions, tier 3: type to confirm

**What and why.** For permanent loss (delete an account or a repository forever, wipe data, transfer ownership), make the end user type the object's name, as GitHub does before deleting a repository. Typing a name cannot happen by reflex, and it proves the end user knows which object is going. The modal says exactly what will be lost; the confirm button stays disabled until the text matches exactly; pasting works, but the field is never prefilled.

**Numbers.**
- Match is exact and case-sensitive, on the full string.
- Field: `autoComplete="off"`, `autoCapitalize="none"`, `autoCorrect="off"`, `spellCheck={false}` (phones otherwise capitalise the first letter and the match fails).
- Show "Does not match" only once the typed text can no longer become a match (it is not a prefix of the name).

**Not when.** Only for the rare, severe cases; used for ordinary deletes it becomes another reflex. Not when an undo or a grace period (for example a 30-day restore) is possible; then tier 1 or tier 2 is enough.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add alert-dialog button field input
import { useRef, useState, type FormEvent } from "react"
import {
  AlertDialog, AlertDialogCancel, AlertDialogContent, AlertDialogDescription,
  AlertDialogFooter, AlertDialogHeader, AlertDialogTitle, AlertDialogTrigger,
} from "@/components/ui/alert-dialog"
import { Button } from "@/components/ui/button"
import { Field, FieldDescription, FieldError, FieldLabel } from "@/components/ui/field"
import { Input } from "@/components/ui/input"

export function DeleteRepo({ name, files, remove }: { name: string; files: number; remove: () => Promise<void> }) {
  const [open, setOpen] = useState(false)
  const [typed, setTyped] = useState("")
  const [status, setStatus] = useState<"editing" | "working" | "failed">("editing")
  const inputRef = useRef<HTMLInputElement>(null)
  const match = typed === name
  const mismatch = typed.length > 0 && !name.startsWith(typed)
  const working = status === "working"

  async function submit(event: FormEvent) {
    event.preventDefault()
    if (!match || working) return
    setStatus("working")
    try {
      await remove()
      setOpen(false)
    } catch {
      setStatus("failed")
    }
  }

  return (
    <AlertDialog open={open} onOpenChange={(next) => { if (working) return; setOpen(next); setTyped(""); setStatus("editing") }}>
      <AlertDialogTrigger asChild><Button variant="destructive">Delete repository</Button></AlertDialogTrigger>
      <AlertDialogContent onOpenAutoFocus={(e) => { e.preventDefault(); inputRef.current?.focus() }}>
        <form onSubmit={submit} className="grid gap-4">
          <AlertDialogHeader>
            <AlertDialogTitle>Delete {name} permanently?</AlertDialogTitle>
            <AlertDialogDescription>
              This deletes {files} files, every issue and pull request, and all settings. It cannot be undone.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <Field data-invalid={mismatch}>
            <FieldLabel htmlFor="confirm-name">Type <strong className="font-mono">{name}</strong> to confirm</FieldLabel>
            <Input id="confirm-name" ref={inputRef} value={typed} onChange={(e) => setTyped(e.target.value)}
              disabled={working} aria-invalid={mismatch} autoComplete="off" autoCapitalize="none"
              autoCorrect="off" spellCheck={false} className="font-mono" />
            {mismatch ? <FieldError>Does not match the repository name.</FieldError>
              : <FieldDescription aria-live="polite">{match ? "Name matches." : "Pasting is fine."}</FieldDescription>}
            {status === "failed" && <FieldError>Deleting failed. Nothing was deleted; try again.</FieldError>}
          </Field>
          <AlertDialogFooter className="sm:justify-between">
            <AlertDialogCancel type="button" disabled={working}>Keep repository</AlertDialogCancel>
            <Button type="submit" variant="destructive" disabled={!match || working}>
              {working ? "Deleting…" : `Delete ${name}`}
            </Button>
          </AlertDialogFooter>
        </form>
      </AlertDialogContent>
    </AlertDialog>
  )
}
```

**HTML/CSS.**

```html
<dialog id="del" role="alertdialog" aria-labelledby="del-t" aria-describedby="del-d">
  <form id="del-form">
    <h2 id="del-t">Delete acme/site permanently?</h2>
    <p id="del-d">This deletes 1,204 files, every issue and pull request, and all settings. It cannot be undone.</p>
    <label for="del-in">Type <code>acme/site</code> to confirm</label>
    <input id="del-in" autofocus autocomplete="off" autocapitalize="none" autocorrect="off" spellcheck="false">
    <p id="del-msg" aria-live="polite"></p>
    <div class="footer">
      <button type="button" id="del-keep">Keep repository</button>
      <button type="submit" id="del-btn" class="destructive" disabled>Delete acme/site</button>
    </div>
  </form>
</dialog>
<style>
  .footer { display: flex; justify-content: space-between; gap: 8px; }
  .footer button { min-height: 44px; }
  .destructive { background: var(--destructive); color: var(--primary-foreground); }
  #del-msg[data-error] { color: var(--destructive); }
</style>
<script>
  const expected = "acme/site", del = document.getElementById("del"), form = document.getElementById("del-form");
  const input = document.getElementById("del-in"), keep = document.getElementById("del-keep");
  const btn = document.getElementById("del-btn"), msg = document.getElementById("del-msg");
  let working = false;
  function show(text, error) { msg.textContent = text; msg.toggleAttribute("data-error", error); input.setAttribute("aria-invalid", String(error)); }
  input.addEventListener("input", () => {
    btn.disabled = input.value !== expected;
    const mismatch = input.value !== "" && !expected.startsWith(input.value);
    show(mismatch ? "Does not match." : input.value === expected ? "Name matches." : "", mismatch);
  });
  form.addEventListener("submit", async (e) => {
    e.preventDefault(); // without this the form sends a GET and reloads the page
    if (working || input.value !== expected) return;
    working = true;
    input.disabled = keep.disabled = btn.disabled = true;
    btn.textContent = "Deleting…";
    show("", false);
    try {
      const res = await fetch("/api/repos/acme/site", { method: "DELETE" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      working = false;
      del.close();
      location.assign("/repositories?deleted=acme%2Fsite"); // the list page shows the confirmation toast
    } catch {
      working = false;
      input.disabled = keep.disabled = btn.disabled = false;
      btn.textContent = "Delete acme/site";
      show("Deleting failed. Nothing was deleted; try again.", true);
    }
  });
  keep.addEventListener("click", () => del.close());
  del.addEventListener("cancel", (e) => { if (working) e.preventDefault(); }); // Escape is ignored while working
  del.addEventListener("close", () => { input.value = ""; btn.disabled = true; show("", false); });
</script>
```

**States.**
- idle: field empty and focused, confirm disabled.
- typing: text is a prefix of the name, no error, confirm disabled.
- mismatch: text can no longer match, "Does not match" shown, field marked invalid, confirm disabled.
- match: exact text, "Name matches." announced, confirm enabled, Enter submits.
- working: field and both buttons disabled, label "Deleting…", Escape ignored.
- done: dialog closes and the app leaves the deleted object's page with a confirmation toast.
- failed: dialog stays open with the typed text kept, error shown, confirm enabled again.
- Also: paste of the exact name (match), paste with a different case (mismatch), Escape or Cancel at any point before working (closes and clears the field).

**Source.**
- docs/research/design-knowledge.md §7.3 End user control, forgiveness and undo
- https://docs.github.com/en/repositories/creating-and-managing-repositories/deleting-a-repository
- https://www.nngroup.com/articles/confirmation-dialog/
- https://www.radix-ui.com/primitives/docs/components/alert-dialog
- https://ui.shadcn.com/docs/components/radix/field
- https://vercel.com/design/guidelines
