# CampusCare Agent

CampusCare Agent is a secure AI support triage agent designed for student services. It automatically processes incoming student support requests, redacts personally identifiable information (PII), blocks prompt injection attacks, classifies ticket categories and urgency, runs deterministic routing rules, and drafts friendly, safe responses for low-risk requests.

---

## 1. Project Architecture

The application is built on a clean, decoupled architecture:
- **Web Layer**: Python FastAPI backend serving JSON APIs and rendering dark-themed glassmorphism HTML pages using Jinja2 templates.
- **Local MCP-Compatible Tool Layer**: A local router (`app/mcp_server.py`) mimicking the Model Context Protocol (MCP) endpoints (`GET /mcp/tools` and `POST /mcp/tools/call`) to handle core modular agent operations.
- **MCP Client**: A client (`app/mcp_client.py`) that executes tool commands by communicating with the MCP server via HTTP (with an in-process fallback to ensure seamless local runs and test executions).
- **Security Guardrails**: Regex-based PII redaction and keyword-based prompt injection blocks located in `app/security.py`.
- **Deterministic Routing**: Clear rule-based routing in `app/routing.py` that dictates ticket status (`pending`, `pending_approval`, `approved`, `rejected`, `escalated`) and risk flags, ensuring LLMs never control security-critical transitions.
- **LLM Integration**: Integrated with Google GenAI SDK (`app/llm.py`) using the Gemini model specified in environment variables, with full local keyword fallbacks if API keys are absent.
- **In-Memory Store**: All ticket states are tracked in-memory using `app/store.py`.

---

## 2. Why is this an AI Agent?

Unlike a standard script, CampusCare behaves as an **AI Agent** because:
1. **Autonomous Perception**: It accepts raw, unstructured text inputs and parses them to extract structured understanding (detecting PII, analyzing intent, and discovering malicious behaviors).
2. **Tool Use (MCP)**: It delegates actions to externalized tools (`redact_pii`, `detect_prompt_injection`, `classify_ticket`, `route_ticket`, `draft_response`) using an MCP-compatible client-server protocol.
3. **Reasoning & Actions**: It combines LLM cognitive capabilities (empathetic drafting) with strict deterministic code-level rules (routing and security gates) to achieve a safe, context-aware triage result.

---

## 3. Google Resources & Safety Concepts Used

- **Antigravity**: Developed with Google's agentic AI coding companion.
- **Gemini API**: Leverages Gemini Flash models for ticket classification and draft replies.
- **Agents CLI & Custom Skill**: Aligned with Google's CLI tools, with instructions structured inside `.agent/skills/support-triage/SKILL.md`.
- **Quality Flywheel (Evals)**: Includes evaluation cases (`evals/eval_cases.json`) and run scripts (`evals/run_evals.py`) to systematically test accuracy and regression.
- **Safety Filters**: Implements input-level PII redaction and injection blocking before LLM calls to prevent data leakage and jailbreaking.

---

## 4. Setup & Running Instructions

### 4.1 Prerequisites
Make sure Python 3.10+ is installed on your system.

### 4.2 Installation
1. Clone the repository and navigate into the folder:
   ```bash
   cd campuscare-agent
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # On Windows:
   .venv\Scripts\activate
   # On macOS/Linux:
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### 4.3 Environment Configuration
Copy `.env.example` to `.env` and optionally set your Gemini API key:
```bash
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash
```
*Note: If no `GEMINI_API_KEY` is provided, the application runs entirely offline using local fallback classification and drafting engines.*

---

## 5. Verification Commands

### 5.1 Run Automated Unit Tests (pytest)
Verify PII redaction, prompt injection, routing rules, and MCP tool client/server calls:
```bash
pytest
```

### 5.2 Run Evaluation Dataset Evals
Measure overall triage accuracy across the structured test suite:
```bash
python evals/run_evals.py
```

### 5.3 Launch the Web App
Start the FastAPI local server:
```bash
uvicorn app.main:app --reload
```
Once started, open your browser and navigate to:
- **Triage Dashboard**: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- **Student Ticket Submission Form**: [http://127.0.0.1:8000/submit](http://127.0.0.1:8000/submit)

---

## 6. Enterprise Upgrade Paths

For detailed info on deploying to Google Cloud Run or refactoring to the official Google Agent Development Kit (ADK), check the [Google Resource Alignment Guide](docs/google_resource_alignment.md).
