# Curated suggestions

Read by `idleflow:library-scout` and `idleflow:stack-advisor`. Each entry is a tool idleflow puts in front of a project whenever the project needs the capability the entry names, beside the hand-written alternative and whatever else research finds. An entry is never recommended above the others and never installed or wired in without the human's yes. The scout and the stack researcher check every entry against its sources each time it is offered, and write what the sources say now when they differ from the entry.

An entry's heading starts with the tool's own name, which no prompt of the plugin may hold. Fields of an entry:
- `capability:` the generic job it does, as the library scout names capabilities.
- `signals:` what in a project's code or description shows that the project needs that job.
- `what:` what it is, in plain words.
- `install:` the install commands, quoted from the tool's own docs, with their source.
- `key steps:` what a project does to use it, from the docs.
- `check first:` what the human weighs before choosing it.
- `alternatives:` the other routes the scout and the advisor list beside it.
- `sources:` every source, with its kind and the date it was seen.
- `last checked:` the date the entry was last checked against its sources.

## Jev (TypeSafe AI)
capability: choosing, per AI request, which model and how much reasoning effort answers it (cheap AI routing)
signals: code that calls an AI model's API, or two or more models' SDKs; a description that asks to send simple requests to a cheaper model, to triage or classify requests before they reach a model, or to cut what AI calls cost
what: a hosted, proprietary model from TypeSafe AI that takes text and typed questions and returns typed answers with probabilities and a confidence score, rather than prose. Through OpenRouter, the `typesafe/jev-router` router uses it to pick a model and a reasoning effort for each request. On TypeSafe's own API there is no router: the project's code reads Jev's answer and routes the request itself.
install: from the Quick Start, quoted: Python with pip, `python3 -m venv .venv` then `.venv/bin/pip install typesafe-sdk`; Python with uv, `uv init --bare` then `uv add typesafe-sdk`; JavaScript or TypeScript, `npm install @typesafe-ai/sdk` then `npm pkg set type=module`. PyPI requires Python 3.11 or later (the docs say 3.10); npm requires Node 22 or later. Through OpenRouter nothing is installed: requests name `"model": "typesafe/jev-router"`. Source: https://docs.typesafe.ai/introduction/quickstart.md, https://openrouter.ai/docs/guides/routing/routers/jev-router
key steps: create an API key at https://console.typesafe.ai/keys and set `TYPESAFE_API_KEY`; send `POST https://api.typesafe.ai/v1/systemone` (or the SDK call) with the request text and the typed question; read the typed answer and its confidence; route on it, sending low-confidence answers on to a stronger model. Through OpenRouter, use an OpenRouter key and the router's model id instead.
check first:
- The speed and cost figures ("193.6x faster / 444.6x cheaper", "40x to 200x faster") are TypeSafe's own evaluations; TrueFoundry notes they have not been reproduced independently.
- New signups were reported paused from 2026-09-22 (flaviocopes, updated 2026-10-09); a later post (aiprofitboardroom, 2026-10-13) says they are open, citing no source. Check the console before planning on a key.
- Request text goes to a third party (TypeSafe, or OpenRouter and then TypeSafe). TypeSafe says it does not train on its customers' data; zero data retention is offered to enterprise customers only. On OpenRouter, the router reads the conversation to route it, and the account's `data_collection` setting defaults to `"allow"`. The project's data rules must allow this.
- Provider fallback is a separate control: on OpenRouter `allow_fallbacks` is on by default and is set apart from the router's model preferences; the router's `models` and `allowed_models` are preferences with fallback, not hard allowlists, and only `excluded_models` restricts. On the direct API, fallback is whatever the project's own code does.
- Price: $0.042 per million input tokens, output free, on TypeSafe's models page; OpenRouter lists the router's price as variable.
- The SDKs are MIT licensed; the model and the service are proprietary.
alternatives: a hand-written router (rules or a small classifier over request features, with a fallback model); another hosted router or AI gateway that research finds; one model for every request
sources:
- https://docs.typesafe.ai/introduction/quickstart.md — docs — 2026-12-01
- https://docs.typesafe.ai/models.md — docs — 2026-12-01
- https://docs.typesafe.ai/legal.md — docs — 2026-12-01
- https://typesafe.ai/blog/introducing-system-one-models-and-jev — vendor — 2026-12-01
- https://pypi.org/pypi/typesafe-sdk/json — registry — 2026-12-01
- https://registry.npmjs.org/@typesafe-ai/sdk — registry — 2026-12-01
- https://openrouter.ai/docs/guides/routing/routers/jev-router — independent (OpenRouter) — 2026-12-01
- https://openrouter.ai/docs/guides/routing/provider-selection — independent (OpenRouter) — 2026-12-01
- https://www.truefoundry.com/blog/typesafe-ai-jev — independent — 2026-12-01
- https://ngrok.com/changelog/ai-gateway-typesafe-jev — independent, seen as a search snippet only — 2026-12-01
- https://towardsdatascience.com/how-to-build-a-cheap-yet-reliable-model-router-with-jev/ — independent (read from the archive.org copy of 2026-10-05; the page returned 403) — 2026-12-01
- https://flaviocopes.com/jev-api-key/ — independent — 2026-12-01
- https://aimlapi.com/blog/jev-router-explained — a reseller with its own router on Jev and its own single benchmark run — 2026-12-01
- https://aiprofitboardroom.com/blog/jev-waitlist/ — independent, no primary source — 2026-12-01
last checked: 2026-12-01
