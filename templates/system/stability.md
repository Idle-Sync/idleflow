# <Project name> — stability policy

What callers may rely on across versions. The API reviewer judges what is breaking by this file.

## Surfaces

<Each surface outside code depends on: wire protocol, public API, config, stored schema, CLI output. One line each: what belongs to it and where it is defined.>

## What counts as breaking

- Wire protocol: <the changes that break a peer on the previous version>
- Public API: <the changes that break a caller compiled or written against the previous version>
- Config: <the changes that make an existing config fail or mean something else>
- Stored schema: <the changes that make existing data unreadable or read differently>

## Deprecation window

<How long, in releases or time, a deprecated surface keeps working, and how its callers are told.>

## Schema changes

<The additive-only rules: what may be added, what may never be removed or retyped, and how a removal goes through the deprecation window.>

## Versioning

<The versioning scheme (semver unless stated), what bumps major, minor and patch, and which surfaces each covers.>

## Change record

<The file each PR adds to record its change, its folder and format, the bump it declares, and the CI check that requires it.>
