# Landing rulings for #507 (25 Dec 2026)

The Lander's review squad for open-kitty/open-packs#507 raised these questions. The Operator answered each one
first-hand in the Lander's session. They amend the design record where it says otherwise. The spec, plan and
proposals in this directory are kept as written.

The squad had five profile-loaded, read-only reviewers, each independent of the authoring session and of the other
reviewers:

| Profile | Lens |
|---|---|
| architect-alphonso | method fidelity against the Crossroads specimen, Wayfinder `3e3f779` |
| doctrine-daphne | breaking moves and consumer risk |
| python-pedro | guard code and security |
| curator-carla | generic framing and docs |
| randy-reducer | opposed |

1. **Every Mission frames at least one line of inquiry.** The specimen requires one: its per-line inquiry
   artifact is blocking. A Mission with no lines would complete investigate and challenge-findings at once and
   publish without an opposed challenge. A question with no sub-questions is framed as a single line. This
   replaces the spec's "a Mission with no lines of inquiry is legitimate".
2. **The opposed-review guard keeps its departures from the specimen and from Q4.** Q4 was "keep the specimen's
   conventions". The guard departs from it in three ways:
   - it requires a verdict;
   - it requires the SHA-256 of the line's current evidence;
   - it also guards challenged → investigating.

   The reason: the specimen's guard lets a review of earlier evidence license acceptance after re-investigation.
   Where opposed reviews of the current evidence disagree in verdict, the move is blocked until they are resolved.
3. **The publish-findings → investigate (`reinvestigate`) edge stays,** labelled as an approximation of Charter #881
   rather than as "left out".
4. **Trimmed at landing:** `research/profile-drafts/`, which the shipped profiles supersede and which carries
   hard-coded local paths, and `.kittify/evidence/01MAP42H…`, which is byte-identical to
   `kitty-ops/research/planning-analysis-grounding-2026-12-25.md`. The move of `domain-aware-decision-interview` and
   its four anti-patterns stays, as ruled in v3.
