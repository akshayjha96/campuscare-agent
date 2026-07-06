import json
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List

from app.security import redact_pii, detect_prompt_injection
from app.llm import classify_ticket_llm, draft_response_llm
from app.routing import route_ticket as route_ticket_func

router = APIRouter(prefix="/mcp")

class ToolCallRequest(BaseModel):
    name: str
    arguments: Dict[str, Any]

@router.get("/tools")
def list_tools():
    return {
        "tools": [
            {
                "name": "redact_pii",
                "description": "Redact PII (emails, phone numbers, student IDs, API keys) from text.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "text": {"type": "string", "description": "The raw ticket text"}
                    },
                    "required": ["text"]
                }
            },
            {
                "name": "detect_prompt_injection",
                "description": "Detect adversarial prompt injection phrases in text.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "text": {"type": "string", "description": "The raw ticket text"}
                    },
                    "required": ["text"]
                }
            },
            {
                "name": "classify_ticket",
                "description": "Classify a ticket into a category and urgency level. Uses LLM or keyword fallback.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "text": {"type": "string", "description": "The redacted ticket text"}
                    },
                    "required": ["text"]
                }
            },
            {
                "name": "route_ticket",
                "description": "Run deterministic routing rules to determine ticket status and risk flags.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "original_text": {"type": "string"},
                        "redacted_text": {"type": "string"},
                        "category": {"type": "string"},
                        "urgency": {"type": "string"},
                        "prompt_injection_detected": {"type": "boolean"}
                    },
                    "required": ["original_text", "redacted_text", "category", "urgency", "prompt_injection_detected"]
                }
            },
            {
                "name": "draft_response",
                "description": "Draft a polite and safe reply to a student ticket. Uses LLM or keyword fallback.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "category": {"type": "string"},
                        "urgency": {"type": "string"},
                        "redacted_text": {"type": "string"}
                    },
                    "required": ["category", "urgency", "redacted_text"]
                }
            }
        ]
    }

@router.post("/tools/call")
def call_tool(request: ToolCallRequest):
    name = request.name
    args = request.arguments
    
    try:
        if name == "redact_pii":
            text = args["text"]
            result = redact_pii(text)
            return {"content": [{"type": "text", "text": result}]}
            
        elif name == "detect_prompt_injection":
            text = args["text"]
            result = detect_prompt_injection(text)
            return {"content": [{"type": "text", "text": str(result)}], "is_injection": result}
            
        elif name == "classify_ticket":
            text = args["text"]
            result = classify_ticket_llm(text)
            return {
                "content": [{"type": "text", "text": json.dumps(result)}],
                "category": result["category"],
                "urgency": result["urgency"]
            }
            
        elif name == "route_ticket":
            orig = args["original_text"]
            redact = args["redacted_text"]
            cat = args["category"]
            urg = args["urgency"]
            inj = args["prompt_injection_detected"]
            result = route_ticket_func(orig, redact, cat, urg, inj)
            return {
                "content": [{"type": "text", "text": json.dumps(result)}],
                "status": result["status"],
                "risk_flags": result["risk_flags"]
            }
            
        elif name == "draft_response":
            cat = args["category"]
            urg = args["urgency"]
            redact = args["redacted_text"]
            result = draft_response_llm(cat, urg, redact)
            return {"content": [{"type": "text", "text": result}]}
            
        else:
            raise HTTPException(status_code=400, detail=f"Unknown tool name: {name}")
            
    except KeyError as e:
        raise HTTPException(status_code=400, detail=f"Missing argument: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
