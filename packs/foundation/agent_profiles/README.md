# Shipped Agent Profiles

The base agent profiles of the `foundation` pack, a member of the built-in distribution. These
define the core roles with their specialization, collaboration contracts, directive references,
and initialization declarations. The comms and documentation profiles live in the `writing` pack;
specialist and stack profiles (for example `architect-alphonso`, `java-jenny`) ship in opt-in
bundles that build on this pack (#73). A role no installed profile fills falls back to
`generic-agent`.

| File | Profile ID | Primary Role |
|------|------------|------|
| `generic-agent.agent.yaml` | `generic-agent` (Generic Giannis) | generic (fallback) |
| `implementer-ivan.agent.yaml` | `implementer-ivan` | implementer |
| `analyst-annie.agent.yaml` | `analyst-annie` | analyst |
| `human-in-charge.agent.yaml` | `human-in-charge` (human-performed: `performer: human`) | operator |

Shipped profiles are read-only at the package level. A project adds its own
profiles in its project pack layer, `.kittify/charter-packs/agent_profiles/`,
under a `profile-id` no installed pack declares; to tailor a shipped profile, it
authors a new profile that specializes the shipped one.
