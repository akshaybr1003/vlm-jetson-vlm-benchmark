# benchmark_moondream2_llamacpp.py
# For Moondream2 running through llama.cpp / llama-mtmd-cli

import csv
import re
import subprocess
import time
from pathlib import Path

# =========================
# EDIT THESE IF NEEDED
# =========================

LLAMA_BIN = Path.home() / "moondream_ws/llama.cpp/build/bin/llama-mtmd-cli"
MODEL_PATH = Path.home() / "moondream_ws/gguf/moondream2-text-model-q4_k_m.gguf"
MMPROJ_PATH = Path.home() / "moondream_ws/gguf/moondream2-mmproj-f16.gguf"

OUTPUT_CSV = "moondream2_llama_cpp_benchmark_results.csv"

TEST_CASES = [
    {
        "test_case": "TC1 - Object Recognition",
        "image": "TC1_ObjectRecognition.jpg",
        "prompt": "What objects do you see in this image? Respond in no more than 3 concise sentences."
    },
    {
        "test_case": "TC2 - Scene Understanding",
        "image": "TC2_SceneUnderstanding.jpg",
        "prompt": "Describe what is happening in this image. Respond in no more than 3 concise sentences."
    },
    {
        "test_case": "TC3 - OCR + Reasoning",
        "image": "TC3_OCRReasoning.jpg",
        "prompt": "Read all clearly visible text in the image and briefly explain its meaning or purpose. Respond in no more than 3 concise sentences."
    }
]


def estimate_tokens(text):
    if not text:
        return 0
    return len(text.split())


def extract_throughput(log_text):
    """
    Tries to extract tokens/sec from llama.cpp output.
    Looks for lines containing 'tokens per second'.
    """
    matches = re.findall(r"([\d.]+)\s*tokens per second", log_text)
    if matches:
        return float(matches[-1])
    return ""


def extract_answer(stdout_text):
    """
    Basic cleanup: returns stdout as model output.
    If llama.cpp prints extra logs to stdout, this may need adjustment.
    """
    lines = [line.strip() for line in stdout_text.splitlines() if line.strip()]
    if not lines:
        return ""
    return lines[-1]


def run_single_test(test_case):
    image_path = Path(test_case["image"])

    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    cmd = [
        str(LLAMA_BIN),
        "-m", str(MODEL_PATH),
        "--mmproj", str(MMPROJ_PATH),
        "--image", str(image_path),
        "-p", test_case["prompt"],
        "-ngl", "99",
    ]

    start_time = time.perf_counter()

    process = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=300
    )

    end_time = time.perf_counter()

    stdout_text = process.stdout.strip()
    stderr_text = process.stderr.strip()
    combined_log = stdout_text + "\n" + stderr_text

    actual_output = extract_answer(stdout_text)
    output_tokens = estimate_tokens(actual_output)
    throughput = extract_throughput(combined_log)

    e2e_latency_ms = (end_time - start_time) * 1000

    result = {
        "model": "Moondream2",
        "runtime": "llama.cpp / llama-mtmd-cli",
        "test_case": test_case["test_case"],
        "image": test_case["image"],
        "prompt": test_case["prompt"],
        "actual_model_output": actual_output,
        "ttft_ms": "",
        "output_tokens_estimated": output_tokens,
        "throughput_tok_s_estimated": throughput,
        "end_to_end_latency_ms": round(e2e_latency_ms, 2),
        "peak_memory_mb": "",
        "avg_gpu_util_percent": "",
        "return_code": process.returncode,
        "notes": "TTFT may need manual extraction from llama.cpp prompt/eval timing logs."
    }

    return result


def main():
    print("=" * 70)
    print("Moondream2 llama.cpp Benchmark Script")
    print("=" * 70)
    print(f"LLAMA_BIN  : {LLAMA_BIN}")
    print(f"MODEL_PATH : {MODEL_PATH}")
    print(f"MMPROJ     : {MMPROJ_PATH}")
    print(f"Output CSV : {OUTPUT_CSV}")
    print("=" * 70)

    results = []

    for test_case in TEST_CASES:
        print(f"\nRunning: {test_case['test_case']}")
        print(f"Image : {test_case['image']}")
        print(f"Prompt: {test_case['prompt']}")

        try:
            result = run_single_test(test_case)
            results.append(result)

            print("\nOutput:")
            print(result["actual_model_output"])
            print("\nMetrics:")
            print(f"Throughput           : {result['throughput_tok_s_estimated']} tok/s")
            print(f"Estimated tokens     : {result['output_tokens_estimated']}")
            print(f"E2E latency          : {result['end_to_end_latency_ms']} ms")
            print(f"Return code          : {result['return_code']}")

        except Exception as e:
            print(f"ERROR during {test_case['test_case']}: {e}")

            results.append({
                "model": "Moondream2",
                "runtime": "llama.cpp / llama-mtmd-cli",
                "test_case": test_case["test_case"],
                "image": test_case["image"],
                "prompt": test_case["prompt"],
                "actual_model_output": "",
                "ttft_ms": "",
                "output_tokens_estimated": "",
                "throughput_tok_s_estimated": "",
                "end_to_end_latency_ms": "",
                "peak_memory_mb": "",
                "avg_gpu_util_percent": "",
                "return_code": "",
                "notes": str(e)
            })

    if results:
        fieldnames = list(results[0].keys())

        with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(results)

        print("\n" + "=" * 70)
        print(f"Benchmark complete. Results saved to: {OUTPUT_CSV}")
        print("=" * 70)


if __name__ == "__main__":
    main()