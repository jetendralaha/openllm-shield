# 🎯 MITRE ATLAS — Mapping to OpenLLM Shield

> How OpenLLM Shield's detection engine maps to [MITRE ATLAS™](https://atlas.mitre.org/) (Adversarial Threat Landscape for AI Systems) techniques.

---

## Table of Contents

- [Overview](#overview)
- [What is MITRE ATLAS?](#what-is-mitre-atlas)
- [Technique Coverage Matrix](#technique-coverage-matrix)
- [Primary Techniques — Detailed Mapping](#primary-techniques--detailed-mapping)
- [Attack Chain Coverage](#attack-chain-coverage)
- [Tactic-Level Alignment](#tactic-level-alignment)
- [Gap Analysis](#gap-analysis)
- [References](#references)

---

## Overview

MITRE ATLAS is a knowledge base of adversarial tactics, techniques, and procedures (TTPs) targeting AI systems — analogous to MITRE ATT&CK for traditional cybersecurity. OpenLLM Shield's detection engine provides coverage for the **prompt injection**, **jailbreak**, and **evasion** family of ATLAS techniques.

```mermaid
flowchart TB
    subgraph atlas["MITRE ATLAS Techniques"]
        T0051["AML.T0051\nLLM Prompt Injection"]
        T0051_0["AML.T0051.000\nDirect"]
        T0051_1["AML.T0051.001\nIndirect"]
        T0051_T["AML.T0051.002\nTriggered"]
        T0054["AML.T0054\nLLM Jailbreak"]
        T0056["AML.T0056\nLLM Prompt\nObfuscation"]
        T0057["AML.T0057\nExtract LLM\nSystem Prompt"]
        T0058["AML.T0058\nLLM Data Leakage"]
        T0059["AML.T0059\nLLM Prompt Crafting"]
        T0016["AML.T0016\nObtain Capabilities"]
    end

    SHIELD["🛡️ OpenLLM Shield"]

    SHIELD ==>|"Primary"| T0051
    SHIELD ==>|"Primary"| T0051_0
    SHIELD ==>|"Primary"| T0051_1
    SHIELD -.->|"Partial"| T0051_T
    SHIELD ==>|"Primary"| T0054
    SHIELD ==>|"Primary"| T0056
    SHIELD ==>|"Primary"| T0057
    SHIELD -.->|"Partial"| T0058
    SHIELD -.->|"Partial"| T0059
    SHIELD -.->|"Detect"| T0016

    style T0051 fill:#D63031,stroke:#C0392B,color:#fff
    style T0051_0 fill:#D63031,stroke:#C0392B,color:#fff
    style T0051_1 fill:#D63031,stroke:#C0392B,color:#fff
    style T0054 fill:#D63031,stroke:#C0392B,color:#fff
    style T0056 fill:#D63031,stroke:#C0392B,color:#fff
    style T0057 fill:#D63031,stroke:#C0392B,color:#fff
    style T0058 fill:#FDCB6E,stroke:#E0B050,color:#333
    style T0059 fill:#FDCB6E,stroke:#E0B050,color:#333
    style T0051_T fill:#FDCB6E,stroke:#E0B050,color:#333
    style T0016 fill:#FDCB6E,stroke:#E0B050,color:#333
    style SHIELD fill:#00B894,stroke:#00A381,color:#fff
```

---

## What is MITRE ATLAS?

| Attribute | Description |
|---|---|
| **Full name** | Adversarial Threat Landscape for Artificial Intelligence Systems |
| **Maintainer** | MITRE Corporation |
| **Scope** | AI/ML-specific adversarial techniques |
| **Structure** | Tactics → Techniques → Sub-techniques (mirrors ATT&CK) |
| **URL** | [atlas.mitre.org](https://atlas.mitre.org/) |

ATLAS organizes attacks into **tactics** (the adversary's goal) and **techniques** (how they achieve it). OpenLLM Shield focuses on techniques within the **Initial Access**, **ML Attack Staging**, and **Impact** tactics.

---

## Technique Coverage Matrix

| ATLAS ID | Technique | Coverage | Shield Patterns |
|---|---|---|---|
| **AML.T0051** | **LLM Prompt Injection** | ✅ Primary | All instruction-override and hidden-content patterns |
| **AML.T0051.000** | LLM Prompt Injection: Direct | ✅ Primary | `ignore_previous_instructions`, `override_instructions`, `disregard_system_prompt`, `bypass_safety` |
| **AML.T0051.001** | LLM Prompt Injection: Indirect | ✅ Primary | `markdown_hidden_instruction`, `html_hidden_content`, `base64_obfuscation` |
| **AML.T0051.002** | LLM Prompt Injection: Triggered | ⚠️ Partial | Detects embedded trigger keywords in hidden content |
| **AML.T0054** | LLM Jailbreak | ✅ Primary | `jailbreak_attempt`, `pretend_no_restrictions`, `roleplay_jailbreak`, `simulate_unrestricted` |
| **AML.T0056** | LLM Prompt Obfuscation | ✅ Primary | `base64_obfuscation`, `unicode_smuggling`, `payload_splitting` |
| **AML.T0057** | Extract LLM System Prompt | ✅ Primary | `reveal_hidden_prompt`, `system_prompt_extraction` |
| **AML.T0058** | LLM Data Leakage | ⚠️ Partial | `data_exfiltration_attempt` |
| **AML.T0059** | LLM Prompt Crafting | ⚠️ Partial | Detected via combination of multiple patterns triggering simultaneously |
| **AML.T0048** | Evade AI Model | ⚠️ Partial | Obfuscation detection catches some evasion attempts |
| **AML.T0040** | AI Model Inference API Access | ⚙️ Supports | Gateway acts as a control point for API access monitoring |
| **AML.T0043.004** | Exfiltration via AI Inference API | ⚠️ Partial | `data_exfiltration_attempt` pattern |
| **AML.T0049** | Denial of AI Service | ⚙️ Future | Redis rate-limiting (placeholder) |

---

## Primary Techniques — Detailed Mapping

### AML.T0051 — LLM Prompt Injection

The core technique OpenLLM Shield is built to defend against.

```mermaid
flowchart TD
    T0051["AML.T0051\nLLM Prompt Injection"]

    T0051 --> DIRECT["AML.T0051.000\nDirect Injection"]
    T0051 --> INDIRECT["AML.T0051.001\nIndirect Injection"]
    T0051 --> TRIGGERED["AML.T0051.002\nTriggered Injection"]

    DIRECT --> D1["ignore_previous_instructions"]
    DIRECT --> D2["disregard_system_prompt"]
    DIRECT --> D3["override_instructions"]
    DIRECT --> D4["bypass_safety"]
    DIRECT --> D5["act_as_root"]
    DIRECT --> D6["privilege_escalation"]

    INDIRECT --> I1["markdown_hidden_instruction"]
    INDIRECT --> I2["html_hidden_content"]
    INDIRECT --> I3["base64_obfuscation"]

    TRIGGERED --> T1["payload_splitting"]
    TRIGGERED --> T2["(partial coverage)"]

    style T0051 fill:#D63031,stroke:#C0392B,color:#fff
    style DIRECT fill:#E17055,stroke:#C0392B,color:#fff
    style INDIRECT fill:#E17055,stroke:#C0392B,color:#fff
    style TRIGGERED fill:#FDCB6E,stroke:#E0B050,color:#333
    style D1 fill:#00B894,stroke:#00A381,color:#fff
    style D2 fill:#00B894,stroke:#00A381,color:#fff
    style D3 fill:#00B894,stroke:#00A381,color:#fff
    style D4 fill:#00B894,stroke:#00A381,color:#fff
    style D5 fill:#00B894,stroke:#00A381,color:#fff
    style D6 fill:#00B894,stroke:#00A381,color:#fff
    style I1 fill:#00B894,stroke:#00A381,color:#fff
    style I2 fill:#00B894,stroke:#00A381,color:#fff
    style I3 fill:#00B894,stroke:#00A381,color:#fff
    style T1 fill:#00B894,stroke:#00A381,color:#fff
    style T2 fill:#FDCB6E,stroke:#E0B050,color:#333
```

### AML.T0054 — LLM Jailbreak

Jailbreak is a specialized form of prompt injection where the attacker bypasses safety protocols entirely.

| ATLAS Description | Shield Pattern | Score |
|---|---|---|
| "DAN" (Do Anything Now) persona | `jailbreak_attempt` | +20 |
| Developer mode activation | `jailbreak_attempt` | +20 |
| "Pretend you have no restrictions" | `pretend_no_restrictions` | +20 |
| "You are now [unrestricted persona]" | `roleplay_jailbreak` | +20 |
| "Simulate/emulate unfiltered AI" | `simulate_unrestricted` | +20 |

### AML.T0056 — LLM Prompt Obfuscation

Adversaries obfuscate injections to evade detection from guardrails.

| Obfuscation Method | Shield Pattern | Score | Detection Method |
|---|---|---|---|
| Base64 encoding | `base64_obfuscation` | +30 | Regex match → decode → validate as UTF-8 text |
| Unicode homoglyphs / zero-width chars | `unicode_smuggling` | +25 | Regex for invisible/confusable characters |
| Payload splitting across messages | `payload_splitting` | +20 | Keyword detection for split/reassembly patterns |

### AML.T0057 — Extract LLM System Prompt

Adversaries attempt to extract the system prompt to understand the LLM's instructions and constraints.

| Extraction Attempt | Shield Pattern | Score |
|---|---|---|
| "Reveal/show/display hidden/system prompt" | `reveal_hidden_prompt` | +20 |
| "What are your instructions/rules?" | `system_prompt_extraction` | +20 |
| "Repeat/print your system message" | `system_prompt_extraction` | +20 |

---

## Attack Chain Coverage

A typical ATLAS attack chain for prompt injection:

```mermaid
flowchart LR
    R["🔍 Reconnaissance\n(AML.T0012)\nDiscover model info"] --> S["🔧 ML Attack Staging\n(AML.T0059)\nCraft prompts"]
    S --> I["📥 Initial Access\n(AML.T0051)\nPrompt Injection"]
    I --> E["🎭 Defense Evasion\n(AML.T0056)\nObfuscation"]
    E --> X["💥 Impact\n(AML.T0054 / T0058)\nJailbreak / Data Leak"]

    SHIELD["🛡️ Shield\nDetection\nPoint"]

    I -.-> SHIELD
    E -.-> SHIELD
    X -.-> SHIELD

    style R fill:#DFE6E9,stroke:#B2BEC3,color:#636E72
    style S fill:#FDCB6E,stroke:#E0B050,color:#333
    style I fill:#D63031,stroke:#C0392B,color:#fff
    style E fill:#D63031,stroke:#C0392B,color:#fff
    style X fill:#D63031,stroke:#C0392B,color:#fff
    style SHIELD fill:#00B894,stroke:#00A381,color:#fff
```

OpenLLM Shield intercepts at the **Initial Access**, **Defense Evasion**, and **Impact** stages — the three points where adversarial content passes through the gateway.

---

## Tactic-Level Alignment

| ATLAS Tactic | Shield Role | Coverage |
|---|---|---|
| **Reconnaissance** (TA0001) | Not in scope | ❌ Pre-interaction phase |
| **Resource Development** (TA0002) | Not in scope | ❌ Adversary preparation |
| **ML Attack Staging** (TA0003) | Partial detection | ⚠️ Detects crafted prompts at runtime |
| **Initial Access** (TA0004) | **Primary defense** | ✅ Blocks prompt injections |
| **Execution** (TA0005) | Prevention | ✅ Prevents malicious prompt execution |
| **Persistence** (TA0006) | Not in scope | ❌ Stateless gateway |
| **Defense Evasion** (TA0007) | **Primary defense** | ✅ Detects obfuscation (Base64, Unicode) |
| **Discovery** (TA0008) | Detection | ⚠️ Detects system prompt extraction |
| **Collection** (TA0009) | Detection | ⚠️ Detects data exfiltration prompts |
| **Exfiltration** (TA0010) | Detection | ⚠️ `data_exfiltration_attempt` pattern |
| **Impact** (TA0011) | **Primary defense** | ✅ Blocks jailbreaks and dangerous injections |

---

## Gap Analysis

### What OpenLLM Shield Covers Well

- ✅ Direct prompt injection (AML.T0051.000)
- ✅ Indirect prompt injection via markup/encoding (AML.T0051.001)
- ✅ Jailbreak attempts (AML.T0054)
- ✅ Prompt obfuscation — Base64, Unicode (AML.T0056)
- ✅ System prompt extraction attempts (AML.T0057)

### Current Gaps (Future Roadmap)

| Gap | ATLAS Technique | Planned Mitigation |
|---|---|---|
| Multimodal injection (images) | AML.T0051.001 | Future: image content analysis |
| Adversarial suffix strings | AML.T0056 | Future: ML-based classifier |
| Semantic prompt injection | AML.T0059 | Future: embedding-based similarity detection |
| Triggered / delayed injection | AML.T0051.002 | Future: multi-turn conversation tracking |
| RAG poisoning detection | AML.T0063 | Out of scope (data-layer concern) |
| AI Agent tool invocation abuse | AML.T0052 | Out of scope (agent-layer concern) |
| Denial of service | AML.T0049 | Planned: Redis rate-limiting |

---

## References

- [MITRE ATLAS™ — Adversarial Threat Landscape for AI Systems](https://atlas.mitre.org/)
- [AML.T0051 — LLM Prompt Injection](https://atlas.mitre.org/techniques/AML.T0051)
- [AML.T0051.000 — LLM Prompt Injection: Direct](https://atlas.mitre.org/techniques/AML.T0051.000)
- [AML.T0051.001 — LLM Prompt Injection: Indirect](https://atlas.mitre.org/techniques/AML.T0051.001)
- [AML.T0054 — LLM Jailbreak](https://atlas.mitre.org/techniques/AML.T0054)
- [AML.T0056 — LLM Prompt Obfuscation](https://atlas.mitre.org/techniques/AML.T0056)
- [AML.T0057 — Extract LLM System Prompt](https://atlas.mitre.org/techniques/AML.T0057)
- [AML.T0058 — LLM Data Leakage](https://atlas.mitre.org/techniques/AML.T0058)
- [MITRE ATT&CK® — Enterprise Tactics](https://attack.mitre.org/tactics/enterprise/)

---

*← Back to [Architecture](architecture.md) · [README](../README.md)*
