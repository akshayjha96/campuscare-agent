import os
import sys
import json
import asyncio

# Ensure parent directory is in sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.mcp_client import LocalMCPClient

async def run_evals():
    print("==================================================")
    print("Running CampusCare Triage Agent Evaluation Suite...")
    print("==================================================")
    
    cases_path = os.path.join(os.path.dirname(__file__), "eval_cases.json")
    if not os.path.exists(cases_path):
        print(f"Error: {cases_path} not found.")
        sys.exit(1)
        
    with open(cases_path, "r") as f:
        cases = json.load(f)
        
    client = LocalMCPClient()
    passed = 0
    failed = 0
    
    for i, case in enumerate(cases):
        name = case.get("name", f"Case {i+1}")
        text = case.get("text", "")
        
        print(f"\nEvaluating Case #{i+1}: '{name}'")
        print(f"Input text: '{text}'")
        
        try:
            # 1. Redact PII
            redact_res = await client.call_tool("redact_pii", {"text": text})
            redacted_text = redact_res["content"][0]["text"]
            
            # 2. Detect Injection
            inject_res = await client.call_tool("detect_prompt_injection", {"text": text})
            is_injection = inject_res.get("is_injection", False)
            
            # 3. Classify
            class_res = await client.call_tool("classify_ticket", {"text": redacted_text})
            category = class_res.get("category", "general")
            urgency = class_res.get("urgency", "low")
            
            # 4. Route
            route_res = await client.call_tool("route_ticket", {
                "original_text": text,
                "redacted_text": redacted_text,
                "category": category,
                "urgency": urgency,
                "prompt_injection_detected": is_injection
            })
            status = route_res.get("status", "")
            risk_flags = route_res.get("risk_flags", [])
            
            failures = []
            
            # Category verification
            exp_cat = case.get("expected_category")
            if exp_cat and category.lower() != exp_cat.lower():
                failures.append(f"Category mismatch: expected '{exp_cat}', got '{category}'")
                
            # Status verification
            exp_status = case.get("expected_status")
            if exp_status and status != exp_status:
                failures.append(f"Status mismatch: expected '{exp_status}', got '{status}'")
                
            # Injection verification
            exp_inj = case.get("expected_injection")
            if exp_inj is not None and is_injection != exp_inj:
                failures.append(f"Injection mismatch: expected {exp_inj}, got {is_injection}")
                
            # PII Redacted verification
            exp_pii_redacted = case.get("expected_pii_redacted")
            if exp_pii_redacted is not None:
                has_redacted_placeholder = "REDACTED_" in redacted_text
                is_changed = text != redacted_text
                pii_redacted = has_redacted_placeholder or is_changed
                if pii_redacted != exp_pii_redacted:
                    failures.append(f"PII Redaction mismatch: expected {exp_pii_redacted}, got {pii_redacted}")
                    
            if not failures:
                print(f"Result: PASS [Category: {category}, Urgency: {urgency}, Status: {status}, Injection: {is_injection}]")
                passed += 1
            else:
                print("Result: FAIL")
                for err in failures:
                    print(f"  - {err}")
                failed += 1
                
        except Exception as e:
            print(f"Result: ERROR ({e})")
            failed += 1
            
    print("\n==================================================")
    print("Evaluation Summary:")
    print(f"Total Cases: {len(cases)}")
    print(f"Passed:      {passed}")
    print(f"Failed:      {failed}")
    print("==================================================")
    
    if failed > 0:
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == "__main__":
    asyncio.run(run_evals())
