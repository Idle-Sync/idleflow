# Lifecycle hunt: the bugs that appear only over time

Read by `idleflow:lifecycle-hunter` from `/idleflow:lifecycle`, and by `idleflow:red-team` when a plan touches a lifecycle. These bugs are found by playing the lifecycle out, not by reading the code.

## 1. Map the lifecycles

A **lifecycle** is anything whose behaviour depends on time or on the order of earlier events: a record moving through statuses; something that expires, is retried, renewed or scheduled; a session or credential with a lifetime; a queue or job picked up and finished; a cache that fills and is invalidated; a counter or quota that resets; a migration or backfill run in steps; data that grows without bound.

For each one, from the code (never from its docs alone):

- its **states** and the **transitions** between them, with each trigger: a call, a time, an event, another lifecycle;
- its **rules**: what must hold in every state and after every transition, as checkable statements over the stored state;
- its **clocks**: every place it reads the time, which clock, timezone and precision;
- what happens when a transition **stops partway**: what was written before the stop and what was not;
- the **outside services** it waits on, and what it does when one answers late, wrongly or never.

A rule the code never states but its behaviour depends on is still a rule: write it down, marked inferred.

## 2. Simulate long use

- **Control the clock** through the project's own way of faking it (test library, injected clock, time parameter). Never sleep through real time. Where the code reads the clock directly and no test can move it, the first finding is that seam: name where the clock is read and what injecting it would take, and test what is reachable without it.
- **Use the project's own harness**: its test framework, fixtures, factories, and the way its tests build state. A probe is a test the project could keep.
- **Play out whole lifecycles**, from creation to past the longest life the code allows, across many cycles where it repeats, carrying state from step to step as real use does.
- **Check the rules after every step**, not only at the end. The first failing step is the bug's location.

## 3. Probe the edges

- **Time boundaries**: exactly at each limit and one unit either side, at calendar unit boundaries, across every change in how local time maps to the clock, with the clock moving backwards or jumping forwards, and with two clocks that disagree.
- **Order**: steps out of order, the same step twice, two runs of one step at once, an event arriving after its state has moved on.
- **Interruption**: stop each transition at each point between its writes, then resume, retry or restart, and check the rules.
- **Growth**: after many cycles, with large accumulated state, at the limits of every counter and size.
- **Outside services**: each one answering late, past every timeout the code sets, with an error, with a well-formed wrong answer, and not at all, during each state that waits on it.

## 4. A bug

A bug is a rule that fails at some step of a played-out lifecycle. Report each with:

- the **scenario**: the lifecycle, the starting state, and each step with its simulated time;
- the **rule** that fails and the step where it first fails, with the state at that step;
- a **test that fails on it**, in the project's own framework with its controlled clock, that passes once the bug is fixed;
- the **cause** in the code: the transition, check or clock read that lets it happen;
- **severity**: `blocking` when it loses or corrupts data, lets someone act beyond their rights, makes an outside effect happen other than exactly once, or leaves state no later step can repair; `major` when the lifecycle reaches a wrong state a later step or a human can repair; `minor` when it only delays or misreports;
- **rarity**, with the conditions that must all hold for it to occur (which steps, in which window, started by a schedule or by hand, and whether the state it needs exists today, or `state today: unknown` when nothing you may read shows it): `common` when it needs no retry, late job, hand step, narrow window or missing state; `occasional` when it needs a retry, a late job or a hand step; `rare` when it needs a narrow window, a once-a-period moment, or state shown to be absent today. The rarest condition it needs decides; an unknown state alone never makes it `rare`.

A lifecycle that could not be played out (missing seam, a service no test can stand in for) is reported as not hunted, with what was missing; never assume it holds.

## 5. For a plan

When a plan changes a lifecycle (any task whose files hold one of section 1's kinds), the red team checks the plan against sections 1 to 3 without running anything: which states, transitions, rules, clocks, partial stops and service failures the change touches, and whether the plan's tasks and acceptance cover them. A gap is a finding with the scenario that would hit it.
