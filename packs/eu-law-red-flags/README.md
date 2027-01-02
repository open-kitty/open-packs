# EU law red flags

A small, optional helper that prompts you to notice obvious mismatches with the GDPR, NIS2 and the EU AI Act while you
write a spec or a plan. It asks a few plain questions. If an answer looks like a problem, it adds a short note: what
stood out, which law it may touch, and that it is worth checking.

It is **not** a governance or compliance tool, and it is not legal advice. It does not check every legal duty, block
work or say that a project is compliant. **No flags does not mean no issues.** If something matters, ask someone who
knows the law.

## What ships

| Kind | Artifact | Purpose |
| --- | --- | --- |
| Directive | `EU_LAW_RED_FLAGS_001` | Ask the questions at the specify and plan steps, and note what stands out. |
| Tactic | `eu-law-red-flags-gdpr` | Questions about personal data. |
| Tactic | `eu-law-red-flags-ai-act` | Questions about AI that people meet or that helps decide about them. |
| Tactic | `eu-law-red-flags-nis2` | Questions about security incidents in sectors such as energy, health or transport. |
| Styleguide | `eu-law-red-flags-note` | How to write a flag: short, plain, "may" and never a verdict. |
| Preset | `eu-law-red-flags` | Turns all of it on. |

## Adopt

Install the pack with `foundation`, then activate the `eu-law-red-flags` preset. Nothing is in force until you do. To
use one law only, activate the directive, the styleguide and that law's tactic. The directive is linked to the specify
and plan steps of the `software-dev` Mission Type, so it stays out of the other steps.

## Sources

The questions were checked against the official texts on 2 January 2027. They follow the law in force on that day, not
proposed changes.

| Law | Used for | Text |
| --- | --- | --- |
| GDPR, Regulation (EU) 2016/679 | Articles 5, 6, 9 and 17 | [EUR-Lex](https://eur-lex.europa.eu/eli/reg/2016/679/oj) |
| AI Act, Regulation (EU) 2024/1689 | Articles 5, 6(2) and 50, Annex III | [EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/1689/oj) |
| AI Act amendment, Regulation (EU) 2026/1744 | New prohibited practices, and the Annex III date of 2 December 2027 | [EUR-Lex](https://eur-lex.europa.eu/eli/reg/2026/1744/oj) |
| NIS2, Directive (EU) 2022/2555 | Articles 2, 21 and 23, Annexes I and II | [EUR-Lex](https://eur-lex.europa.eu/eli/dir/2022/2555/oj) |

NIS2 is a directive, so the rules that apply to an organisation are in its country's own law.

## Provenance

Written for this repository, not ported from another pack. Proposed in
[open-packs#591](https://github.com/open-kitty/open-packs/issues/591). Maintained by Patryk Ellerik (`patrykellerik`),
who updates the questions when the laws change.
