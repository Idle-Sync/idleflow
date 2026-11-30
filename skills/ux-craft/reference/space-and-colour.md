# Space and colour

Written against: shadcn/ui (CLI 4.23, Radix variant, Tailwind CSS v4.3), React 19.3, Next.js 16.4 App Router, Motion 14.14 (`motion/react`). Last checked: 2026-11-30.

How much room things get and how colour is shared out across a screen. A small spacing scale used the same way everywhere, and a colour split with one dominant hue, make a screen read as ordered before the end user reads a word.

## One spacing scale from a 4px base

**What and why.** Every gap, padding and margin comes from one short scale built on 4px. A small set of steps makes spacing decisions fast, keeps parallel work consistent, and lets a reviewer spot an off-scale value at a glance. Steps that roughly double keep each one clearly different from its neighbours.

**Numbers.** 4, 8, 16, 24, 32, 48px. Tailwind v4 computes spacing from `--spacing: 0.25rem` (4px), so the scale maps to these steps:

| px | rem | Tailwind step | typical use |
|---|---|---|---|
| 4 | 0.25 | `1` | icon to its text, items in a tight group |
| 8 | 0.5 | `2` | label to field, title to caption |
| 16 | 1 | `4` | between fields, card padding on phones |
| 24 | 1.5 | `6` | card padding on desktop, between cards |
| 32 | 2 | `8` | between sections |
| 48 | 3 | `12` | page top and bottom, between major regions |

Steps 3, 5, 7, 10 and 16 are off the scale; `px` (1px) is for hairlines only.

**Not when.** Optical fixes of 1 to 2px (see optical centering) and border widths are not spacing. Typography line height follows the type scale, not this one. Do not add a step because one layout "almost fits"; change the layout.

**shadcn.**

```tsx
// npx shadcn@latest add card skeleton
import { Card } from "@/components/ui/card"
import { Skeleton } from "@/components/ui/skeleton"

type Stat = { label: string; value: string; change: string }

export function StatGrid({ stats }: { stats: Stat[] | null }) {
  return (
    <section aria-labelledby="stats-heading" className="flex flex-col gap-4 md:gap-6">
      <h2 id="stats-heading" className="text-lg font-semibold">This month</h2>
      <div className="grid gap-4 sm:grid-cols-2 md:gap-6 lg:grid-cols-4">
        {stats === null
          ? Array.from({ length: 4 }, (_, i) => <Skeleton key={i} className="h-28 rounded-xl" />)
          : stats.map((stat) => (
              <Card key={stat.label} className="gap-2 p-4 md:p-6">
                <p className="truncate text-sm text-muted-foreground">{stat.label}</p>
                <p className="text-2xl font-semibold tabular-nums">{stat.value}</p>
                <p className="text-sm text-muted-foreground">{stat.change}</p>
              </Card>
            ))}
      </div>
      {stats?.length === 0 && <p className="text-sm text-muted-foreground">No activity yet this month.</p>}
    </section>
  )
}
```

**HTML/CSS.**

```css
:root {
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 16px;
  --space-4: 24px;
  --space-5: 32px;
  --space-6: 48px;
}
.stats { display: grid; gap: var(--space-3); }
.stat { display: flex; flex-direction: column; gap: var(--space-2); padding: var(--space-3); }
@media (min-width: 768px) {
  .stats { gap: var(--space-4); grid-template-columns: repeat(2, 1fr); }
  .stat { padding: var(--space-4); }
}
```

**States.**
- Loading (skeletons hold the same gaps), loaded, empty.
- A long label (truncates, padding unchanged).
- Each width from phone to desktop: steps change from 16 to 24px, never to an off-scale value.

**Source.**
- docs/research/design-knowledge.md §3.2 Take spacing from a scale
- https://tailwindcss.com/docs/theme
- https://tailwindcss.com/docs/padding
- https://m3.material.io/foundations/layout/understanding-layout/spacing

## About 8px between a label and its field

**What and why.** A label must sit visibly closer to its own field than to the field above, or the eye pairs it with the wrong input. About 8px between label and field, with 16px or more between fields, makes each pair read as one unit. Help and error text sit the same 8px below the field, so they belong to it too.

**Numbers.** Label to field 8px (`gap-2`). Field to help or error text 8px. Field to next field 16 to 24px (`gap-4` to `gap-6`). shadcn's `Field` uses `gap-3` (12px) by default; pass `gap-2` to tighten it.

**Not when.** Inline labels in a horizontal layout (a checkbox and its label) use 8px horizontally and align on the centre line. Dense data-entry tables use their own row rhythm. Never close the gap to 0 by putting the label inside the field as a placeholder.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add field input
import { useState } from "react"
import { Field, FieldDescription, FieldError, FieldLabel } from "@/components/ui/field"
import { Input } from "@/components/ui/input"

export function EmailField() {
  const [value, setValue] = useState("")
  const [touched, setTouched] = useState(false)
  const invalid = touched && !/^\S+@\S+\.\S+$/.test(value)

  return (
    <Field data-invalid={invalid} className="gap-2">
      <FieldLabel htmlFor="email">Work email</FieldLabel>
      <Input
        id="email"
        type="email"
        autoComplete="email"
        placeholder="name@company.com"
        value={value}
        aria-invalid={invalid}
        aria-describedby="email-help"
        onChange={(event) => setValue(event.target.value)}
        onBlur={() => setTouched(true)}
      />
      {invalid ? (
        <FieldError id="email-help">Enter an email address with an @ and a domain.</FieldError>
      ) : (
        <FieldDescription id="email-help">Invoices are sent to this address.</FieldDescription>
      )}
    </Field>
  )
}
```

**HTML/CSS.**

```html
<div class="field">
  <label for="email">Work email</label>
  <input id="email" type="email" autocomplete="email" aria-describedby="email-help" />
  <p id="email-help" class="help">Invoices are sent to this address.</p>
</div>
<style>
  .field { display: flex; flex-direction: column; gap: 8px; }
  .field + .field { margin-top: 16px; }
</style>
```

**States.**
- Empty, focused, typing, filled.
- Error after blur: the message replaces the help text in the same 8px slot, and the field does not jump by more than one line.
- Each width: the label stays above the field.

**Source.**
- docs/research/design-knowledge.md §3.1 Group by proximity
- https://www.nngroup.com/articles/form-design-white-space/
- https://ui.shadcn.com/docs/components/field

## About 32px between sections

**What and why.** Sections need a gap clearly larger than the gaps inside them, so the end user sees where one topic ends and the next begins without a divider. About 32px between sections, against 16 to 24px between fields, gives that jump. Breaking a long form into sections this way makes it feel shorter.

**Numbers.** Between sections 32px (`gap-8`); 48px (`gap-12`) between major page regions. Inside a section 16px (`gap-4`). shadcn's `FieldGroup` defaults to `gap-7` (28px) and `FieldSet` to `gap-6` (24px); set `gap-8` on the outer group.

**Not when.** A short form with one topic is one section; inventing headings and gaps for three fields adds noise. Do not add a divider line and 32px and a card border all at once; one separation cue is enough.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add button field input switch
import { useActionState } from "react"
import { Button } from "@/components/ui/button"
import { Field, FieldDescription, FieldGroup, FieldLabel, FieldLegend, FieldSet } from "@/components/ui/field"
import { Input } from "@/components/ui/input"
import { Switch } from "@/components/ui/switch"

async function save(_: string | null, form: FormData): Promise<string | null> {
  await new Promise((resolve) => setTimeout(resolve, 600))
  return `Saved for ${String(form.get("name") ?? "")}`
}

export function SettingsForm() {
  const [message, action, pending] = useActionState(save, null)

  return (
    <form action={action}>
      <FieldGroup className="gap-8">
        <FieldSet className="gap-4">
          <FieldLegend>Profile</FieldLegend>
          <Field className="gap-2">
            <FieldLabel htmlFor="name">Display name</FieldLabel>
            <Input id="name" name="name" autoComplete="name" />
          </Field>
        </FieldSet>
        <FieldSet className="gap-4">
          <FieldLegend>Notifications</FieldLegend>
          <Field orientation="horizontal">
            <FieldLabel htmlFor="digest">Weekly digest</FieldLabel>
            <Switch id="digest" name="digest" />
          </Field>
          <FieldDescription>A summary of activity, sent on Mondays.</FieldDescription>
        </FieldSet>
        <Field orientation="horizontal">
          <Button type="submit" disabled={pending}>{pending ? "Saving…" : "Save changes"}</Button>
          <p role="status" className="text-sm text-muted-foreground">{message}</p>
        </Field>
      </FieldGroup>
    </form>
  )
}
```

**HTML/CSS.**

```css
form { display: flex; flex-direction: column; gap: 32px; }
fieldset { display: flex; flex-direction: column; gap: 16px; border: 0; padding: 0; margin: 0; }
```

**Next.js.** Swap the local `save` for a server action in a `"use server"` file; `useActionState` and the pending flag work the same way.

**States.**
- Idle, saving (button disabled with a label change), saved (status message announced).
- Each width: the 32px section gap stays larger than every gap inside a section.

**Source.**
- docs/research/design-knowledge.md §3.1 Group by proximity
- docs/research/design-knowledge.md §3.6 Separate with space and contrast before lines
- https://www.nngroup.com/articles/form-design-white-space/
- https://ui.shadcn.com/docs/components/field
- https://react.dev/reference/react/useActionState

## About three spacing values per screen

**What and why.** A screen that uses six different gaps has no rhythm; one that uses three reads as deliberate. Pick one value for "tight" (inside a group), one for "related" (between items) and one for "separate" (between sections), all from the scale, and use them for every relationship of that kind on the screen. A responsive step (16px on phones to 24px on desktop) counts as the same role.

**Numbers.** Three roles, for example 8 / 16 / 32px (`2` / `4` / `8`), or 4 / 16 / 32 for denser screens. Four is acceptable when a screen has a page-level region gap (48px).

**Not when.** Component internals that shadcn already sets (button padding, input height) do not count toward the three. Do not force a fourth relationship into one of the three if it is genuinely different; rethink the grouping instead.

**shadcn.** This account screen uses three steps only: `2`, `4` and `8`.

```tsx
// npx shadcn@latest add avatar badge button card
import { Avatar, AvatarFallback } from "@/components/ui/avatar"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"

type Account = { name: string; email: string; plan: string; seats: number }

export function AccountScreen({ account }: { account: Account }) {
  return (
    <main className="flex flex-col gap-8 p-4 md:p-8">
      <header className="flex items-center gap-4">
        <Avatar className="size-12"><AvatarFallback>{account.name.slice(0, 2).toUpperCase()}</AvatarFallback></Avatar>
        <div className="flex min-w-0 flex-col gap-2">
          <h1 className="truncate text-xl font-semibold">{account.name}</h1>
          <p className="truncate text-sm text-muted-foreground">{account.email}</p>
        </div>
      </header>
      <Card className="gap-4 p-4">
        <div className="flex items-center gap-2">
          <h2 className="font-medium">Plan</h2>
          <Badge variant="secondary">{account.plan}</Badge>
        </div>
        <p className="text-sm text-muted-foreground tabular-nums">{account.seats} seats in use</p>
        <Button variant="outline" className="self-start">Change plan</Button>
      </Card>
    </main>
  )
}
```

A reviewer lists the steps a file uses; more than three or four distinct values, or any value off the scale, is a finding:

```bash
grep -oE '\b-?(p|m)[trblxy]?-[0-9.]+\b|\bgap(-[xy])?-[0-9.]+\b|\bspace-[xy]-[0-9.]+\b' app/account/page.tsx \
  | sed -E 's/.*-//' | sort -n | uniq -c
```

**HTML/CSS.**

```css
:root { --tight: 8px; --related: 16px; --separate: 32px; }
main { display: flex; flex-direction: column; gap: var(--separate); padding: var(--related); }
.card { display: flex; flex-direction: column; gap: var(--related); padding: var(--related); }
.title-row { display: flex; gap: var(--tight); }
@media (min-width: 768px) { main { padding: var(--separate); } }
```

**States.**
- A long name and email (truncate without changing any gap).
- Each width: page padding moves from 16 to 32px, both values already in the set.

**Source.**
- docs/research/design-knowledge.md §3.2 Take spacing from a scale
- https://m3.material.io/foundations/layout/understanding-layout/spacing
- https://www.nngroup.com/articles/principles-visual-design/

## Grouping by proximity with consistent spacing

**What and why.** Things that sit close together are read as one group, so the gap between groups has to be clearly larger than the gap inside them, and the same relationship has to get the same gap everywhere on the screen. A toolbar shows it well: buttons that do related things sit 4px apart, groups sit 16px apart, and no divider is needed.

**Numbers.** Inside a group 4 to 8px; between groups at least twice that, 16px or more. Touch targets stay at least 44x44px (`pointer-coarse:size-11`), so the gap never has to make up for a small hit area.

**Not when.** If groups are not visually distinct by spacing alone (very long toolbars, mixed controls), add a common region or a separator. Do not vary the gap between items of the same kind to fit the width; let the row wrap or move items into an overflow menu.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add button toggle-group
import { useState } from "react"
import { AlignCenter, AlignLeft, AlignRight, Bold, Italic, Redo2, Underline, Undo2 } from "lucide-react"
import { Button } from "@/components/ui/button"
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group"

const touch = "pointer-coarse:h-11 pointer-coarse:min-w-11"

export function EditorToolbar({ onUndo, onRedo }: { onUndo: () => void; onRedo: () => void }) {
  const [marks, setMarks] = useState<string[]>([])
  const [align, setAlign] = useState("left")

  return (
    <div role="toolbar" aria-label="Formatting" className="flex flex-wrap items-center gap-x-4 gap-y-2">
      <ToggleGroup type="multiple" spacing={1} value={marks} onValueChange={setMarks} aria-label="Text style">
        <ToggleGroupItem value="bold" aria-label="Bold" className={touch}><Bold /></ToggleGroupItem>
        <ToggleGroupItem value="italic" aria-label="Italic" className={touch}><Italic /></ToggleGroupItem>
        <ToggleGroupItem value="underline" aria-label="Underline" className={touch}><Underline /></ToggleGroupItem>
      </ToggleGroup>
      <ToggleGroup type="single" spacing={1} value={align} onValueChange={(next) => next && setAlign(next)} aria-label="Alignment">
        <ToggleGroupItem value="left" aria-label="Align left" className={touch}><AlignLeft /></ToggleGroupItem>
        <ToggleGroupItem value="center" aria-label="Align centre" className={touch}><AlignCenter /></ToggleGroupItem>
        <ToggleGroupItem value="right" aria-label="Align right" className={touch}><AlignRight /></ToggleGroupItem>
      </ToggleGroup>
      <div className="flex gap-1">
        <Button variant="ghost" size="icon" className="pointer-coarse:size-11" aria-label="Undo" onClick={onUndo}><Undo2 /></Button>
        <Button variant="ghost" size="icon" className="pointer-coarse:size-11" aria-label="Redo" onClick={onRedo}><Redo2 /></Button>
      </div>
    </div>
  )
}
```

**HTML/CSS.**

```css
.toolbar { display: flex; flex-wrap: wrap; align-items: center; column-gap: 16px; row-gap: 8px; }
.toolbar .group { display: flex; gap: 4px; }
.toolbar button { min-width: 36px; height: 36px; }
@media (pointer: coarse) { .toolbar button { min-width: 44px; height: 44px; } }
```

**States.**
- Hover, pressed (toggle on), focus-visible, keyboard arrows inside each group.
- Each width: groups wrap as whole units with an 8px row gap, never splitting a group.
- Touch pointer: every button grows to 44px.

**Source.**
- docs/research/design-knowledge.md §3.1 Group by proximity
- https://www.nngroup.com/articles/gestalt-proximity/
- https://lawsofux.com/law-of-proximity/
- https://ui.shadcn.com/docs/components/toggle-group

## The 60:30:10 colour split

**What and why.** About 60% of a screen is the dominant neutral surface, about 30% a secondary surface that structures it (cards, sidebars, muted panels), and about 10% an accent reserved for what matters most: the main action, the current selection, a key status. Holding the accent back is what makes it work; when everything is the accent colour, nothing stands out.

**Numbers.** 60% `background`, 30% `card`, `muted`, `secondary` and `sidebar`, 10% `primary` (plus `destructive` and chart colours where needed). In practice one or two `bg-primary` fills per view: the main call to action and, at most, one selection indicator. Text on each surface uses its paired `-foreground` token at 4.5:1 or more.

**Not when.** Data visualisation, where colour encodes values and follows its own palette rules. Marketing hero sections may invert the split for impact. Hover states use `accent` (a neutral in shadcn), not `primary`, so hovering does not inflate the 10%.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add button card tabs
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"

type Invoice = { id: string; customer: string; amount: string }

export function BillingScreen({ open, paid }: { open: Invoice[]; paid: Invoice[] }) {
  return (
    // 60%: the page surface
    <main className="flex min-h-dvh flex-col gap-8 bg-background p-4 text-foreground md:p-8">
      <div className="flex items-center justify-between gap-4">
        <h1 className="text-2xl font-semibold">Billing</h1>
        {/* 10%: the one main action */}
        <Button>New invoice</Button>
      </div>
      <Tabs defaultValue="open">
        {/* 30%: structure in muted and card surfaces */}
        <TabsList>
          <TabsTrigger value="open">Open</TabsTrigger>
          <TabsTrigger value="paid">Paid</TabsTrigger>
        </TabsList>
        {([["open", open], ["paid", paid]] as const).map(([value, rows]) => (
          <TabsContent key={value} value={value}>
            <Card>
              <CardHeader><CardTitle className="capitalize">{value} invoices</CardTitle></CardHeader>
              <CardContent>
                {rows.length === 0 ? (
                  <p className="text-sm text-muted-foreground">Nothing here yet.</p>
                ) : (
                  <ul className="flex flex-col gap-2">
                    {rows.map((row) => (
                      <li key={row.id} className="flex justify-between gap-4 rounded-md px-2 py-2 hover:bg-accent">
                        <span className="truncate">{row.customer}</span>
                        <span className="tabular-nums">{row.amount}</span>
                      </li>
                    ))}
                  </ul>
                )}
              </CardContent>
            </Card>
          </TabsContent>
        ))}
      </Tabs>
    </main>
  )
}
```

**HTML/CSS.**

```css
:root {
  --surface: oklch(0.99 0 0);       /* 60 */
  --surface-raised: oklch(0.96 0 0); /* 30 */
  --accent-fill: oklch(0.5 0.2 260); /* 10 */
}
body { background: var(--surface); }
.card, .sidebar { background: var(--surface-raised); }
.button-primary, [aria-current="page"]::before { background: var(--accent-fill); }
```

**States.**
- Each tab active; hover on a row (neutral `accent`, not `primary`).
- Empty list.
- Light and dark theme: the split holds in both.
- Squint test or a blurred screenshot: the primary button is the first thing the eye finds.

**Source.**
- docs/research/design-knowledge.md §2.5 Let neutrals carry most of the interface
- https://www.freecodecamp.org/news/the-60-30-10-rule-in-design/
- https://ui.shadcn.com/docs/theming
- https://m3.material.io/styles/color/roles

## One dominant hue with tinted neutrals

**What and why.** Pure greys next to a coloured accent look cold and unrelated to it. Giving every neutral (background, card, muted, border, muted text) a trace of the accent's hue ties the palette together, so the whole interface reads as one family with one dominant hue. Borders, shadows and secondary text on a tinted surface take the same hue instead of a flat grey.

**Numbers.** In OKLCH: neutrals at chroma 0.002 to 0.015 on the accent's hue, the accent at chroma 0.12 to 0.2. Keep lightness steps as in the base theme so contrast holds: muted text at 4.5:1 or more on `muted` and `background`, `primary-foreground` at 4.5:1 or more on `primary`. Measure each pair after tinting, because chroma shifts perceived contrast slightly.

**Not when.** Products that must look neutral next to the end user's own content (photo editors, design tools, video), where tinted greys distort colour judgement. Status colours (destructive, success, warning) keep their own hues. Do not tint so strongly that neutrals read as a second colour.

**shadcn.** The hue is one variable, so the theme stays brand-agnostic and a subtree can re-tint itself.

```css
/* app/globals.css: replaces the matching tokens in shadcn's :root and .dark blocks */
:root { --hue: 250; }
:root, [data-hue] {
  --background: oklch(0.995 0.002 var(--hue));
  --foreground: oklch(0.18 0.015 var(--hue));
  --card: oklch(1 0.001 var(--hue));
  --muted: oklch(0.965 0.008 var(--hue));
  --muted-foreground: oklch(0.5 0.02 var(--hue));
  --accent: oklch(0.955 0.012 var(--hue));
  --border: oklch(0.91 0.01 var(--hue));
  --primary: oklch(0.52 0.17 var(--hue));
  --primary-foreground: oklch(0.985 0.005 var(--hue));
  --ring: oklch(0.65 0.12 var(--hue));
}
.dark, .dark [data-hue] {
  --background: oklch(0.16 0.01 var(--hue));
  --foreground: oklch(0.97 0.005 var(--hue));
  --card: oklch(0.2 0.012 var(--hue));
  --muted: oklch(0.26 0.012 var(--hue));
  --muted-foreground: oklch(0.72 0.015 var(--hue));
  --accent: oklch(0.28 0.015 var(--hue));
  --border: oklch(1 0 0 / 10%);
  --primary: oklch(0.72 0.14 var(--hue));
  --primary-foreground: oklch(0.18 0.03 var(--hue));
  --ring: oklch(0.6 0.1 var(--hue));
}
```

```tsx
// npx shadcn@latest add button card
import type { CSSProperties } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"

export function HuePreview({ hue }: { hue: number }) {
  return (
    <div data-hue="" style={{ "--hue": hue } as CSSProperties} className="rounded-xl bg-background p-4 text-foreground">
      <Card>
        <CardHeader>
          <CardTitle>Workspace</CardTitle>
          <CardDescription>Neutrals carry a trace of hue {hue}.</CardDescription>
        </CardHeader>
        <CardContent className="flex gap-2">
          <Button>Primary</Button>
          <Button variant="outline">Outline</Button>
        </CardContent>
      </Card>
    </div>
  )
}
```

**HTML/CSS.** The CSS block above works unchanged without React: set `--hue` on `:root`, or on any element with a `data-hue` attribute.

**States.**
- Light and dark theme.
- Two or three hues side by side (`HuePreview` with different values): each looks like one family.
- Contrast of `muted-foreground` on `muted`, `primary-foreground` on `primary`, and `foreground` on `background`, measured after tinting.
- Focus ring visible on the tinted background.

**Source.**
- https://vercel.com/design/guidelines
- https://ui.shadcn.com/docs/theming
- https://developer.apple.com/design/human-interface-guidelines/color
- https://developer.mozilla.org/en-US/docs/Web/CSS/color_value/oklch
