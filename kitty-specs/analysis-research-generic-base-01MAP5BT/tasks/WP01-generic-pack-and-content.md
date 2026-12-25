---
work_package_id: WP01
title: The generic pack and its content
dependencies: []
requirement_refs:
- FR-001
- FR-002
- FR-003
- FR-004
- FR-005
- FR-006
- FR-007
- FR-008
- FR-009
- FR-010
- NFR-002
- NFR-003
- C-003
- C-004
planning_base_branch: kitty/mission-analysis-research-generic-base-01MAP5BT
merge_target_branch: main
branch_strategy: Planning artifacts for this mission were generated on kitty/mission-analysis-research-generic-base-01MAP5BT. During /spec-kitty.implement this WP may branch from a dependency-specific base, but completed changes must merge back into main unless the human explicitly redirects the landing branch.
subtasks:
- T001
- T002
- T003
- T004
- T005
- T006
phase: Phase 1 - Content
history:
- at: '2026-12-25T09:20:00Z'
  actor: claude
  action: Prompt written from plan.md
agent_profile: ''
authoritative_surface: packs/analysis-research/
create_intent:
- packs/analysis-research/pack.yaml
execution_mode: code_change
owned_files:
- packs/analysis-research/**
- packs/research-inquiry/**
- packs/planning-analysis/**
- packs/foundation/**
- tests/ci/test_research_inquiry.py
role: implementer
tags: []
task_type: implement
tracker_refs: []
---

# Work Package Prompt: WP01 - The generic pack and its content

Implement IC-01 of plan.md. The design is research/proposal-v3-2026-12-25.md, which records the Operator's rulings
R1 to R5. Keep ids. Mint one ULID. Use `git mv` for moves. No software vocabulary in analysis-research (NFR-003).

Done when pack-doctor rc.10 passes over foundation, analysis-research and planning-analysis with their closures,
and tests/ci/test_research_inquiry.py passes against the new paths.
