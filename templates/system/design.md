# <Project name> — system design

How the system is built and why. The planner reads it before every plan; doc-keeper keeps it true to the code; a change to it is a decision in `decisions.md`.

## Thesis

<One paragraph: what the system is, who calls it, and the one idea it is built on.>

## Goals and their tension

<Each goal, one line, in priority order. Then each pair of goals that pull against each other and which one wins.>

## Core primitive

<The one abstraction everything else is built from: what it holds, what operations it offers, what it guarantees.>

## Seams

<Each interface with more than one implementation: its name, where it is defined, its implementations, and what a new implementation must pass.>

## Package graph

<Each package, one line: what it does, which packages it depends on, and `adapter` when it binds a seam to an outside system. Dependencies point one way; name the direction.>

## Scaling tiers

<Each tier the system supports, smallest first: its size, what runs where, and what changes between tiers.>

## Runtimes

<Each runtime, platform or language host the system runs on, with its version range and what differs on it.>
