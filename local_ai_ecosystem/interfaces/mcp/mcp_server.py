"""Minimal stdio MCP server exposing the DroidTown orchestrator.

Transport: JSON-RPC 2.0 over stdin/stdout (stdlib only — no `mcp` package
required). Tools exposed:

  mcp.chat       — chat through the orchestrator (routing/fallback apply)
  mcp.structured — structured JSON extraction through the orchestrator

Security surface: stdin/stdout only, no network listeners, no credentials.
Routes sensitive task kinds (code, cli_automation, extract) to the GPU model
and never silently falls back to the CPU-only model.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]  # local_ai_ecosystem/
sys.path.insert(0, str(ROOT))

from core.orchestrator import Orchestrator  # noqa: E402

ORCH = Orchestrator()


def _result(text: str) -> dict[str, Any]:
    return {"content": [{"type": "text", "text": text}]}


def _error(code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "error": {"code": code, "message": message}, "id": None}


def handle(payload: dict[str, Any]) -> dict[str, Any] | None:
    rpc = payload.get("jsonrpc")
    msg_id = payload.get("id")
    method = payload.get("method")
    params = payload.get("params") or {}

    if rpc != "2.0" or not method:
        return _error(-32600, "Invalid Request")

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "serverInfo": {"name": "droidtown-mcp", "version": "0.1.0"},
                "capabilities": {"tools": {}},
            },
        }

    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "tools": [
                    {
                        "name": "mcp.chat",
                        "description": "Chat via DroidTown orchestrator (GPU default, reasoning on demand)",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "message": {"type": "string"},
                                "task_kind": {"type": "string", "default": "default"},
                                "allow_fallback": {"type": "boolean", "default": True},
                            },
                            "required": ["message"],
                        },
                    },
                    {
                        "name": "mcp.structured",
                        "description": "Structured JSON extraction via orchestrator",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "message": {"type": "string"},
                                "schema": {"type": "string"},
                                "task_kind": {"type": "string", "default": "extract"},
                            },
                            "required": ["message", "schema"],
                        },
                    },
                ]
            },
        }

    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        try:
            if name == "mcp.chat":
                kind = args.get("task_kind", "default")
                result = ORCH.chat(
                    [{"role": "user", "content": args["message"]}],
                    kind=kind,
                    allow_fallback=args.get("allow_fallback", True),
                )
                text = result.get("text", "")
                if result.get("fallback"):
                    text = f"[FALLBACK USED] {text}"
                return {"jsonrpc": "2.0", "id": msg_id, "result": _result(text)}
            if name == "mcp.structured":
                result = ORCH.structured(
                    [{"role": "user", "content": args["message"]}],
                    kind=args.get("task_kind", "extract"),
                )
                return {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "result": _result(json.dumps(result.get("json", {}))),
                }
            return _error(-32601, f"Method not found: {name}")
        except Exception as exc:  # noqa: BLE001 — surface backend errors as MCP errors
            return {"jsonrpc": "2.0", "id": msg_id, "result": _result(f"ERROR: {exc}")}
        # MCP convention: tool errors go in result.isError, not JSON-RPC error
        # Keep the response valid either way.

    return _error(-32601, f"Method not found: {method}")


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            sys.stdout.write(json.dumps(_error(-32700, "Parse error")) + "\n")
            continue
        response = handle(payload)
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
