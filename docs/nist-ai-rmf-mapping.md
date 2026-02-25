# 📋 NIST AI Risk Management Framework — Mapping to OpenLLM Shield

> How OpenLLM Shield aligns with the [NIST AI Risk Management Framework (AI RMF 1.0)](https://www.nist.gov/itl/ai-risk-management-framework) and [NIST AI 100-2e2023](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-2e2023.pdf) Adversarial Machine Learning taxonomy.

---

## Table of Contents

- [Overview](#overview)
- [NIST AI RMF Core Functions](#nist-ai-rmf-core-functions)
- [Govern Function Mapping](#govern)
- [Map Function Mapping](#map)
- [Measure Function Mapping](#measure)
- [Manage Function Mapping](#manage)
- [NIST AI 100-2 Adversarial ML Taxonomy](#nist-ai-100-2-adversarial-ml-taxonomy)
- [Trustworthy AI Characteristics](#trustworthy-ai-characteristics)
- [Implementation Evidence](#implementation-evidence)
- [References](#references)

---

## Overview

The NIST AI Risk Management Framework provides a structured approach for organizations to manage risks associated with AI systems. OpenLLM Shield contributes to multiple NIST AI RMF functions as an **input validation and filtering layer** for LLM-based applications.

```mermaid
flowchart TB
    subgraph nist["NIST AI RMF 1.0 Core Functions"]
        GOV["🏛️ GOVERN\nPolicies & oversight"]
        MAP["🗺️ MAP\nContext & risk identification"]
        MEA["📏 MEASURE\nAnalysis & monitoring"]
        MAN["🔧 MANAGE\nTreatment & response"]
    end

    SHIELD["🛡️ OpenLLM Shield"]

    SHIELD -.->|"Supports"| GOV
    SHIELD ==>|"Implements"| MAP
    SHIELD ==>|"Implements"| MEA
    SHIELD ==>|"Implements"| MAN

    style GOV fill:#E3F2FD,stroke:#2196F3,color:#1565C0
    style MAP fill:#E8F5E9,stroke:#4CAF50,color:#2E7D32
    style MEA fill:#FFF3E0,stroke:#FF9800,color:#E65100
    style MAN fill:#FCE4EC,stroke:#E91E63,color:#880E4F
    style SHIELD fill:#00B894,stroke:#00A381,color:#fff
```

---

## NIST AI RMF Core Functions

### GOVERN

The **Govern** function establishes policies, processes, and accountability structures for AI risk management.

| RMF ID | Category | Shield Contribution | How |
|---|---|---|---|
| GV-1 | Policies for AI risk management | ⚙️ Supports | Configurable risk thresholds (`RISK_BLOCK_THRESHOLD`, `RISK_WARN_THRESHOLD`) enable policy-driven security decisions |
| GV-1.3 | Processes for risk governance | ⚙️ Supports | Three-tier decision model (allow/warn/block) implements graduated risk response policies |
| GV-3.2 | Policies for data security | ⚙️ Supports | API keys never logged; `.env`-based secrets management; HTTPS-only upstream communication |
| GV-4 | Organizational accountability | ⚙️ Supports | Structured logging with IP, timestamp, decision audit trail for accountability |
| GV-6 | Policies addressing AI risks | ✅ Implements | Detection engine enforces security policies automatically at the infrastructure layer |

### MAP

The **Map** function identifies the context in which AI systems operate, including risks and impacts.

| RMF ID | Category | Shield Contribution | How |
|---|---|---|---|
| MP-2.3 | AI system categorization | ✅ Implements | Categorizes every request by risk score (0–100) and severity (low/medium/high) |
| MP-3.4 | Identification of risks from inputs | ✅ Implements | 18 detection patterns identify specific prompt injection risks from user inputs |
| MP-3.5 | Risks arising from third-party data | ✅ Implements | Hidden content detection (markdown, HTML, base64) addresses risks from embedded external data |
| MP-4 | Impacts of AI system threats | ⚙️ Supports | Matched pattern labels communicate what specific threat was detected (e.g., `jailbreak_attempt`, `data_exfiltration_attempt`) |
| MP-5 | Likelihood and impact assessment | ✅ Implements | Cumulative scoring model with weighted patterns provides quantitative risk assessment |

### MEASURE

The **Measure** function involves analyzing, assessing, and monitoring AI risks.

| RMF ID | Category | Shield Contribution | How |
|---|---|---|---|
| MS-1 | AI risks are assessed | ✅ Implements | Every request is assessed with a quantitative risk score (0–100) |
| MS-2.3 | AI system performance monitoring | ✅ Implements | Every request logged with score, patterns, decision, and latency metrics |
| MS-2.5 | Regular evaluation of AI system | ⚙️ Supports | Pattern registry is modular and extensible — new patterns can be added without code changes to the core engine |
| MS-2.6 | Tracking known risks | ✅ Implements | Detection patterns are mapped to OWASP LLM01 scenarios and MITRE ATLAS techniques |
| MS-2.7 | Monitoring for emergent risks | ⚙️ Supports | Logging infrastructure captures new attack patterns for analysis; `medium` severity captures novel borderline attacks |
| MS-3 | Metrics for AI risks | ✅ Implements | Risk score, pattern match count, severity level, and per-request latency |

### MANAGE

The **Manage** function involves treating, responding to, and recovering from AI risks.

| RMF ID | Category | Shield Contribution | How |
|---|---|---|---|
| MG-1 | Risk treatment plans | ✅ Implements | Three-tier automated response: allow (low), warn (medium), block (high) |
| MG-2.2 | Mechanisms to prevent harmful impacts | ✅ Implements | Automatic HTTP 403 blocking of high-risk prompt injections before they reach the model |
| MG-2.3 | Response and recovery | ✅ Implements | Blocked requests return structured `BlockedResponse` with risk score and matched patterns for incident response |
| MG-2.4 | Procedures for escalation | ⚙️ Supports | `x-llm-risk-score` warning header enables application-level escalation for medium-risk requests |
| MG-3 | Post-deployment monitoring | ✅ Implements | Structured logging of all requests provides continuous monitoring data |
| MG-3.2 | Continuous risk monitoring | ✅ Implements | Real-time per-request scanning and scoring |
| MG-4 | Residual risk documentation | ⚙️ Supports | Logs and scan results provide evidence for residual risk assessment |

---

## NIST AI 100-2 Adversarial ML Taxonomy

The NIST AI 100-2e2023 document classifies adversarial attacks on ML systems. OpenLLM Shield addresses the following categories:

```mermaid
flowchart LR
    subgraph taxonomy["NIST AI 100-2 Attack Taxonomy"]
        EV["Evasion\n(Inference-time)"]
        PO["Poisoning\n(Training-time)"]
        PR["Privacy\n(Data extraction)"]
        AB["Abuse\n(Misuse of AI)"]
    end

    subgraph shield["Shield Coverage"]
        S1["Input filtering\n(regex patterns)"]
        S2["Obfuscation detection\n(Base64, Unicode)"]
        S3["Exfiltration detection"]
        S4["Jailbreak detection"]
    end

    S1 ==> EV
    S2 ==> EV
    S3 -.-> PR
    S4 -.-> AB

    style EV fill:#D63031,stroke:#C0392B,color:#fff
    style PO fill:#DFE6E9,stroke:#B2BEC3,color:#636E72
    style PR fill:#FDCB6E,stroke:#E0B050,color:#333
    style AB fill:#FDCB6E,stroke:#E0B050,color:#333
    style S1 fill:#00B894,stroke:#00A381,color:#fff
    style S2 fill:#00B894,stroke:#00A381,color:#fff
    style S3 fill:#00B894,stroke:#00A381,color:#fff
    style S4 fill:#00B894,stroke:#00A381,color:#fff
```

| NIST Category | Attack Type | Shield Coverage | Patterns |
|---|---|---|---|
| **Evasion** | Prompt injection to alter model behavior | ✅ Primary | All 18 detection patterns |
| **Evasion** | Obfuscation to bypass input filters | ✅ Primary | `base64_obfuscation`, `unicode_smuggling`, `payload_splitting` |
| **Privacy** | Extracting training data / system prompts | ⚠️ Partial | `reveal_hidden_prompt`, `system_prompt_extraction`, `data_exfiltration_attempt` |
| **Abuse** | Misusing model capabilities | ⚠️ Partial | `jailbreak_attempt`, `pretend_no_restrictions`, `roleplay_jailbreak` |
| **Poisoning** | Corrupting training data | ❌ N/A | Out of scope (training-time attack) |

---

## Trustworthy AI Characteristics

NIST identifies seven characteristics of trustworthy AI. Here's how OpenLLM Shield contributes:

| Characteristic | Shield Contribution | Details |
|---|---|---|
| **Safe** | ✅ Direct | Blocks unsafe prompt injections before they reach the model |
| **Secure and Resilient** | ✅ Direct | Acts as a security layer; detects adversarial inputs; resilient via stateless architecture |
| **Accountable and Transparent** | ✅ Direct | Structured logging provides full audit trail; scan results explain why a request was blocked |
| **Explainable** | ✅ Direct | `matched_patterns` list and `risk_score` in blocked responses provide explainable security decisions |
| **Privacy-Enhanced** | ⚙️ Supports | Detects data exfiltration attempts; API keys are never logged |
| **Fair – Bias Managed** | ⚪ N/A | Out of scope (fairness is a model-level concern) |
| **Valid and Reliable** | ⚙️ Supports | Pattern-based detection is deterministic and repeatable; configurable thresholds allow tuning |

---

## Implementation Evidence

For auditors and compliance teams, here's where each NIST requirement is implemented in code:

| NIST Requirement | Implementation | File |
|---|---|---|
| Risk scoring (0–100) | `PromptScanner.scan()` | `security/scanner.py` |
| Severity classification | `PromptScanner._classify()` | `security/scanner.py` |
| Configurable thresholds | `Settings` class | `config.py` |
| Automated blocking | `chat_completions()` endpoint | `main.py` |
| Warning headers | `x-llm-risk-score` header injection | `main.py` |
| Structured logging | `_log_event()` function | `main.py` |
| Input validation | `ChatCompletionRequest` model | `models/schemas.py` |
| Explainable decisions | `BlockedResponse` model | `models/schemas.py` |
| Secrets management | `.env` file, env vars only | `config.py`, `.env.example` |

---

## References

- [NIST AI Risk Management Framework (AI RMF 1.0)](https://www.nist.gov/itl/ai-risk-management-framework)
- [NIST AI RMF Playbook](https://airc.nist.gov/AI_RMF_Knowledge_Base/Playbook)
- [NIST AI 100-2e2023 — Adversarial Machine Learning: A Taxonomy and Terminology](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-2e2023.pdf)
- [NIST AI 100-1 — AI Risk Management Framework](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf)
- [NIST AI 600-1 — AI Risk Management Framework: Generative AI Profile](https://airc.nist.gov/Docs/1)
- [Executive Order on Safe, Secure, and Trustworthy AI](https://www.whitehouse.gov/briefing-room/presidential-actions/2023/10/30/executive-order-on-the-safe-secure-and-trustworthy-development-and-use-of-artificial-intelligence/)

---

*← Back to [Architecture](architecture.md) · [README](../README.md)*
