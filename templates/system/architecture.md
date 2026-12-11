# <Project name> — architecture

The map of the system: its parts, how they talk, where they run and which part owns which data. It changes rarely and only by decision: a plan that would change it asks the human first, and each change is an entry in `decisions.md`. The planner and the explorer read it before every plan; doc-keeper keeps it true to the code. `prd.md` holds what the product does; this file holds how it is built.

## What it is

<One paragraph: what the system is, who or what calls it, and the one idea it is built on. Then each goal, one line, in priority order, and each pair of goals that pull against each other with the one that wins.>

## Core primitive

<Only under `track: system`, else leave this section out. The one abstraction everything else is built from: what it holds, what operations it offers, what it guarantees.>

## Parts

<Each part (app, service, worker, package, store, outside service), one line: what it owns, and the parts it depends on. Dependencies point one way; name the direction.>

## Boundaries

<Each place two parts talk: the two parts, how (call, event, queue, file), and the contract's home (the API reference, the schema, the interface). An interface with more than one implementation also names its implementations and what a new one must pass.>

## Where it runs

<Each runtime, platform or host, with its version range; how the parts are deployed; and each scale the system supports, smallest first, with what changes between them.>

## Stack

<Each choice of language, framework, store and outside service, one line, with its reason or the decision in `decisions.md` that made it.>

## Rules every part follows

<Identity and permissions, where secrets live, error and retry policy, logging and observability: one line each, with where it is enforced.>

## Data ownership

<Each entity or kind of data: the part that owns it and the store that holds it. The fields and rules are in `design/`.>

## In two years

<What should still be true in two years: the data model, API, file format or boundary that would be the most costly to rewrite, and why.>
