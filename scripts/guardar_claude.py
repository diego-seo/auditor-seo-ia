"""Guarda en formato compacto una respuesta de Claude (LLM Responses) que el MCP imprimió entera.
Uso: py scripts/guardar_claude.py <archivo.json> '<spec JSON>'
spec: {"prompt","id","cost","marcas":[...],"urls":[...],"fanout":[...],"resultados":[...],"nota"}"""
import json, sys
archivo, spec = sys.argv[1], json.loads(sys.argv[2])
texto = "Marcas mencionadas, en orden:\n" + "\n".join(f"- **{m}**" for m in spec["marcas"])
secs = [{"type": "text", "text": texto, "annotations": None}] + \
       [{"type": "text", "text": u, "annotations": [{"title": u, "url": u}]} for u in spec["urls"]]
res = {"user_prompt": spec["prompt"], "items": [{"type": "message", "sections": secs}],
       "fan_out_queries": spec.get("fanout", []), "search_results": [{"url": u} for u in spec.get("resultados", spec["urls"])]}
d = {"nota": spec.get("nota", "Transcripción compacta: marcas en orden y URL citadas."),
     "tasks": [{"id": spec["id"], "status_code": 20000, "cost": spec.get("cost"),
                "path": ["v3", "ai_optimization", "claude", "llm_responses", "live"],
                "data": {"user_prompt": spec["prompt"]}, "result": [res]}]}
json.dump(d, open(archivo, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok", archivo)
