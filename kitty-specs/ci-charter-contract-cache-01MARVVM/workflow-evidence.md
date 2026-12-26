# Workflow evidence: ci-charter-contract-cache-01MARVVM

The Mission changes `.github/workflows/`, so approval rests on a real-runner run (SC-003).

**Run**: [51935013986](https://github.com/open-kitty/open-packs/actions/runs/51935013986), `pull_request` on draft
PR #522, head `82f3f19bcf63413ae37eb9ceb948bd5378012393`, 26 Dec 2026. All checks on the head passed:
`Validate packs gate`, `Charter Pack validation`, `Charter service validation`, and the docs workflow's `build`,
`Docs freshness` and `Generated-content drift gate` (`deploy` skipped, as on every pull request).

Read back from the job logs:

| What | Job | Log line |
| --- | --- | --- |
| Cold path: miss, one git fetch, save | Charter service validation (160572465894) | `Cache not found for input keys: charter-contract-v1-96419b48…`; `charter contract at 96419b48…: fetched`; `Cache saved with key: charter-contract-v1-96419b48…` |
| Warm path: hit, objects verified | Charter Pack validation (160572466243) | `Cache restored from key: charter-contract-v1-96419b48…`; `charter contract at 96419b48…: cached objects verified` |
| Every consumer reads the resolved directory | both | `CHARTER_CONTRACT_DIR: /home/runner/work/_temp/charter-contract/repo/contracts/packs` on every later step; `charter contract: charter 96419b48… (stamped for the pin); 29 schemas loaded` |
| Guard-1 proof ran, unskipped | Charter Pack validation | `ok: 1 required test(s) ran and passed, none skipped` |
| Pack validator tests | Charter Pack validation | `Ran 453 tests`, `OK (skipped=27)` |
| RealPackDoctor proof | Charter service validation | `ok: 27 required test(s) ran and passed, none skipped` |
| Workflow lint, pinned tools, 0 findings | Charter Pack validation | `actionlint_1.7.12_linux_amd64.tar.gz: OK`; `shellcheck-v0.12.0.linux.x86_64.tar.xz: OK`; `version: 0.12.0`; the step passed with no finding printed |
| No raw fetch | both | no `raw.githubusercontent` in either log |
| No Node 20 deprecation | both | no `Node.js 20` line in either log; annotations are `not held` notices only |

Not exercised by a pull request: the `push` to `main`, `release.yml`'s call, and charter-track's call with a moved pin.
They run the same steps after the move (reviewed in WP02 and the pre-merge squad). #501's "release run shows no Node 20
annotation" is confirmed at the next release.
