# Suggestion context receipt

Independent standalone synthetic portfolio project inspired by Cloudfield's multiplayer coding-agent sessions. Not affiliated with or endorsed by Cloudfield, not an integration and not a report of a product gap or vulnerability. Cloudfield already documents collaborative suggestions, approval by the current controller, and handovers.

A collaboration review can be clear at the time it was recorded but no longer describe the current suggestion or task context. This metadata-only receipt compares a supplied review snapshot against a supplied current context and exposes mismatches for a human to inspect.

## Run

Python 3.9+ standard library only:
- `python main.py demo.json` (exit 1, intentionally mixed synthetic evidence)
- `python -m unittest -v` (13 tests)

Exit 0: all records have MATCHED_CONTEXT. Exit 1: at least one HOLD. Exit 2: invalid or ambiguous input (including duplicate keys or records).

No network, code execution, file modification, agent prompt delivery, or actual permission decisions.

## Original schema

- `sessions`: unique session IDs with current controller, opaque controller epoch, and task revision.
- `suggestions`: unique (session, suggestion) pairs with current suggestion revision.
- `reviews`: at most one selected review record per (session, suggestion), with the reviewed revision, reviewer, controller epoch, task revision, and decision (accepted, declined or pending).

This is a custom synthetic metadata schema, not Cloudfield's API or export format. The supplied current snapshot and selected review records are assumed consistent as captures. Only exact opaque identity equality is used: no inferred chronological ordering. A matched record must be accepted and equal to all current identities; missing context, missing reviews and mismatches hold. Unused reviews are counted separately.

## Demo

A fictional library project has five suggestions:
- catalog/sample-check: matching review and current context.
- catalog/sorting-copy: review was for r2; suggestion now r3.
- report/column-label: same controller name, but review epoch e2 differs from current e4 (e.g. handover and return).
- newsletter/wording: suggestion revision matches but task revision t7 differs from current t8.
- newsletter/layout: no review record.

Result: 1 MATCHED_CONTEXT, 4 HOLD.

The output **does not authorize a prompt, control transfer or action**. It is only a comparison of supplied records, not a policy engine. It does not authenticate controller or reviewer identities, verify signatures, verify the contents corresponding to labels, establish chronological freshness, handle revocation or consumed approvals, enforce access, or prove permission. Real systems require their own authoritative checks. Do not supply real prompts or confidential material.

## Public sources checked December 31, 2026

- https://www.ycombinator.com/companies/cloudfield (YC W27, four-person team)
- https://www.ycombinator.com/companies/cloudfield/jobs (no current YC jobs; no internship verified)
- https://cloudfield.ai/ (shared self-hosted runtime, multiplayer suggestions and control; managed workspaces described as coming soon)
- https://cloudfield.ai/faq (workspace roles and session permissions)
- https://cloudfield.ai/docs/assistant (former name Aether through November 2026)
- https://github.com/cloudfield-ai/cloudfield/releases/tag/v0.15.0-nightly.14 (Dec. 30, 2026 nightly prerelease)
