import json
s = '{"jsonrpc":"2.0","method":"mcp.chat","params":{"messages":[{"role":"user","content":"Hello"}]},"id":1}'
d = json.loads(s)
ok = (d.get("jsonrpc")=="2.0" and d.get("method")=="mcp.chat"
      and isinstance(d.get("params"),dict) and isinstance(d["params"].get("messages"),list)
      and d.get("id")==1)
print("PARSE_OK:", True)
print("SHAPE_OK:", ok)
print("KEYS:", sorted(d.keys()))
