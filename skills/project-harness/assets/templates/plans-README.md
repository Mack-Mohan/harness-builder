# Plans

The planner writes one file per feature: `docs/plans/<feature>.md`. The user approves it before any code.

Each plan has:
- **Goal link:** which MVP item and milestone it serves.
<!-- if: ui -->
- **User flow** for the real usage situation.
- **Screens / endpoints / data**, and the access rules for any data.
- **Edge cases:** offline, permission denied, partial failure, the user leaving midway.
<!-- /if -->
<!-- if: not ui -->
- **Consumers and flow:** who calls it and in what order.
- **Endpoints / jobs / data**, with the access rule for each (who may read and write which rows).
- **Edge cases:** another tenant's IDs, retries and duplicates, partial failure, timeouts, pagination ends.
- **Migrations:** each one reversible or with a written rollback.
<!-- /if -->
- **Tasks in order**, each one PR, tagged with the agent that builds it.
- **Acceptance checks** the user can verify themselves.
- **Left out:** one line.
- **Pre-release TODO / Follow-ups:** accepted risks, so reviewers don't re-report them.
