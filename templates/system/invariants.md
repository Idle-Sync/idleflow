# <Project name> — invariants

The rules correctness rests on. One `## INV-<n>:` heading per invariant, numbered in order, never renumbered; a retired invariant keeps its number with `retired: <date>, <reason>`. A plan names the invariants each task could break; the correctness reviewer checks them.

## INV-<n>: <the rule, one sentence>

test: <the test that enforces it, or none yet>
why: <what breaks without it>
