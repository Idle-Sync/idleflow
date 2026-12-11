# <Project name> — runbook

How the running system is operated. Commands are exact; a step no one has run says so. Name where a secret lives, never its value.

## Deploy

<The steps, and how to tell it worked.>

## Roll back

<The steps, what they cannot undo, and how to tell it worked.>

## Logs and health

<Where each log and metric is, and what healthy looks like.>

## Secrets

<Each secret: what uses it, where it lives, and how to rotate it.>

## When something breaks

<How a failure is noticed, who decides, and the first steps.>

## Incidents

<Newest first, one entry per failure in production.>

### <YYYY-MM-DD>: <what broke>

impact: <who was affected, and for how long>
cause: <why it happened>
fix: <what ended it, and what stops it from happening again>
lesson: <the line it added to the lessons file, or none>
