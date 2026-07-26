# benchmark_llama_server.py
# For Gemma 4 running through Jetson AI Lab llama.cpp / llama-server
# Assumed endpoint: http://localhost:8080/v1/chat/completions

import base64
import csv
import json
import time
from pathlib import Path

import requests


# =========================
# EDIT THESE IF NEEDED
# =========================

SERVER_URL = "http://localhost:8080/v1/chat/completions"
MODEL_NAME = "gemma-4"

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

OUTPUT_CSV = "gemma4_llama_cpp_benchmark_results.csv"


# =========================
# HELPER FUNCTIONS
# =========================

def image_to_base64_data_url(image_path):
    image_path = Path(image_path)

    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    suffix = image_path.suffix.lower()

    if suffix in [".jpg", ".jpeg"]:
        mime_type = "image/jpeg"
    elif suffix == ".png":
        mime_type = "image/png"
    else:
        raise ValueError("Only JPG/JPEG/PNG images are supported.")

    with open(image_path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")

    return f"data:{mime_type};base64,{encoded}"


def estimate_tokens(text):
    """
    Fallback token estimate if tokenizer-level token count is unavailable.
    This is not exact, but acceptable for API-only benchmarking.
    """
    if not text:
        return 0

    # Rough approximation: word-based token estimate
    return len(text.split())


def run_single_test(test_case):
    image_data_url = image_to_base64_data_url(test_case["image"])

    payload = {
        "model": MODEL_NAME,
        "stream": True,
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": test_case["prompt"]
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": image_data_url
                        }
                    }
                ]
            }
        ]
    }

    headers = {
        "Content-Type": "application/json"
    }

    start_time = time.perf_counter()
    first_token_time = None
    end_time = None

    output_text = ""

    response = requests.post(
        SERVER_URL,
        headers=headers,
        json=payload,
        stream=True,
        timeout=300
    )

    response.raise_for_status()

    for line in response.iter_lines():
        if not line:
            continue

        decoded_line = line.decode("utf-8").strip()

        # OpenAI-compatible streaming usually sends lines like:
        # data: {"choices":[{"delta":{"content":"text"}}]}
        if decoded_line.startswith("data: "):
            decoded_line = decoded_line[len("data: "):]

        if decoded_line == "[DONE]":
            break

        try:
            data = json.loads(decoded_line)
        except json.JSONDecodeError:
            continue

        choices = data.get("choices", [])
        if not choices:
            continue

        delta = choices[0].get("delta", {})
        token_piece = delta.get("content", "")

        if token_piece:
            if first_token_time is None:
                first_token_time = time.perf_counter()

            output_text += token_piece

    end_time = time.perf_counter()

    if first_token_time is None:
        ttft_ms = None
        generation_time_s = None
        throughput = None
    else:
        ttft_ms = (first_token_time - start_time) * 1000
        generation_time_s = end_time - first_token_time

        output_tokens = estimate_tokens(output_text)

        if generation_time_s > 0:
            throughput = output_tokens / generation_time_s
        else:
            throughput = None

    e2e_latency_ms = (end_time - start_time) * 1000
    output_tokens = estimate_tokens(output_text)

    result = {
        "model": MODEL_NAME,
        "runtime": "llama.cpp / llama-server",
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
    print("Gemma 4 llama.cpp Benchmark Script")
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
                "runtime": "llama.cpp / llama-server",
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