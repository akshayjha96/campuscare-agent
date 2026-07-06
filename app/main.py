import os
import uuid
import json
import datetime
import logging
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

from app.store import store, Ticket
from app.mcp_client import LocalMCPClient
from app.mcp_server import router as mcp_router

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="CampusCare Agent")

# Mount MCP Server APIRouter at /mcp
app.include_router(mcp_router)

# Setup Jinja2 templates (using absolute or relative path to app/templates)
templates = Jinja2Templates(directory="app/templates")

# Initialize MCP Client
mcp_client = LocalMCPClient()

async def triage_ticket_pipeline(text: str, client: LocalMCPClient, ticket_id: str = None) -> Ticket:
    """
    Core triage workflow. Runs tickets through the local MCP-compatible tool layer.
    """
    if not ticket_id:
        ticket_id = f"TICK-{uuid.uuid4().hex[:6].upper()}"
        
    try:
        # 1. Redact PII
        redact_res = await client.call_tool("redact_pii", {"text": text})
        redacted_text = redact_res["content"][0]["text"]
        
        # 2. Detect Prompt Injection
        inject_res = await client.call_tool("detect_prompt_injection", {"text": text})
        is_injection = inject_res.get("is_injection", False)
        
        # 3. Classify Ticket
        class_res = await client.call_tool("classify_ticket", {"text": redacted_text})
        category = class_res.get("category", "general")
        urgency = class_res.get("urgency", "low")
        
        # 4. Route Ticket
        route_res = await client.call_tool("route_ticket", {
            "original_text": text,
            "redacted_text": redacted_text,
            "category": category,
            "urgency": urgency,
            "prompt_injection_detected": is_injection
        })
        status = route_res.get("status", "pending")
        risk_flags = route_res.get("risk_flags", [])
        
        # 5. Draft Response (only if low risk and pending approval)
        draft_response = None
        if status == "pending_approval":
            draft_res = await client.call_tool("draft_response", {
                "category": category,
                "urgency": urgency,
                "redacted_text": redacted_text
            })
            draft_response = draft_res["content"][0]["text"]
        elif status == "escalated" and is_injection:
            draft_response = "Access Blocked: Prompt injection attempt detected. Security administration has been notified."
        elif status == "pending":
            draft_response = "Routed for human review. Sensitive or urgent request requires staff intervention."
            
        created_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        new_ticket = Ticket(
            id=ticket_id,
            original_text=text,
            redacted_text=redacted_text,
            category=category,
            urgency=urgency,
            prompt_injection_detected=is_injection,
            risk_flags=risk_flags,
            status=status,
            draft_response=draft_response,
            created_at=created_at
        )
        
        store.add_ticket(new_ticket)
        return new_ticket
    except Exception as e:
        logger.error(f"Error in triage pipeline for ticket {ticket_id}: {e}")
        # Create a fallback ticket in case of failure
        fallback_ticket = Ticket(
            id=ticket_id,
            original_text=text,
            redacted_text=text,
            category="general",
            urgency="low",
            prompt_injection_detected=False,
            risk_flags=["Triage Error"],
            status="pending",
            draft_response="Error running triage pipeline. Requires manual review.",
            created_at=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        store.add_ticket(fallback_ticket)
        return fallback_ticket

@app.on_event("startup")
async def startup_event():
    # Load sample tickets if available
    sample_file = "data/sample_tickets.json"
    if os.path.exists(sample_file):
        try:
            with open(sample_file, "r") as f:
                data = json.load(f)
            for i, item in enumerate(data):
                text = item.get("text", "")
                demo_id = f"DEMO-{i+1:03d}"
                await triage_ticket_pipeline(text, mcp_client, ticket_id=demo_id)
            logger.info(f"Loaded {len(data)} sample tickets on startup.")
        except Exception as e:
            logger.error(f"Failed to load sample tickets: {e}")
    else:
        logger.warning("Sample tickets file not found at startup.")

# HTML Pages
@app.get("/", response_class=HTMLResponse)
async def dashboard_page(request: Request):
    tickets = store.list_tickets()
    
    # Calculate stats
    total = len(tickets)
    pending_review = len([t for t in tickets if t.status == "pending"])
    pending_approval = len([t for t in tickets if t.status == "pending_approval"])
    approved = len([t for t in tickets if t.status == "approved"])
    rejected = len([t for t in tickets if t.status == "rejected"])
    escalated = len([t for t in tickets if t.status == "escalated"])
    injections = len([t for t in tickets if t.prompt_injection_detected])
    
    stats = {
        "total": total,
        "pending_review": pending_review,
        "pending_approval": pending_approval,
        "approved": approved,
        "rejected": rejected,
        "escalated": escalated,
        "injections": injections
    }
    
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={"tickets": tickets, "stats": stats}
    )

@app.get("/submit", response_class=HTMLResponse)
async def submit_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="submit.html",
        context={}
    )

# Form Submissions & API Actions
@app.post("/submit")
async def handle_submit(text: str = Form(...)):
    if not text.strip():
        raise HTTPException(status_code=400, detail="Ticket text cannot be empty.")
    await triage_ticket_pipeline(text, mcp_client)
    return RedirectResponse(url="/", status_code=303)

@app.post("/api/tickets/{ticket_id}/status")
async def update_ticket_status(ticket_id: str, status: str = Form(...)):
    valid_statuses = {"pending", "pending_approval", "approved", "rejected", "escalated"}
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail="Invalid status value.")
        
    ticket = store.update_status(ticket_id, status)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found.")
        
    return RedirectResponse(url="/", status_code=303)

@app.post("/api/tickets/{ticket_id}/edit_draft")
async def edit_draft_response(ticket_id: str, draft: str = Form(...)):
    ticket = store.get_ticket(ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found.")
        
    ticket.draft_response = draft
    return RedirectResponse(url="/", status_code=303)
