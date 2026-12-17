# Install in under 30 minutes
1. git clone <repo> && cd governance-library
2. GATE_API_KEY=your-secret docker compose up -d
3. curl localhost:8000/health
4. POST /v1/check with X-API-Key header (see sdk-python/gomostha_gate.py)
Keys never leave your server. Policy: policies/starter.yaml (edit limits).
Fail-closed: T2/T3 denied when gate unreachable by your agent config.
