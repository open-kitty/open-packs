# research-inquiry in Open Packs: plan and open semantics (Op 01MAP42HVBSDP1ZTQGC6NGT758, 25 Dec 2026)

Sources read:
- Wayfinder `3e3f779`: `probes/definitions/packs/crossroads-xdefs` (the `research-inquiry` lifecycle, the
  `architectural-research` type, two guards and their assets) and `extensions/architectural-research.d8-extension.yaml`.
- Charter's qualification `build_packs.py` (lifecycle-provision), which folds the extension into the rc.10 shape.
- The Charter rc.10 contract: the mission-type, lifecycle, guard and asset schemas.
- ADR-0054 (guard/1) and ADR-0089.
- Charter issues #879, #881, #882 and #883, and the unreleased E-1 branch.
- My own C2 record (`kitty-ops/research/c2-representative-definitions/`), with the Operator's research ruling of 22 Dec.

## Proposed shape

- **Home: a new pack, `packs/research-inquiry`** (name `research-inquiry`, a new ULID, `depends_on` foundation).
  - It holds the Mission Type `research-inquiry`, its lifecycle `research-inquiry`, the two guards, their two assets
    and four step prompts.
  - Why a pack of its own, not foundation:
    1. These are the first executable assets Open Packs would ship. Core runs asset guards only from packs the project
       trusts, so they belong in a pack a project adopts on purpose. Foundation is adopted by everyone through
       general-purpose.
    2. Foundation keeps its decision-based `research` type (C2), whose ruling forbids a source-count proxy.
    3. It does not join the general-purpose aggregator.
- **Lifecycle `research-inquiry`.**
  - States: `proposed`, `investigating`, `challenged`, `accepted` (terminal, `outcome: complete`) and `rejected`
    (terminal, `outcome: complete-negative`). These are the specimen's outcomes; rc.10 expresses them.
  - Edges, as the probe has them: `start`, `out_of_scope`, `submit` (guard `evidence-cited`), `more_evidence`, and
    `sufficient` and `refuted` (each with guard `opposed-review-recorded`, `min_opposed: 1`).
- **Steps** (`work_package_lifecycle: research-inquiry`):
  - **frame-question:** next.
  - **investigate:**
    - moves `proposed→investigating`, `proposed→rejected` and `investigating→challenged`;
    - `completes_when [challenged, accepted, rejected]`.
  - **challenge-findings** (`role: reviewer`):
    - moves `challenged→investigating`, `challenged→accepted` and `challenged→rejected`;
    - `completes_when [investigating, accepted, rejected]`;
    - transitions `more_evidence → investigate` and `sufficient → publish-findings`.
  - **publish-findings:**
    - `completes_when [accepted, rejected]`, which is the specimen's completion `work_units_in`, put where rc.10 can
      say it;
    - transition `published → end`.
- **Guard assets** (python, guard/1): stdin keys marked as assumed, exit 0/1/2, a `{verdict, findings}` verdict, and
  fail-closed on anything unreadable.
- **Left out and listed in the PR:**
  - the `when` predicates of the back-edge and the branch (#881);
  - performer independence on challenge (#882);
  - `action.per` (#882);
  - undertaking outcomes and `completion.all_of` (#883);
  - decomposition, one Work Package per line of inquiry (Crossroads G11, no issue found);
  - transition actions (E-1, unreleased).

## Open semantics for the Operator

Q1 — Home and name. The plan above uses a new pack, `research-inquiry`. Open Packs' contribution guide asks for a
"Pack proposal" issue first. Does the Operator's decision stand in for that issue, or should I file one?

Q2 — `evidence-cited` and the "no source-count proxy" ruling. On 22 Dec the Operator ruled that research adequacy is
not to be proxied by counting sources, a ruling made for foundation `research`. `evidence-cited` passes when a line's
evidence note cites at least one source. As written, it would check that a citation is **present**, not that the
evidence is **adequate**; adequacy stays with the opposed challenge. Is a presence check acceptable here, or should
the guard be left out?

Q3 — Where the guards find a line's files. guard/1 publishes no key for the Mission's workspace (#879), only, in
prose, the repository root and the work-package id. Options:
- (a) Read an assumed `mission_workspace` key and fail closed (exit 2) without it. This is honest, but every move
  then blocks until a client passes that key.
- (b) Resolve the type's `path_conventions.workspace` (`research/`) against the repository root. That assumes one
  Mission per repository.
- (c) (a), and fall back to (b).

My recommendation is (a): it fakes nothing, and the comment on #879 asks for the key. Core S1b would need to pass
it.

Q4 — File conventions the guards read (they are prompts' instructions, and assumptions in the asset):
- `<workspace>/evidence/<work-package-id>.md` holds a `source:` line;
- `<workspace>/challenges/<work-package-id>/*.review.md` carries `stance: opposed`.

These are the specimen's conventions. Keep them?
