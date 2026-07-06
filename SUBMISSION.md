# Submission: CampusCare Agent

## 1. Metadata
*   **Project Title**: CampusCare Agent
*   **One-Line Pitch**: A secure AI support triage agent for student services that redacts PII, blocks prompt injections, and deterministically routes critical tickets while leveraging Gemini API for drafting safe, empathetic replies.
*   **Problem Statement**: Student support centers face high ticket volumes, long response cycles, and significant data privacy risks. Standard AI assistants often fail because sending raw student inputs to LLMs risks leaking Sensitive Personal Identifiable Information (PII) or executing malicious instructions (Prompt Injections).

---

## 2. System Architecture & Workflows
CampusCare Agent utilizes a **secure sandboxed loop** combining local deterministic rules with LLM cognitive features:

```mermaid
graph TD
    A[Student Input] --> B[Local PII Redactor]
    B --> C[Local Injection Scanner]
    C --> D[Local Category & Urgency Classifier]
    D --> E[Deterministic Routing Engine]
    E -- Injection Blocked --> F[Escalated / Blocked]
    E -- Safety or PII Docs Request --> G[Pending Review (Staff Action)]
    E -- Low Risk Query --> H[FastAPI / Jinja2 Frontend]
    H --> I[Gemini API: Draft Empathetic Reply]
    I --> J[Pending Approval (Draft Ready)]
```

### Core Operations
1.  **PII Redaction**: Regular expressions redact emails, phone numbers, student IDs, and API keys before any network call.
2.  **Prompt Injection Detection**: Inputs are scanned for adversarial payloads (e.g. *ignore previous instructions*).
3.  **Deterministic Routing Rules**: Security-critical transitions (safety alerts, injections, document requests containing PII) are handled **100% locally** (never by the LLM) to guarantee safety boundaries are never bypassed.
4.  **Local MCP-Compatible Layer**: Core capabilities are isolated as standard tools (`redact_pii`, `detect_prompt_injection`, `classify_ticket`, `route_ticket`, `draft_response`) running via a local HTTP-compatible Model Context Protocol interface.
5.  **Gemini API Integration**: Leverages `gemini-2.5-flash` for drafting replies and suggestion classification, with robust local keyword fallback engines in case of API quotas or network offline states.

---

## 3. Google Course & Platform Resource Alignment

-   **Antigravity**: Developed and co-designed with Antigravity, Google's agentic AI coding companion.
-   **Gemini API**: Leveraged Google's state-of-the-art Flash models for cognitive drafting.
-   **Agents CLI & Custom Skill**: Aligned with the Google agentic toolchain, using a structured skill template in `.agent/skills/support-triage/SKILL.md`.
-   **Quality Flywheel (Evals)**: Includes evaluation dataset cases (`evals/eval_cases.json`) and runs evaluations (`evals/run_evals.py`) to systematically measure regression and classification accuracy.

---

## 4. Verification & Validation Results

*   **Unit Tests (`pytest`)**: **15 / 15 tests passed** successfully.
*   **Pipeline Evaluations (`run_evals.py`)**: **7 / 7 evaluation cases passed (100% accuracy)**.
*   **MCP Endpoint Integrity**: Real network tests successfully verified GET `/mcp/tools` and POST `/mcp/tools/call` over loopback.

---

## 5. Limitations & Future Roadmap

1.  **Statelessness**: The MVP uses in-memory storage. Future versions will integrate Cloud SQL (PostgreSQL) for persistence.
2.  **Google ADK Upgrade**: Transition tools into `@tool` definitions and use ADK `AgentState` to manage multi-turn history.
3.  **Cloud Run Deployment**: Containerize the FastAPI backend and deploy via GCP Cloud Run with Secret Manager integrations.
