# gomostha Governance Library — Action Gate

No AI action runs unless policy allows, human approves when needed, proof saved.

Week 1 core (2026-12-17): deterministic gate (ALLOW/APPROVE/DENY), tiers T0-T3,
allowlisted tools, verified-actor check, amount limits, duplicate protection,
kill switch, hash-chained audit log with redaction. Starter policy in
policies/starter.yaml, trap tests in tests/test_gate.py (all passing).

Next: Week 2 adapter (Help Scout/Intercom) + approval queue; Week 3 NeMo
IORails wrapper + MCP gateway; Week 4 pilot offer. Spec:
~/workspace/research_notes/governance-library-software-build-spec-20261217-0658/report.md

Status 2026-12-17: core gate, FastAPI API (auth/approval/executor token/audit
export/kill switch), SQLite store + blocked-loss, Intercom/Crisp/MCP adapters,
console page, NeMo wrapper interface, Python SDK, Dockerfile, 100 trap tests
passing. Investment proposal PDF delivered same day. Next: Postgres, live
deploy, dashboard wiring, design-partner validation (3 paid pilots gate).
