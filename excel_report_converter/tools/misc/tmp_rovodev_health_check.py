import os, json, sqlite3

report = {"templates": {}, "databases": {}}

# 1) Check template candidates
candidates = [
    "templates/監造最佳單一範本.xlsx",
    "templates/監造快照單一範本.xlsx",
    "output/templates/監造最佳單一範本.xlsx",
    "output/templates/監造快照單一範本.xlsx",
]
found = []
for p in candidates:
    report["templates"][p] = os.path.exists(p)
    if os.path.exists(p):
        found.append(p)

# List some existing templates/generations under templates/ and output/generated/
existing_list = []
for base in ("templates", "output/generated"):
    if os.path.isdir(base):
        for fn in os.listdir(base):
            if fn.lower().endswith('.xlsx'):
                existing_list.append(f"{base}/{fn}")
report["templates"]["existing_candidates"] = existing_list

# 2) Check database
for dbp in ("excel_reports.db", "databases/mcp_system.db"):
    if os.path.exists(dbp):
        try:
            con = sqlite3.connect(dbp)
            cur = con.cursor()
            cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [r[0] for r in cur.fetchall()]
            info = {"exists": True, "tables": tables, "counts": {}}
            for t in ("report_data", "supervision_reports", "complete_cell_data"):
                if t in tables:
                    try:
                        cur.execute(f"SELECT COUNT(*) FROM {t}")
                        info["counts"][t] = cur.fetchone()[0]
                    except Exception:
                        info["counts"][t] = "error"
            con.close()
        except Exception as e:
            info = {"exists": True, "error": str(e)}
    else:
        info = {"exists": False}
    report["databases"][dbp] = info

print(json.dumps(report, ensure_ascii=False, indent=2))
