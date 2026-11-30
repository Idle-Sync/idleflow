# Laws of UX

Written against: shadcn/ui (CLI 4.23, Radix variant, Tailwind CSS v4.3), React 19.3, Next.js 16.4 App Router, Motion 14.14 (`motion/react`). Last checked: 2026-11-30.

The laws and effects from psychology and engineering that interface decisions rest on, each turned into a practical rule. Where a law changes code, the section has an example; where it changes a decision rather than code, it has a **How to check** line a designer or reviewer can apply instead. The examples use shadcn's Radix variant; on the Base UI variant, `asChild` becomes the `render` prop.

## Fitts's law

**What and why.** The time to hit a target grows with the distance to it and shrinks with its size. Small, far targets are slow and error-prone, especially on touch. The practical rule: make the hit area bigger than the visible icon, put frequent targets near where the pointer or thumb already is, and keep destructive targets away from frequent ones.

**Numbers.**
- Movement time `MT = a + b · log2(D / W + 1)` (Shannon form): D is distance, W is target width along the motion.
- Hit area at least 44 × 44 CSS px on touch (WCAG 2.5.5 AAA, Apple HIG 44 pt; Material asks 48 dp). WCAG 2.5.8 AA minimum: 24 × 24 px, or 24 px of spacing.
- The visible icon can stay 16 to 20 px; extend the hit area with a pseudo-element.
- Leave at least 8 px between neighbouring hit areas so they never overlap.
- Screen edges and corners act as infinitely deep targets for a mouse.

**Not when.** Do not grow the hit area into a neighbour's, and do not enlarge the visible icon to fix the hit area (the layout gets heavy). Dangerous actions are the exception that should be harder to hit: smaller, farther, and confirmed.

**shadcn.** `size="icon-sm"` draws a 32 px button; a `before:` pseudo-element extends its hit area by 6 px on each side to 44 px without changing the layout.

```tsx
"use client"
// npx shadcn@latest add button tooltip
import { XIcon } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from "@/components/ui/tooltip"

export function CloseButton({ onClose }: { onClose: () => void }) {
  return (
    <TooltipProvider delayDuration={400}>
      <Tooltip>
        <TooltipTrigger asChild>
          <Button
            variant="ghost"
            size="icon-sm"
            aria-label="Close"
            onClick={onClose}
            className="relative before:absolute before:-inset-1.5 before:rounded-md"
          >
            <XIcon />
          </Button>
        </TooltipTrigger>
        <TooltipContent>Close</TooltipContent>
      </Tooltip>
    </TooltipProvider>
  )
}
```

The pseudo-element belongs to the button, so a press on it is a press on the button; `before:absolute` alone generates the pseudo-element in Tailwind v4.

**HTML/CSS.**

```html
<button class="icon-button" aria-label="Close"><svg width="16" height="16" aria-hidden="true"><path d="M3 3l10 10M13 3L3 13" stroke="currentColor"/></svg></button>
<style>
  .icon-button { position: relative; width: 32px; height: 32px; }
  .icon-button::before { content: ""; position: absolute; inset: -6px; } /* 44 x 44 hit area */
  .icon-button:focus-visible { outline: 2px solid; outline-offset: 2px; }
</style>
```

**States.**
- Hover and press just outside the visible button, inside the 44 px area.
- focus-visible ring on the button (not on the pseudo-element).
- Two icon buttons side by side: hit areas do not overlap.
- Phone width with touch.

**Source.**
- docs/research/design-knowledge.md §9.5 Make targets big enough, and offer alternatives to gestures
- https://lawsofux.com/fittss-law/
- https://www.nngroup.com/articles/fitts-law/
- https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html
- https://www.w3.org/WAI/WCAG22/Understanding/target-size-enhanced.html
- https://doi.org/10.1037/h0055392 (Fitts, 1954)

## Hick's law

**What and why.** The time to make a decision grows with the number and complexity of the choices. More options on one screen means slower, less confident choices. Cut the visible choices to the ones that matter now, recommend a default, and put the rest behind progressive disclosure or search.

**Numbers.**
- Decision time `RT = a + b · log2(n + 1)` for n equally likely choices.
- The law holds for choices the end user has to compare. A long list the end user scans for a known name (countries, contacts) is a search problem: add filtering instead of cutting items.

**Not when.** Do not hide choices so deep that finding them takes longer than choosing among them. Do not split one decision into a chain of screens just to show fewer options per screen.

**How to check.** On each screen, count the options competing for the same decision. More than about five equal-weight options without a recommended default, or a long list without search, is a finding. The fix is a highlighted default, grouping, progressive disclosure ("More options"), or a searchable list (shadcn Command).

**HTML/CSS.** None: this law has no code-level core.

**States.**
- First visit (no history to sort by) and a returning visit.
- The list at its longest real length.

**Source.**
- docs/research/design-knowledge.md §7.8 Progressive disclosure
- https://lawsofux.com/hicks-law/
- https://www.nngroup.com/articles/progressive-disclosure/
- https://www.nngroup.com/articles/simplicity-vs-choice/
- https://doi.org/10.1080/17470215208416600 (Hick, 1952)

## Miller's law

**What and why.** Working memory holds only a few items at once. Miller's 1956 paper put the span at about seven, plus or minus two; later work puts it nearer four chunks. The practical rule is chunking: group long strings and long lists into small, meaningful pieces, and never make the end user carry information from one screen to the next in their head.

**Numbers.**
- Plan for about 4 chunks in working memory, not 7.
- Chunk codes and numbers in 3 or 4 characters: `482 913`, `4242 4242 4242 4242`.
- Do not use "seven" as a cap on navigation items; it is a memory limit, not a menu limit.

**Not when.** Items the end user can see do not need to be remembered: a visible menu of nine items is fine. Do not split a value the end user will paste into separate inputs that break paste.

**shadcn.** InputOTP splits a 6-digit code into two groups of three, accepts paste of the whole code and keeps one value.

```tsx
"use client"
// npx shadcn@latest add input-otp field button
import { useState } from "react"
import { REGEXP_ONLY_DIGITS } from "input-otp"
import { Button } from "@/components/ui/button"
import { Field, FieldDescription, FieldLabel } from "@/components/ui/field"
import { InputOTP, InputOTPGroup, InputOTPSeparator, InputOTPSlot } from "@/components/ui/input-otp"

export function VerifyCode({ onVerify }: { onVerify: (code: string) => void }) {
  const [code, setCode] = useState("")
  return (
    <form
      className="space-y-4"
      onSubmit={(event) => {
        event.preventDefault()
        onVerify(code)
      }}
    >
      <Field>
        <FieldLabel htmlFor="code">Verification code</FieldLabel>
        <InputOTP id="code" maxLength={6} pattern={REGEXP_ONLY_DIGITS} value={code} onChange={setCode} autoComplete="one-time-code">
          <InputOTPGroup>
            <InputOTPSlot index={0} />
            <InputOTPSlot index={1} />
            <InputOTPSlot index={2} />
          </InputOTPGroup>
          <InputOTPSeparator />
          <InputOTPGroup>
            <InputOTPSlot index={3} />
            <InputOTPSlot index={4} />
            <InputOTPSlot index={5} />
          </InputOTPGroup>
        </InputOTP>
        <FieldDescription>The 6-digit code from the email we just sent.</FieldDescription>
      </Field>
      <Button type="submit" disabled={code.length < 6}>Verify</Button>
    </form>
  )
}
```

**HTML/CSS.**

```html
<label for="code">Verification code</label>
<input id="code" inputmode="numeric" autocomplete="one-time-code" maxlength="7" pattern="[0-9]{3} ?[0-9]{3}" placeholder="123 456">
<script>
  const input = document.getElementById("code")
  input.addEventListener("input", () => {
    const digits = input.value.replace(/\D/g, "").slice(0, 6)
    input.value = digits.length > 3 ? digits.slice(0, 3) + " " + digits.slice(3) : digits
  })
</script>
```

**States.**
- Empty, typing (focus moves slot to slot), pasted whole code, complete (button enabled), backspace across the group gap.
- One-time-code autofill on phones.

**Source.**
- https://lawsofux.com/millers-law/
- https://www.nngroup.com/articles/working-memory-external-memory/
- https://ui.shadcn.com/docs/components/radix/input-otp
- https://doi.org/10.1037/h0043158 (Miller, 1956)
- https://doi.org/10.1017/S0140525X01003922 (Cowan, 2001)

## Doherty threshold

**What and why.** Productivity rises sharply when the system responds faster than about 400 ms, because neither side waits on the other and the end user keeps their train of thought. When the real work takes longer, show the result optimistically and confirm it in the background, or show progress at once.

**Numbers.**
- Respond within 400 ms (Doherty and Thadani, IBM, 1982).
- Visible feedback to any input within 100 ms (pressed state, optimistic row, spinner).
- Over 1 s: skeleton or progress. Over 10 s: progress with an estimate and a way to leave (see `flows-and-copy.md`, Response-time budgets).

**Not when.** Do not show optimistic success for actions that often fail or that cannot be quietly undone (payments, sending money, deleting for good): show a pending state and wait for the server.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add button input sonner
import { startTransition, useOptimistic, useState } from "react"
import { toast } from "sonner"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"

type Comment = { id: string; text: string; pending?: boolean }

export function Comments({ initial, save }: { initial: Comment[]; save: (text: string) => Promise<Comment> }) {
  const [comments, setComments] = useState(initial)
  const [draft, setDraft] = useState("")
  const [shown, addShown] = useOptimistic(comments, (list: Comment[], text: string) => [
    ...list,
    { id: `pending-${list.length}`, text, pending: true },
  ])

  function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const text = draft.trim()
    if (!text) return
    setDraft("")
    startTransition(async () => {
      addShown(text)
      try {
        const saved = await save(text)
        startTransition(() => setComments((list) => [...list, saved]))
      } catch {
        // Restore only into an empty box, so nothing typed since is overwritten.
        setDraft((current) => (current === "" ? text : current))
        toast.error("Your comment was not posted. Try again.", { description: text })
      }
    })
  }

  return (
    <div className="space-y-3">
      <ul className="space-y-1">
        {shown.map((c) => (
          <li key={c.id} className={c.pending ? "text-muted-foreground" : undefined}>
            {c.text}
            {c.pending && <span className="sr-only"> (sending)</span>}
          </li>
        ))}
      </ul>
      <form onSubmit={submit} className="flex gap-2">
        <Input aria-label="Comment" value={draft} onChange={(event) => setDraft(event.target.value)} />
        <Button type="submit">Post</Button>
      </form>
    </div>
  )
}
```

Mount `<Toaster />` from `@/components/ui/sonner` once in the root layout.

**HTML/CSS.** React only for `useOptimistic`; in plain JS, insert the row before `fetch` resolves and remove it, restoring the text, if the request fails.

**Next.js.** Pass a server action as `save`; the optimistic row shows while the action runs, and `revalidatePath` or `refresh` (both from `next/cache`) brings the confirmed list.

**States.**
- Posting on a fast connection, on a throttled connection (row appears at once in muted text, then confirms), and offline (row disappears, error toast quoting the text, which returns to the box only if the box is empty).
- Two comments posted quickly.
- A new comment typed while the first one fails (the new text stays in the box).
- Empty draft (nothing happens).

**Source.**
- docs/research/design-knowledge.md §7.9 Response-time limits
- https://lawsofux.com/doherty-threshold/
- https://react.dev/reference/react/useOptimistic
- https://ui.shadcn.com/docs/components/radix/sonner
- https://www.nngroup.com/articles/response-times-3-important-limits/

## Postel's law

**What and why.** "Be conservative in what you do, be liberal in what you accept from others" (RFC 761). In interfaces: accept input in the many forms end users type it (spaces, dashes, currency symbols, different case), normalise it yourself, and show back one clean format. Reject only what cannot be understood.

**Numbers.** None.

**Not when.** Do not guess when the input is truly ambiguous (`03/04` as a date in a product with end users in several countries): ask, or use a picker. Do not silently change meaning (rounding money).

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add field input
import { useState } from "react"
import { Field, FieldDescription, FieldError, FieldLabel } from "@/components/ui/field"
import { Input } from "@/components/ui/input"

const format = new Intl.NumberFormat("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })

function parseAmount(raw: string): number | null {
  const cleaned = raw.replace(/[\s$,]/g, "")
  if (!/^\d+(\.\d{0,2})?$/.test(cleaned)) return null
  return Number(cleaned)
}

export function AmountField() {
  const [value, setValue] = useState("")
  const [error, setError] = useState<string | null>(null)

  function normalise() {
    if (!value.trim()) return setError(null)
    const amount = parseAmount(value)
    if (amount === null) return setError("Enter an amount in dollars, such as 1200 or 1,200.50.")
    setError(null)
    setValue(format.format(amount))
  }

  return (
    <Field data-invalid={error ? true : undefined}>
      <FieldLabel htmlFor="amount">Amount (USD)</FieldLabel>
      <Input id="amount" inputMode="decimal" value={value} onChange={(e) => setValue(e.target.value)} onBlur={normalise} aria-invalid={error ? true : undefined} />
      {error ? <FieldError>{error}</FieldError> : <FieldDescription>Spaces, commas and a $ sign are fine.</FieldDescription>}
    </Field>
  )
}
```

**HTML/CSS.** The core is the parse-and-normalise function; it runs the same on an `<input>` `blur` event. Avoid `type="number"`, which rejects commas and currency signs outright.

**States.**
- Empty, `1200`, `$1,200.5`, ` 1 200 `, `12.345` (error), `abc` (error), corrected after an error.
- Blur by Tab and by click.

**Source.**
- docs/research/design-knowledge.md §7.5 Error prevention
- https://lawsofux.com/postels-law/
- https://www.rfc-editor.org/info/rfc761/
- https://www.nngroup.com/articles/errors-forms-design-guidelines/

## Jakob's law

**What and why.** End users spend most of their time on other products, so they expect yours to work the same way. Follow the conventions of the platform and the category (where the logo, search, account menu and cart sit, how a link and a button look, what a swipe does), and spend novelty only where it creates real value.

**Numbers.** None.

**Not when.** A convention that is itself bad (a hidden main navigation behind a burger on desktop) is not protected by this law. Changing a long-standing pattern in your own product also breaks expectations: migrate gradually and let end users use the old version for a while.

**How to check.** Compare each screen against two or three leading products in the same category and the platform guidelines. Flag any placement or behaviour that differs without a stated reason: logo not linking home, search not where the category puts it, a custom control replacing a native one, a gesture with a non-standard meaning.

**HTML/CSS.** None: this law has no code-level core. Native elements (`<a>`, `<button>`, `<select>`, `<dialog>`) carry the platform conventions for free.

**States.**
- Desktop and phone widths (conventions differ per platform).

**Source.**
- docs/research/design-knowledge.md §7.4 Consistency and standards
- https://lawsofux.com/jakobs-law/
- https://www.nngroup.com/videos/jakobs-law-internet-ux/

## Parkinson's law

**What and why.** Work expands to fill the time available for it. In interfaces, a task takes as long as the interface lets it: shorten it below what end users expect by prefilling what is known, letting the browser autofill, and removing steps, so the task ends before attention runs out.

**Numbers.**
- Every field that can be autofilled has an `autocomplete` token (WCAG 1.3.5).
- Every field asked for is needed now; optional fields wait for later.

**Not when.** Do not add a countdown or artificial time pressure to make end users hurry, except where time is truly limited (a held seat, a one-time code), and then show the real time left.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add field input button
import { Button } from "@/components/ui/button"
import { Field, FieldGroup, FieldLabel } from "@/components/ui/field"
import { Input } from "@/components/ui/input"

export function ShippingForm({ action }: { action: (data: FormData) => void }) {
  return (
    <form action={action} className="space-y-6">
      <FieldGroup>
        <Field>
          <FieldLabel htmlFor="name">Full name</FieldLabel>
          <Input id="name" name="name" autoComplete="shipping name" required />
        </Field>
        <Field>
          <FieldLabel htmlFor="address">Street address</FieldLabel>
          <Input id="address" name="address" autoComplete="shipping street-address" required />
        </Field>
        <div className="grid gap-4 sm:grid-cols-2">
          <Field>
            <FieldLabel htmlFor="postal">Postal code</FieldLabel>
            <Input id="postal" name="postal" autoComplete="shipping postal-code" required />
          </Field>
          <Field>
            <FieldLabel htmlFor="city">City</FieldLabel>
            <Input id="city" name="city" autoComplete="shipping address-level2" required />
          </Field>
        </div>
        <Field>
          <FieldLabel htmlFor="email">Email for the receipt</FieldLabel>
          <Input id="email" name="email" type="email" autoComplete="email" required />
        </Field>
      </FieldGroup>
      <Button type="submit">Continue to payment</Button>
    </form>
  )
}
```

**HTML/CSS.** The same `autocomplete` tokens on plain `<input>` elements: `shipping name`, `shipping street-address`, `shipping postal-code`, `shipping address-level2`, `email`.

**States.**
- Empty, browser autofill applied to all fields at once, partly filled, submitted with a missing field.
- Phone width (fields stack).

**Source.**
- docs/research/design-knowledge.md §8.2 Ask for less
- https://lawsofux.com/parkinsons-law/
- https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/autocomplete
- https://www.w3.org/WAI/WCAG22/Understanding/identify-input-purpose.html

## Tesler's law

**What and why.** Every system has a certain amount of complexity that cannot be removed, only moved. The question is who carries it: the product (in code and defaults) or the end user (in settings and decisions). Move as much as possible into the product, so the end user deals only with what truly needs their judgement.

**Numbers.** None.

**Not when.** Do not hide complexity so completely that experts cannot reach it when the default is wrong. An automatic decision the end user cannot see or override moves the complexity into frustration.

**How to check.** For each field, setting and choice on a screen, ask whether the product could work it out (time zone, currency, country, file type, a sensible default). Each one the product could infer but asks for is a finding. Each automatic choice must be visible and changeable.

**HTML/CSS.** None: this law has no code-level core.

**States.**
- Default path (nothing changed) and the override path.

**Source.**
- https://lawsofux.com/teslers-law/
- https://www.nngroup.com/articles/minimize-cognitive-load/

## Von Restorff effect

**What and why.** When several similar items are shown, the one that differs is the one remembered and noticed. Use this on purpose: make the one primary action or the one key fact visually distinct, and keep everything else alike. If several things are emphasised, none of them stands out.

**Numbers.**
- One primary (filled) button per view or per section; the rest outline, ghost or link.
- Distinction never by colour alone: pair it with weight, fill, size or an icon (WCAG 1.4.1).

**Not when.** Do not make ads-like highlights for content (see Banner blindness). Do not use motion as the only distinction, and keep emphasis away from destructive actions unless deletion is the screen's purpose.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add button card badge
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardAction, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"

const PLANS = [
  { id: "starter", name: "Starter", price: "$0" },
  { id: "team", name: "Team", price: "$12", recommended: true },
  { id: "business", name: "Business", price: "$30" },
]

export function Plans({ onChoose }: { onChoose: (id: string) => void }) {
  return (
    <div className="grid gap-4 md:grid-cols-3">
      {PLANS.map((plan) => (
        <Card key={plan.id} className={plan.recommended ? "border-primary ring-1 ring-primary" : undefined}>
          <CardHeader>
            <CardTitle>{plan.name}</CardTitle>
            <CardDescription>{plan.price} per seat a month</CardDescription>
            {plan.recommended && <CardAction><Badge>Recommended</Badge></CardAction>}
          </CardHeader>
          <CardFooter>
            <Button className="w-full" variant={plan.recommended ? "default" : "outline"} onClick={() => onChoose(plan.id)}>
              Choose {plan.name}
            </Button>
          </CardFooter>
        </Card>
      ))}
    </div>
  )
}
```

**HTML/CSS.**

```css
.plan { border: 1px solid var(--border); }
.plan[data-recommended] { border-color: var(--primary); box-shadow: 0 0 0 1px var(--primary); }
.plan button { background: transparent; border: 1px solid var(--border); }
.plan[data-recommended] button { background: var(--primary); color: var(--primary-foreground); border-color: transparent; }
```

**States.**
- Hover and focus-visible on each button; the recommended one remains the only filled one.
- Grayscale view (the recommended plan still stands out by border, badge and fill).
- Phone width (cards stack; the recommended one is not pushed far down).

**Source.**
- docs/research/design-knowledge.md §3.3 Give each screen one focal point and order by importance
- https://lawsofux.com/von-restorff-effect/
- https://www.nngroup.com/articles/visual-hierarchy-ux-definition/
- https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html

## Serial position effect

**What and why.** In a list, end users best remember the first items (primacy) and the last items (recency); the middle fades. Put the most important items at the start and the end of navigation, menus and lists, and the least important in the middle.

**Numbers.** None.

**Not when.** A list with a natural order (alphabetical, by date, by step) keeps that order. Do not reorder a list the end user has learned, or let it reorder itself by usage, which breaks spatial memory.

**How to check.** In every navigation bar, tab bar and menu, check that the primary destinations sit first and last, and that the middle holds the lesser ones. In a long form or onboarding sequence, check that the essential step is not buried in the middle.

**HTML/CSS.** None: this law has no code-level core.

**States.**
- Each width: when a nav collapses into "More", the items that move are the middle, low-priority ones.

**Source.**
- https://lawsofux.com/serial-position-effect/
- https://www.nngroup.com/articles/menu-design/

## Peak-end rule

**What and why.** End users judge an experience mostly by how it felt at its most intense point and at its end, not by the average of every moment. Find the peak moments (the first result, the moment of value, the worst frustration) and the end (confirmation, completion), and design those with the most care.

**Numbers.** None.

**Not when.** A good ending does not excuse a painful middle that blocks completion. Do not stage a celebration for a routine end (see `animation.md`, Secondary action, for when one fits).

**How to check.** For each journey, name its peak and its end. The end screen states what happened in plain words, what happens next, and offers the next useful action; a bare "Success" or a redirect to an unrelated page is a finding. The worst moment (a long wait, an error) has a specific message and a way out.

**HTML/CSS.** None: this law has no code-level core.

**States.**
- The journey's end on success and on failure.
- The slowest step on a throttled connection.

**Source.**
- https://lawsofux.com/peak-end-rule/
- https://www.nngroup.com/articles/peak-end-rule/

## Zeigarnik effect

**What and why.** End users remember unfinished tasks better than finished ones, and an open task pulls attention until it is closed. Show clearly what is unfinished and how to finish it (a draft, a setup checklist, an incomplete profile), and save progress so returning to it is cheap.

**Numbers.** None.

**Not when.** Do not invent unfinished tasks to pull end users back (fake "profile 60% complete" for fields the product does not need). Do not nag on every screen; show the unfinished item where it is relevant and let the end user dismiss it.

**How to check.** Interrupt each long task halfway (close the tab, navigate away) and come back. Progress is kept, and the entry screen shows the unfinished item with a direct way to resume. A lost draft or a restart from step one is a finding.

**HTML/CSS.** None: this law has no code-level core. An onboarding checklist that shows open items is in `flows-and-copy.md`, Onboarding to a first useful result.

**States.**
- Task interrupted and resumed; task finished (the reminder disappears).

**Source.**
- https://lawsofux.com/zeigarnik-effect/

## Goal-gradient effect

**What and why.** Motivation rises as the goal gets closer. Show progress toward completion, and give a head start where one is real (a step already done counts), so the end user feels nearer the end and is more likely to finish.

**Numbers.**
- Kivetz, Urminsky and Zheng (2006): a 12-stamp card with 2 stamps already given was completed faster than a 10-stamp card with none, though both needed 10 purchases.
- Count completed steps honestly; "Step 2 of 4" or a bar starting at the real progress.

**Not when.** Do not fake progress or move the goal back. Do not show a progress bar for a one-step task.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add progress
import { CheckIcon } from "lucide-react"
import { Progress } from "@/components/ui/progress"
import { cn } from "@/lib/utils"

type Step = { id: string; label: string; done: boolean }

export function StepProgress({ steps }: { steps: Step[] }) {
  const done = steps.filter((step) => step.done).length
  const current = steps.find((step) => !step.done)
  const percent = Math.round((done / steps.length) * 100)

  return (
    <div className="space-y-3">
      <div className="flex items-baseline justify-between text-sm">
        <span className="font-medium">{current ? `Step ${done + 1} of ${steps.length}: ${current.label}` : "All steps done"}</span>
        <span className="text-muted-foreground tabular-nums">{percent}%</span>
      </div>
      <Progress value={percent} aria-label="Setup progress" className="motion-reduce:[&>*]:transition-none" />
      <ol className="flex flex-wrap gap-x-4 gap-y-1 text-sm">
        {steps.map((step) => (
          <li key={step.id} aria-current={step === current ? "step" : undefined} className={cn("flex items-center gap-1", step.done ? "text-foreground" : "text-muted-foreground", step === current && "font-medium text-foreground")}>
            {step.done && <CheckIcon className="size-4 text-primary" aria-hidden />}
            {step.label}
            {step.done && <span className="sr-only"> (done)</span>}
          </li>
        ))}
      </ol>
    </div>
  )
}
```

Pass the account creation as the first step with `done: true`: it is real progress and gives the head start.

**HTML/CSS.**

```html
<p>Step 2 of 4: Add your team</p>
<progress max="4" value="1" aria-label="Setup progress">1 of 4</progress>
```

**States.**
- First step done (head start), middle, last step, all done.
- Long step labels wrapping at phone width.
- Reduced motion: the bar jumps instead of sliding.

**Source.**
- https://lawsofux.com/goal-gradient-effect/
- https://doi.org/10.1509/jmkr.43.1.39 (Kivetz, Urminsky and Zheng, 2006)
- https://ui.shadcn.com/docs/components/radix/progress

## Aesthetic-usability effect

**What and why.** End users perceive attractive designs as easier to use, and they forgive small usability problems in them. That makes visual polish worth doing, and it also means a good-looking design can hide real problems in testing.

**Numbers.** None.

**Not when.** Never treat polish as a substitute for a working flow. In usability tests, watch what end users do, not only what they say about how it looks.

**How to check.** Review the screen at full fidelity for consistency (one spacing scale, one type scale, aligned edges, tokens rather than raw colours), then test the flow with a plain, unstyled version or by task success rates. A task that fails in the plain version is a finding even if end users praised the polished one.

**HTML/CSS.** None: this law has no code-level core.

**States.**
- Light and dark theme; each width.

**Source.**
- https://lawsofux.com/aesthetic-usability-effect/
- https://www.nngroup.com/articles/aesthetic-usability-effect/

## Occam's razor

**What and why.** Among options that work equally well, choose the one with the fewest assumptions. For an interface: the simplest design that fully does the job wins. Remove every element, step and setting that does not serve the task, and stop when removing one more would break it.

**Numbers.** None.

**Not when.** Simplicity is not minimalism by hiding: removing labels, affordances or feedback to look clean makes the interface harder. Do not remove what experts rely on without a replacement.

**How to check.** For each element on the screen, ask what breaks if it is removed. If nothing does, it is a finding. Check for duplicate paths to the same action on one screen, decorative elements competing with content, and settings nobody changes.

**HTML/CSS.** None: this law has no code-level core.

**States.**
- The screen with real content at its smallest and largest.

**Source.**
- docs/research/design-knowledge.md §4.5 Make every element earn its place
- https://lawsofux.com/occams-razor/
- https://www.nngroup.com/articles/minimize-cognitive-load/

## Pareto principle

**What and why.** For many outcomes, roughly 80% of the effects come from 20% of the causes. A few features carry most of the use, and a few problems cause most of the complaints. Spend design and polish where the use and the pain concentrate.

**Numbers.**
- The 80/20 split is a heuristic, not a measured constant; find the real distribution in usage data or support tickets.

**Not when.** Do not drop the long tail when it holds accessibility needs or rare but critical tasks (recovering an account, exporting data). Low frequency is not low importance.

**How to check.** Rank features by usage and issues by frequency. The top few of each get the most prominent placement, the shortest path and the first fixes; a top feature that is hard to reach, or a top complaint left open in favour of polish elsewhere, is a finding.

**HTML/CSS.** None: this law has no code-level core.

**States.**
- None beyond the screens the ranking points to.

**Source.**
- https://lawsofux.com/pareto-principle/

## Frequency of use

**What and why.** The more often an action is used, the shorter its path should be. Frequent actions are visible and one tap away; occasional ones sit one level down (an overflow menu); rare ones go to settings. A frequent action hidden in a menu costs every end user time on every use.

**Numbers.**
- Daily, by most end users: visible on the screen, one tap.
- Weekly or by some end users: one level down (overflow or secondary menu), with a keyboard shortcut for experts.
- Rarely: settings or a details page.
- At most about 3 visible actions in a toolbar on phones; the rest go to "More".

**Not when.** Do not let frequency alone decide: a rare but urgent action (stop, cancel a payment, report a problem) stays reachable. Do not reshuffle positions automatically by usage; decide placement from data and keep it stable.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add button dropdown-menu
import { MoreHorizontalIcon, PencilIcon, ShareIcon } from "lucide-react"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuShortcut,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"

type Action = () => void

export function DocumentToolbar(a: { edit: Action; share: Action; duplicate: Action; move: Action; history: Action; remove: Action }) {
  return (
    <div role="toolbar" aria-label="Document actions" className="flex items-center gap-2">
      <Button onClick={a.edit}><PencilIcon />Edit</Button>
      <Button variant="outline" onClick={a.share}><ShareIcon />Share</Button>
      <DropdownMenu>
        <DropdownMenuTrigger asChild>
          <Button variant="ghost" size="icon" aria-label="More actions"><MoreHorizontalIcon /></Button>
        </DropdownMenuTrigger>
        <DropdownMenuContent align="end">
          <DropdownMenuItem onSelect={a.duplicate}>Duplicate<DropdownMenuShortcut>⌘D</DropdownMenuShortcut></DropdownMenuItem>
          <DropdownMenuItem onSelect={a.move}>Move to folder</DropdownMenuItem>
          <DropdownMenuItem onSelect={a.history}>Version history</DropdownMenuItem>
          <DropdownMenuSeparator />
          <DropdownMenuItem variant="destructive" onSelect={a.remove}>Delete</DropdownMenuItem>
        </DropdownMenuContent>
      </DropdownMenu>
    </div>
  )
}
```

Edit and Share are the daily actions; the rest are occasional; Delete sits last and apart.

**HTML/CSS.** None at the CSS level; the decision is which actions get a visible button. The same split applies to a plain `<menu>` with a `<details>` overflow.

**States.**
- Each width: at phone width, Share may move into the menu before Edit does.
- Menu open and closed; keyboard: Tab to the toolbar, Enter on "More actions", arrows in the menu.

**Source.**
- docs/research/design-knowledge.md §7.8 Progressive disclosure
- https://www.nngroup.com/articles/ui-accelerators/
- https://www.nngroup.com/articles/menu-design/
- https://ui.shadcn.com/docs/components/radix/dropdown-menu

## Banner blindness

**What and why.** End users learn to ignore anything that looks like an ad or sits where ads usually sit: the top banner area, the right rail, boxes with a loud colour or animation, and content next to real ads. Important messages styled that way are skipped, so put key information in the content flow and style it like content.

**Numbers.**
- NN/g (2018) found banner blindness still common, first reported in 1997; in one eyetracking example, a right rail received about 33 times fewer fixations than its size warranted.

**Not when.** A truly global, system-level message (an outage, a required action) can use a top banner, but it should look like part of the interface, not a promotion, and be short.

**How to check.** For each important message, check where it sits and how it looks. A message in the right rail, in a full-width coloured strip at the top, in a box with an image and a call to action that resembles an ad, or animated to grab attention, is a finding. The fix is an inline notice (shadcn Alert) next to the content it is about, in the theme's normal styling.

**HTML/CSS.** None: this law has no code-level core.

**States.**
- Desktop (right rail present) and phone (inline placement).
- Pages with and without third-party ads.

**Source.**
- https://www.nngroup.com/articles/banner-blindness-old-and-new-findings/
- https://lawsofux.com/selective-attention/
