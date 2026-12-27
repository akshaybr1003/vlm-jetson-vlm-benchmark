# Moondream2 Benchmark on NVIDIA Jetson Orin Nano

This directory contains the scripts and instructions required to reproduce the benchmarking experiments for **Moondream2** using **llama.cpp** on an **NVIDIA Jetson Orin Nano (8 GB)**.

The benchmark evaluates:

- Time to First Token (TTFT)
- End-to-End Latency
- Estimated Throughput (tokens/sec)
- Generated Model Output

The benchmark script automatically records hardware statistics, including memory usage and GPU utilization, using `tegrastats`.

---

# Hardware

| Component | Specification |
|-----------|---------------|
| Platform | NVIDIA Jetson Orin Nano |
| Memory | 8 GB Unified Memory |
| JetPack | 6.2.2 |
| L4T | 36.5.0 |
| CUDA | 12.6 |

---

# Software

| Component | Version |
|-----------|---------|
| Runtime | llama.cpp |
| Server | llama-server |
| Python | 3.10+ |
| Quantization | Q4_K_M GGUF |
| Model | Moondream2 |

---

# Repository Structure

```text
moondream2/
│
├── README.md
├── benchmark_moondream2_master.py
└── results/
```

---

# System Verification

Verify the installed JetPack version.

```bash
apt list --installed | grep nvidia-jetpack
```

Verify L4T.

```bash
cat /etc/nv_tegra_release
```

Verify CUDA.

```bash
nvcc --version
```

Verify Python.

```bash
python3 --version
```

---

# Install Dependencies

Update the system.

```bash
sudo apt update
sudo apt upgrade -y
```

Install required packages.

```bash
sudo apt install \
build-essential \
cmake \
git \
curl \
python3-pip
```

Install Python dependencies.

```bash
pip3 install requests pillow --break-system-packages
```

Install the Hugging Face CLI.

```bash
pip3 install -U "huggingface_hub[cli]" --break-system-packages
```

---

# Clone the Repository

```bash
git clone https://github.com/akshaybr1003/vlm-jetson-vlm-benchmark.git

cd vlm-jetson-vlm-benchmark/moondream2
```

---

# Build llama.cpp

Clone the repository.

```bash
git clone https://github.com/ggml-org/llama.cpp.git

cd llama.cpp
```

Configure the build.

```bash
cmake -B build \
-DGGML_CUDA=ON \
-DCMAKE_CUDA_ARCHITECTURES=87 \
-DCMAKE_BUILD_TYPE=Release
```

Compile.

```bash
cmake --build build --config Release -j"$(nproc)"
```

---

# Download the Model

Create a workspace.

```bash
mkdir -p ~/moondream_ws/gguf

cd ~/moondream_ws/gguf
```

Download the text model.

```bash
hf download ggml-org/moondream2-20250414-GGUF \
moondream2-text-model-f16_ct-vicuna.gguf \
--local-dir .
```

Download the multimodal projector.

```bash
hf download ggml-org/moondream2-20250414-GGUF \
moondream2-mmproj-f16-20250414.gguf \
--local-dir .
```

---

# Quantize the Model

Generate the Q4_K_M model.

```bash
./build/bin/llama-quantize \
~/moondream_ws/gguf/moondream2-text-model-f16_ct-vicuna.gguf \
~/moondream_ws/gguf/moondream2-text-model-q4_k_m.gguf \
Q4_K_M
```

Verify.

```bash
ls -lh ~/moondream_ws/gguf
```

---

# Configure the Jetson

Enable maximum performance mode.

```bash
sudo nvpmodel -m 0

sudo jetson_clocks
```

Verify.

```bash
sudo nvpmodel -q
```

(Optional)

```bash
sudo systemctl stop gdm3
```

---

# Verify Model Loading

Run a quick inference test.

```bash
./build/bin/llama-mtmd-cli \
-m ~/moondream_ws/gguf/moondream2-text-model-q4_k_m.gguf \
--mmproj ~/moondream_ws/gguf/moondream2-mmproj-f16-20250414.gguf \
--image ~/moondream_ws/test.jpg \
-p "Describe what you see in this image." \
-ngl 99
```

If the model produces a valid description, the deployment is successful.

---

# Launch the Server

```bash
./build/bin/llama-server \
-m ~/moondream_ws/gguf/moondream2-text-model-q4_k_m.gguf \
--mmproj ~/moondream_ws/gguf/moondream2-mmproj-f16-20250414.gguf \
-ngl 99 \
--ctx-size 2048 \
--host 0.0.0.0 \
--port 8080
```

---

# Verify the Server

Check server properties.

```bash
curl http://localhost:8080/props
```

Verify inference.

```bash
curl http://localhost:8080/completion \
-H "Content-Type: application/json" \
-d '{"prompt":"Hello"}'
```

---

# Configure the Benchmark Script

Open

```text
benchmark_moondream2_master.py
```

Verify.

```python
SERVER_URL = "http://localhost:8080/completion"

PROPS_URL = "http://localhost:8080/props"
```

---

# Run the Benchmark

```bash
python3 benchmark_moondream2_master.py
```

The benchmark automatically:

- Performs a warm-up request
- Benchmarks all configured test images
- Evaluates multiple image resolutions
- Collects hardware statistics
- Stores benchmark results

---

# Output

The benchmark generates

```text
moondream2_benchmark_master_results.csv
```

Verify.

```bash
ls -lh
```

Inspect.

```bash
head moondream2_benchmark_master_results.csv
```

---

# Results

Nine combinations (three tasks at three image resolutions) were each measured three times.
The model gave the same answer in all three runs of every combination.

## Performance

Averages over the three tasks:

| Resolution | Time to first token | End-to-end latency | Peak memory | Average power |
|---|---|---|---|---|
| 280 px | 1.43 s | 2.33 s | 3523 MB | 9.3 W |
| 512 px | 1.43 s | 1.70 s | 3844 MB | 8.9 W |
| 1024 px | 1.43 s | 1.64 s | 4303 MB | 8.8 W |

## Model answers

| Task | 280 px | 512 px | 1024 px |
|---|---|---|---|
| Object recognition | Full sentence about the street scene, partly invented | "1" | "1" |
| Scene understanding | Correct: a photographer taking a picture of a seated person | Unrelated apology | Asks for a caption instead of answering |
| OCR and reasoning | "BAGGAGE" | "Bagage" | "BAGGASI" |

## What this means

- **280 px is the only usable setting in this test.** At 512 px and 1024 px the object
  recognition and scene understanding answers were unusable.
- **The lower latency at higher resolutions is not a real gain.** The model simply wrote
  fewer words: 23 tokens on average at 280 px, but only 8 at 512 px and 6 at 1024 px.
- **Time to first token does not depend on the resolution.** It stayed at about 1.43 s.
- **The OCR task was only partly solved.** The model read a word from the sign but never
  explained its meaning, as the prompt asked.

The test uses one image per task, so it shows behaviour in these cases and is not a general
accuracy measurement. The cause of the poor answers at higher resolutions was not confirmed.

The measurements are in [`results/moondream2`](../results/moondream2). The benchmark script
was provided by Akshay Bengaluru Ravindra, and the Moondream2 runs were carried out by
Karthik Bhadravathi Chandrashekharaiah.

---

# Troubleshooting

### Server not responding

Verify.

```bash
curl http://localhost:8080/props
```

Restart the server if necessary.

---

### Model files missing

Verify.

```bash
ls ~/moondream_ws/gguf
```

Expected files.

```text
moondream2-text-model-q4_k_m.gguf

moondream2-mmproj-f16-20250414.gguf
```

---

### Quantization failed

Ensure the F16 model exists before running `llama-quantize`.

---

### CUDA not enabled

Delete the existing build.

```bash
rm -rf build
```

Reconfigure.

```bash
cmake -B build \
-DGGML_CUDA=ON \
-DCMAKE_CUDA_ARCHITECTURES=87
```

Compile again.

```bash
cmake --build build --config Release -j"$(nproc)"
```

---

### Out of Memory

Stop unnecessary services.

```bash
sudo systemctl stop ollama
```

Optionally disable the desktop.

```bash
sudo systemctl stop gdm3
```

---

# Benchmark Outputs

Each benchmark run records:

- Generated response
- Time to First Token
- Estimated throughput
- End-to-End latency

The benchmark also automatically collects:

- Peak RAM usage
- Peak GPU utilization
- Average GPU utilization

These metrics are written to the output CSV file.

---

# Citation

If you use this repository, please cite the accompanying project report.
