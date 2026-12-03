import json

EXP = (r"C:\Users\carol\vix-agent-c\results\audit"
       r"\C_authorized_20261122_172107\transcripts"
       r"\auditor_session_ses_dfd74b728ffdszEjKga6Nj5ShC.json")
d = json.load(open(EXP, encoding="utf-8"))
ms = d["messages"]
model_counts = {}
tool_contents = 0
for m in ms:
    if m.get("type") == "assistant":
        mid = (m.get("model") or {}).get("id")
        pid = (m.get("model") or {}).get("providerID")
        key = f"{pid}/{mid}"
        model_counts[key] = model_counts.get(key, 0) + 1
    for c in (m.get("content") or []):
        if isinstance(c, dict) and c.get("type") == "tool":
            tool_contents += 1
print("assistant records by model:", json.dumps(model_counts, indent=1))
print("tool content entries:", tool_contents)
switches = [(m.get("type"), (m.get("content") or [{}])[0].get("text", "")[:160])
            for m in ms if m.get("type") in ("model-switched", "agent-switched")]
print("switch records:")
for s in switches:
    print("  ", s)
