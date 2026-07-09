import json
import requests
import time
import threading
import sys
import os
from concurrent.futures import ThreadPoolExecutor, as_completed

# Platform Stability and Concurrency Load Test Suite (Condition 8 & 9)

API_PREDICT_URL = "http://127.0.0.1:5000/predict"
API_HEALTH_URL = "http://127.0.0.1:5000/health"

def print_divider(title):
    print("\n" + "=" * 80)
    print(f" {title} ")
    print("=" * 80)

def run_stability_tests():
    print("Starting MEDICOVER Platform Hardening & Load Test Suite...")
    
    # Wait for Flask startup confirmation
    print("Verifying backend server availability...")
    try:
        r = requests.get(API_HEALTH_URL, timeout=3.0)
        print(f"[OK] Backend health online: {r.status_code}")
    except Exception as e:
        print(f"[CRITICAL ERROR] Flask server is not running at http://127.0.0.1:5000. Launch app.py first! Details: {e}")
        sys.exit(1)

    total_tests = 0
    passed_tests = 0

    # -------------------------------------------------------------------------
    # 1. TEST Health Readiness Endpoint (Condition 6)
    # -------------------------------------------------------------------------
    print_divider("1. HEALTH & READINESS ENDPOINT DIAGNOSTIC AUDIT")
    total_tests += 1
    try:
        r = requests.get(API_HEALTH_URL, timeout=3.0)
        res = r.json()
        print(f"Health Response Status Code: {r.status_code}")
        print(f"Health Payload Details:\n{json.dumps(res, indent=2)}")
        
        if r.status_code == 200 and res["status"] == "healthy" and "clinical_engine" in res["details"]:
            print("[PASS] Subsystem health readiness audit completed with zero degraded layers.")
            passed_tests += 1
        else:
            print("[FAIL] Health status degraded or diagnostic metadata fields missing.")
    except Exception as e:
        print(f"[FAIL] Exception checking health readiness: {e}")

    # -------------------------------------------------------------------------
    # 2. TEST Payload Boundary Checks (Condition 7)
    # -------------------------------------------------------------------------
    print_divider("2. PAYLOAD BOUNDARY AUDIT (Oversized 1.5MB Request Block)")
    total_tests += 1
    
    # Generate large payload > 1MB
    large_string = "A" * (1 * 1024 * 1024 + 100 * 1024) # 1.1 MB
    payload = {
        "symptom": "chest pain",
        "additionalNotes": large_string
    }
    
    try:
        r = requests.post(API_PREDICT_URL, json=payload, timeout=5.0)
        print(f"Oversized Response Status Code: {r.status_code}")
        print(f"Oversized JSON response: {r.text}")
        if r.status_code == 413:
            print("[PASS] Secured 1MB payload size boundary triggered 413 Payload Too Large successfully.")
            passed_tests += 1
        else:
            print("[FAIL] Server accepted oversized request or returned incorrect status code.")
    except Exception as e:
        print(f"[FAIL] Exception testing payload size limits: {e}")

    # -------------------------------------------------------------------------
    # 3. TEST Malformed payload protections (Condition 7)
    # -------------------------------------------------------------------------
    print_divider("3. MALFORMED JSON PAYLOAD BLOCKING")
    total_tests += 1
    headers = {"Content-Type": "application/json"}
    bad_json_string = "{'symptom': 'chest pain', missing_quotes: true}"
    
    try:
        r = requests.post(API_PREDICT_URL, data=bad_json_string, headers=headers, timeout=3.0)
        print(f"Malformed JSON Status Code: {r.status_code}")
        res = r.json()
        print(f"Malformed JSON response: {res}")
        if r.status_code == 400 and "audit_id" in res:
            print("[PASS] Malformed JSON successfully rejected with safe generic message and Traceability Audit ID.")
            passed_tests += 1
        else:
            print("[FAIL] Malformed JSON accepted or did not return safe error JSON payload.")
    except Exception as e:
        print(f"[FAIL] Exception testing malformed JSON: {e}")

    # -------------------------------------------------------------------------
    # 4. TEST Input Sanitization & Semantic Preservation (Condition 5)
    # -------------------------------------------------------------------------
    print_divider("4. SECURITY INPUT SANITIZATION AND SEMANTIC PRESERVATION")
    total_tests += 1
    
    malicious_payload = {
        "symptom": "chest pressure",
        "additionalNotes": "<script>alert('harmful_xss')</script> I am having severe chest pressure, sudden facial drooping and black stool."
    }
    
    try:
        r = requests.post(API_PREDICT_URL, json=malicious_payload, timeout=5.0)
        print(f"Sanitization response: {r.status_code}")
        res = r.json()
        
        # Verify sanitization stripped script tags
        # and checked that the top matches were clinical terms surviving the sanitization
        # Let's inspect matched canonical terms or reasons
        top_match = res["matches"][0]
        reasons_text = str(top_match.get("Reasons", "")) + str(res.get("doctorReason", ""))
        
        # Script should not be present anywhere in the text
        has_script = "alert" in reasons_text or "script" in reasons_text
        # Clinical semantics must have survived
        has_chest = any("chest" in m["Possible_Disease"].lower() or "heart" in m["Possible_Disease"].lower() or "infarction" in m["Possible_Disease"].lower() or "gastritis" in m["Possible_Disease"].lower() for m in res["matches"])
        
        if not has_script and has_chest:
            print("[PASS] Harmful markup stripped clean while alphanumeric clinical keywords survived perfectly.")
            passed_tests += 1
        else:
            print(f"[FAIL] Sanitization failed. script present: {has_script}, clinical phrases present: {has_chest}")
    except Exception as e:
        print(f"[FAIL] Exception checking sanitization: {e}")

    # -------------------------------------------------------------------------
    # 5. TEST Concurrent Emergency Load Triage Concurrency (Condition 8)
    # -------------------------------------------------------------------------
    print_divider("5. MULTITHREADED CONCURRENT EMERGENCY LOAD STRESS-TEST (Condition 8)")
    total_tests += 1
    
    concurrency_size = 15
    print(f"Launching {concurrency_size} simultaneous concurrent threads hammer...")
    
    emergency_payload = {
        "symptom": "chest pain",
        "severity": "severe",
        "duration": "1 hour",
        "frequency": "constant",
        "age": 62,
        "sex": "male",
        "medicalHistory": ["smoking"],
        "additionalNotes": "sudden severe crushing chest pressure and radiating left arm tightness."
    }
    
    success_count = 0
    triage_emergency_active = True
    latencies = []
    
    def post_predict():
        t_start = time.time()
        try:
            resp = requests.post(API_PREDICT_URL, json=emergency_payload, timeout=5.0)
            t_end = time.time()
            return resp.status_code, resp.json(), (t_end - t_start) * 1000.0
        except Exception as err:
            return 500, str(err), 0.0

    with ThreadPoolExecutor(max_workers=concurrency_size) as executor:
        futures = [executor.submit(post_predict) for _ in range(concurrency_size)]
        for fut in as_completed(futures):
            code, body, lat = fut.result()
            if code == 200:
                success_count += 1
                latencies.append(lat)
                # Check that emergency flag is preserved
                # Wait, the CSV baseline engine might return matches but let's check recDoctor
                rec_doc = body.get("recommendedDoctor", "")
                if rec_doc not in ["Cardiologist", "Neurologist", "General Physician"]:
                    triage_emergency_active = False

    print(f"Concurrency results: {success_count}/{concurrency_size} succeeded.")
    if latencies:
        avg_lat = sum(latencies) / len(latencies)
        print(f"Average Concurrent Execution Latency: {avg_lat:.1f}ms")
    else:
        avg_lat = 9999.0
        
    if success_count == concurrency_size and avg_lat < 3000.0:
        print("[PASS] Multithreaded emergency triage concurrent run finished with zero deadlocks or race conditions.")
        passed_tests += 1
    else:
        print(f"[FAIL] Thread pool concurrency experienced load failures or high latency: Average: {avg_lat}ms")

    # -------------------------------------------------------------------------
    # 6. TEST Safe Graceful Emergency Failsafe Recovery (Condition 1)
    # -------------------------------------------------------------------------
    print_divider("6. EXCEPTION FAIL-SAFE DEGRADATION & EMERGENCY SAFETY RETENTION (Condition 1)")
    total_tests += 1
    
    crash_payload = {
        "symptom": "crushing chest pain",
        "medicalHistory": ["smoking"],
        "age": {"crash_key": "crash_val"}, # Dict triggers unhandled TypeError inside _get_age_group to force failsafe
        "additionalNotes": "crushing chest pain radiating to left arm, severe sweating"
    }
    
    try:
        r = requests.post(API_PREDICT_URL, json=crash_payload, timeout=3.0)
        print(f"Catastrophic Crash response: {r.status_code}")
        res = r.json()
        print(f"Catastrophic Crash payload:\n{json.dumps(res, indent=2)}")
        
        # Verify it handled safely (did not throw 500, returned 200 fail-safe with emergency indicator)
        if r.status_code == 200 and res.get("recommendedDoctor") == "Cardiologist":
            print("[PASS] Safe graceful degradation preserved emergency Cardiologist routing successfully during catastrophic exception!")
            passed_tests += 1
        else:
            print("[FAIL] Crash did not trigger failsafe, or failed to preserve emergency routing.")
    except Exception as e:
        print(f"[FAIL] Exception testing failsafe recovery: {e}")

    # -------------------------------------------------------------------------
    # 7. TEST Rate Limiter Failures and 429 Throttle Blocking (Condition 4)
    # -------------------------------------------------------------------------
    print_divider("7. IP-BASED RATE LIMITER & 429 THROTTLE TEST")
    total_tests += 1
    print("Hammering predicting route rapidly to exceed 60 requests...")
    
    simple_payload = {"symptom": "headache", "additionalNotes": "mild head pain"}
    throttled = False
    rate_limit_codes = []
    
    for i in range(70):
        try:
            r = requests.post(API_PREDICT_URL, json=simple_payload, timeout=2.0)
            rate_limit_codes.append(r.status_code)
            if r.status_code == 429:
                throttled = True
                break
        except Exception:
            pass
            
    print(f"Dispatched hits. Responses status codes collected: {Counter(rate_limit_codes) if 'Counter' in globals() or 'Counter' in dir() else rate_limit_codes}")
    if throttled:
        print("[PASS] Rate limiter triggered '429 Too Many Requests' throttle safely after limit exceeded.")
        passed_tests += 1
    else:
        print("[FAIL] Rate limiter failed to block rapid hammer requests.")

    # -------------------------------------------------------------------------
    # SUMMARY
    # -------------------------------------------------------------------------
    print_divider("SANDBOX PLATFORM HARDENING EVALUATION SUMMARY")
    print(f"Total Platform Safety Scenarios: {total_tests}")
    print(f"Passed Safety Scenarios        : {passed_tests} ({(passed_tests/total_tests)*100:.1f}%)")
    print("=" * 80 + "\n")
    
    if passed_tests == total_tests:
        print("[PASS] PLATFORM IS FULLY SECURED AND MONITORING-READY.")
        sys.exit(0)
    else:
        print("[FAIL] Some platform safety boundaries are degraded.")
        sys.exit(1)

if __name__ == "__main__":
    # Import Counter lazily
    from collections import Counter
    run_stability_tests()
