# Forms

Written against: shadcn/ui (CLI 4.23, Radix variant, Tailwind CSS v4.3), React 19.3, Next.js 16.4 App Router, Motion 14.14 (`motion/react`). Last checked: 2026-11-30.

How a form tells the end user what each field wants, when it says something is wrong, and how it keeps their work. The examples use shadcn's `Field` family (`Field`, `FieldLabel`, `FieldDescription`, `FieldError`, `FieldGroup`), which replaced the older `Form` component in the shadcn docs; `FieldLabel` renders shadcn's `Label`.

## Labels above fields

**What and why.** Every field has a visible label, placed above it and close to it. A label above the field is read in one downward pass with the field, works at every width, and leaves room for long translations. Keep the label closer to its own field than to the field above, so each pair reads as one unit.

**Numbers.**
- About 8 px between label and field: `Field` stacks its children with `gap-2` (8 px).
- Space between fields clearly larger than 8 px: `FieldGroup` uses `gap-5` (20 px) in the current style.
- Label text: short, sentence case, no trailing colon.
- Checkboxes and switches: the label sits to the right, with `Field orientation="horizontal"`.

**Not when.** Do not put the label beside the field on narrow screens; side labels only suit wide, dense forms such as settings tables, and still need about 8 px to the field. Do not use a floating label that shrinks into the border unless space is truly tight; it still hides the hint and shrinks the text.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add field input switch
import { Field, FieldGroup, FieldLabel } from "@/components/ui/field"
import { Input } from "@/components/ui/input"
import { Switch } from "@/components/ui/switch"

export function ProfileFields({ disabled }: { disabled: boolean }) {
  return (
    <FieldGroup className="max-w-md">
      <Field data-disabled={disabled}>
        <FieldLabel htmlFor="full-name">Full name</FieldLabel>
        <Input id="full-name" name="name" autoComplete="name" disabled={disabled} />
      </Field>
      <Field data-disabled={disabled}>
        <FieldLabel htmlFor="job-title">Job title</FieldLabel>
        <Input id="job-title" name="jobTitle" autoComplete="organization-title" disabled={disabled} />
      </Field>
      <Field orientation="horizontal" data-disabled={disabled}>
        <Switch id="public-profile" name="public" disabled={disabled} />
        <FieldLabel htmlFor="public-profile">Show my profile to other teams</FieldLabel>
      </Field>
    </FieldGroup>
  )
}
```

**HTML/CSS.**

```html
<div class="field">
  <label for="full-name">Full name</label>
  <input id="full-name" name="name" autocomplete="name">
</div>
<style>
  .field { display: flex; flex-direction: column; gap: 8px; }
  .field + .field { margin-top: 20px; }
  .field label { font-weight: 500; }
  .field input { min-height: 44px; }
</style>
```

**States.** empty; focused (label stays visible, focus ring on the field); filled; disabled (label and field dimmed together); a long label that wraps at 320 px; 200 % zoom; a click on the label focuses the field.

**Source.**
- docs/research/design-knowledge.md §8.1 Keep labels visible; placeholders are not labels
- https://ui.shadcn.com/docs/components/radix/field
- https://www.uxmatters.com/mt/archives/2006/07/label-placement-in-forms.php
- https://design-system.service.gov.uk/components/text-input/
- https://www.w3.org/WAI/WCAG22/Understanding/labels-or-instructions.html

## Placeholders hint, they never label

**What and why.** A placeholder shows the expected format or an example value (`name@example.com`, `+44 20 7946 0000`, `sk-0123…`). It disappears as soon as typing starts and some screen readers skip it, so it never carries the label or anything the end user must remember. It must stay readable, yet look clearly lighter than typed text, so an empty field never looks filled in.

**Numbers.**
- Placeholder contrast at least 4.5:1 against the field background (WCAG 1.4.3 covers placeholder text).
- shadcn's Input uses `placeholder:text-muted-foreground`. In the neutral theme that is about 4.7:1 on white against about 19.8:1 for typed `text-foreground`, and about 7.6:1 against about 19:1 on the dark background: readable, and clearly lighter. Measure again after changing either token.
- Example values only; Vercel's guidelines suggest ending a placeholder that trails off with an ellipsis (`Search projects…`).

**Not when.** No placeholder that repeats the label ("Email" under "Email"). No placeholder that looks like a real default value the end user might skip. No placeholder in place of a label, even in a compact search bar: give it an `aria-label` or a visually hidden label.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add field input
import { useState } from "react"
import { Field, FieldLabel } from "@/components/ui/field"
import { Input } from "@/components/ui/input"

export function WorkEmail() {
  const [value, setValue] = useState("")
  return (
    <Field className="max-w-sm">
      <FieldLabel htmlFor="work-email">Work email</FieldLabel>
      <Input
        id="work-email"
        name="email"
        type="email"
        autoComplete="email"
        spellCheck={false}
        value={value}
        onChange={(event) => setValue(event.target.value)}
        placeholder="name@company.com"
        className="text-foreground placeholder:text-muted-foreground"
      />
    </Field>
  )
}
```

**HTML/CSS.**

```html
<label for="work-email">Work email</label>
<input id="work-email" type="email" autocomplete="email" spellcheck="false" placeholder="name@company.com">
<style>
  input { color: var(--foreground); }
  input::placeholder { color: var(--muted-foreground); opacity: 1; } /* Firefox lowers placeholder opacity by default */
</style>
```

**States.** empty (placeholder lighter than any typed text); focused and empty (placeholder still shown); typing (placeholder gone, label still there); filled; error (placeholder and label unchanged, error below); dark theme contrast; Windows high-contrast mode.

**Source.**
- docs/research/design-knowledge.md §8.1 Keep labels visible; placeholders are not labels
- https://www.nngroup.com/articles/form-design-placeholders/
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- https://developer.mozilla.org/en-US/docs/Web/CSS/::placeholder
- https://vercel.com/design/guidelines
- https://ui.shadcn.com/docs/components/radix/input

## Help text for rules and instructions

**What and why.** Rules, formats and consequences ("At least 12 characters", "Shown on invoices", "We never share it") go in help text under the field, where they stay visible while the end user types and are read out with the field. A rule hidden in a placeholder is gone the moment it is needed. Where the rule can be checked as the end user types (a new password), the help text can show progress live.

**Numbers.** One short sentence, no links; tie it to the field with `aria-describedby`; place it right under the field, about 8 px below (the same `Field` gap). Live checks update on every keystroke but announce politely, never as an alert.

**Not when.** Not for something obvious from the label. Not paragraphs: long guidance belongs on the page before the form or in a linked page. Not duplicated in a tooltip.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add field input
import { useState } from "react"
import { CheckIcon, CircleIcon } from "lucide-react"
import { Field, FieldDescription, FieldLabel } from "@/components/ui/field"
import { Input } from "@/components/ui/input"

const rules = [
  { id: "length", text: "At least 12 characters", test: (v: string) => v.length >= 12 },
  { id: "mixed", text: "A letter and a number", test: (v: string) => /[a-z]/i.test(v) && /\d/.test(v) },
]

export function NewPassword() {
  const [value, setValue] = useState("")
  return (
    <Field className="max-w-sm">
      <FieldLabel htmlFor="new-password">New password</FieldLabel>
      <Input
        id="new-password"
        name="password"
        type="password"
        autoComplete="new-password"
        aria-describedby="new-password-help"
        value={value}
        onChange={(event) => setValue(event.target.value)}
      />
      <FieldDescription id="new-password-help" aria-live="polite">
        {rules.map((rule) => {
          const met = rule.test(value)
          return (
            <span key={rule.id} className={met ? "flex items-center gap-1.5 text-foreground" : "flex items-center gap-1.5"}>
              {met ? <CheckIcon className="size-3.5" aria-hidden="true" /> : <CircleIcon className="size-3.5" aria-hidden="true" />}
              {rule.text}
              <span className="sr-only">{met ? "(done)" : "(not yet)"}</span>
            </span>
          )
        })}
      </FieldDescription>
    </Field>
  )
}
```

**HTML/CSS.**

```html
<label for="vat">VAT number</label>
<input id="vat" name="vat" aria-describedby="vat-help" placeholder="GB123456789" spellcheck="false">
<p id="vat-help" class="help">Shown on every invoice you send</p>
<style>
  label { display: block; margin-bottom: 8px; }
  .help { margin-top: 8px; font-size: .875rem; color: var(--muted-foreground); }
</style>
```

**States.** empty (all rules shown, none met); typing (rules tick as they are met); all met; field focused and blurred (help stays); error (error message added under the help, help not removed); screen reader (the help is read with the field).

**Source.**
- docs/research/design-knowledge.md §8.1 Keep labels visible; placeholders are not labels
- https://www.nngroup.com/articles/form-design-placeholders/
- https://design-system.service.gov.uk/components/text-input/
- https://www.w3.org/WAI/tutorials/forms/instructions/
- https://ui.shadcn.com/docs/components/radix/field

## Errors next to the field, input kept

**What and why.** An error appears directly under the field it belongs to, says what is wrong and how to fix it, and leaves everything the end user typed in place. After a failed submit, focus moves to the first field in error. A list of errors at the top of a long form can add an overview, but never replaces the message at the field.

**Numbers.**
- Error under the field and its help, about 8 px below; colour plus text (never colour alone), with `aria-invalid` on the field.
- One sentence that names the fix: "Enter a date in the past", not "Invalid date".
- React resets uncontrolled fields after a form Action completes without throwing, including one that returns validation errors; return the submitted values from the Action and feed them back as `defaultValue` so nothing is lost.

**Not when.** Do not clear a field because its value was invalid. Do not show errors in a toast or an alert dialog. Do not disable the submit button to signal errors; let the submit run and show what is missing.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add field input button spinner
import { useActionState, useEffect, useRef } from "react"
import { Button } from "@/components/ui/button"
import { Field, FieldError, FieldGroup, FieldLabel } from "@/components/ui/field"
import { Input } from "@/components/ui/input"
import { Spinner } from "@/components/ui/spinner"

export type SignupState = {
  values: { name: string; email: string }
  errors: Partial<Record<"name" | "email", string>>
  ok: boolean
}

export function SignupForm({ action }: { action: (prev: SignupState, data: FormData) => Promise<SignupState> }) {
  const [state, formAction, pending] = useActionState(action, { values: { name: "", email: "" }, errors: {}, ok: false })
  const formRef = useRef<HTMLFormElement>(null)

  useEffect(() => {
    formRef.current?.querySelector<HTMLElement>("[aria-invalid=true]")?.focus()
  }, [state])

  return (
    <form ref={formRef} action={formAction} noValidate className="max-w-sm">
      <FieldGroup>
        <Field data-invalid={!!state.errors.name}>
          <FieldLabel htmlFor="su-name">Full name</FieldLabel>
          <Input id="su-name" name="name" autoComplete="name" defaultValue={state.values.name}
            aria-invalid={!!state.errors.name} aria-describedby={state.errors.name ? "su-name-error" : undefined} />
          {state.errors.name && <FieldError id="su-name-error">{state.errors.name}</FieldError>}
        </Field>
        <Field data-invalid={!!state.errors.email}>
          <FieldLabel htmlFor="su-email">Email</FieldLabel>
          <Input id="su-email" name="email" type="email" autoComplete="email" spellCheck={false}
            defaultValue={state.values.email} aria-invalid={!!state.errors.email}
            aria-describedby={state.errors.email ? "su-email-error" : undefined} />
          {state.errors.email && <FieldError id="su-email-error">{state.errors.email}</FieldError>}
        </Field>
        <Button type="submit" disabled={pending} className="min-h-11 md:min-h-9">
          {pending && <Spinner />}
          {pending ? "Creating account" : "Create account"}
        </Button>
        {state.ok && <p role="status" className="text-sm text-muted-foreground">Account created. Check your inbox.</p>}
      </FieldGroup>
    </form>
  )
}
```

**HTML/CSS.**

```html
<form novalidate id="f">
  <label for="email">Email</label>
  <input id="email" name="email" type="email" autocomplete="email" required aria-describedby="email-error">
  <p id="email-error" class="error" hidden></p>
  <button>Create account</button>
</form>
<style>
  .error { margin-top: 8px; color: var(--destructive); }
  input[aria-invalid="true"] { border-color: var(--destructive); }
</style>
<script>
  document.getElementById("f").addEventListener("submit", (e) => {
    const input = document.getElementById("email"), msg = document.getElementById("email-error");
    if (input.checkValidity()) return;
    e.preventDefault();
    input.setAttribute("aria-invalid", "true");
    msg.textContent = "Enter an email address like name@example.com";
    msg.hidden = false;
    input.focus();
  });
</script>
```

**Next.js.** The Action is a Server Function; validate there and hand the values back with the errors:

```ts
"use server"
import type { SignupState } from "./signup-form"

export async function signup(_prev: SignupState, data: FormData): Promise<SignupState> {
  const values = { name: String(data.get("name") ?? "").trim(), email: String(data.get("email") ?? "").trim() }
  const errors: SignupState["errors"] = {}
  if (!values.name) errors.name = "Enter your full name"
  if (!/^\S+@\S+\.\S+$/.test(values.email)) errors.email = "Enter an email address like name@example.com"
  if (Object.keys(errors).length > 0) return { values, errors, ok: false }
  return { values: { name: "", email: "" }, errors: {}, ok: true }
}
```

Render it as `<SignupForm action={signup} />` from a Server Component page.

**States.** empty submit (both errors, focus on the first); one field fixed and resubmitted (its error gone, the other stays, values kept); pending (button shows progress, label kept); server error on submit; success (form cleared, status message); screen reader (error read with the field through `aria-describedby`).

**Source.**
- docs/research/design-knowledge.md §8.4 Write errors that say what to do
- docs/research/design-knowledge.md §7.6 Error recovery
- https://www.nngroup.com/articles/errors-forms-design-guidelines/
- https://react.dev/reference/react-dom/components/form
- https://ui.shadcn.com/docs/forms/next
- https://www.w3.org/WAI/WCAG22/Understanding/error-identification.html
- https://www.w3.org/WAI/WCAG22/Understanding/error-suggestion.html
- https://vercel.com/design/guidelines

## The right input type, autocomplete and inputmode

**What and why.** Each field tells the browser what it holds. `type` picks validation and the right control, `inputmode` picks the on-screen keyboard without changing behaviour, and `autocomplete` lets the browser and password manager fill it. The end user types less, and makes fewer mistakes on a phone. WCAG 1.3.5 requires `autocomplete` on fields that collect the end user's own personal data.

**Numbers.**

| Field | Attributes |
|---|---|
| Email | `type="email"` `autocomplete="email"` `spellcheck="false"` `autocapitalize="none"` |
| Phone | `type="tel"` `autocomplete="tel"` |
| Full name | `autocomplete="name"` (or `given-name`, `family-name`) |
| Username | `autocomplete="username"` `autocapitalize="none"` `spellcheck="false"` |
| Current password | `type="password"` `autocomplete="current-password"` |
| New password | `type="password"` `autocomplete="new-password"` |
| One-time code | `inputmode="numeric"` `autocomplete="one-time-code"` `maxlength="6"` |
| Amount, price | `type="text"` `inputmode="decimal"` |
| Whole number (quantity, card number) | `type="text"` `inputmode="numeric"`; card number adds `autocomplete="cc-number"` |
| Postcode | `autocomplete="postal-code"` (text, not numeric: many countries use letters) |
| Street address | `autocomplete="address-line1"`, `address-line2`, `address-level2` (city), `country-name` |
| Website | `type="url"` `autocomplete="url"` |
| Search | `type="search"` `enterkeyhint="search"` |
| Date of birth | `autocomplete="bday"` (or `bday-day`, `bday-month`, `bday-year` for three fields) |

In JSX the attributes are `autoComplete`, `inputMode`, `enterKeyHint`, `autoCapitalize` and `spellCheck`.

**Not when.** Avoid `type="number"` for anything that is not a true quantity: it adds spinners, changes value on scroll, and drops leading zeros. Never `autocomplete="off"` on login, address or payment fields; reserve it for values that must not be remembered, such as a type-to-confirm field. Never block paste.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add field input
import { useState } from "react"
import { Field, FieldDescription, FieldGroup, FieldLabel } from "@/components/ui/field"
import { Input } from "@/components/ui/input"

export function PayoutDetails() {
  const [amount, setAmount] = useState("")
  const numeric = amount === "" || /^\d+([.,]\d{0,2})?$/.test(amount)

  return (
    <FieldGroup className="max-w-sm">
      <Field>
        <FieldLabel htmlFor="po-phone">Phone</FieldLabel>
        <Input id="po-phone" name="phone" type="tel" autoComplete="tel" placeholder="+44 20 7946 0000" />
      </Field>
      <Field data-invalid={!numeric}>
        <FieldLabel htmlFor="po-amount">Amount</FieldLabel>
        <Input id="po-amount" name="amount" type="text" inputMode="decimal" value={amount}
          onChange={(event) => setAmount(event.target.value)} aria-invalid={!numeric}
          aria-describedby="po-amount-help" placeholder="250.00" className="tabular-nums" />
        <FieldDescription id="po-amount-help">
          {numeric ? "In GBP, up to two decimals" : "Use digits and one decimal point, like 250.00"}
        </FieldDescription>
      </Field>
      <Field>
        <FieldLabel htmlFor="po-code">Verification code</FieldLabel>
        <Input id="po-code" name="code" inputMode="numeric" autoComplete="one-time-code" maxLength={6}
          enterKeyHint="done" className="font-mono tracking-widest" />
      </Field>
      <Field>
        <FieldLabel htmlFor="po-postcode">Postcode</FieldLabel>
        <Input id="po-postcode" name="postcode" autoComplete="postal-code" autoCapitalize="characters" spellCheck={false} />
      </Field>
    </FieldGroup>
  )
}
```

**HTML/CSS.**

```html
<label for="phone">Phone</label>
<input id="phone" name="phone" type="tel" autocomplete="tel">
<label for="amount">Amount</label>
<input id="amount" name="amount" type="text" inputmode="decimal">
<label for="code">Verification code</label>
<input id="code" name="code" inputmode="numeric" autocomplete="one-time-code" maxlength="6">
```

**States.** on a phone (each field opens the matching keyboard); autofill from the browser (fields fill, including the code from an SMS); paste into each field; amount with letters (help turns into a correction, the value is kept); password manager offers a new password on `new-password`.

**Source.**
- docs/research/design-knowledge.md §8.5 Use the right input type, keyboard, autofill and width
- https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/autocomplete
- https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Global_attributes/inputmode
- https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Global_attributes/enterkeyhint
- https://www.w3.org/WAI/WCAG22/Understanding/identify-input-purpose.html
- https://design-system.service.gov.uk/components/text-input/
- https://web.dev/articles/sign-in-form-best-practices
- https://web.dev/articles/payment-and-address-form-best-practices

## Validate on blur, not on every keystroke

**What and why.** Check a field when the end user leaves it, not while they type: an error that appears after the first character ("invalid email" at "a") scolds them for a field they have not finished. Once a field shows an error, re-check it on every change, so the error disappears the moment the value is fixed. Submit checks everything that was never touched.

**Numbers.**
- React Hook Form: `mode: "onTouched"` (first check on blur, then on every change); `reValidateMode` stays `"onChange"` after a submit.
- CSS: `:user-invalid` applies only after the end user has changed the field and left it, or after a submit.
- Exceptions that check as you type: a new password's rules, a character limit, and username availability (debounced 300 to 500 ms).

**Not when.** Do not validate on blur when the end user only tabbed through an empty field on the way elsewhere; leave required-but-empty for submit. Do not move focus or open dialogs on blur.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add field input button
// npm install react-hook-form @hookform/resolvers zod
import { zodResolver } from "@hookform/resolvers/zod"
import { Controller, useForm } from "react-hook-form"
import * as z from "zod"
import { Button } from "@/components/ui/button"
import { Field, FieldError, FieldGroup, FieldLabel } from "@/components/ui/field"
import { Input } from "@/components/ui/input"

const schema = z.object({
  email: z.email("Enter an email address like name@example.com"),
  website: z.union([z.literal(""), z.url("Enter a full address starting with https://")]),
})
type Values = z.infer<typeof schema>

export function ContactForm({ onSave }: { onSave: (values: Values) => Promise<void> }) {
  const form = useForm<Values>({
    resolver: zodResolver(schema),
    mode: "onTouched",
    defaultValues: { email: "", website: "" },
  })

  return (
    <form onSubmit={form.handleSubmit(onSave)} noValidate className="max-w-sm">
      <FieldGroup>
        <Controller name="email" control={form.control} render={({ field, fieldState }) => (
          <Field data-invalid={fieldState.invalid}>
            <FieldLabel htmlFor={field.name}>Email</FieldLabel>
            <Input {...field} id={field.name} type="email" autoComplete="email" spellCheck={false} aria-invalid={fieldState.invalid} />
            {fieldState.invalid && <FieldError errors={[fieldState.error]} />}
          </Field>
        )} />
        <Controller name="website" control={form.control} render={({ field, fieldState }) => (
          <Field data-invalid={fieldState.invalid}>
            <FieldLabel htmlFor={field.name}>Website</FieldLabel>
            <Input {...field} id={field.name} type="url" autoComplete="url" placeholder="https://example.com" aria-invalid={fieldState.invalid} />
            {fieldState.invalid && <FieldError errors={[fieldState.error]} />}
          </Field>
        )} />
        <Button type="submit" disabled={form.formState.isSubmitting}>Save</Button>
      </FieldGroup>
    </form>
  )
}
```

**HTML/CSS.**

```html
<label for="email">Email</label>
<input id="email" type="email" autocomplete="email" required aria-describedby="email-hint">
<p id="email-hint" class="hint">Enter an email address like name@example.com</p>
<style>
  .hint { display: none; color: var(--destructive); margin-top: 8px; }
  input:user-invalid { border-color: var(--destructive); }
  input:user-invalid + .hint { display: block; }
</style>
```

**States.** typing a partial value (no error); leaving the field with a bad value (error appears); fixing it (error clears on the keystroke that makes it valid); tabbing through untouched (no error); submit with untouched required fields (errors on all, focus on the first); submitting (button disabled while the save runs).

**Source.**
- docs/research/design-knowledge.md §8.3 Validate at the right moment
- https://www.nngroup.com/articles/errors-forms-design-guidelines/
- https://react-hook-form.com/docs/useform
- https://ui.shadcn.com/docs/forms/react-hook-form
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Selectors/:user-invalid <!-- vocab: allow -->

## Required and optional marking

**What and why.** The end user should know before submitting which fields they can skip. Mark every required field with an asterisk in the label and the native `required` attribute (which screen readers announce), and add "(optional)" to the few optional ones. A note at the top such as "All fields are required" is easily skipped.

**Numbers.** The asterisk follows the label text, in `text-destructive` or the label colour, at least 3:1 contrast, hidden from screen readers (`aria-hidden`) because `required` already says it. "(optional)" in `text-muted-foreground`, at normal weight. Ask only for what is needed: every optional field is a candidate for removal.

**Not when.** Do not mark only optional fields while most are optional; then mark the required ones. Do not rely on colour alone for the marker. Do not mark fields in a one-field form (a search box, a newsletter sign-up).

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add field input
import { Field, FieldGroup, FieldLabel } from "@/components/ui/field"
import { Input } from "@/components/ui/input"

function MarkedLabel({ htmlFor, text, required }: { htmlFor: string; text: string; required: boolean }) {
  return (
    <FieldLabel htmlFor={htmlFor}>
      {text}
      {required ? (
        <span aria-hidden="true" className="text-destructive">*</span>
      ) : (
        <span className="font-normal text-muted-foreground">(optional)</span>
      )}
    </FieldLabel>
  )
}

export function ShippingContact() {
  return (
    <FieldGroup className="max-w-sm">
      <Field>
        <MarkedLabel htmlFor="sc-name" text="Full name" required />
        <Input id="sc-name" name="name" autoComplete="shipping name" required />
      </Field>
      <Field>
        <MarkedLabel htmlFor="sc-line1" text="Address line 1" required />
        <Input id="sc-line1" name="line1" autoComplete="shipping address-line1" required />
      </Field>
      <Field>
        <MarkedLabel htmlFor="sc-line2" text="Address line 2" required={false} />
        <Input id="sc-line2" name="line2" autoComplete="shipping address-line2" />
      </Field>
      <Field>
        <MarkedLabel htmlFor="sc-company" text="Company" required={false} />
        <Input id="sc-company" name="company" autoComplete="shipping organization" />
      </Field>
    </FieldGroup>
  )
}
```

**HTML/CSS.**

```html
<label for="name">Full name <span aria-hidden="true" class="req">*</span></label>
<input id="name" name="name" autocomplete="name" required>
<label for="company">Company <span class="opt">(optional)</span></label>
<input id="company" name="company" autocomplete="organization">
<style>
  .req { color: var(--destructive); }
  .opt { color: var(--muted-foreground); font-weight: 400; }
</style>
```

**States.** required and empty on submit (error at the field); optional left empty (no error); screen reader (announces "required" from the attribute, not the asterisk); dark theme (asterisk contrast); long label wrapping with the marker kept at its end.

**Source.**
- https://www.nngroup.com/articles/required-fields/
- https://www.gov.uk/service-manual/design/form-structure
- https://www.w3.org/WAI/WCAG22/Understanding/labels-or-instructions.html
- https://ui.shadcn.com/docs/components/radix/field
