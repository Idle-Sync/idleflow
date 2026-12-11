# <subsystem or feature>

How this part works: one file per subsystem or feature, `design/<subsystem>.md`, written by the task that builds it and changed by the task that changes it, with the code. The map of the parts is `architecture.md`. Once code exists, the schema and migrations are the source of truth for the data model: doc-keeper checks this file against them and marks what drifted.

flows: <each flow, step by step, and the states the subsystem moves through over time>
contracts: <the requests, events and payloads it exchanges with other parts; link the API reference rather than copy it>
rules: <the algorithms and the rules it applies>
failures: <how each failure is handled: retried, surfaced, rolled back>
limits: <its limits and how it scales>
data model: <each entity: fields with types, relations, the rules that must always hold, its lifecycle, and how a change to it is migrated>
measured by: <each event the app records for a "worked when" in `prd.md`, and where; or none>
checked against: <the schema or migration files this data model is read from, or none yet>
