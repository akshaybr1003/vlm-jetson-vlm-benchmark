# Gemma 4 Benchmark on NVIDIA Jetson Orin Nano

This directory contains the scripts and instructions required to reproduce the Gemma 4 benchmarking experiments presented in our Vision-Language Model (VLM) benchmarking project.

The benchmark evaluates **Gemma 4 E2B IT (Q4_K_S GGUF)** deployed using **llama.cpp** on an **NVIDIA Jetson Orin Nano 8 GB**, measuring:

- Time to First Token (TTFT)
- End-to-End Latency
- Estimated Throughput (tokens/sec)
- Generated Model Output

Memory usage and GPU utilization are collected separately using `tegrastats`.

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
| Runtime | NVIDIA Jetson AI Lab (`llama.cpp`) |
| Server | `llama-server` |
| Python | 3.10+ |
| Quantization | Q4_K_S GGUF |
| Model | Gemma 4 E2B IT |

---

# Repository Structure

```text
gemma4/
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
libcurl4-openssl-dev \
python3-pip \
imagemagick
```

Install Python dependencies.

```bash
pip install \
requests \
pillow \
pandas \
openpyxl
```

---

# Clone the Repository

```bash
git clone https://github.com/akshaybr1003/vlm-jetson-vlm-benchmark.git

cd vlm-jetson-vlm-benchmark/gemma4
```

---

# Configure the Jetson

Enable maximum performance mode.

```bash
sudo nvpmodel -m 0
sudo jetson_clocks
```

Verify the power mode.

```bash
sudo nvpmodel -q
```

(Optional) When running remotely via SSH, the desktop may be stopped to free additional unified memory.

```bash
sudo systemctl stop gdm3
```

---

# Start tegrastats

Open a second terminal.

```bash
tegrastats --interval 500 | tee ~/gemma4_tegrastats_log.txt
```

Keep this terminal running during the benchmark.

---

# Launch Gemma 4

Launch the inference server using the official NVIDIA Jetson AI Lab deployment.

```bash
sudo docker run -it --rm --pull always \
  --runtime=nvidia \
  --network host \
  -v $HOME/.cache/huggingface:/root/.cache/huggingface \
  ghcr.io/nvidia-ai-iot/llama_cpp:latest-jetson-orin \
  llama-server \
  -hf unsloth/gemma-4-E2B-it-GGUF:Q4_K_S
```

During the first execution, the required model is automatically downloaded from Hugging Face and cached locally. Subsequent executions reuse the cached model, eliminating the need to download it again.

---

# Verify the Server

After the inference server has started successfully, verify that it is operational.

Health endpoint:

```bash
curl http://localhost:8080/health
```

Expected response:

```json
{"status":"ok"}
```

Verify that the model has been loaded.

```bash
curl http://localhost:8080/v1/models
```

A valid JSON response confirms that the inference server is ready to receive benchmark requests.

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
MODEL_NAME = "gemma-4"
```

If the server reports a different model identifier, update the script accordingly.

---

# Run the Benchmark

Execute

```bash
python3 benchmark_llama_server.py
```

The benchmark automatically performs all test cases and stores the generated results.

---

# Output

The benchmark produces

```text
gemma4_llama_cpp_benchmark_results.csv
```

Verify

```bash
ls -lh
```

Inspect

```bash
head gemma4_llama_cpp_benchmark_results.csv
```

---

# Collect Hardware Statistics

Stop tegrastats.

```text
Ctrl+C
```

Peak RAM

```bash
grep -o "RAM [0-9]*/[0-9]*MB" ~/gemma4_tegrastats_log.txt \
| grep -o "^RAM [0-9]*" \
| awk '{print $2}' \
| sort -n \
| tail -1
```

Peak GPU utilization

```bash
grep -o "GR3D_FREQ [0-9]*%" ~/gemma4_tegrastats_log.txt \
| grep -o "[0-9]*%" \
| tr -d '%' \
| sort -n \
| tail -1
```

Average GPU utilization

```bash
grep -o "GR3D_FREQ [0-9]*%" ~/gemma4_tegrastats_log.txt \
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

Restart the server if necessary.

---

### Port already in use

```bash
sudo ss -ltnp | grep :8080
```

---

### CUDA not detected

Verify that Docker has access to the NVIDIA runtime.

```bash
docker info | grep Runtime
```

If the NVIDIA runtime is unavailable, verify that the NVIDIA Container Toolkit has been installed correctly before launching the Jetson AI Lab container.
---

### Benchmark cannot connect

Ensure the inference server is still running.

```bash
curl http://localhost:8080/health
```

Also verify that

```python
SERVER_URL
```

in `benchmark_llama_server.py` matches the running inference server.
---

### Out of memory

Close unnecessary applications.

Stop Ollama if running.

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

Hardware telemetry collected through `tegrastats` provides:

- Peak RAM usage
- Peak GPU utilization
- Average GPU utilization

---

# Citation

If you use this repository, please cite the accompanying project report.
