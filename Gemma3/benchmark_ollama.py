# benchmark_ollama.py
# For Gemma 3 running through Ollama
# Assumed endpoint: http://localhost:11434/api/generate

import base64
import csv
import json
import time
from pathlib import Path

import requests


# =========================
# EDIT THESE IF NEEDED
# =========================

SERVER_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "gemma3"   # Change to exact name from: ollama list

TEST_CASES = [
    {
        "test_case": "TC1 - Object Recognition",
        "image": "TC1_ObjectRecognition.jpg",
        "prompt": "What objects do you see in this image?"
    },
    {
        "test_case": "TC2 - Scene Understanding",
        "image": "TC2_SceneUnderstanding.jpg",
        "prompt": "Describe what is happening in this image."
    },
    {
        "test_case": "TC3 - OCR + Reasoning",
        "image": "TC3_OCRReasoning.jpg",
        "prompt": "Read the visible text and briefly explain what it means."
    }
]

OUTPUT_CSV = "gemma3_ollama_benchmark_results.csv"


def image_to_base64(image_path):
    image_path = Path(image_path)

    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def estimate_tokens(text):
    if not text:
        return 0
    return len(text.split())


def run_single_test(test_case):
    image_base64 = image_to_base64(test_case["image"])

    payload = {
        "model": MODEL_NAME,
        "prompt": test_case["prompt"],
        "images": [image_base64],
        "stream": True
    }

    start_time = time.perf_counter()
    first_token_time = None
    output_text = ""

    response = requests.post(
        SERVER_URL,
        json=payload,
        stream=True,
        timeout=300
    )

    response.raise_for_status()

    for line in response.iter_lines():
        if not line:
            continue

        decoded_line = line.decode("utf-8").strip()

        try:
            data = json.loads(decoded_line)
        except json.JSONDecodeError:
            continue

        token_piece = data.get("response", "")

        if token_piece:
            if first_token_time is None:
                first_token_time = time.perf_counter()

            output_text += token_piece

        if data.get("done", False):
            break

    end_time = time.perf_counter()

    output_tokens = estimate_tokens(output_text)

    if first_token_time is not None:
        ttft_ms = (first_token_time - start_time) * 1000
        generation_time_s = end_time - first_token_time
        throughput = output_tokens / generation_time_s if generation_time_s > 0 else None
    else:
        ttft_ms = None
        throughput = None

    e2e_latency_ms = (end_time - start_time) * 1000

    result = {
        "model": MODEL_NAME,
        "runtime": "Ollama",
        "test_case": test_case["test_case"],
        "image": test_case["image"],
        "prompt": test_case["prompt"],
        "actual_model_output": output_text.strip(),
        "ttft_ms": round(ttft_ms, 2) if ttft_ms is not None else "",
        "output_tokens_estimated": output_tokens,
        "throughput_tok_s_estimated": round(throughput, 2) if throughput is not None else "",
        "end_to_end_latency_ms": round(e2e_latency_ms, 2),
        "peak_memory_mb": "",
        "avg_gpu_util_percent": ""
    }

    return result


def main():
    print("=" * 70)
    print("Gemma 3 Ollama Benchmark Script")
    print("=" * 70)
    print(f"Server URL : {SERVER_URL}")
    print(f"Model Name : {MODEL_NAME}")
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
            print(f"TTFT                 : {result['ttft_ms']} ms")
            print(f"Estimated tokens     : {result['output_tokens_estimated']}")
            print(f"Estimated throughput : {result['throughput_tok_s_estimated']} tok/s")
            print(f"E2E latency          : {result['end_to_end_latency_ms']} ms")

        except Exception as e:
            print(f"ERROR during {test_case['test_case']}: {e}")

            results.append({
                "model": MODEL_NAME,
                "runtime": "Ollama",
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
                "error": str(e)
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