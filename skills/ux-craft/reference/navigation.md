# Navigation

Written against: shadcn/ui (CLI 4.23, Radix variant, Tailwind CSS v4.3), React 19.3, Next.js 16.4 App Router, Motion 14.14 (`motion/react`). Last checked: 2026-11-30.

Navigation without clutter: how often an end user goes somewhere decides where its link lives, the layout changes with the width instead of squeezing, and overflow takes the rare items, never the main ones. The examples mark each bar with a `data-nav` attribute, each top-level item with `data-nav-item` and each main destination with `data-primary`, so the crowding check at the end can find them in the rendered page.

## Frequency of use decides placement

**What and why.** Rank every destination and action by how often end users need it. What they use most is visible and one tap away; what they use rarely goes into an overflow menu or settings. When analytics or research show a hidden item is used often (a profile, an inbox, a switcher), promote it to its own tab or nav item; demote a visible item nobody uses. Hidden navigation is found less and slows tasks down, so a frequent item in a kebab or burger menu costs every visit.

**Numbers.**
- NN/g measured hidden navigation used in 27 % of desktop cases against 48 % for visible links, with tasks at least 39 % slower.
- Rule of thumb for review: an item used in more than about a third of sessions is visible; an item used in under about 5 % of sessions can move to overflow or settings. Recheck after each release that changes usage.
- An account or profile used daily becomes its own item with the avatar, at least 44 by 44 px.

**Not when.** Do not reorder visible items automatically per end user on every visit: positions that move break muscle memory. Change placement deliberately, at release time. Do not promote destructive or one-off actions (delete account, sign out) because of a spike.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add navigation-menu dropdown-menu avatar button
import Link from "next/link"
import { usePathname } from "next/navigation"
import { MoreHorizontalIcon } from "lucide-react"
import { Avatar, AvatarFallback } from "@/components/ui/avatar"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import {
  NavigationMenu, NavigationMenuItem, NavigationMenuLink, NavigationMenuList, navigationMenuTriggerStyle,
} from "@/components/ui/navigation-menu"

type Destination = { href: string; label: string; sessionShare: number }

export function HeaderNav({ destinations, initials }: { destinations: Destination[]; initials: string }) {
  const pathname = usePathname()
  const frequent = destinations.filter((d) => d.sessionShare >= 0.05).sort((a, b) => b.sessionShare - a.sessionShare)
  const rare = destinations.filter((d) => d.sessionShare < 0.05)

  return (
    <header className="flex h-14 items-center gap-2 border-b border-border px-4">
      <NavigationMenu viewport={false} data-nav="top">
        <NavigationMenuList>
          {frequent.map((d) => (
            <NavigationMenuItem key={d.href} data-nav-item data-primary>
              <NavigationMenuLink asChild active={pathname === d.href || pathname.startsWith(d.href + "/")} className={navigationMenuTriggerStyle()}>
                <Link href={d.href}>{d.label}</Link>
              </NavigationMenuLink>
            </NavigationMenuItem>
          ))}
        </NavigationMenuList>
      </NavigationMenu>
      <div className="ml-auto flex items-center gap-1">
        {rare.length > 0 && (
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button variant="ghost" size="icon" aria-label="More pages" className="size-11 md:size-9">
                <MoreHorizontalIcon aria-hidden="true" />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end" data-nav="overflow">
              {rare.map((d) => (
                <DropdownMenuItem key={d.href} asChild>
                  <Link href={d.href}>{d.label}</Link>
                </DropdownMenuItem>
              ))}
            </DropdownMenuContent>
          </DropdownMenu>
        )}
        <Link href="/profile" aria-label="Your profile" data-primary
          className="inline-flex size-11 items-center justify-center rounded-full outline-none focus-visible:ring-3 focus-visible:ring-ring/50">
          <Avatar className="size-8"><AvatarFallback>{initials}</AvatarFallback></Avatar>
        </Link>
      </div>
    </header>
  )
}
```

**HTML/CSS.**

```html
<header class="bar" data-nav="top">
  <nav aria-label="Main">
    <a href="/inbox" aria-current="page" data-nav-item data-primary>Inbox</a>
    <a href="/projects" data-nav-item data-primary>Projects</a>
    <a href="/calendar" data-nav-item data-primary>Calendar</a>
  </nav>
  <a class="profile" href="/profile" aria-label="Your profile" data-primary>AB</a>
  <details class="more"><summary aria-label="More pages">More</summary>
    <ul data-nav="overflow"><li><a href="/archive">Archive</a></li><li><a href="/settings">Settings</a></li></ul>
  </details>
</header>
<style>
  .bar { display: flex; align-items: center; gap: 8px; height: 56px; }
  .bar nav { display: flex; gap: 4px; }
  .bar a, .more summary { min-height: 44px; display: inline-flex; align-items: center; padding: 0 12px; }
  .bar a[aria-current="page"] { font-weight: 600; }
  .profile { margin-left: auto; border-radius: 50%; }
</style>
```

**States.** each destination active (`aria-current="page"`); overflow open and closed; overflow empty (button not rendered); profile focused; keyboard through the nav (Tab, then arrow keys inside the menu); a destination whose usage changes crosses the threshold at the next release.

**Source.**
- docs/research/design-knowledge.md §7.8 Progressive disclosure
- https://www.nngroup.com/articles/hamburger-menus/
- https://www.nngroup.com/articles/menu-design/
- https://ui.shadcn.com/docs/components/radix/navigation-menu
- https://ui.shadcn.com/docs/components/radix/dropdown-menu

## On mobile, a top bar and a bottom tab bar together

**What and why.** On a phone, use both bars. The top bar carries the current screen's title, search and that screen's own actions. The bottom tab bar holds the three to five main destinations, in thumb reach, always labelled. A burger menu, if there is one, holds only secondary items (settings, help, legal, switch workspace), never a main destination.

**Numbers.**
- Tab bar: 3 to 5 items (Material: three to five destinations; Apple: five or fewer); fewer than 3, use tabs in the top bar.
- Tab bar height about 56 to 64 px plus `env(safe-area-inset-bottom)`; each item at least 44 by 44 px; icon 24 px with a label of one word.
- Top bar 56 px; it gains a border or shadow once content scrolls under it.
- Page content gets bottom padding equal to the tab bar height so nothing hides behind it.

**Not when.** No tab bar for a flow with one task (checkout, onboarding) or inside a modal. Do not hide the tab bar on scroll for an app whose main job is switching between sections. No actions (compose, add) as tab items; those go in the top bar or as a floating button.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add sheet button
import { useEffect, useState, type ReactNode } from "react"
import Link from "next/link"
import { usePathname } from "next/navigation"
import { HomeIcon, InboxIcon, MenuIcon, SearchIcon, UserIcon, FolderIcon } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Sheet, SheetContent, SheetHeader, SheetTitle, SheetTrigger } from "@/components/ui/sheet"
import { cn } from "@/lib/utils"

const tabs = [
  { href: "/home", label: "Home", icon: HomeIcon },
  { href: "/inbox", label: "Inbox", icon: InboxIcon },
  { href: "/projects", label: "Projects", icon: FolderIcon },
  { href: "/profile", label: "Profile", icon: UserIcon },
]
const secondary = [{ href: "/settings", label: "Settings" }, { href: "/help", label: "Help" }]

export function MobileShell({ title, children }: { title: string; children: ReactNode }) {
  const pathname = usePathname()
  const [scrolled, setScrolled] = useState(false)
  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 0)
    onScroll()
    window.addEventListener("scroll", onScroll, { passive: true })
    return () => window.removeEventListener("scroll", onScroll)
  }, [])

  return (
    <div className="min-h-dvh pb-[calc(4rem+env(safe-area-inset-bottom))]">
      <header className={cn("sticky top-0 z-40 flex h-14 items-center gap-1 bg-background px-2 transition-shadow", scrolled && "border-b border-border shadow-sm")}>
        <Sheet>
          <SheetTrigger asChild>
            <Button variant="ghost" size="icon" aria-label="More options" className="size-11"><MenuIcon aria-hidden="true" /></Button>
          </SheetTrigger>
          <SheetContent side="left" data-nav="overflow">
            <SheetHeader><SheetTitle>More</SheetTitle></SheetHeader>
            <nav className="flex flex-col px-2">
              {secondary.map((s) => (
                <Link key={s.href} href={s.href} className="flex min-h-11 items-center rounded-md px-3 hover:bg-muted">{s.label}</Link>
              ))}
            </nav>
          </SheetContent>
        </Sheet>
        <h1 className="flex-1 truncate text-base font-medium">{title}</h1>
        <Button variant="ghost" size="icon" aria-label="Search" className="size-11"><SearchIcon aria-hidden="true" /></Button>
      </header>
      <main>{children}</main>
      <nav aria-label="Main" data-nav="tabbar"
        className="fixed inset-x-0 bottom-0 z-40 grid grid-cols-4 border-t border-border bg-background pb-[env(safe-area-inset-bottom)]">
        {tabs.map(({ href, label, icon: Icon }) => {
          const active = pathname === href || pathname.startsWith(href + "/")
          return (
            <Link key={href} href={href} data-nav-item data-primary aria-current={active ? "page" : undefined}
              className={cn("flex h-16 flex-col items-center justify-center gap-1 text-xs outline-none focus-visible:ring-3 focus-visible:ring-ring/50",
                active ? "text-foreground" : "text-muted-foreground")}>
              <Icon className="size-6" aria-hidden="true" strokeWidth={active ? 2.25 : 1.75} />
              {label}
            </Link>
          )
        })}
      </nav>
    </div>
  )
}
```

**HTML/CSS.**

```html
<header class="top"><button aria-label="More options">☰</button><h1>Inbox</h1><button aria-label="Search">⌕</button></header>
<main class="content"><p>Messages</p></main>
<nav class="tabs" aria-label="Main" data-nav="tabbar">
  <a href="/home" data-nav-item data-primary>Home</a><a href="/inbox" aria-current="page" data-nav-item data-primary>Inbox</a>
  <a href="/projects" data-nav-item data-primary>Projects</a><a href="/profile" data-nav-item data-primary>Profile</a>
</nav>
<style>
  .top { position: sticky; top: 0; display: flex; align-items: center; height: 56px; background: var(--background); }
  .top h1 { flex: 1; }
  .top button { width: 44px; height: 44px; }
  .content { padding-bottom: calc(64px + env(safe-area-inset-bottom)); }
  .tabs { position: fixed; inset: auto 0 0 0; display: grid; grid-auto-flow: column; grid-auto-columns: 1fr;
          padding-bottom: env(safe-area-inset-bottom); background: var(--background); border-top: 1px solid var(--border); }
  .tabs a { display: grid; place-items: center; height: 64px; color: var(--muted-foreground); }
  .tabs a[aria-current="page"] { color: var(--foreground); font-weight: 600; }
</style>
```

The page needs `<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">` for the safe-area insets to apply; in Next.js set `viewportFit: "cover"` in the `viewport` export of the root layout.

**States.** each tab active; top of page (no border) and scrolled (border and shadow); burger open (secondary items only) and closed; keyboard open over a text field (tab bar may be covered; nothing important hides under it); landscape phone; device with a home indicator (safe-area padding); reduced motion (Sheet still opens, no slide needed).

**Source.**
- https://developer.apple.com/design/human-interface-guidelines/tab-bars
- https://developer.android.com/develop/ui/compose/components/navigation-bar
- https://developer.android.com/design/ui/mobile/guides/layout-and-content/layout-and-nav-patterns
- https://www.nngroup.com/articles/hamburger-menus/
- https://ui.shadcn.com/docs/components/radix/sheet
- https://nextjs.org/docs/app/api-reference/functions/generate-viewport

## The nav adapts by width

**What and why.** The same destinations take a different shape at each width: a bottom tab bar on phones, a collapsible icon sidebar on tablets, a full sidebar (or a top nav, for a few destinations) on desktop. Each shape suits how the screen is held and how much room there is; squeezing a desktop sidebar onto a phone, or stretching a tab bar across a monitor, serves neither.

**Numbers.**
- Below 768 px (shadcn's `useIsMobile` breakpoint and Tailwind's `md`): tab bar.
- 768 px and up: shadcn Sidebar, 16 rem wide, collapsing to a 3 rem icon rail (`collapsible="icon"`).
- Switch with CSS breakpoints (`md:hidden`, `hidden md:flex`) so the server render already shows the right bar and nothing flashes on load.

**Not when.** Do not show the sidebar and the tab bar together at any width. Do not switch by sniffing the browser or device; switch by width, so a narrow desktop window gets the phone layout. Do not change the order of destinations between shapes.

**shadcn.** shadcn's `Sidebar` already turns into a `Sheet` below 768 px; here it is hidden there and the tab bar takes over.

```tsx
"use client"
// npx shadcn@latest add sidebar
import Link from "next/link"
import { usePathname } from "next/navigation"
import type { ReactNode } from "react"
import { FolderIcon, HomeIcon, InboxIcon, UserIcon } from "lucide-react"
import {
  Sidebar, SidebarContent, SidebarGroup, SidebarGroupContent, SidebarInset, SidebarMenu,
  SidebarMenuButton, SidebarMenuItem, SidebarProvider, SidebarTrigger,
} from "@/components/ui/sidebar"
import { cn } from "@/lib/utils"

const destinations = [
  { href: "/home", label: "Home", icon: HomeIcon },
  { href: "/inbox", label: "Inbox", icon: InboxIcon },
  { href: "/projects", label: "Projects", icon: FolderIcon },
  { href: "/profile", label: "Profile", icon: UserIcon },
]

export function AdaptiveShell({ children }: { children: ReactNode }) {
  const pathname = usePathname()
  return (
    <SidebarProvider>
      <Sidebar collapsible="icon" className="hidden md:flex" data-nav="sidebar">
        <SidebarContent>
          <SidebarGroup>
            <SidebarGroupContent>
              <SidebarMenu>
                {destinations.map(({ href, label, icon: Icon }) => (
                  <SidebarMenuItem key={href} data-nav-item data-primary>
                    <SidebarMenuButton asChild isActive={pathname === href || pathname.startsWith(href + "/")} tooltip={label}>
                      <Link href={href}><Icon aria-hidden="true" /><span>{label}</span></Link>
                    </SidebarMenuButton>
                  </SidebarMenuItem>
                ))}
              </SidebarMenu>
            </SidebarGroupContent>
          </SidebarGroup>
        </SidebarContent>
      </Sidebar>
      <SidebarInset className="pb-[calc(4rem+env(safe-area-inset-bottom))] md:pb-0">
        <header className="flex h-14 items-center gap-2 border-b border-border px-4">
          <SidebarTrigger className="hidden md:inline-flex" />
        </header>
        {children}
      </SidebarInset>
      <nav aria-label="Main" data-nav="tabbar"
        className="fixed inset-x-0 bottom-0 z-40 grid grid-cols-4 border-t border-border bg-background pb-[env(safe-area-inset-bottom)] md:hidden">
        {destinations.map(({ href, label, icon: Icon }) => {
          const active = pathname === href || pathname.startsWith(href + "/")
          return (
            <Link key={href} href={href} data-nav-item data-primary aria-current={active ? "page" : undefined}
              className={cn("flex h-16 flex-col items-center justify-center gap-1 text-xs", active ? "text-foreground" : "text-muted-foreground")}>
              <Icon className="size-6" aria-hidden="true" />
              {label}
            </Link>
          )
        })}
      </nav>
    </SidebarProvider>
  )
}
```

**HTML/CSS.**

```css
.sidebar { display: none; }
.tabbar { display: grid; position: fixed; inset: auto 0 0 0; }
@media (min-width: 768px) {
  .sidebar { display: flex; flex-direction: column; width: 16rem; transition: width 200ms ease-out; }
  .sidebar[data-collapsed] { width: 3rem; }
  .tabbar { display: none; }
}
@media (prefers-reduced-motion: reduce) { .sidebar { transition: none; } }
```

**States.** 360 px (tab bar), 767 px (tab bar), 768 px (sidebar), 1024 px, 1440 px; sidebar expanded and collapsed to icons (tooltips show labels only when collapsed); window resized across the breakpoint (one bar swaps for the other, the active destination stays marked); keyboard shortcut Ctrl/Cmd+B toggles the sidebar (shadcn default).

**Source.**
- docs/research/design-knowledge.md §3.5 Lay out for the space available, not the device
- https://ui.shadcn.com/docs/components/radix/sidebar
- https://developer.apple.com/design/human-interface-guidelines/tab-bars
- https://developer.android.com/design/ui/mobile/guides/layout-and-content/layout-and-nav-patterns

## Priority+ overflow, one item at a time

**What and why.** A horizontal nav shows as many items as fit, in priority order, and moves the rest into a "More" menu. As the width shrinks, the lowest-priority item moves into More, then the next, one at a time; as it widens, they come back. The nav never wraps onto a second line and never squashes its labels. Measure with `ResizeObserver` on the nav itself, not on the window, so it also responds to a sidebar opening.

**Numbers.**
- Items keep their natural width (`whitespace-nowrap`, `shrink-0`); reserve the width of the More button whenever anything overflows.
- Measure from a hidden copy of the row, so widths are known even for items currently in the menu.
- If the active destination is in More, mark the More button as active too.
- Main destinations (`primary: true`) come first in the priority order, so they are the last to move; one that still ends up in More fails the crowding check.
- The highest-priority items never leave: if even two items do not fit, switch to the mobile pattern instead.

**Not when.** Not as a way to keep ten top-level items: it hides the clutter without removing it (see the crowding check). Not for tab bars on phones; those hold 3 to 5 fixed items.

**shadcn.**

```tsx
"use client"
// npx shadcn@latest add dropdown-menu button navigation-menu
import { useLayoutEffect, useRef, useState } from "react"
import Link from "next/link"
import { usePathname } from "next/navigation"
import { ChevronDownIcon } from "lucide-react"
import { Button } from "@/components/ui/button"
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from "@/components/ui/dropdown-menu"
import { navigationMenuTriggerStyle } from "@/components/ui/navigation-menu"

type NavItem = { href: string; label: string; primary?: boolean } // ordered by priority, highest first
const GAP = 4

function fitCount(widths: number[], moreWidth: number, available: number) {
  const total = widths.reduce((sum, w, i) => sum + w + (i > 0 ? GAP : 0), 0)
  if (total <= available) return widths.length
  let used = moreWidth
  let count = 0
  for (const w of widths) {
    if (used + GAP + w > available) break
    used += GAP + w
    count += 1
  }
  return count
}

export function PriorityNav({ items }: { items: NavItem[] }) {
  const pathname = usePathname()
  const navRef = useRef<HTMLElement>(null)
  const measureRef = useRef<HTMLDivElement>(null)
  const [count, setCount] = useState(items.length)

  useLayoutEffect(() => {
    const nav = navRef.current
    const measure = measureRef.current
    if (!nav || !measure) return
    const update = () => {
      const widths = Array.from(measure.children, (el) => (el as HTMLElement).offsetWidth)
      const moreWidth = widths.pop() ?? 0
      setCount(fitCount(widths, moreWidth, nav.clientWidth))
    }
    const observer = new ResizeObserver(update)
    observer.observe(nav)
    observer.observe(measure)
    return () => observer.disconnect()
  }, [items])

  const visible = items.slice(0, count)
  const overflow = items.slice(count)
  const isCurrent = (href: string) => pathname === href || pathname.startsWith(href + "/")
  const overflowActive = overflow.some((item) => isCurrent(item.href))

  return (
    <nav ref={navRef} aria-label="Main" data-nav="top" className="relative flex min-w-0 flex-1 flex-nowrap items-center gap-1 overflow-hidden">
      <div ref={measureRef} aria-hidden="true" className="invisible absolute flex gap-1 whitespace-nowrap">
        {items.map((item) => <span key={item.href} className={navigationMenuTriggerStyle()}>{item.label}</span>)}
        <span className={navigationMenuTriggerStyle()}>More <ChevronDownIcon className="size-4" /></span>
      </div>
      {visible.map((item) => (
        <Link key={item.href} href={item.href} data-nav-item data-primary={item.primary || undefined}
          aria-current={isCurrent(item.href) ? "page" : undefined}
          className={`${navigationMenuTriggerStyle()} shrink-0 aria-[current=page]:bg-muted`}>
          {item.label}
        </Link>
      ))}
      {overflow.length > 0 && (
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="ghost" className={`shrink-0 ${overflowActive ? "bg-muted" : ""}`}>
              More <ChevronDownIcon aria-hidden="true" />
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" data-nav="overflow">
            {overflow.map((item) => (
              <DropdownMenuItem key={item.href} asChild>
                <Link href={item.href} data-primary={item.primary || undefined} aria-current={isCurrent(item.href) ? "page" : undefined}>
                  {item.label}
                </Link>
              </DropdownMenuItem>
            ))}
          </DropdownMenuContent>
        </DropdownMenu>
      )}
    </nav>
  )
}
```

**HTML/CSS.**

```html
<nav id="pnav" aria-label="Main" data-nav="top">
  <ul class="row"><li data-nav-item data-primary><a href="/home">Home</a></li><li data-nav-item data-primary><a href="/projects">Projects</a></li><li data-nav-item><a href="/reports">Reports</a></li><li data-nav-item><a href="/archive">Archive</a></li></ul>
  <details class="more" hidden><summary>More</summary><ul data-nav="overflow"></ul></details>
</nav>
<style>
  #pnav { display: flex; align-items: center; gap: 4px; min-width: 0; }
  .row { display: flex; gap: 4px; flex-wrap: nowrap; white-space: nowrap; min-width: 0; overflow: hidden; margin: 0; padding: 0; list-style: none; }
  .more { position: relative; flex: none; }
  .more > summary { list-style: none; cursor: pointer; white-space: nowrap; }
  .more > ul { position: absolute; top: 100%; right: 0; z-index: 50; min-width: max-content; margin: 4px 0 0; padding: 4px; list-style: none;
    background: var(--popover); color: var(--popover-foreground); border: 1px solid var(--border); border-radius: 8px; }
</style>
<script>
  const GAP = 4;
  const nav = document.getElementById("pnav"), row = nav.querySelector(".row");
  const more = nav.querySelector(".more"), summary = more.querySelector("summary"), list = more.querySelector("ul");
  const items = Array.from(row.children);
  new ResizeObserver(() => {
    items.forEach((li) => row.append(li));
    more.hidden = false; // measure the summary only; the open list is positioned out of the flow
    const moreWidth = summary.offsetWidth + GAP;
    more.hidden = true;
    while (row.scrollWidth + (more.hidden ? 0 : moreWidth) > nav.clientWidth && row.children.length > 1) {
      more.hidden = false;
      list.prepend(row.lastElementChild);
    }
    if (more.hidden) more.open = false;
  }).observe(nav);
  document.addEventListener("click", (e) => { if (more.open && !more.contains(e.target)) more.open = false; });
  more.addEventListener("keydown", (e) => { if (e.key === "Escape" && more.open) { more.open = false; summary.focus(); } });
</script>
```

**States.** wide (all items, no More); narrowing (items leave one at a time from the end); narrow (two items plus More); widening (items return in order); active item visible; active item in More (More marked); More open and closed; a sidebar opening beside the nav (recalculates without a window resize); web fonts loading late (recalculates when the hidden row changes size); keyboard into More and back.

**Source.**
- docs/research/design-knowledge.md §3.5 Lay out for the space available, not the device
- https://bradfrost.com/blog/post/revisiting-the-priority-pattern/
- https://developer.mozilla.org/en-US/docs/Web/API/ResizeObserver
- https://ui.shadcn.com/docs/components/radix/dropdown-menu
- https://ui.shadcn.com/docs/components/radix/navigation-menu

## Crowding check

**What and why.** A check the designer applies before handing over a spec and the reviewer runs against the rendered page. Navigation is crowded when the tab bar has more than five items, when the top-level nav has more than about seven, or when a main destination sits inside an overflow menu (More, a kebab, a burger). Each is a sign the information architecture needs regrouping or demotion, not a smaller font.

**Numbers.**
- Tab bar: more than 5 items fails.
- Top-level nav (top bar or sidebar first level): more than about 7 items is a warning to justify or regroup.
- Any item marked as a main destination inside an overflow container fails.
- Run at 360 px, 768 px and 1280 px, since priority+ moves items at narrow widths.

**Not when.** Not for a site map, a footer or a settings index, which list many links on purpose. A documentation sidebar with many second-level items is fine when its first level stays small.

**shadcn.** A development-only hook that warns in the console, using the `data-nav` and `data-primary` markers from the examples above:

```tsx
"use client"
import { useEffect } from "react"

export type CrowdingIssue = { rule: string; detail: string }

export function checkNavCrowding(root: ParentNode): CrowdingIssue[] {
  const issues: CrowdingIssue[] = []
  root.querySelectorAll<HTMLElement>('[data-nav="tabbar"]').forEach((bar) => {
    const n = bar.querySelectorAll("[data-nav-item]").length
    if (n > 5) issues.push({ rule: "tab bar over 5 items", detail: `${n} items` })
  })
  root.querySelectorAll<HTMLElement>('[data-nav="top"], [data-nav="sidebar"]').forEach((nav) => {
    const n = nav.querySelectorAll("[data-nav-item]").length
    if (n > 7) issues.push({ rule: "top-level nav over about 7 items", detail: `${n} items` })
  })
  root.querySelectorAll<HTMLElement>('[data-nav="overflow"] [data-primary]').forEach((el) => {
    issues.push({ rule: "main destination in overflow", detail: el.textContent?.trim() ?? "" })
  })
  return issues
}

export function useNavCrowdingCheck() {
  useEffect(() => {
    if (process.env.NODE_ENV !== "development") return
    const report = () => checkNavCrowding(document).forEach((i) => console.warn(`[nav] ${i.rule}: ${i.detail}`))
    report()
    const observer = new ResizeObserver(report)
    observer.observe(document.body)
    return () => observer.disconnect()
  }, [])
}
```

Overflow menus are portalled and only exist while open, so open each menu once during the review for the last rule to see its contents.

**HTML/CSS.** The same check in plain script, for any stack or for a browser test:

```html
<script>
  function navCrowding() {
    const out = [];
    document.querySelectorAll('[data-nav="tabbar"]').forEach((b) => {
      const n = b.querySelectorAll("[data-nav-item]").length; if (n > 5) out.push(`tab bar: ${n} items`);
    });
    document.querySelectorAll('[data-nav="top"], [data-nav="sidebar"]').forEach((b) => {
      const n = b.querySelectorAll("[data-nav-item]").length; if (n > 7) out.push(`top-level nav: ${n} items`);
    });
    document.querySelectorAll('[data-nav="overflow"] [data-primary]').forEach((e) => out.push(`in overflow: ${e.textContent.trim()}`));
    return out;
  }
  console.table(navCrowding());
</script>
```

**States.** 360 px, 768 px and 1280 px; every overflow menu opened once; tab bar with 4, 5 and 6 items (6 fails); sidebar first level with 7 and 9 items (9 warns); a main destination pushed into More by priority+ at a narrow width (fails, so lower its priority or shorten the nav).

**Source.**
- https://www.nngroup.com/articles/hamburger-menus/
- https://www.nngroup.com/articles/menu-design/
- https://developer.apple.com/design/human-interface-guidelines/tab-bars
- https://developer.android.com/develop/ui/compose/components/navigation-bar
