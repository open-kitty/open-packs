---
name: "administer-charter"
description: "Use when you are to set up, connect to or change a Charter served by the spec-kitty-charter service over its REST API, or you have been given a Charter endpoint and token, including before any Charter is configured. Covers obtaining and starting the service, finding the token, registering the Open Packs distribution, reading what is available and what is in force, changing activations, and handling scope, If-Match and refusals. Not for the spec-kitty charter commands of Spec Kitty core."
---

<!-- Generated from packs/foundation/skills/administer-charter.skill.yaml by scripts/docs/render_native_skills.py. Edit the pack skill, then re-run the script. -->

# Administer a Charter service

A Charter is the Spec Kitty governance service (`spec-kitty-charter`). It holds the packs on offer, the activations
that put chosen artifacts in force, and the guidance that applies to a piece of work. It is administered over a REST
contract with a bearer token. Charter owns its documentation. This skill gives the order of work and the rules that
keep you safe. The [Charter service toolguide](references/charter-service.guide.md) maps each topic to Charter's
own pages. Read the page before you act on a topic.

## 1. Establish where you stand

- **No Charter is configured.** Nothing is established here. That is not the same as nothing applying. If your
  task is not to set up a Charter, say that none is configured and carry on without one. If it is, the deployer
  decides the token, the port, the configuration root and whether registration is on. Follow the toolguide's
  *Obtain and start it*, and ask for any of those decisions you do not have.
- **You have an endpoint and a token.** Continue with step 2.
- **It answers `401`.** The token is missing, malformed or wrong. Fix it, or ask for the token.
- **A Charter exists but does not answer, or the connection fails.** It is unavailable. Report it with what you saw,
  and do not proceed as if no Charter exists.

## 2. Connect and record what you are talking to

1. Request the API root, `GET <endpoint>/api/v1/`, with `Authorization: Bearer <token>`. Follow its links.
2. Read `GET /api/v1/info`. Note `serviceVersion`, `contractVersion` and `packsContractVersion`. Charter's
   documentation site describes `main`. The running service's `GET /api/v1/openapi.yaml` is the authority for that
   service.
3. Keep the token out of command arguments, logs, files you commit, and your report.

## 3. Read before you change anything

- `GET /api/v1/offering` lists what is **available**: packs, their dependencies and registration state, and any
  refused closures.
- `GET /api/v1/activations` and one activation's effective artifacts show what is **in force**, with each item's
  `state` and `reason`. Never report something on offer as something in force.

## 4. Change things one conditional write at a time

- Before each activation write or per-artifact write, read the resource again. Send its revision in `If-Match`, or
  `If-None-Match: *` to create. A whole-pack registration needs none, except that one from a git branch that names
  no commit takes `If-Match` or `If-None-Match: *`
  ([Conditional requests](https://open-kitty.github.io/spec-kitty-charter/development/rest-resource-conventions/#conditional-requests)).
- For a pack registration, judge it first with `dryRun=true`. Register dependencies before the packs that depend
  on them. Registering a pack puts nothing in force.
- After each write, read the result back. Report what you read, not the status code alone.

## 5. Handle answers by their meaning

- `403 scope_missing`: your token lacks the scope that its `WWW-Authenticate` header names. Stop. Ask the person
  who issues tokens. Do not look for another token.
- `412`: someone else changed the resource. Read it again and decide again. Do not replay the write.
- `428`: the write needs a precondition and you sent none. See the conditional-write rule in step 4.
- A body with a `code`: a charter refusal. Branch on the code. Retry only a code the contract marks retryable.
  Otherwise fix the request, or report the refusal verbatim.
- `503 pack_source_unavailable`: registration, or that source kind, is switched off. That is the deployer's
  setting. Stop and ask the deployer, unless setting it up is your task.

## 6. Report

Report the endpoint (never the token), the versions from `GET /info`, every write you sent with its answer, what
you read back, and what you could not do and who decides it.
