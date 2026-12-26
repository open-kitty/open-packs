---
title: go pack reference
description: "Generated reference for the go Charter Pack: artifact inventory, per-kind counts, and content checksum."
doc_status: active
updated: '2026-11-12'
kind: Reference
related:
- packs
- architecture/docsite-design
- packs/catalog-proposal
generated:
  by: scripts/docs/gen_pack_reference.py
  at: '2026-11-12'
editUrl: false
---

# go pack reference

> **Generated page — do not edit by hand.** This file is produced by `scripts/docs/gen_pack_reference.py` from the pack source. Hand edits are overwritten on regeneration, and the CI drift gate fails on any difference.

## Provenance & integrity

- **Pack directory:** `packs/go`
- **Label (`pack_level`, display only):** `org`
- **Declared version:** `2.2.1`
- **Content checksum (sha256):** `254c4329d0e630460c19789c84c91fcbc1e55c1a2fb86f867d7d8a9a82f03667`
- **Checksum recipe:** sha256 over the sorted `(relative-path + NUL + bytes + LF)` of every file in the pack directory. Re-hash a downloaded pack with the same recipe to verify integrity.

## Purpose

Idiomatic Go for any Go codebase: validated typed constants, wrapped errors matched with
`errors.Is`/`errors.As`, context first, explicit dependencies instead of package globals, money that
is never `float64`, owned goroutines, and a cheapest-first review gate.

An opt-in org stack pack with general-purpose Go doctrine for teams that build in Go under Spec Kitty.

| Artifact | Kind | What it gives an agent |
| --- | --- | --- |
| `go-conventions` | styleguide | How to write the code: typed constants with a validated parse, errors wrapped with `%w` and matched with `errors.Is`/`errors.As`, `context.Context` first, an explicit dependency struct instead of package globals, money as a decimal or minor units with its currency, `defer` for cleanup, owned goroutines, table-driven tests. Each rule comes with bad and good examples. |
| `go-review-checks` | toolguide | What to run before approving: `gofmt`, `go vet`, `staticcheck` or `golangci-lint`, `go test -race`, fuzzing, `govulncheck`, `go mod verify`. Cheapest first. |
| `go-gwen` | agent profile | A Go implementer that requires `go-conventions` and self-reviews with `go-review-checks`. |
| `go` | preset | Puts the three above in force. |

**Depends on:** [`foundation`](foundation.md) `>=5.0,<6`, [`testing`](testing.md) `>=5.0,<6`

## Artifact inventory

| Kind | Count |
| --- | --- |
| `styleguides` | 1 |
| `toolguides` | 2 |
| `anti_patterns` | 8 |
| `agent_profiles` | 1 |
| `drg` | 1 |
| `presets` | 1 |
| **Total files** | **17** |

### Full listing

<details>
<summary><code>styleguides</code> (1)</summary>

- `go-conventions.styleguide.yaml`

</details>

<details>
<summary><code>toolguides</code> (2)</summary>

- `go-review-checks.guide.md`
- `go-review-checks.toolguide.yaml`

</details>

<details>
<summary><code>anti_patterns</code> (8)</summary>

- `backward-goto-and-fall-through-flow.anti-pattern.yaml`
- `context-stored-in-a-struct.anti-pattern.yaml`
- `copying-a-struct-with-a-mutex.anti-pattern.yaml`
- `error-string-matching.anti-pattern.yaml`
- `package-level-mutable-globals.anti-pattern.yaml`
- `producer-side-interface.anti-pattern.yaml`
- `typed-nil-error.anti-pattern.yaml`
- `unchecked-conversion-into-a-typed-set.anti-pattern.yaml`

</details>

<details>
<summary><code>agent_profiles</code> (1)</summary>

- `go-gwen.agent.yaml`

</details>

<details>
<summary><code>drg</code> (1)</summary>

- `fragment.yaml`

</details>

<details>
<summary><code>presets</code> (1)</summary>

- `go.yaml`

</details>
