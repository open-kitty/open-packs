# Charter Service Administration (REST)

## Overview

The charter service (`spec-kitty-charter`) is the Spec Kitty governance service. It holds an **offering** of
registered packs, **activations** that put chosen artifacts of those packs in force, and the **effective guidance**
an activation answers for a piece of work. It is administered over a REST contract, `/api/v1/`, with a bearer token.
It is not the `spec-kitty charter` command of Spec Kitty core, which reads packs in process.

This guide is a map. Charter owns its operational documentation. The guide points to Charter's own pages for each
procedure and states only what an agent needs to choose the right page. A specific marked *(as of Charter rc.10)* is
stated for Charter `service-v0.1.0-rc.10` and may differ on another release.
Charter's documentation site is `https://open-kitty.github.io/spec-kitty-charter/` (`llms.txt` there indexes it).
It documents Charter's `main` branch, not a release. The service you talk to says which contract it implements
(`GET /api/v1/info`: `serviceVersion`, `contractVersion`, `packsContractVersion`), and its own contract
(`GET /api/v1/openapi.yaml`) is the authority for that service. Where a page and the running service disagree,
trust the service and say so.

## Where you start

Establish which of three states you are in before you act:

- **No Charter here.** Nothing is established. That is ordinary. It does not mean that nothing applies. Do not start
  a service as a side effect of another task. Setting one up is a deployer's act: follow *Obtain and start it*
  below only when that is your task.
- **You were given an endpoint and a token.** Start at the API root. The links and the contract lead from there.
- **A Charter exists but cannot be reached** (no answer, a connection failure, a refused host). It is unavailable.
  Report it, and treat what it would require as undetermined. Never treat it as absent.
- **It answers `401`.** The token is missing, malformed or wrong. Fix it or ask for it. Until then, treat what the
  Charter would require as undetermined.

## Obtain and start it

- Charter publishes the service as a jar on its GitHub releases (`v<version>` from `0.2.0` on; the candidates before
  it are `service-v<version>`), with checksums and attestations. It needs Java 25 or later. There is no native
  executable. From `0.2.0` on there is also a container image, which brings its own Java.
  [Run the service](https://open-kitty.github.io/spec-kitty-charter/guides/run-the-service/) covers download,
  check, token, configuration root, port and the first reads.
- To run it under docker compose, with secrets mounted, see
  [Run the service in a container](https://open-kitty.github.io/spec-kitty-charter/guides/run-in-a-container/).
- To build it from a checkout, see
  [Building the service](https://open-kitty.github.io/spec-kitty-charter/guides/service-build/).

## Connect and find your credentials

- The deployer issues tokens. Charter has no login flow. The token comes from whoever started the service: its
  `CHARTER_TOKEN`, which holds every scope, or a scoped token listed in `charter.scoped-tokens`. Ask that person
  for the token. Do not search the machine for one.
- Send it as `Authorization: Bearer <token>` on every request, including the API root. Keep it out of argv, logs,
  commits and reports.
- Charter refuses any request from a browser with `403` (as of Charter rc.10). Call it from a shell, a script or a server.
- From `0.3.0` on, a running service also answers AI agents over MCP, at `/mcp`: read-only, with the same bearer token.
  Give an agent a token of its own with the scopes `activation:read` and `offering:read`.
  [Connect an agent over MCP](https://open-kitty.github.io/spec-kitty-charter/guides/connect-an-agent-over-mcp/) covers the
  setup and the four questions it can ask.
- [Run the service, Start it and check it](https://open-kitty.github.io/spec-kitty-charter/guides/run-the-service/#start-it-and-check-it)
  covers the bind address, the port (random unless set), the API root and `GET /info`.
- [Run the service in a container, Health check](https://open-kitty.github.io/spec-kitty-charter/guides/run-in-a-container/#health-check)
  covers the tokenless health check of the container profile. Observed on Charter rc.10: a jar started as in
  *Run the service* answered `401` on that path without a token. To check that it is up there, use `GET /api/v1/info` with the token.

## Register the Open Packs distribution

- Open Packs publishes each release (`vX.Y.Z` on its GitHub releases, and on `ghcr.io/open-kitty/open-packs`) as one
  archive per pack, each with a `.sha256`, plus a registration index that lists every pack's dependencies. The
  distribution is an aggregator pack whose members must be registered at the same release. That release's notes
  name it.
- Before you register, check that the release is written for the packs contract the service reads. Compare
  `packsContractVersion` from `GET /info` with the charter that the release's `charter.lock.yaml` pins. If they
  differ, register with `dryRun=true` first. The service's judgment decides, and a refusal names each fault.
- Registration is off by default and answers `503 pack_source_unavailable` until the deployer switches it on (as of Charter rc.10).
- Register each pack after the packs it depends on, aggregator last. Registering a pack makes it available. It puts
  nothing in force.
- [Run the service, Give it the Open Packs foundation packs](https://open-kitty.github.io/spec-kitty-charter/guides/run-the-service/#give-it-the-open-packs-foundation-packs)
  covers registering and placing the packs.
- [Compose packs, Register a pack](https://open-kitty.github.io/spec-kitty-charter/guides/compose-packs/#register-a-pack)
  covers the version rule, the dry run and the refusals.

## Inspect definitions

- **Registered (available).** `GET /offering` lists the packs in merge order, with their dependencies, their
  registration state and any refused closures. The pack reads below `/packs/{packId}` serve a pack's artifacts,
  presets, skills and profiles. Everything on offer is available. None of it is in force by being on offer.
- **Applicable (in force).** An activation's effective artifacts carry their `state` and their `reason`, such as
  `selected` or `locked`. Its consultation read answers what applies to a piece of work.
- [Run the service, Start a charter from a preset](https://open-kitty.github.io/spec-kitty-charter/guides/run-the-service/#start-a-charter-from-a-preset)
  covers the effective reads.
- [Consult a Charter without a mission](https://open-kitty.github.io/spec-kitty-charter/guides/consult-a-charter-without-a-mission/)
  covers consultation by profile and circumstance.
- [Service contract, Built surface](https://open-kitty.github.io/spec-kitty-charter/api/service-contract/#built-surface)
  lists every built operation.

## Manage activations

- An activation names the packs it is built on, what it selects and what it excludes. You can create it, replace
  it, apply a preset to it, select or unselect an artifact, deactivate or reactivate an artifact, and delete it.
- [Run the service, Start a charter from a preset](https://open-kitty.github.io/spec-kitty-charter/guides/run-the-service/#start-a-charter-from-a-preset)
  covers create, preset and select.
- [Run the service, Register a pack while the service runs](https://open-kitty.github.io/spec-kitty-charter/guides/run-the-service/#register-a-pack-while-the-service-runs)
  covers adding a pack to an activation.
- [Enforce presets on an organization's projects](https://open-kitty.github.io/spec-kitty-charter/guides/enforce-org-presets/)
  covers governing presets and locks.

## Scope, concurrency and refusals

- **Scope.** A token holds role scopes: `offering:read`, `offering:publish`, `activation:read`,
  `activation:compose` and `activation:modify`. `activation:modify` adds to an activation. Undoing an established
  choice needs `activation:compose`. A scope covers every activation (scopes as of Charter rc.10). A missing scope is
  `403 scope_missing`, and its `WWW-Authenticate` header names the scope. That is a question of authority for the
  person who issues tokens, not an error to work around. The table of scopes is in
  [Run the service in a container, Scoped tokens](https://open-kitty.github.io/spec-kitty-charter/guides/run-in-a-container/#scoped-tokens).
- **Concurrency** (as of Charter rc.10). Activation writes and per-artifact writes are conditional. To create an
  activation, send `If-None-Match: *`. To write, send `If-Match` with the revision from a fresh read: a stale
  revision answers `412`, and a sub-resource or per-artifact write without `If-Match` answers `428`. A whole-pack
  registration needs none, except that one from a git branch that names no commit takes `If-Match` or
  `If-None-Match: *`. On `412`, read again and decide again. Do not replay the write blindly. The rules are in
  [REST resource conventions, Conditional requests](https://open-kitty.github.io/spec-kitty-charter/development/rest-resource-conventions/#conditional-requests)
  and [HTTP status codes](https://open-kitty.github.io/spec-kitty-charter/development/http-status-codes/) (`428`).
- **Refusals.** Every error is `application/problem+json`. A refusal carries a `code` from a closed enum, so branch
  on `code`, never on `title`. The same request is refused again unless the code is retryable or the packs change.
  A `401`, and a `403` to a browser request, carry no charter code. `403 scope_missing` is a refusal with a code
  ([HTTP status codes](https://open-kitty.github.io/spec-kitty-charter/development/http-status-codes/)). Pack writes take `dryRun=true` to be judged
  without being written. How a client dispatches and which codes are retryable are in
  [HTTP status codes, How a client dispatches](https://open-kitty.github.io/spec-kitty-charter/development/http-status-codes/#how-a-client-dispatches)
  and [Service contract, Error model](https://open-kitty.github.io/spec-kitty-charter/api/service-contract/#error-model).
  Each code's status and retry flag are in the contract's `CharterRefusalCode` (`x-refusal`).

## Read the contract

- The API root's links and each resource's links lead to the next request. A link does not name every method or
  parameter that its target accepts. The contract does.
- The contract is large. Search it by `operationId` or path instead of reading it whole.
- To generate a typed Java or Python client, see
  [Generate your own client](https://open-kitty.github.io/spec-kitty-charter/guides/generate-a-client/).
