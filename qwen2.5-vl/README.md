# Qwen2.5-VL 3B Benchmark on NVIDIA Jetson Orin Nano

This directory contains the scripts and instructions required to reproduce the benchmarking experiments for **Qwen2.5-VL 3B** using **llama.cpp** on an **NVIDIA Jetson Orin Nano (8 GB)**.

The benchmark measures:

- Time to First Token (TTFT)
- End-to-End Latency
- Estimated Throughput (tokens/sec)
- Generated Model Output

Peak memory usage and GPU utilization are collected using `tegrastats`.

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
| Model | Qwen2.5-VL 3B Instruct |

---

# Repository Structure

```text
qwen2.5-vl/
│
├── README.md
├── benchmark_llama_server.py
└── results/
```

---

# System Verification

Verify the installed JetPack version.

```bash
apt list --installed | grep nvidia-jetpack
```

Verify the L4T release.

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
wget \
libcurl4-openssl-dev \
python3-pip
```

Install Python dependencies.

```bash
pip3 install \
requests \
pillow \
pandas \
openpyxl
```

---

# Clone the Repository

```bash
git clone https://github.com/akshaybr1003/vlm-jetson-vlm-benchmark.git

cd vlm-jetson-vlm-benchmark/qwen2.5-vl
```

---

# Build llama.cpp
This step compiles a CUDA-enabled version of llama.cpp for the NVIDIA Jetson Orin Nano. The resulting binaries are used to run the Qwen2.5-VL inference server.

Clone llama.cpp.

```bash
cd ~

git clone https://github.com/ggml-org/llama.cpp

cd llama.cpp
```

Configure CMake.

```bash
cmake -B build \
-DGGML_CUDA=ON \
-DCMAKE_CUDA_ARCHITECTURES=87 \
-DCUDA_TOOLKIT_ROOT_DIR=/usr/local/cuda

```

Compile.

```bash

cmake --build build --config Release -j4
```

---

# Download the Model

Create a model directory.

```bash
mkdir -p ~/models/qwen25vl-gguf

cd ~/models/qwen25vl-gguf
```

Download the text model.

```bash
wget \
"https://huggingface.co/Mungert/Qwen2.5-VL-3B-Instruct-GGUF/resolve/main/Qwen2.5-VL-3B-Instruct-q4_k_m.gguf" \
-O model.gguf
```

Download the multimodal projector.

```bash
wget \
"https://huggingface.co/Mungert/Qwen2.5-VL-3B-Instruct-GGUF/resolve/main/Qwen2.5-VL-3B-Instruct-mmproj-f16.gguf" \
-O mmproj.gguf
```

Verify.

```bash
ls -lh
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

# Start tegrastats

Open another terminal.

```bash
tegrastats --interval 500 | tee ~/qwen25vl_tegrastats_log.txt
```

Leave this terminal running.

---

# Launch the Server

```bash
~/llama.cpp/build/bin/llama-server \
-m ~/models/qwen25vl-gguf/model.gguf \
--mmproj ~/models/qwen25vl-gguf/mmproj.gguf \
-ngl 99 \
--host 0.0.0.0 \
--port 8080 \
--log-disable
```

---

# Verify the Server

Health endpoint.

```bash
curl http://localhost:8080/health
```

Verify the model.

```bash
curl http://localhost:8080/v1/models
```

---

# Configure the Benchmark Script

Open

```text
benchmark_llama_server.py
```

Verify

```python
SERVER_URL = "http://localhost:8080/v1/chat/completions"
```

and

```python
MODEL_NAME = "model.gguf"
```

---

# Run the Benchmark

```bash
python3 benchmark_llama_server.py
```

The benchmark automatically executes all configured test cases.

---

# Output

The benchmark generates

```text
qwen25vl_llama_cpp_benchmark_results.csv
```

Verify.

```bash
ls -lh
```

Inspect.

```bash
head qwen25vl_llama_cpp_benchmark_results.csv
```

---

# Collect Hardware Statistics

Stop tegrastats.

```text
Ctrl+C
```

Peak RAM

```bash
grep -o "RAM [0-9]*/[0-9]*MB" ~/qwen25vl_tegrastats_log.txt \
| grep -o "^RAM [0-9]*" \
| awk '{print $2}' \
| sort -n \
| tail -1
```

Peak GPU utilization

```bash
grep -o "GR3D_FREQ [0-9]*%" ~/qwen25vl_tegrastats_log.txt \
| grep -o "[0-9]*%" \
| tr -d '%' \
| sort -n \
| tail -1
```

Average GPU utilization

```bash
grep -o "GR3D_FREQ [0-9]*%" ~/qwen25vl_tegrastats_log.txt \
| grep -o "[0-9]*%" \
| tr -d '%' \
| awk '$1>0{sum+=$1;n++}END{printf("%.2f%%\n",sum/n)}'
```

---

# Troubleshooting

### Server not running

```bash
curl http://localhost:8080/health
```

---

### Port already in use

```bash
sudo ss -ltnp | grep :8080
```

---

### Model not found

Verify.

```bash
ls ~/models/qwen25vl-gguf
```

Expected files

```text
model.gguf
mmproj.gguf
```

---

### Benchmark cannot connect

Verify

```python
SERVER_URL
```

matches the running server.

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

Hardware telemetry provides:

- Peak RAM usage
- Peak GPU utilization
- Average GPU utilization

---

# Citation

If you use this repository or reproduce the benchmark workflow, please cite the accompanying project report and reference this GitHub repository.
