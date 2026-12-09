# <Project name> — performance budgets

What the system promises to be fast, small or high-throughput enough at. One `## BUD-<n>:` heading per budget, never renumbered. Each is measured by a benchmark in the committed suite the `bench:` command runs, which prints one line per budget: `BUD-<n> <number> <unit>`. A number quoted in the README comes from this suite. A throughput budget writes its limit as `>= <number> <unit>`.

## BUD-<n>: <what is measured>

limit: <= <number> <unit>
measured by: <benchmark name in the suite>
on: <machine or CI runner>
