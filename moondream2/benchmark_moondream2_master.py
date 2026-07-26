# benchmark_moondream2_master.py
# Moondream2 benchmark via llama.cpp llama-server native /completion endpoint

import base64
import csv
import io
import re
import signal
import subprocess
import threading
import time
from pathlib import Path

import requests

try:
    from PIL import Image
except ImportError:
    raise SystemExit("Pillow is required. Run: pip3 install requests pillow --break-system-packages")


SERVER_URL = "http://localhost:8080/completion"
PROPS_URL = "http://localhost:8080/props"

OUTPUT_CSV = "moondream2_benchmark_master_results.csv"

TEMPERATURE = 0.1
SEED = 42
MAX_TOKENS = 96
REPEAT_PENALTY = 1.15

RESOLUTIONS = [280, 512, 1024]
N_RUNS = 1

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


class TegraStatsMonitor:
    RAM_RE = re.compile(r"RAM (\d+)/(\d+)MB")
    GPU_RE = re.compile(r"GR3D_FREQ (\d+)%")
    POWER_RE = re.compile(r"VDD_IN (\d+)mW")

    def __init__(self, interval_ms=300):
        self.interval_ms = interval_ms
        self.proc = None
        self.samples = []
        self._thread = None

    def _reader(self):
        while True:
            line = self.proc.stdout.readline()
            if not line:
                break

            ram = self.RAM_RE.search(line)
            gpu = self.GPU_RE.search(line)
            pwr = self.POWER_RE.search(line)

            self.samples.append({
                "ram_used_mb": int(ram.group(1)) if ram else None,
                "gpu_pct": int(gpu.group(1)) if gpu else None,
                "power_mw": int(pwr.group(1)) if pwr else None,
            })

    def start(self):
        self.samples = []
        self.proc = subprocess.Popen(
            ["tegrastats", "--interval", str(self.interval_ms)],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True
        )
        self._thread = threading.Thread(target=self._reader, daemon=True)
        self._thread.start()

    def stop(self):
        if self.proc:
            self.proc.send_signal(signal.SIGINT)
            try:
                self.proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self.proc.kill()

        if self._thread:
            self._thread.join(timeout=2)

    def summary(self):
        rams = [s["ram_used_mb"] for s in self.samples if s["ram_used_mb"] is not None]
        gpus = [s["gpu_pct"] for s in self.samples if s["gpu_pct"] is not None]
        pwrs = [s["power_mw"] for s in self.samples if s["power_mw"] is not None]

        return {
            "peak_ram_mb": max(rams) if rams else "",
            "avg_gpu_util_pct": round(sum(gpus) / len(gpus), 1) if gpus else "",
            "peak_gpu_util_pct": max(gpus) if gpus else "",
            "avg_power_mw": round(sum(pwrs) / len(pwrs), 1) if pwrs else "",
            "peak_power_mw": max(pwrs) if pwrs else "",
        }


def get_media_marker():
    response = requests.get(PROPS_URL, timeout=30)
    response.raise_for_status()

    props = response.json()
    marker = props.get("media_marker")

    if not marker:
        raise RuntimeError("media_marker not found in /props response.")

    return marker


def resize_image_to_base64(image_path, target_width):
    image_path = Path(image_path)

    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    with Image.open(image_path) as img:
        img = img.convert("RGB")
        w, h = img.size
        new_h = round(h * (target_width / w))

        resized = img.resize((target_width, new_h), Image.LANCZOS)

        buf = io.BytesIO()
        resized.save(buf, format="JPEG", quality=90)

        return base64.b64encode(buf.getvalue()).decode("utf-8")


def run_single_test(test_case, resolution, run_num, media_marker):
    image_b64 = resize_image_to_base64(test_case["image"], resolution)

    prompt_string = (
        f"USER: {media_marker}\n"
        f"{test_case['prompt']}\n"
        f"ASSISTANT:"
    )

    payload = {
        "prompt": {
            "prompt_string": prompt_string,
            "multimodal_data": [image_b64]
        },
        "stream": False,
        "temperature": TEMPERATURE,
        "seed": SEED,
        "n_predict": MAX_TOKENS,
        "repeat_penalty": REPEAT_PENALTY,
        "cache_prompt": False
    }

    monitor = TegraStatsMonitor(interval_ms=300)
    monitor.start()
    time.sleep(0.3)

    start_wall = time.perf_counter()

    response = requests.post(
        SERVER_URL,
        headers={"Content-Type": "application/json"},
        json=payload,
        timeout=300
    )

    end_wall = time.perf_counter()

    monitor.stop()
    stats = monitor.summary()

    response.raise_for_status()
    data = response.json()

    output = data.get("content", "").strip()
    timings = data.get("timings", {})

    prompt_ms = timings.get("prompt_ms", "")
    predicted_ms = timings.get("predicted_ms", "")
    predicted_n = timings.get("predicted_n", "")
    throughput = timings.get("predicted_per_second", "")

    if prompt_ms != "" and predicted_ms != "":
        e2e_latency_ms = round(prompt_ms + predicted_ms, 2)
    else:
        e2e_latency_ms = round((end_wall - start_wall) * 1000, 2)

    return {
        "model": "Moondream2",
        "runtime": "llama.cpp / llama-server /completion",
        "image_resolution_px": resolution,
        "run": run_num,
        "test_case": test_case["test_case"],
        "image": test_case["image"],
        "prompt": test_case["prompt"],
        "actual_model_output": output,
        "ttft_ms": round(prompt_ms, 2) if prompt_ms != "" else "",
        "output_tokens": predicted_n,
        "throughput_tok_s": round(throughput, 2) if throughput != "" else "",
        "end_to_end_latency_ms": e2e_latency_ms,
        "tokens_cached": data.get("tokens_cached", ""),
        "tokens_evaluated": data.get("tokens_evaluated", ""),
        "peak_ram_mb": stats["peak_ram_mb"],
        "avg_gpu_util_pct": stats["avg_gpu_util_pct"],
        "peak_gpu_util_pct": stats["peak_gpu_util_pct"],
        "avg_power_mw": stats["avg_power_mw"],
        "peak_power_mw": stats["peak_power_mw"],
        "temperature": TEMPERATURE,
        "seed": SEED,
        "max_tokens": MAX_TOKENS,
        "repeat_penalty": REPEAT_PENALTY,
        "stop_type": data.get("stop_type", ""),
        "error": ""
    }


def run_warmup(media_marker):
    try:
        test_case = TEST_CASES[0]
        image_b64 = resize_image_to_base64(test_case["image"], 512)

        prompt_string = (
            f"USER: {media_marker}\n"
            f"Warm-up request.\n"
            f"ASSISTANT:"
        )

        payload = {
            "prompt": {
                "prompt_string": prompt_string,
                "multimodal_data": [image_b64]
            },
            "stream": False,
            "temperature": TEMPERATURE,
            "seed": SEED,
            "n_predict": 8,
            "repeat_penalty": REPEAT_PENALTY,
            "cache_prompt": False
        }

        requests.post(SERVER_URL, json=payload, timeout=120)

    except Exception as e:
        print(f"Warm-up failed, continuing anyway: {e}")


def blank_result(test_case, resolution, run_num, error_msg):
    return {
        "model": "Moondream2",
        "runtime": "llama.cpp / llama-server /completion",
        "image_resolution_px": resolution,
        "run": run_num,
        "test_case": test_case["test_case"],
        "image": test_case["image"],
        "prompt": test_case["prompt"],
        "actual_model_output": "",
        "ttft_ms": "",
        "output_tokens": "",
        "throughput_tok_s": "",
        "end_to_end_latency_ms": "",
        "tokens_cached": "",
        "tokens_evaluated": "",
        "peak_ram_mb": "",
        "avg_gpu_util_pct": "",
        "peak_gpu_util_pct": "",
        "avg_power_mw": "",
        "peak_power_mw": "",
        "temperature": TEMPERATURE,
        "seed": SEED,
        "max_tokens": MAX_TOKENS,
        "repeat_penalty": REPEAT_PENALTY,
        "stop_type": "",
        "error": error_msg
    }


def main():
    print("=" * 70)
    print("Moondream2 Master Benchmark - llama-server /completion")
    print("=" * 70)
    print(f"Server URL  : {SERVER_URL}")
    print(f"Resolutions : {RESOLUTIONS}")
    print(f"Runs each   : {N_RUNS}")
    print(f"Output CSV  : {OUTPUT_CSV}")
    print("=" * 70)

    print("\nFetching media marker from /props...")
    media_marker = get_media_marker()
    print(f"Media marker: {media_marker}")

    print("\nRunning warm-up request...")
    run_warmup(media_marker)
    print("Warm-up done.\n")

    results = []
    total = len(RESOLUTIONS) * N_RUNS * len(TEST_CASES)
    done = 0

    for run_num in range(1, N_RUNS + 1):
        for resolution in RESOLUTIONS:
            for test_case in TEST_CASES:
                done += 1

                print(f"[{done}/{total}] run={run_num} res={resolution}px {test_case['test_case']}")

                try:
                    result = run_single_test(test_case, resolution, run_num, media_marker)
                    results.append(result)

                    print(f"  Output      : {result['actual_model_output'][:100]}")
                    print(f"  TTFT        : {result['ttft_ms']} ms")
                    print(f"  Throughput  : {result['throughput_tok_s']} tok/s")
                    print(f"  E2E Latency : {result['end_to_end_latency_ms']} ms")
                    print(f"  Peak RAM    : {result['peak_ram_mb']} MB")
                    print(f"  Avg GPU     : {result['avg_gpu_util_pct']}%")

                except Exception as e:
                    print(f"  ERROR: {e}")
                    results.append(blank_result(test_case, resolution, run_num, str(e)))

    if results:
        fieldnames = list(results[0].keys())

        with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(results)

        print("\n" + "=" * 70)
        print(f"Done. {len(results)} results saved to: {OUTPUT_CSV}")
        print("=" * 70)


if __name__ == "__main__":
    main()