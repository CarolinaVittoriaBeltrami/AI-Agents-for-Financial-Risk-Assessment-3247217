import json

EXP = (r"C:\Users\carol\vix-agent-c\results\audit"
       r"\C_authorized_20261122_172107\transcripts"
       r"\auditor_session_ses_dfd74b728ffdszEjKga6Nj5ShC.json")
d = json.load(open(EXP, encoding="utf-8"))
ms = d["messages"]
m = ms[1]
print(json.dumps(m, ensure_ascii=False)[:800])
raw = open(EXP, encoding="utf-8").read()
print("occurrences of tool-ish keys:")
for k in ['"tool"', '"tool-call"', "toolCall", '"toolcall"', '"function"',
          "tool_part", '"tools"', '"tool_invoke"', '"tool_use"']:
    print(" ", k, raw.count(k))
