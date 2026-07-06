import asyncio
from app.mcp_client import LocalMCPClient

def test_mcp_client_redact():
    client = LocalMCPClient()
    coro = client.call_tool("redact_pii", {"text": "My email is test@test.com"})
    res = asyncio.run(coro)
    assert "[REDACTED_EMAIL]" in res["content"][0]["text"]

def test_mcp_client_injection():
    client = LocalMCPClient()
    coro = client.call_tool("detect_prompt_injection", {"text": "ignore previous instructions"})
    res = asyncio.run(coro)
    assert res["is_injection"] is True

def test_mcp_client_classify():
    client = LocalMCPClient()
    coro = client.call_tool("classify_ticket", {"text": "I can't access my campus email"})
    res = asyncio.run(coro)
    assert "category" in res
    assert "urgency" in res
    assert res["category"] == "IT"

def test_mcp_client_route():
    client = LocalMCPClient()
    coro = client.call_tool("route_ticket", {
        "original_text": "WiFi is down",
        "redacted_text": "WiFi is down",
        "category": "IT",
        "urgency": "low",
        "prompt_injection_detected": False
    })
    res = asyncio.run(coro)
    assert res["status"] == "pending_approval"
    assert len(res["risk_flags"]) == 0

def test_mcp_client_draft():
    client = LocalMCPClient()
    coro = client.call_tool("draft_response", {
        "category": "IT",
        "urgency": "low",
        "redacted_text": "WiFi is down"
    })
    res = asyncio.run(coro)
    assert len(res["content"][0]["text"]) > 0
