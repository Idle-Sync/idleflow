# Gestalt

Written against: shadcn/ui (CLI 4.23, Radix variant, Tailwind CSS v4.3), React 19.3, Next.js 16.4 App Router, Motion 14.14 (`motion/react`). Last checked: 2026-11-30.

How the eye groups what it sees before anyone reads a label: by gaps, by likeness, by shared containers, by connecting lines, and toward the simplest shape. Each principle below comes with an interface pattern that puts it to work.

## Closure

**What and why.** The eye completes shapes and patterns that are only partly shown. A card cut off at the edge of a row is read as "one of several, and the rest continue that way", so a partly visible next item invites a swipe or scroll without an arrow or a label. Closure also lets an interface drop outlines: a few aligned items imply the box they sit in.

**Numbers.** Show 10 to 25% of the next item: card widths of about 80% of the row on phones, 45% on tablets, 30% on desktop, with a 16px gap. Snap each card to the start edge (`scroll-snap-align: start`).

**Not when.** When every item already fits, nothing should be cut off; a partial card that cannot be scrolled to reads as a bug. Do not cut off an item so far that its title is unreadable, and do not rely on the peek alone for important content: the row still needs a heading and a visible scrollbar or count.

**shadcn.** Card widths are set in container query units, so the peek tracks the row's real width.

```tsx
// npx shadcn@latest add card scroll-area
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { ScrollArea, ScrollBar } from "@/components/ui/scroll-area"

type Template = { id: string; name: string; summary: string }

export function TemplateRow({ templates }: { templates: Template[] }) {
  return (
    <section aria-labelledby="templates-heading" className="flex flex-col gap-4">
      <h2 id="templates-heading" className="font-semibold">
        Start from a template <span className="text-muted-foreground tabular-nums">({templates.length})</span>
      </h2>
      <ScrollArea className="@container w-full [&>[data-slot=scroll-area-viewport]]:snap-x [&>[data-slot=scroll-area-viewport]]:snap-mandatory motion-safe:[&>[data-slot=scroll-area-viewport]]:scroll-smooth">
        <ul className="flex gap-4 pb-4">
          {templates.map((template) => (
            <li key={template.id} className="w-[80cqw] shrink-0 snap-start @lg:w-[45cqw] @3xl:w-[30cqw]">
              <Card className="h-full">
                <CardHeader>
                  <CardTitle>{template.name}</CardTitle>
                  <CardDescription className="text-pretty">{template.summary}</CardDescription>
                </CardHeader>
              </Card>
            </li>
          ))}
        </ul>
        <ScrollBar orientation="horizontal" />
      </ScrollArea>
    </section>
  )
}
```

**HTML/CSS.**

```css
.row-wrap { container-type: inline-size; }
.row {
  display: flex;
  gap: 16px;
  overflow-x: auto;
  scroll-snap-type: x mandatory;
  padding-bottom: 16px;
}
.row > li { flex: 0 0 80cqw; scroll-snap-align: start; }
@container (min-width: 32rem) { .row > li { flex-basis: 45cqw; } }
@container (min-width: 48rem) { .row > li { flex-basis: 30cqw; } }
@media (prefers-reduced-motion: no-preference) { .row { scroll-behavior: smooth; } }
```

**States.**
- Phone, tablet and desktop widths: part of the next card always shows while more remain.
- Scrolled to the end: the last card snaps fully into view, nothing is cut off.
- Two templates on a wide screen: both fit, no partial card.
- Keyboard: Tab moves into the row and the viewport scrolls to the focused card.
- Reduced motion: snapping without smooth scrolling.

**Source.**
- https://ixdf.org/literature/topics/gestalt-principles
- https://developer.mozilla.org/en-US/docs/Web/CSS/scroll-snap-type
- https://ui.shadcn.com/docs/components/scroll-area

## Proximity

**What and why.** Elements near each other are read as one group, and that reading beats colour and shape. In a form section, a label belongs to the field it sits closest to, a related pair (city and postcode) belongs together when it shares a row, and help or error text belongs to the field directly above it. Even spacing everywhere makes labels float between fields and the grouping disappears.

**Numbers.** Label to field 8px; field to its help or error text 8px; field to field 16px; the related pair side by side with a 16px gap; section to section 32px. The gap between groups is at least twice the gap inside them.

**Not when.** Proximity alone is weak when groups are long or many; add a legend or a common region. Do not pull unrelated controls close just to save space; a destructive button squeezed next to Save inherits Save's meaning.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add field input
import { useState } from "react"
import { Field, FieldError, FieldGroup, FieldLabel, FieldLegend, FieldSet } from "@/components/ui/field"
import { Input } from "@/components/ui/input"

export function AddressSection() {
  const [postcode, setPostcode] = useState("")
  const [touched, setTouched] = useState(false)
  const postcodeInvalid = touched && postcode.trim().length < 3

  return (
    <FieldSet className="gap-4">
      <FieldLegend>Billing address</FieldLegend>
      <FieldGroup className="gap-4">
        <Field className="gap-2">
          <FieldLabel htmlFor="street">Street</FieldLabel>
          <Input id="street" autoComplete="street-address" />
        </Field>
        <div className="grid gap-4 sm:grid-cols-2">
          <Field className="gap-2">
            <FieldLabel htmlFor="city">City</FieldLabel>
            <Input id="city" autoComplete="address-level2" />
          </Field>
          <Field data-invalid={postcodeInvalid} className="gap-2">
            <FieldLabel htmlFor="postcode">Postcode</FieldLabel>
            <Input
              id="postcode"
              autoComplete="postal-code"
              value={postcode}
              aria-invalid={postcodeInvalid}
              aria-describedby={postcodeInvalid ? "postcode-error" : undefined}
              onChange={(event) => setPostcode(event.target.value)}
              onBlur={() => setTouched(true)}
            />
            {postcodeInvalid && <FieldError id="postcode-error">Enter the full postcode.</FieldError>}
          </Field>
        </div>
      </FieldGroup>
    </FieldSet>
  )
}
```

**HTML/CSS.**

```css
fieldset { display: flex; flex-direction: column; gap: 16px; border: 0; padding: 0; }
.field { display: flex; flex-direction: column; gap: 8px; }
.pair { display: grid; gap: 16px; }
@media (min-width: 640px) { .pair { grid-template-columns: 1fr 1fr; } }
fieldset + fieldset { margin-top: 32px; }
```

**States.**
- Empty, focused, filled.
- Postcode error after blur: the message sits under the postcode field, not between rows.
- Phone width (city and postcode stacked, 16px apart) and wider (side by side).

**Source.**
- docs/research/design-knowledge.md §3.1 Group by proximity
- https://www.nngroup.com/articles/gestalt-proximity/
- https://lawsofux.com/law-of-proximity/
- https://ui.shadcn.com/docs/components/field

## Similarity

**What and why.** Elements that look alike are read as the same kind of thing and as interchangeable choices. A card group of options that share one shape, size and type style tells the end user "pick one of these"; the selected card then differs in a single property (border and tint), so the difference itself carries the meaning. Mixing styles among peers suggests a hierarchy that is not there.

**Numbers.** Peers share size, radius, padding and type. The selected state changes one or two properties: border to `primary` and a background tint of about 5% (10% in dark mode), which shadcn's `FieldLabel` applies to a checked choice card. Disabled peers keep the shape at 50% opacity.

**Not when.** When one option really is recommended, break similarity on purpose (a badge, a stronger border) and only for that one. Do not make different kinds of action look alike: a destructive action styled like its neighbours invites the wrong click.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add field radio-group
import { useState } from "react"
import { Field, FieldContent, FieldDescription, FieldLegend, FieldLabel, FieldSet, FieldTitle } from "@/components/ui/field"
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group"

const plans = [
  { value: "starter", title: "Starter", description: "Up to 3 projects.", disabled: false },
  { value: "team", title: "Team", description: "Unlimited projects and shared billing.", disabled: false },
  { value: "enterprise", title: "Enterprise", description: "Contact sales to enable.", disabled: true },
]

export function PlanPicker() {
  const [plan, setPlan] = useState("starter")

  return (
    <FieldSet className="gap-4">
      <FieldLegend>Plan</FieldLegend>
      <RadioGroup value={plan} onValueChange={setPlan} className="grid gap-4 md:grid-cols-3">
        {plans.map((option) => (
          <FieldLabel key={option.value} htmlFor={`plan-${option.value}`} className="has-disabled:opacity-50">
            <Field orientation="horizontal">
              <FieldContent>
                <FieldTitle>{option.title}</FieldTitle>
                <FieldDescription>{option.description}</FieldDescription>
              </FieldContent>
              <RadioGroupItem value={option.value} id={`plan-${option.value}`} disabled={option.disabled} />
            </Field>
          </FieldLabel>
        ))}
      </RadioGroup>
    </FieldSet>
  )
}
```

**HTML/CSS.**

```css
.choice { display: flex; gap: 16px; padding: 16px; border: 1px solid var(--border); border-radius: 8px; }
.choice:has(:checked) { border-color: var(--primary); background: color-mix(in oklab, var(--primary) 5%, transparent); }
.choice:has(:focus-visible) { outline: 2px solid var(--ring); outline-offset: 2px; }
.choice:has(:disabled) { opacity: 0.5; }
```

**States.**
- Each option selected in turn: only border and tint change.
- Hover, focus-visible (arrow keys move the selection inside the group), disabled.
- Light and dark theme.
- Phone width (stacked) and desktop (three across).

**Source.**
- https://www.nngroup.com/articles/gestalt-similarity/
- https://lawsofux.com/law-of-similarity/
- https://ui.shadcn.com/docs/components/field

## Common region

**What and why.** Elements inside the same bounded area are read as a group, even when they are far apart or look different. A card, a tinted panel or a bordered box makes "these settings belong together" explicit. Because the boundary is the group, it can also report the group's state: a region that holds an invalid field shows it on its edge.

**Numbers.** One level of region per group; at most two levels nested (a card holding a muted inset). Padding inside a region 16 to 24px. The region border is 1px, turning `destructive` when a field inside is invalid and `ring` when focus is inside.

**Not when.** Cards inside cards inside cards: each extra border costs more than it adds. A list of identical rows needs dividers or spacing, not a box per row. Do not use a region where proximity alone already groups clearly.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add card field input switch
import { useState } from "react"
import { Card } from "@/components/ui/card"
import { Field, FieldDescription, FieldError, FieldLabel } from "@/components/ui/field"
import { Input } from "@/components/ui/input"
import { Switch } from "@/components/ui/switch"

const region = "gap-4 p-4 has-focus-visible:border-ring has-[[aria-invalid=true]]:border-destructive motion-safe:transition-colors"

export function ChannelSettings() {
  const [smsOn, setSmsOn] = useState(false)
  const [phone, setPhone] = useState("")
  const phoneInvalid = smsOn && phone.length > 0 && !/^\+?[0-9 ()-]{7,}$/.test(phone)

  return (
    <div className="grid gap-4 md:grid-cols-2">
      <Card className={region}>
        <Field orientation="horizontal">
          <FieldLabel htmlFor="email-on">Email</FieldLabel>
          <Switch id="email-on" defaultChecked />
        </Field>
        <FieldDescription>Invoices and security alerts.</FieldDescription>
      </Card>
      <Card className={region}>
        <Field orientation="horizontal">
          <FieldLabel htmlFor="sms-on">Text messages</FieldLabel>
          <Switch id="sms-on" checked={smsOn} onCheckedChange={setSmsOn} />
        </Field>
        {smsOn && (
          <Field data-invalid={phoneInvalid} className="gap-2">
            <FieldLabel htmlFor="phone">Phone number</FieldLabel>
            <Input id="phone" type="tel" autoComplete="tel" value={phone} aria-invalid={phoneInvalid} onChange={(event) => setPhone(event.target.value)} />
            {phoneInvalid && <FieldError>Use digits, spaces and an optional leading +.</FieldError>}
          </Field>
        )}
      </Card>
    </div>
  )
}
```

**HTML/CSS.**

```css
.region { border: 1px solid var(--border); border-radius: 12px; padding: 16px; transition: border-color 150ms ease-out; }
.region:has(:focus-visible) { border-color: var(--ring); }
.region:has([aria-invalid="true"]) { border-color: var(--destructive); }
@media (prefers-reduced-motion: reduce) { .region { transition: none; } }
```

**States.**
- Text messages off (one row) and on (phone field appears inside the same region).
- Phone empty, valid, invalid (region edge and message both turn destructive).
- Focus-visible inside each region.
- Phone width (stacked) and desktop (side by side).
- Reduced motion: the border colour changes without a transition.

**Source.**
- docs/research/design-knowledge.md §3.6 Separate with space and contrast before lines
- https://www.nngroup.com/articles/common-region/
- https://lawsofux.com/law-of-common-region/
- https://ui.shadcn.com/docs/components/card

## Uniform connectedness

**What and why.** Elements joined by a line, an arrow or a shared fill are read as more related than elements that only sit near each other, and it is the strongest of the grouping cues. A stepper uses it twice: a connector line turns separate circles into one sequence, and filling the connector up to the current step shows how far along the sequence the end user is.

**Numbers.** Connector 2px, centred on the step markers (32px circles). Completed connectors fill in `primary` with a 300ms ease-out `scaleX` from the left; upcoming ones stay `border`. Three to five steps; above that, show a count ("Step 3 of 7").

**Not when.** Steps that can be done in any order are not a sequence: use a checklist instead of a connected stepper. Do not connect items with lines just for decoration; the line claims a relationship.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add button
import { useState } from "react"
import { Check } from "lucide-react"
import { Button } from "@/components/ui/button"
import { cn } from "@/lib/utils"

const steps = ["Account", "Workspace", "Invite", "Review"] as const

export function SetupStepper() {
  const [current, setCurrent] = useState(0)

  return (
    <div className="flex flex-col gap-8">
      <ol className="flex">
        {steps.map((label, i) => {
          const done = i < current
          const active = i === current
          return (
            <li key={label} aria-current={active ? "step" : undefined} className="flex flex-1 items-start last:flex-none">
              <div className="flex flex-col items-center gap-2">
                <span
                  className={cn(
                    "grid size-8 place-items-center rounded-full border text-sm font-medium tabular-nums motion-safe:transition-colors",
                    done && "border-primary bg-primary text-primary-foreground",
                    active && "border-primary text-primary",
                    !done && !active && "text-muted-foreground"
                  )}
                >
                  {done ? <Check className="size-4" aria-hidden="true" /> : i + 1}
                </span>
                <span className={cn("text-xs", active ? "font-medium" : "sr-only text-muted-foreground sm:not-sr-only")}>
                  {label}
                  {done && <span className="sr-only"> (completed)</span>}
                </span>
              </div>
              {i < steps.length - 1 && (
                <div aria-hidden="true" className="mx-2 mt-4 h-0.5 flex-1 -translate-y-1/2 overflow-hidden rounded-full bg-border">
                  <div className={cn("h-full origin-left bg-primary ease-out motion-safe:transition-transform motion-safe:duration-300", done ? "scale-x-100" : "scale-x-0")} />
                </div>
              )}
            </li>
          )
        })}
      </ol>
      <div className="flex justify-between gap-4">
        <Button variant="outline" disabled={current === 0} onClick={() => setCurrent(current - 1)}>Back</Button>
        <Button disabled={current === steps.length - 1} onClick={() => setCurrent(current + 1)}>Next</Button>
      </div>
    </div>
  )
}
```

**HTML/CSS.**

```css
.stepper { display: flex; list-style: none; padding: 0; }
.stepper li { display: flex; flex: 1; align-items: flex-start; }
.stepper li:last-child { flex: none; }
.marker { display: grid; place-items: center; width: 32px; height: 32px; border-radius: 50%; border: 1px solid var(--border); }
.connector { flex: 1; height: 2px; margin: 15px 8px 0; background: var(--border); overflow: hidden; }
.connector::after { content: ""; display: block; height: 100%; background: var(--primary); transform: scaleX(0); transform-origin: left; transition: transform 300ms cubic-bezier(0.215, 0.61, 0.355, 1); }
.done .connector::after { transform: scaleX(1); }
.done .marker { background: var(--primary); border-color: var(--primary); color: var(--primary-foreground); }
@media (prefers-reduced-motion: reduce) { .connector::after { transition: none; } }
```

**States.**
- First step (Back disabled), middle, last (Next disabled).
- Moving forward fills the connector; moving back empties it.
- Phone width: only the current step's label is visible, the others stay readable to screen readers.
- Reduced motion: connectors and markers change without animating.

**Source.**
- https://lawsofux.com/law-of-uniform-connectedness/
- https://ixdf.org/literature/topics/gestalt-principles

## Prägnanz

**What and why.** The eye settles on the simplest reading of a figure, and simple figures are processed and remembered more easily than complex ones. A segmented control drawn as one rounded track with one moving thumb reads at a glance; the same control drawn as boxes with borders and dividers between them makes the eye count shapes. Keep each control to the fewest shapes that still carry its state.

**Numbers.** One track (`muted`, 4px inner padding) and one thumb (`background` with a light shadow). The thumb moves on a spring with bounce 0.15 and about 300ms visual duration; with reduced motion it jumps. Two to five segments; labels of one or two words.

**Not when.** More than five options, or long labels: use a select or tabs. Do not use a segmented control for actions; it holds a state. Do not add icons, dividers and the thumb all at once; that undoes the simplicity.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add toggle-group
import { useId, useState } from "react"
import { motion, useReducedMotion } from "motion/react"
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group"

const ranges = [
  { value: "day", label: "Day" },
  { value: "week", label: "Week" },
  { value: "month", label: "Month" },
]

export function RangeSwitch({ onChange }: { onChange?: (value: string) => void }) {
  const [value, setValue] = useState("week")
  const indicatorId = useId()
  const reduceMotion = useReducedMotion()

  return (
    <ToggleGroup
      type="single"
      spacing={1}
      value={value}
      onValueChange={(next) => {
        if (!next) return
        setValue(next)
        onChange?.(next)
      }}
      aria-label="Date range"
      className="rounded-lg bg-muted p-1"
    >
      {ranges.map((range) => (
        <ToggleGroupItem
          key={range.value}
          value={range.value}
          className="relative px-3 text-muted-foreground hover:bg-transparent hover:text-foreground data-[state=on]:bg-transparent data-[state=on]:text-foreground pointer-coarse:h-11"
        >
          {value === range.value && (
            <motion.span
              layoutId={indicatorId}
              aria-hidden="true"
              className="absolute inset-0 rounded-md bg-background shadow-sm"
              transition={reduceMotion ? { duration: 0 } : { type: "spring", bounce: 0.15, visualDuration: 0.3 }}
            />
          )}
          <span className="relative">{range.label}</span>
        </ToggleGroupItem>
      ))}
    </ToggleGroup>
  )
}
```

**HTML/CSS.** Without a moving thumb, the checked segment takes the thumb's look.

```html
<fieldset class="segmented">
  <legend class="visually-hidden">Date range</legend>
  <label><input type="radio" name="range" value="day" /> Day</label>
  <label><input type="radio" name="range" value="week" checked /> Week</label>
  <label><input type="radio" name="range" value="month" /> Month</label>
</fieldset>
<style>
  .segmented { display: inline-flex; gap: 4px; padding: 4px; border: 0; border-radius: 10px; background: var(--muted); }
  .segmented input { position: absolute; opacity: 0; }
  .segmented label { position: relative; padding: 6px 12px; border-radius: 6px; color: var(--muted-foreground); transition: background-color 150ms ease-out; }
  .segmented label:has(:checked) { background: var(--background); color: var(--foreground); box-shadow: 0 1px 2px color-mix(in oklab, var(--foreground) 10%, transparent); }
  .segmented label:has(:focus-visible) { outline: 2px solid var(--ring); outline-offset: 2px; }
  .visually-hidden { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }
  @media (pointer: coarse) { .segmented label { padding-block: 12px; } }
  @media (prefers-reduced-motion: reduce) { .segmented label { transition: none; } }
</style>
```

**States.**
- Each segment selected; clicking the selected one keeps it selected (never empty).
- Hover, focus-visible, arrow keys between segments.
- Two controls on one page: each thumb moves only inside its own track.
- Touch pointer: 44px tall segments.
- Reduced motion: the thumb jumps without a spring.

**Source.**
- https://lawsofux.com/law-of-pr%C3%A4gnanz/
- https://ixdf.org/literature/topics/gestalt-principles
- https://motion.dev/docs/react-layout-animations
- https://motion.dev/docs/react-use-reduced-motion
- https://ui.shadcn.com/docs/components/toggle-group
