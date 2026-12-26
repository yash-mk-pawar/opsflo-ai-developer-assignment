from llm_handler import REFUSAL_MESSAGE, answer_question
from main import log_retrieval_record, print_qa_result

TEST_CASES = [
    {
        "question": "How do I inspect a conveyor belt?",
        "expect_refusal": False,
        "expected_sources": ["maintenance_manual.txt"],
    },
    {
        "question": "What causes unusual vibration?",
        "expect_refusal": False,
        "expected_sources": ["troubleshooting.txt", "maintenance_manual.txt"],
    },
    {
        "question": "What should I do before repairs?",
        "expect_refusal": False,
        "expected_sources": ["machine_safety.txt", "maintenance_manual.txt"],
    },
    {
        "question": "What PPE should I wear near active lines?",
        "expect_refusal": False,
        "expected_sources": ["machine_safety.txt"],
    },
    {
        "question": "What should I check if a belt is slipping on the drive pulley?",
        "expect_refusal": False,
        "expected_sources": ["troubleshooting.txt"],
    },
    {
        "question": "What should I do if a motor is overheating or has damaged wiring?",
        "expect_refusal": False,
        "expected_sources": ["troubleshooting.txt"],
    },
    {
        "question": "How frequently should components be inspected?",
        "expect_refusal": False,
        "expected_sources": ["maintenance_manual.txt"],
    },
    {
        "question": "What is the recommended procedure for sensor calibration?",
        "expect_refusal": True,
        "expected_sources": [],
    },
    {
        "question": "How do I calibrate a hydraulic press pressure gauge?",
        "expect_refusal": True,
        "expected_sources": [],
    },
    {
        "question": "Who invented the telephone?",
        "expect_refusal": True,
        "expected_sources": [],
    },
]


def run_tests(provider=None, max_distance=1.40):
    passed = 0
    total = len(TEST_CASES)

    for idx, case in enumerate(TEST_CASES, start=1):
        print(f"\n=== Test {idx}/{total} ===")
        result = answer_question(
            case["question"],
            max_distance=max_distance,
            provider=provider,
        )
        print_qa_result(result)
        log_retrieval_record(result)

        hits = result.get("hits", [])
        answer = result.get("answer", "").lower()
        hit_sources = [h.get("source_name") for h in hits]

        if case["expect_refusal"]:
            is_refusal = (
                "not available" in answer
                or "does not provide sufficient" in answer
                or result.get("answer") == REFUSAL_MESSAGE
            )
            ok = len(hits) == 0 or is_refusal
        else:
            has_expected_source = any(src in hit_sources for src in case["expected_sources"])
            ok = len(hits) > 0 and has_expected_source

        status = "PASS" if ok else "FAIL"
        print(f"\nStatus: {status}")
        if ok:
            passed += 1

    print(f"\nSummary: {passed}/{total} tests passed (max_distance={max_distance})")


if __name__ == "__main__":
    import sys

    provider_arg = None
    if "--provider" in sys.argv:
        i = sys.argv.index("--provider")
        if i + 1 < len(sys.argv):
            provider_arg = sys.argv[i + 1]

    run_tests(provider=provider_arg)
