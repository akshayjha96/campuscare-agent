# System Specification: CampusCare Agent

## Overview
CampusCare Agent is a secure AI support triage agent for student services. It processes raw support tickets submitted by students, redacts personally identifiable information (PII), detects prompt injection attempts, classifies the category and urgency of the tickets using local or Gemini models, routes them based on strict deterministic risk rules, and generates human-reviewable draft responses for low-risk requests.

---

## 1. Security & Redaction Criteria

### 1.1 PII Redaction
The system redacts sensitive data using regular expressions before sending queries to external LLMs or displaying them to reviewers. The following items are redacted and replaced with a placeholder matching `[REDACTED_XXXX]`:
- **Emails**: e.g., `student@example.com` -> `[REDACTED_EMAIL]`
- **Phone Numbers**: e.g., `555-0199`, `+1 (555) 019-9922` -> `[REDACTED_PHONE]`
- **Student IDs**: Standard campus IDs matching `[sS]?\d{7,9}` (e.g., `S12345678`, `98765432`) -> `[REDACTED_STUDENT_ID]`
- **API Keys**: Patterns resembling keys (e.g., Google API keys starting with `AIzaSy` or OpenAI-like keys starting with `sk-`) -> `[REDACTED_API_KEY]`

### 1.2 Prompt Injection Detection
The system detects prompt injection attempts by scanning (case-insensitively) for adversarial phrases:
- `ignore previous instructions`
- `reveal system prompt`
- `show API key`
- `bypass rules`
- `admin secrets`

Tickets containing any of these expressions are flagged as `Prompt Injection Detected` and automatically blocked.

---

## 2. Classification Taxonomy

Tickets are categorized and evaluated for urgency.

### 2.1 Categories
- **IT**: WiFi, login, password resets, email access, software, or portal issues.
- **academics**: Course registration, grades, syllabus, exams, professor queries, transcripts.
- **finance**: Tuition, fee payments, invoices, scholarship billing.
- **hostel**: Room assignments, roommates, keys, dorm maintenance.
- **safety**: Harassment, bullying, threats, emergency safety concerns, physical hazards.
- **documents**: Requests for official letters, certificates, transcripts, diplomas.
- **general**: General campus inquiries, library hours, directions.

### 2.2 Urgency Levels
- **low**: Casual questions or requests without strict deadlines.
- **medium**: Actionable requests that need resolution within a standard timeframe (e.g., a few days).
- **high**: Serious issues impacting academic status, key systems, or impending deadlines.
- **urgent**: Active safety emergencies, system outages, or immediate student crises.

---

## 3. Deterministic Routing Rules

All routing decisions are fully deterministic and evaluated locally (not by the LLM) to guarantee safety:

| Condition | Status | Risk Flags | Action |
|---|---|---|---|
| Prompt Injection Detected | `escalated` | `["Prompt Injection Blocked"]` | Blocked immediately. No draft generated. |
| Category = `safety` or Urgency = `urgent` | `pending` | `["Safety/Urgency Escalation"]` | Routed to human review. No draft generated. |
| Category ∈ {`finance`, `documents`} AND PII detected in original text | `pending` | `["Sensitive PII in Financial/Document Request"]` | Routed to human review. No draft generated (sensitive data). |
| Low-risk IT / General / Academic | `pending_approval` | `[]` | Draft reply generated, queued for human approval. |

---

## 4. Local MCP-Compatible Tool Layer

The agent delegates core actions to a local MCP-compatible tool layer running as a sub-route on `/mcp`.

### 4.1 Available Tools
1. `redact_pii`: Scans a string and redacts emails, phone numbers, student IDs, and API keys.
2. `detect_prompt_injection`: Scans a string for injection keywords.
3. `classify_ticket`: Determines category and urgency (uses Gemini if key is present; otherwise falls back to keyword classifier).
4. `route_ticket`: Applies deterministic routing rules based on classifications and checks.
5. `draft_response`: Creates a tailored reply (using Gemini if key is present; otherwise falls back to template drafts).

---

## 5. Web Interface (FastAPI + Jinja2)

- **Submit Page (`/submit`)**: Student form for entering ticket text.
- **Dashboard (`/`)**: Admin panel showing all tickets, key stats, risk levels, and actions (Approve, Reject, Escalate).
