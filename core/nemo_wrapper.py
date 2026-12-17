"""NeMo IORails wrapper interface. Deterministic gate runs first; NeMo is an
extra signal, never sole allow for money/delete. require_iorails=True always
(silent fallback can disable tool rails). Install: pip install nemoguardrails.
"""
class NeMoSignal:
    def __init__(self, config_path: str | None = None):
        self.config_path = config_path; self.available = False
        try:
            import nemoguardrails  # noqa
            self.available = True
        except ImportError:
            pass
    def check_tool_call(self, tool: str, args: dict) -> dict:
        if not self.available:
            return {"signal": "unavailable", "note": "deterministic gate decides"}
        return {"signal": "pending_integration", "tool": tool}
