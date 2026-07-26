<div align="center">

# 🚀 Benchmarking Vision-Language Models on NVIDIA Jetson Orin Nano 8 GB

**A reproducible benchmarking framework for evaluating lightweight Vision-Language Models (VLMs) on edge AI hardware.**

Performance evaluation of **Gemma 4**, **Qwen2.5-VL 3B**, and **Moondream2** using standardized multimodal benchmark tasks on the NVIDIA Jetson Orin Nano 8 GB platform.

</div>

---

# 📖 Overview

Vision-Language Models (VLMs) have become increasingly capable of performing multimodal tasks such as object recognition, scene understanding, optical character recognition (OCR), and visual reasoning. While these models perform exceptionally well on high-end GPU systems, deploying them on resource-constrained edge devices remains a significant challenge.

This project investigates the deployment and benchmarking of three lightweight Vision-Language Models on an **NVIDIA Jetson Orin Nano 8 GB** edge AI platform. Each model was evaluated under identical hardware and software conditions using the same benchmark images, prompts, runtime configuration, and telemetry collection methodology to enable a fair comparison of computational performance, resource utilization, and response quality.

The repository contains the complete benchmarking framework, deployment guides, benchmark scripts, datasets, benchmark results, research material, and final project documentation.

**Keywords:** Vision-Language Models, Edge AI, NVIDIA Jetson Orin Nano, llama.cpp, Embedded AI, Computer Vision, Benchmarking, CUDA, GGUF
---

# 🎯 Objectives

- Benchmark multiple Vision-Language Models on edge hardware.
- Compare deployment efficiency under identical conditions.
- Measure latency, throughput, memory usage, and GPU utilization.
- Evaluate qualitative performance across common multimodal tasks.
- Provide a reproducible benchmarking framework for future research.

---

# 🤖 Models Evaluated

| Model | Description |
|--------|-------------|
| **Gemma 4 (E2B-IT)** | High-quality multimodal reasoning and OCR |
| **Qwen2.5-VL 3B** | Strong multilingual OCR and balanced visual understanding |
| **Moondream2** | Lightweight Vision-Language Model optimized for edge deployment |

All models were deployed using **4-bit GGUF quantization** with **llama.cpp** as the inference backend.

---
## 📂 Model Documentation

| Model | Documentation |
|------|---------------|
| Gemma 4 | [gemma4/README.md](gemma4/README.md) |
| Qwen2.5-VL 3B | [qwen2.5-vl/README.md](qwen2.5-vl/README.md) |
| Moondream2 | [moondream2/README.md](moondream2/README.md) |

---

# 🖥 Hardware Platform

| Component | Specification |
|------------|---------------|
| Platform | NVIDIA Jetson Orin Nano 8 GB |
| Carrier Board | Seeed Studio reComputer J30 |
| GPU | NVIDIA Ampere |
| CUDA Cores | 1024 |
| Tensor Cores | 32 |
| Memory | 8 GB LPDDR5 Unified Memory |
| Memory Bandwidth | 68 GB/s |

---

# ⚙ Software Environment

- NVIDIA JetPack 6.2.2
- Linux for Tegra (L4T 36.5.0)
- CUDA 12.6
- llama.cpp
- llama-server
- Python 3.10
- tegrastats
- jtop (jetson-stats)

---

# 🧪 Benchmark Methodology

Each model was evaluated under identical benchmark conditions.

## Benchmark Tasks

### 📸 Object Recognition

Identify multiple objects within a complex urban environment.

### 🏙 Scene Understanding

Interpret activities, interactions, and contextual relationships within a scene.

### 🔤 OCR + Reasoning

Extract visible text from an image and explain its meaning.

## Image Resolutions

- 280 × 280
- 512 × 512
- 1024 × 1024

Every model receives the **same prompt**, **same image**, and **same runtime configuration** to ensure a fair comparison.

---

# 📊 Performance Metrics

## Quantitative

- Time to First Token (TTFT)
- Generation Throughput (tokens/sec)
- End-to-End Latency
- Peak Unified Memory Usage
- Average GPU Utilization
- Peak GPU Utilization

## Qualitative

- Object Recognition
- Scene Understanding
- OCR Accuracy
- Response Completeness
- Hallucination Analysis

---

# 📁 Repository Structure

```text
vlm-jetson-vlm-benchmark/

├── benchmark-images/
│   ├── 280/
│   ├── 512/
│   └── 1024/
│
vlm-jetson-vlm-benchmark/
│
├── benchmark-images/
│
├── gemma4/
│   ├── README.md
│   ├── benchmark_llama_server.py
│   ├── gemma4-benchmark-guide.docx
│   └── gemma4-deployment-summary.docx
│
├── qwen2.5-vl/
│   ├── README.md
│   ├── benchmark_llama_server.py
│   ├── qwen2.5-vl-benchmark-guide.docx
│   └── qwen2.5-vl-environment-setup.docx
│
├── moondream2/
│   ├── project-summary/
│   ├── README.md
│   ├── benchmark_moondream2_master.py
│   ├── moondream2-benchmark-execution-guide.pdf
│   └── moondream2-deployment-guide.pdf
│
├── results/
│   ├── gemma4/
│   ├── qwen2.5-vl/
│   ├── moondream2/
│   └── benchmark-reference.xlsx
│
├── report/
│   ├── FinalReport.pdf
│   └── FinalReport.docx
│
└── README.md
```

---

# 📂 Repository Contents

This repository includes:

- Benchmark image dataset
- Benchmark execution scripts
- Deployment guides
- Environment setup documentation
- Raw benchmark CSV files
- Consolidated benchmark summaries
- Benchmark reference sheet
- Research presentations
- Benchmark progress presentations
- Project management presentations
- Final project report

---

# 🚀 Running the Benchmarks

## General Workflow

Each model has its own deployment guide and benchmark script. The typical workflow is:

1. Configure the Jetson Orin Nano.
2. Download and prepare the model.
3. Launch the inference server.
4. Execute the benchmark script.
5. Collect benchmark results and hardware telemetry.

Refer to the individual model documentation for detailed instructions:

- [Gemma 4](gemma4/README.md)
- [Qwen2.5-VL](qwen2.5-vl/README.md)
- [Moondream2](moondream2/README.md)

General workflow:

1. Prepare the Jetson platform.
2. Deploy the selected model.
3. Launch the inference server.
4. Execute the benchmark script.
5. Record hardware telemetry.
6. Export benchmark results.

Refer to the documentation within each model folder for detailed deployment instructions.

---

# 📈 Results

The repository contains:

- Raw benchmark CSV files
- Consolidated benchmark summary spreadsheets
- Benchmark reference sheet
- Final benchmark report

covering all evaluated models and image resolutions.

---

# ⚠️ Model Weights

**Model weights are not included in this repository.**

Please download the required Vision-Language Model weights separately before running the benchmark scripts.

---

# 👥 Contributors

| Member | Primary Contribution |
|---------|----------------------|
| **Akshay Bengaluru Ravindra** | Benchmark Design, Automation Framework, Evaluation, Technical Documentation, Repository Organization |
| **Maheen Amjad** | Qwen2.5-VL Deployment & Benchmarking |
| **Karthik Bhadravathi Chandrashekharaiah** | Moondream2 Deployment & Benchmarking |
| **Sebastian Medina Garza** | Gemma 4 Deployment & Benchmarking |
| **Shahab Heidaribali** | Documentation, Literature Review & Presentation |

### Supervisor

**Prof. Dr. Thomas Schumann**  
Hochschule Darmstadt – University of Applied Sciences

---

# 🔮 Future Work

Potential extensions of this benchmarking framework include:

- Multi-camera edge AI deployments
- Real-time video benchmarking
- Evaluation of additional Vision-Language Models
- Energy efficiency analysis
- Hardware-in-the-loop benchmarking
- Automated benchmarking dashboards

---

# 📚 Citation

If you use this repository in academic work, please cite:

> **Benchmarking Study of State-of-the-Art Vision-Language Models (VLMs) on the NVIDIA Jetson Orin Nano 8 GB**  
> Hochschule Darmstadt – Summer Semester 2026

---

# 🙏 Acknowledgements

We thank **Prof. Dr. Thomas Schumann** for his guidance, valuable feedback, and continuous support throughout this project. We also thank every team member whose collaboration made this benchmarking study possible.
