# Rehearsal: Charter run-the-service walk-through on service-v0.1.0-rc.10 with the Open Packs 2.0 packs (#493)

Date: 2026-12-24. Linux x64 (cloud container), Java 25. Service jar service-v0.1.0-rc.10
(sha256 753b8546...c429, matching the release's .sha256). Open Packs archives built locally with
`scripts/release/release_assets.py build v0.4.0 --rev 14c3407` from #493; not the published release.

Not a qualification: the page must be re-qualified with the published Open Packs 0.4.0 archives.

## Result
Every step from "Get the service" (bar the download and attestation) to "Add your project's own pack" ran,
plus "Place them instead", with `general-purpose` in place of `built-in` and foundation range ==4.0.0.
- info: serviceVersion 0.1.0-rc.10, contractVersion 0.2.0-rc.10, packsContractVersion 0.1.0-rc.5.
- The seven foundation packs register, `general-purpose` last, each succeeded/created; offering registered.
- Activation over general-purpose: 201. Presets: default, minimal. The minimal preset applies the same seven artifacts.
- The implement context prints the same six ids as on rc.8.
- implementer-ivan is selected; its fit is primary. python 3.1.0 registers; adding it to the activation answers 200.
- my-project registers; offering level null. Placed packs are listed with registrationState unrecorded.

## What the Charter docs PR must change (docs/guides/run-the-service.md)
1. Release: v=0.1.0-rc.10 and the jar names; GET /info values 0.2.0-rc.10 and 0.1.0-rc.5.
2. Open Packs v0.3.0 -> v0.4.0 throughout (download loop, python step, op= URL, the "Which Open Packs release" paragraph).
3. Aggregator built-in -> general-purpose: the member list paragraph, the registration order ("general-purpose last"),
   the activation body, the "Place them instead" ls listing, "the activation's packs are general-purpose and python".
4. Drop the paragraph saying v0.3.0 predates 2.0 and the page stays on rc.8 (lines 186-189).
5. The example pack's foundation range ==3.14.0 -> ==4.0.0.
6. "the offering lists my-project as a `project` pack" is wrong under S2: my-project declares no pack_level and
   the offering echoes level null. Remove the clause, or give the example a pack_level label.
7. The registration-index sentence says it lists every pack's level: under S2 it is echoed only when declared.
8. The qualification table: a new recorded walk-through of rc.10 with v0.4.0.
