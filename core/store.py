"""Persistent audit store. SQLite for local/pilot, same schema ports to Postgres."""
import sqlite3, json, pathlib
class Store:
    def __init__(self, path="gate.db"):
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS audit(
            seq INTEGER PRIMARY KEY AUTOINCREMENT, ts INT, tenant TEXT, agent TEXT,
            tool TEXT, action TEXT, verdict TEXT, tier TEXT, entry TEXT, hash TEXT UNIQUE)""")
        self.db.commit()
    def save(self, entry: dict):
        self.db.execute("INSERT OR IGNORE INTO audit(ts,tenant,agent,tool,action,verdict,tier,entry,hash) VALUES(?,?,?,?,?,?,?,?,?)",
            (entry["ts"], entry["tenant"], entry["agent"], entry["tool"], entry["action"],
             entry["verdict"], entry["tier"], json.dumps(entry), entry["hash"]))
        self.db.commit()
    def blocked_loss(self, tenant: str) -> dict:
        rows = self.db.execute("SELECT entry FROM audit WHERE tenant=? AND verdict IN ('DENY','APPROVE')", (tenant,)).fetchall()
        total = 0.0; count = 0
        for (e,) in rows:
            amt = json.loads(e).get("args_redacted", {}).get("amount", 0)
            if isinstance(amt, (int, float)): total += amt; count += 1
        return {"tenant": tenant, "gated_actions": count, "amount_protected": total}
