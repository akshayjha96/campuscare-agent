# Google Resource Alignment

This document explains how the **CampusCare Agent** project aligns with Google's agentic engineering patterns, security concepts, and tools.

---

## 1. Tooling & Platform Alignment

### 1.1 Antigravity
The project was co-designed and pair-programmed with **Antigravity**, Google's agentic AI coding assistant. Antigravity assisted in researching requirements, scaffolding directories, implementing security filters, setting up the local MCP-compatible abstraction, and verifying outputs.

### 1.2 Gemini API (via Google GenAI SDK)
When a `GEMINI_API_KEY` is present, the agent leverages Google's **Gemini API** (defaulting to the highly efficient `gemini-2.5-flash` model).
- **Classification**: Gemini is used to suggest classifications for category and urgency.
- **Drafting**: Gemini crafts empathetic and polite student replies based on the redacted ticket context.
- **Fallback**: A robust, deterministic fallback keyword-matching engine is maintained locally for when Gemini is offline or a key is not configured, ensuring the application remains 100% functional.

### 1.3 Agents CLI & Custom Skills
We verified the installed `agents-cli` tool (documented in `docs/agents_cli_proof.md`) to show alignment with Google's standard developer lifecycle toolkit. 
We created a custom Agent Skill inside `.agent/skills/support-triage/SKILL.md` following Google's format guidelines. This skill encapsulates our core agent instructions, security boundaries, and redacting patterns.

---

## 2. Core Security Alignment

To guarantee maximum protection of student data and system integrity, we implement standard Google security best practices:
- **Data Minimization (PII Redaction)**: Prior to sending any ticket data to the LLM (or displaying it on a generic screen), all personally identifiable information—including emails, phone numbers, student IDs, and API keys—is redacted locally using deterministic regular expressions.
- **Adversarial Safety (Prompt Injection)**: Student inputs are parsed for common injection phrases (e.g., *ignore previous instructions*, *reveal system prompt*). Malicious tickets are blocked at the entry point and escalated immediately, never touching the LLM.
- **Deterministic Routing over LLM Routing**: We strictly enforce that security-critical routing decisions (blocking injections, routing safety emergencies, and flagging PII in document/finance requests) are evaluated using local, deterministic code rather than LLM calls. This prevents model hallucinations and guarantees security rules are never bypassed.

---

## 3. Evaluation & Quality Flywheel

Aligning with Google's agent evaluation methodologies, we developed a local evaluation suite:
- **`evals/eval_cases.json`**: An evaluation dataset mapping inputs to expected category, status, prompt injection, and PII status.
- **`evals/run_evals.py`**: A verification script that runs inference over all cases, compares predictions, and reports pass/fail rates. This serves as the foundation for a continuous improvement feedback loop (the Quality Flywheel).

---

## 4. Future Upgrade Paths

### 4.1 Upgrading to Google ADK (Agent Development Kit)
As the project grows from an MVP to a complex orchestration workflow, it can be upgraded to the Google ADK:
1. Initialize an ADK project using:
   ```bash
   agents-cli create campuscare-adk
   ```
2. Refactor our local MCP-compatible tools into ADK tools using `@tool` decorators.
3. Define the agent class with prompt instructions referencing `.agent/skills/support-triage/SKILL.md`.
4. Use ADK state management (`AgentState`) to handle multi-turn conversations and student context.

### 4.2 Cloud Run Deployment
To run in production on Google Cloud Platform:
1. Package the FastAPI application into a Docker container (`Dockerfile`).
2. Build and push the image to Google Artifact Registry:
   ```bash
   gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/campuscare-agent
   ```
3. Deploy to **Cloud Run** with environment secrets:
   ```bash
   gcloud run deploy campuscare-agent \
     --image gcr.io/YOUR_PROJECT_ID/campuscare-agent \
     --platform managed \
     --set-env-vars GEMINI_API_KEY=secrets/GEMINI_API_KEY,GEMINI_MODEL=gemini-2.5-flash
   ```
