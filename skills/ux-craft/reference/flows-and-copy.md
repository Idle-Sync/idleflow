# Flows and copy

Written against: shadcn/ui (CLI 4.23, Radix variant, Tailwind CSS v4.3), React 19.3, Next.js 16.4 App Router, Motion 14.14 (`motion/react`). Last checked: 2026-11-30.

The work that comes before and around the screens: mapping each journey, structuring and naming the product, writing the words as part of the spec, getting a new end user to a first useful result, and setting a response-time budget for each action. Code appears only where it helps; the rest is templates and checks. The examples use shadcn's Radix variant; on the Base UI variant, `asChild` becomes the `render` prop.

## Flows before screens

**What and why.** A screen designed alone handles the path its designer pictured and nothing else. Mapping each journey first, with every entry, step, decision, exit and dead end, shows which screens are needed, which states each one must handle, and where an end user can get stuck, before any of it is drawn.

**Numbers.**
- One flow map per journey (a goal the end user has, from first intent to done), not per screen.
- Every decision has at least two outgoing branches; every branch ends at an exit or rejoins a step.
- Zero dead ends: each error, empty and permission state has a way forward or back.

**Not when.** A single-screen change with no new path (a label, a colour, a layout tweak inside one state) does not need a flow map. Do not map every theoretical branch of a complex system in one diagram; split by journey.

**Template.** Write the map in the spec as plain text. The screen list at the end is what the design work then covers.

```text
Flow: <journey name, in the end user's words>
Goal: <what the end user wants done, one sentence>
Who: <roles or segments that take this path>
Entry points:
  E1 <screen or event> -> <control or trigger>
  E2 <deep link, notification, empty state, search result>
Preconditions: <signed in, role, data that must exist>
Steps:
  S1 <what the end user does> -> S2
  S2 <what the end user does> -> D1
Decisions:
  D1 <question the system or the end user answers>
     yes -> S3
     no  -> X2
Exits:
  X1 Success: <what is shown, what changed, the next useful action>
  X2 <failure or alternative>: <message, how input is kept, where it leads>
  X3 Cancel or back: <where it returns, what is kept or discarded>
Dead ends found (each must get a way out before screens are drawn):
  - <state> at <step>: <fix>
Screens and states needed:
  - <screen>: <states: empty, loading, partial, error, success, no permission>
```

A filled-in map, for reference:

```text
Flow: Invite a teammate
Goal: Give a colleague access to the workspace
Who: Owners and admins
Entry points:
  E1 Team page -> "Invite teammates" button
  E2 Projects empty state -> "Invite your team"
Preconditions: signed in; role is owner or admin
Steps:
  S1 Enter one or more email addresses -> S2
  S2 Choose a role (default: Member) -> D1
Decisions:
  D1 Seats left for every address?
     yes -> X1
     no  -> X2
Exits:
  X1 Success: invites sent; the team list shows each address as "Invited"; toast with Undo
  X2 Not enough seats: says how many seats are free; offers "Add seats" or send to fewer; addresses kept
  X3 Cancel: back to the entry screen; nothing sent
Dead ends found:
  - An address already on the team at S1: inline message on that address; the others still go out
  - A member (not admin) opens the invite link at E1: show who can invite, not a blank page
Screens and states needed:
  - Invite dialog: empty, typing, invalid address, already a member, sending, sent, seats exceeded
  - Team list: with an "Invited" row, resend and revoke actions
```

**HTML/CSS.** None: this practice has no code-level core.

**States.** The map itself lists them; a reviewer checks that every exit and dead end in the map has a screen state in the build.

**Source.**
- https://www.nngroup.com/articles/user-journeys-vs-user-flows/ <!-- vocab: allow -->
- https://www.nngroup.com/articles/task-analysis/
- https://www.nngroup.com/articles/customer-journey-mapping/

## Information architecture

**What and why.** Information architecture is how the product's content and functions are grouped, labelled and connected; navigation is only its visible surface. A structure that follows how end users think about the domain lets them predict where things are. One that mirrors the company's org chart or the database schema makes them hunt.

**Numbers.**
- No fixed depth or breadth; go flatter when categories are distinct and recognisable, and add an intermediate level only when one level would be too long to scan.
- Each item lives in one place in the hierarchy; cross-links can point to it from elsewhere.
- Validate with card sorting (to find the groups end users expect) and tree testing (to check that end users can find items in the proposed structure before it is built).

**Not when.** Do not restructure a mature product without evidence; existing end users have learned the current places. Do not create a category for one item.

**How to check.** List every destination and function. For each top-level group, write one sentence that says what belongs there; if two sentences overlap, the groups overlap. Then pick the five most common tasks and trace where an end user would look first. A task whose answer is "it depends" or sits under a label that does not hint at it (weak information scent) is a finding.

**HTML/CSS.** None: this practice has no code-level core. The structure appears in code as the route tree (`app/` folders in Next.js), which should match the hierarchy.

**States.**
- Each top-level section reachable at every width (see the navigation practice for how it adapts).
- Breadcrumbs or a clear back path at the deepest level.

**Source.**
- docs/research/design-knowledge.md §7.2 Match with the real world
- https://www.nngroup.com/articles/ia-vs-navigation/
- https://www.nngroup.com/articles/flat-vs-deep-hierarchy/
- https://www.nngroup.com/articles/card-sorting-definition/
- https://www.nngroup.com/articles/tree-testing/
- https://www.nngroup.com/articles/information-scent/

## Naming in the end user's words

**What and why.** Labels, menu items, headings and messages use the words end users already use for the thing, not the team's internal names, the database table or the marketing name. A familiar word is recognised at a glance; an internal one has to be learned, and end users cannot search for a word they do not know.

**Numbers.**
- One term per concept across the whole product: if it is a "project" in the nav, it is a "project" in the button, the email and the error message.
- Keep a glossary in the repo: the term, what it means, and the words never to use for it.

**Not when.** Do not drop a precise domain term end users in that domain rely on (a clinician's or an accountant's vocabulary) for a vaguer everyday one. Do not rename a feature end users already know without a transition.

**How to check.** Collect the words end users use: support tickets, search logs, interview notes, the competitors in the category. Compare them to every label on the screen. A label that appears in none of those sources, or two different words for one concept, is a finding.

**HTML/CSS.** None: this practice has no code-level core.

**States.**
- Every place the term appears: navigation, headings, buttons, empty states, errors, emails, notifications.

**Source.**
- docs/research/design-knowledge.md §7.2 Match with the real world
- https://www.nngroup.com/articles/match-system-real-world/
- https://www.nngroup.com/articles/ui-copy/
- https://www.nngroup.com/articles/plain-language-experts/

## Microcopy as part of the spec

**What and why.** The words on a screen (labels, button text, hints, empty states, confirmations, errors) are part of the design, not filler for later. A spec that leaves them as "Lorem ipsum" or "Button" lets the implementer invent them under time pressure, and the reviewer has nothing to check against.

**Numbers.**
- Buttons: a verb plus an object ("Save changes", "Invite teammates"), never "Submit", "OK" or "Click here". The confirm button repeats the action named in the title.
- Labels: a noun or short question, always visible above the field; the placeholder only shows a format or example.
- Empty states: what this place is for, why it is empty, and one action to fill it.
- Sentence case for interface text unless the design system says otherwise; one choice across the product.
- Loading text ends with an ellipsis: "Saving…".

**Not when.** No humour in errors or repeated messages; it wears thin. No explanatory paragraphs where a clearer label would do.

**Template.** Each screen in the spec carries a copy table covering every state.

```text
Screen: Projects list
| Element               | State   | Text                                                         |
|-----------------------|---------|--------------------------------------------------------------|
| Page title            | all     | Projects                                                     |
| Primary button        | all     | New project                                                  |
| Empty title           | empty   | No projects yet                                              |
| Empty body            | empty   | Projects keep a team's files and tasks together.             |
| Empty action          | empty   | Create a project                                             |
| Search, no match      | search  | No projects match "{query}". Check the spelling or clear it. |
| Load error            | error   | Projects did not load. Check your connection and try again.  |
| Retry button          | error   | Try again                                                    |
```

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add empty button
import { FolderPlusIcon } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from "@/components/ui/empty"

export function ProjectsEmpty({ onCreate }: { onCreate: () => void }) {
  return (
    <Empty className="border border-dashed border-border">
      <EmptyHeader>
        <EmptyMedia variant="icon">
          <FolderPlusIcon />
        </EmptyMedia>
        <EmptyTitle>No projects yet</EmptyTitle>
        <EmptyDescription>Projects keep a team&apos;s files and tasks together.</EmptyDescription>
      </EmptyHeader>
      <EmptyContent>
        <Button onClick={onCreate}>Create a project</Button>
      </EmptyContent>
    </Empty>
  )
}
```

**HTML/CSS.** None: the practice is the words, which go into any markup unchanged.

**States.**
- Every row of the copy table, each seen in the build: empty, populated, search with no match, error.
- Longest real values (names, translated strings) at phone width.

**Source.**
- https://www.nngroup.com/articles/ui-copy/
- https://www.nngroup.com/articles/empty-state-interface-design/
- https://www.gov.uk/service-manual/design/writing-for-user-interfaces <!-- vocab: allow -->
- https://vercel.com/design/guidelines

## Clear error messages

**What and why.** An error message has one job: get the end user going again. It says what happened in plain words, why if that helps, and exactly what to do next, next to the thing that went wrong, without losing anything they entered.

**Numbers.**
- Three parts: what happened, the cause when known, and the fix or next step. One or two short sentences.
- Show field errors on submit or on leaving a field the end user has changed, not while they are still typing; on submit, move focus to the first field with an error.
- A different message for each kind of problem (empty, too long, wrong format, taken), never "Invalid input" or "An error occurred".
- Keep everything entered, including the wrong value, so it can be corrected.
- Error codes only as a secondary detail for support ("Reference: E1042").

**Not when.** No modal dialog for a field error; reserve blocking dialogs for failures that stop the whole task. Do not blame ("You entered…", "illegal"), do not apologise in place of a fix, no "oops". Permission and eligibility problems are not errors on a field: explain them on their own screen or notice.

**Rules for the words.**
- Empty field: an instruction. "Enter your email address", not "Email is required".
- Wrong value: say what is expected. "Enter an email address like name@example.com".
- System failure: say what did not happen and what is kept. "Your changes were not saved. They are still here; try again in a moment."
- Match the label's wording so the message points at its field.

**shadcn.** One component renders the system-failure pattern; the mapping keeps messages specific per cause.

```tsx
"use client"
// npx shadcn@latest add alert button
import { AlertCircleIcon } from "lucide-react"
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { Button } from "@/components/ui/button"

export type Failure = "offline" | "timeout" | "conflict" | "server"

const MESSAGES: Record<Failure, { title: string; body: string; retry: boolean }> = {
  offline: { title: "You are offline", body: "Your changes are kept on this page. They will save when you try again online.", retry: true },
  timeout: { title: "Saving took too long", body: "Nothing was lost. Try again; if it keeps happening, check your connection.", retry: true },
  conflict: { title: "Someone else changed this", body: "Reload to see their version. Your text is copied below so you can add it back.", retry: false },
  server: { title: "Your changes were not saved", body: "This is a problem on our side. Your changes are still here; try again in a moment.", retry: true },
}

export function SaveError({ failure, reference, onRetry }: { failure: Failure; reference?: string; onRetry: () => void }) {
  const message = MESSAGES[failure]
  return (
    <Alert variant="destructive" role="alert">
      <AlertCircleIcon />
      <AlertTitle>{message.title}</AlertTitle>
      <AlertDescription>
        <p>{message.body}</p>
        {reference && <p className="text-xs">Reference for support: {reference}</p>}
        {message.retry && (
          <Button variant="outline" size="sm" className="mt-2" onClick={onRetry}>
            Try again
          </Button>
        )}
      </AlertDescription>
    </Alert>
  )
}
```

For field errors use `Field`, `FieldError` and `aria-invalid` (the shadcn `FieldError` already renders `role="alert"`); `laws.md` (Postel's law) has a field-level example.

**HTML/CSS.**

```html
<label for="email">Email address</label>
<p id="email-error" class="error" hidden>Enter an email address like name@example.com</p>
<input id="email" type="email" aria-describedby="email-error">
<script>
  const input = document.getElementById("email")
  const error = document.getElementById("email-error")
  input.form.addEventListener("submit", (event) => {
    if (input.validity.valid) return
    event.preventDefault()
    error.hidden = false
    input.setAttribute("aria-invalid", "true")
    input.focus()
  })
</script>
```

**States.**
- Each failure kind, with and without a reference code.
- Retry that succeeds (the alert goes away) and retry that fails again (the alert stays, focus is not stolen).
- Field error on submit, corrected, then valid; input kept throughout.
- Screen reader announcement of the error.

**Source.**
- docs/research/design-knowledge.md §7.6 Error recovery
- docs/research/design-knowledge.md §8.4 Write errors that say what to do
- https://www.nngroup.com/articles/error-message-guidelines/
- https://www.nngroup.com/articles/errors-forms-design-guidelines/
- https://design-system.service.gov.uk/components/error-message/
- https://www.w3.org/WAI/WCAG22/Understanding/error-identification.html
- https://www.w3.org/WAI/WCAG22/Understanding/error-suggestion.html

## Onboarding to a first useful result

**What and why.** A new end user decides whether the product is worth it in the first session, by whether they got something useful out of it. Onboarding should lead to that first useful result (a first project with real content, a first report, a first message sent) by doing it, not by touring the interface before they have a reason to care.

**Numbers.**
- Name the first useful result in the spec, and count the steps from sign-up to it; every step that is not needed for it moves later.
- A setup checklist of 3 to 5 items, with the first one already done (the account) as a real head start.
- Prefill with sample data or a template where an empty start would leave nothing to see.
- Tours and coach marks: none up front; contextual tips appear the first time a feature is reached, one at a time, and can be dismissed for good.

**Not when.** Do not block the product behind a multi-step tutorial or a long profile form. Do not keep the checklist forever: it disappears when done or when dismissed. Products used once (a checkout, a form service) do not need onboarding; they need a clear flow.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add card button progress
import Link from "next/link"
import { CheckCircle2Icon, CircleIcon, XIcon } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card, CardAction, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"

export type SetupStep = { id: string; label: string; hint: string; href: string; done: boolean }

export function SetupChecklist({ steps, onDismiss }: { steps: SetupStep[]; onDismiss: () => void }) {
  const done = steps.filter((step) => step.done).length
  if (done === steps.length) return null
  const next = steps.find((step) => !step.done)

  return (
    <Card>
      <CardHeader>
        <CardTitle>Get your first report</CardTitle>
        <CardDescription>{done} of {steps.length} done</CardDescription>
        <CardAction>
          <Button variant="ghost" size="icon-sm" aria-label="Hide setup checklist" onClick={onDismiss}>
            <XIcon />
          </Button>
        </CardAction>
      </CardHeader>
      <CardContent className="space-y-4">
        <Progress value={(done / steps.length) * 100} aria-label="Setup progress" />
        <ol className="space-y-2">
          {steps.map((step) => (
            <li key={step.id} className="flex items-start gap-3">
              {step.done ? <CheckCircle2Icon className="mt-0.5 size-5 text-primary" aria-hidden /> : <CircleIcon className="mt-0.5 size-5 text-muted-foreground" aria-hidden />}
              <div className="flex-1">
                <p className={step.done ? "text-muted-foreground line-through" : "font-medium"}>
                  {step.label}
                  {step.done && <span className="sr-only"> (done)</span>}
                </p>
                {!step.done && <p className="text-sm text-muted-foreground">{step.hint}</p>}
              </div>
              {step === next && (
                <Button asChild size="sm">
                  <Link href={step.href}>Start</Link>
                </Button>
              )}
            </li>
          ))}
        </ol>
      </CardContent>
    </Card>
  )
}
```

Steps are marked done by the product when the end user actually does the task (a first data source connected, a first report saved), not by ticking a box.

**HTML/CSS.** None: the checklist is ordinary markup; the practice is choosing the steps.

**Next.js.** Read the steps' `done` flags on the server (a server component that queries the account) and pass them in, so the checklist is right on first paint with no flash of unfinished steps.

**States.**
- First visit (only the account step done), partway, last step left, all done (checklist gone), dismissed (gone, and reachable again from help or settings).
- Long hints at phone width.
- Keyboard: the Start link and the dismiss button in order.

**Source.**
- https://www.nngroup.com/articles/onboarding-tutorials/
- https://www.nngroup.com/articles/mobile-app-onboarding/
- https://www.nngroup.com/articles/empty-state-interface-design/
- https://lawsofux.com/goal-gradient-effect/

## Response-time budgets per action

**What and why.** How long an action may take, and what the end user sees while it runs, is a design decision made per action, not left to whatever the network does. Three limits from the research on human attention set the budgets: under 0.1 s feels instant, under 1 s keeps the train of thought, and over 10 s loses attention unless progress is shown.

**Numbers.**

| Budget | What the end user sees | Typical actions |
|---|---|---|
| Under 100 ms | The result itself, or an optimistic result; a pressed state at most | Toggles, typing, selection, local filters, opening a menu |
| 100 ms to 1 s | Pressed or pending state on the control; no spinner for the first 300 ms, so fast responses do not flicker | Saving a form, loading the next page, search |
| 1 s to 10 s | Skeleton of the coming content, or a spinner with a label that says what is happening ("Loading invoices…") | Reports, uploads of a few MB, first load of a heavy page |
| Over 10 s | Progress bar with percentage or steps, a time estimate, a way to cancel, and the freedom to leave and be notified | Exports, imports, video processing, large uploads |

- Write the budget for each action into the spec next to its flow step.
- Once a spinner appears, keep it at least 300 to 500 ms so it does not flash.
- An action known to take over 10 s shows the progress view at once, not after 10 s.
- Writes (POST, PATCH, DELETE) aim to complete in under 500 ms.

**Not when.** Do not add artificial delays to look thorough on routine actions. Do not show a percentage you cannot measure; use steps ("2 of 3: Building the file") instead.

**shadcn.** One control that escalates its feedback as time passes: pressed state, then spinner after 300 ms, then a status line after 1 s, then progress, estimate and Cancel after 10 s.

```tsx
"use client"
// npx shadcn@latest add button progress spinner
import { useEffect, useRef, useState } from "react"
import { Button } from "@/components/ui/button"
import { Progress } from "@/components/ui/progress"
import { Spinner } from "@/components/ui/spinner"

type Run = (onProgress: (fraction: number) => void, signal: AbortSignal) => Promise<void>
type Outcome = "done" | "failed" | "cancelled" | null

export function ExportButton({ run }: { run: Run }) {
  const [startedAt, setStartedAt] = useState<number | null>(null)
  const [now, setNow] = useState(0)
  const [progress, setProgress] = useState(0)
  const [outcome, setOutcome] = useState<Outcome>(null)
  const controller = useRef<AbortController | null>(null)

  useEffect(() => {
    if (startedAt === null) return
    const id = setInterval(() => setNow(performance.now()), 200)
    return () => clearInterval(id)
  }, [startedAt])

  async function start() {
    const abort = new AbortController()
    controller.current = abort
    const t = performance.now()
    setOutcome(null)
    setProgress(0)
    setStartedAt(t)
    setNow(t)
    try {
      await run(setProgress, abort.signal)
      setOutcome("done")
    } catch {
      setOutcome(abort.signal.aborted ? "cancelled" : "failed")
    } finally {
      setStartedAt(null)
    }
  }

  const busy = startedAt !== null
  const elapsed = busy ? now - startedAt : 0
  const secondsLeft = progress > 0.05 ? Math.ceil((elapsed / progress - elapsed) / 1000) : null

  return (
    <div className="space-y-3">
      <Button onClick={start} disabled={busy}>
        {busy && elapsed > 300 && <Spinner />}
        {busy ? "Exporting…" : "Export CSV"}
      </Button>
      {busy && elapsed > 10_000 && (
        <div className="space-y-2">
          <Progress value={progress * 100} aria-label="Export progress" />
          <div className="flex items-center justify-between gap-2 text-sm text-muted-foreground tabular-nums">
            <span>{Math.round(progress * 100)}%{secondsLeft !== null && `, about ${secondsLeft} s left`}</span>
            <Button variant="outline" size="sm" onClick={() => controller.current?.abort()}>Cancel export</Button>
          </div>
        </div>
      )}
      <p role="status" className="text-sm text-muted-foreground">
        {busy && elapsed > 1000 && elapsed <= 10_000 && "Collecting rows for the export…"}
        {!busy && outcome === "done" && "Export ready. The file is in your downloads."}
        {!busy && outcome === "cancelled" && "Export cancelled. Nothing was downloaded."}
        {!busy && outcome === "failed" && "The export did not finish. Try again; your filters are kept."}
      </p>
    </div>
  )
}
```

**HTML/CSS.** The same escalation in plain JS: start timers at 300 ms, 1 s and 10 s when the request begins, reveal the spinner, status line and progress view as each fires, and clear all three when it ends. The progress view uses `<progress>` and a cancel button wired to an `AbortController`.

**Next.js.** For page loads, `loading.js` in a route segment shows a skeleton through Suspense while the server renders; give heavy parts their own `<Suspense>` boundary so the rest of the page arrives within budget.

**States.**
- Finishes under 300 ms (no spinner), at about 2 s (spinner and status line), over 10 s (progress, estimate, cancel).
- Cancelled, failed, done; started again after each.
- Progress unknown (no estimate shown).
- Status line announced by screen readers (`role="status"`).
- Throttled network in the browser's dev tools to reach each band.

**Source.**
- docs/research/design-knowledge.md §7.9 Response-time limits
- https://www.nngroup.com/articles/response-times-3-important-limits/
- https://www.nngroup.com/articles/progress-indicators/
- https://www.nngroup.com/articles/skeleton-screens/
- https://lawsofux.com/doherty-threshold/
- https://vercel.com/design/guidelines
- https://nextjs.org/docs/app/api-reference/file-conventions/loading
