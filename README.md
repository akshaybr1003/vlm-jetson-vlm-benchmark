# Benchmarking Vision-Language Models on NVIDIA Jetson Orin Nano 8 GB

Performance evaluation of state-of-the-art Vision-Language Models (VLMs) on an NVIDIA Jetson Orin Nano 8 GB edge AI platform. This project benchmarks three lightweight quantized VLMs—**Gemma 4**, **Qwen2.5-VL 3B**, and **Moondream2**—under identical hardware and software conditions to compare latency, throughput, memory usage, GPU utilization, and qualitative performance. :contentReference[oaicite:0]{index=0}

---

## Overview

Large Vision-Language Models have demonstrated impressive multimodal capabilities but are typically designed for high-end GPU servers. This project investigates how efficiently modern open-weight VLMs can be deployed on a resource-constrained edge device while maintaining useful inference performance.

All benchmarks were executed on the same Jetson Orin Nano hardware using identical benchmark images, prompts, runtime configuration, and measurement methodology to ensure fair comparison across models. :contentReference[oaicite:1]{index=1}

---

## Models Evaluated

- Gemma 4 (E2B-IT)
- Qwen2.5-VL 3B
- Moondream2

Each model was deployed using 4-bit GGUF quantization and evaluated on standardized multimodal benchmark tasks. :contentReference[oaicite:2]{index=2}

---

## Hardware

- NVIDIA Jetson Orin Nano 8 GB
- Seeed Studio reComputer J30
- NVIDIA Ampere GPU
- 1024 CUDA Cores
- 32 Tensor Cores
- 8 GB LPDDR5 Unified Memory
- 68 GB/s Memory Bandwidth

:contentReference[oaicite:3]{index=3}

---

## Software Environment

- NVIDIA JetPack 6.2.2
- Linux for Tegra (L4T 36.5.0)
- CUDA 12.6
- llama.cpp
- Python 3.10
- tegrastats
- jtop (jetson-stats)

:contentReference[oaicite:4]{index=4}

---

## Benchmark Tasks

Each model was evaluated using three representative multimodal tasks.

### TC1 — Object Recognition

Identify multiple objects present within an urban street scene.

### TC2 — Scene Understanding

Describe the activities, interactions, and context present within a complex image.

### TC3 — OCR + Reasoning

Extract multilingual text from an airport sign and explain its meaning.

Each task was evaluated at three different image resolutions:

- 280 × 280
- 512 × 512
- 1024 × 1024

using identical prompts for every model. :contentReference[oaicite:5]{index=5}

---

## Metrics Evaluated

### Quantitative Metrics

- Time to First Token (TTFT)
- Generation Throughput (tokens/sec)
- End-to-End Latency
- Peak Unified Memory Usage
- Average GPU Utilization
- Peak GPU Utilization

### Qualitative Metrics

- Object Recognition
- Scene Understanding
- OCR Accuracy
- Response Completeness
- Hallucination Analysis

:contentReference[oaicite:6]{index=6}

---

## Repository Structure

```
BenchmarkImages/
│
├── 280/
├── 512/
└── 1024/

Gemma4/
│
├── Benchmark Script
├── Deployment Guide
└── Supporting Files

Qwen/
│
├── Benchmark Script
├── Environment Setup
└── Supporting Files

Moondream2/
│
├── Benchmark Script
├── Deployment Guide
├── Benchmark Guide
└── Supporting Files

Results/
│
├── Gemma4
├── Qwen
├── Moondream2
└── Summary

Presentations/

Report/
```

---

## Running the Benchmarks

Each model includes its own deployment guide and benchmark script.

General workflow:

1. Configure the Jetson device.
2. Deploy the selected model.
3. Start the inference server.
4. Execute the benchmark script.
5. Record hardware telemetry.
6. Export benchmark results as CSV.

Refer to the model-specific guides for complete deployment instructions.

---

## Results

The repository contains:

- Raw benchmark CSV files
- Consolidated benchmark summaries
- Hardware telemetry
- Benchmark scripts
- Deployment documentation
- Project report
- Presentation material

---

## Team

- Akshay Bengaluru Ravindra
- Maheen Amjad
- Karthik Bhadravathi Chandrashekharaiah
- Sebastian Medina Garza
- Shahab Heidaribali

Project Supervisor

Prof. Dr. Thomas Schumann

:contentReference[oaicite:7]{index=7}

---

## Citation

If you use this repository in your research or academic work, please cite:

**Benchmarking Study of State-of-the-Art Vision-Language Models (VLMs) on the NVIDIA Jetson Orin Nano 8 GB**, Hochschule Darmstadt, Summer Semester 2026.

---

## Acknowledgements

We thank Prof. Dr. Thomas Schumann for his guidance throughout the project and the project team for their collaborative contributions to model deployment, benchmarking, automation, evaluation, and documentation. :contentReference[oaicite:8]{index=8}
