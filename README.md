# HabbitSentry 🛡️

> **Privacy-First Local Security Behavior Scanner & Personalized Upskilling Engine**

HabbitSentry is a lightweight, local-only cybersecurity assessment tool designed to help individual users identify behavioral security risks on their personal devices without compromising their privacy. 

Instead of uploading raw, sensitive user configurations to a centralized cloud, HabbitSentry runs entirely on the host machine. It evaluates user behavior across four critical domains, maps vulnerabilities using an explainable rule-based inference engine, and generates a personalized **Cybersecurity Competency Portfolio** alongside an actionable upskilling plan.

---

## 🚀 Key Features

* **Privacy-by-Design:** Zero data leaves your machine. No cloud tracking, telemetry, or remote collection.
* **4-Domain Posture Assessment:**
  * 🔑 **Passwords:** Identifies locally stored exposed credentials or weak parameters.
  * 🌐 **Browser:** Evaluates security flags, tracking states, and high-permission extensions.
  * 📂 **Files:** Scans common directories (Desktop/Downloads) for sensitive plain-text exposures.
  * 💻 **OS Posture:** Audits local firewall status, disk encryption, and update parameters.
* **Explainable Recommendations:** Delivers tailored advice explaining *why* a specific behavior poses a risk and *how* to structurally fix it.

---

## 🛠️ Architecture Overview

HabbitSentry functions via a strict three-stage execution pipeline executed entirely in a local runtime environment:

1. **Extraction:** Lightweight system queries map current configuration metadata into a standardized, anonymous JSON feature map.
2. **Inference Engine:** An explainable, rule-based expert system evaluates the feature map against strict security baselines.
3. **Portfolio Generation:** Maps discovered anomalies to discrete competency gaps and ranks personalized instructional guidance.

---

## 🔧 Getting Started

### Prerequisites
* Python 3.10 or higher
* Administrative / Root privileges (required exclusively to query local OS firewall and update states)

### Installation
Clone the repository locally:
```bash
git clone [https://github.com/your-username/HabbitSentry.git](https://github.com/your-username/HabbitSentry.git)
cd HabbitSentry