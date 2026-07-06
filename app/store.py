import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel

class Ticket(BaseModel):
    id: str
    original_text: str
    redacted_text: str
    category: str
    urgency: str
    prompt_injection_detected: bool
    risk_flags: List[str]
    status: str  # "pending_approval", "pending", "approved", "rejected", "escalated"
    draft_response: Optional[str] = None
    created_at: str

class TicketStore:
    def __init__(self):
        self.tickets: Dict[str, Ticket] = {}

    def add_ticket(self, ticket: Ticket):
        self.tickets[ticket.id] = ticket

    def get_ticket(self, ticket_id: str) -> Optional[Ticket]:
        return self.tickets.get(ticket_id)

    def list_tickets(self) -> List[Ticket]:
        return sorted(self.tickets.values(), key=lambda x: x.created_at, reverse=True)

    def update_status(self, ticket_id: str, status: str) -> Optional[Ticket]:
        if ticket_id in self.tickets:
            self.tickets[ticket_id].status = status
            return self.tickets[ticket_id]
        return None

    def clear(self):
        self.tickets.clear()

# Global in-memory ticket store
store = TicketStore()
