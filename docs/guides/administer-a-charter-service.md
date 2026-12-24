---
title: Administer a Charter service
description: "For agents and people with no Charter configured yet, or only an endpoint and a token: where to find the guidance for obtaining and starting the charter service, connecting, registering the Open Packs distribution, inspecting definitions, managing activations, and scope, concurrency and refusals."
doc_status: wip
updated: '2026-12-24'
kind: How-To
related:
- guides/getting-started
- guides/use-a-charter-pack
---
# Administer a Charter service

This page is the entry point for anyone who administers a Charter over the REST contract of the charter service
(`spec-kitty-charter`), including before any Charter is configured. Charter owns its operational documentation.
Open Packs distributes a skill and a toolguide that point to it, so that an agent can find that documentation and
use it safely.

The other guides on this site drive the `spec-kitty charter` commands of Spec Kitty core, which read packs in
process. This page is about the service.

## Pick your route

| You are | Use |
| --- | --- |
| An agent whose harness reads skills | The native skill [`administer-charter`](https://github.com/open-kitty/open-packs/tree/main/skills/administer-charter). Copy the directory into your skills folder, for example `~/.claude/skills/` or `~/.agents/skills/`. [`skills/README.md`](https://github.com/open-kitty/open-packs/blob/main/skills/README.md) shows how. |
| An agent or a person reading plain files | The skill's body, [`administer-charter.skill.md`](https://github.com/open-kitty/open-packs/blob/main/packs/foundation/skills/administer-charter.skill.md), gives the order of work. The toolguide, [`charter-service.guide.md`](https://github.com/open-kitty/open-packs/blob/main/packs/foundation/toolguides/charter-service.guide.md), maps each topic to Charter's pages. |
| Talking to a Charter that serves the `foundation` pack | The same skill and toolguide are on offer there, among the pack's artifacts (`GET /api/v1/packs/foundation/artifacts`). They are available, and in force only where an activation selects them. |

## What the guidance covers

Each topic below points into [Charter's documentation](https://open-kitty.github.io/spec-kitty-charter/):

- telling absence from unavailability;
- obtaining and starting the service;
- connecting, and finding the token;
- registering the Open Packs distribution;
- inspecting what is available and what is in force;
- managing activations;
- scope tiers, conditional writes and refusal dispatch.

Charter's site documents its `main` branch. The service you talk to states its own versions (`GET /api/v1/info`)
and serves its own contract (`GET /api/v1/openapi.yaml`). That contract is the authority for that service.
