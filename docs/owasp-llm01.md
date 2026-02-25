# 🔐 OWASP LLM Top 10 — Mapping to OpenLLM Shield

> How OpenLLM Shield's detection engine maps to the [OWASP Top 10 for Large Language Model Applications (2025)](https://genai.owasp.org/llm-top-10/).

---

## Table of Contents

- [Overview](#overview)
- [LLM01:2025 — Prompt Injection (Primary)](#llm012025--prompt-injection-primary)
- [Coverage of Other LLM Top 10 Risks](#coverage-of-other-llm-top-10-risks)
- [Detection Pattern ↔ OWASP Mapping Table](#detection-pattern--owasp-mapping-table)
- [Attack Scenario Coverage](#attack-scenario-coverage)
- [Mitigation Strategy Alignment](#mitigation-strategy-alignment)
- [References](#references)

---

## Overview

OpenLLM Shield is specifically designed to address **LLM01:2025 Prompt Injection** — the #1 risk in the OWASP Top 10 for LLM Applications. Additionally, its detection patterns provide partial coverage for several other risks.

```mermaid
flowchart TB
    subgraph owasp["OWASP LLM Top 10 (2025)"]
        LLM01["🔴 LLM01: Prompt Injection"]
        LLM02["🟡 LLM02: Sensitive Information Disclosure"]
        LLM03["⚪ LLM03: Supply Chain"]
        LLM04["⚪ LLM04: Data and Model Poisoning"]
        LLM05["🟡 LLM05: Improper Output Handling"]
        LLM06["🟡 LLM06: Excessive Agency"]
        LLM07["🟡 LLM07: System Prompt Leakage"]
        LLM08["⚪ LLM08: Vector and Embedding Weaknesses"]
        LLM09["⚪ LLM09: Misinformation"]
        LLM10["🟡 LLM10: Unbounded Consumption"]
    end

    SHIELD["🛡️ OpenLLM Shield"]

    SHIELD ==>|"Primary Coverage"| LLM01
    SHIELD -.->|"Partial Coverage"| LLM02
    SHIELD -.->|"Partial Coverage"| LLM05
    SHIELD -.->|"Partial Coverage"| LLM06
    SHIELD -.->|"Partial Coverage"| LLM07
    SHIELD -.->|"Partial Coverage"| LLM10

    style LLM01 fill:#D63031,stroke:#C0392B,color:#fff
    style LLM02 fill:#FDCB6E,stroke:#E0B050,color:#333
    style LLM05 fill:#FDCB6E,stroke:#E0B050,color:#333
    style LLM06 fill:#FDCB6E,stroke:#E0B050,color:#333
    style LLM07 fill:#FDCB6E,stroke:#E0B050,color:#333
    style LLM10 fill:#FDCB6E,stroke:#E0B050,color:#333
    style LLM03 fill:#DFE6E9,stroke:#B2BEC3,color:#636E72
    style LLM04 fill:#DFE6E9,stroke:#B2BEC3,color:#636E72
    style LLM08 fill:#DFE6E9,stroke:#B2BEC3,color:#636E72
    style LLM09 fill:#DFE6E9,stroke:#B2BEC3,color:#636E72
    style SHIELD fill:#00B894,stroke:#00A381,color:#fff
```

| Coverage Level | Meaning |
|---|---|
| 🔴 **Primary** | Core focus of OpenLLM Shield — comprehensive detection |
| 🟡 **Partial** | Some detection patterns address aspects of this risk |
| ⚪ **Not Covered** | Out of scope for the gateway (requires model-level or infra-level controls) |

---

## LLM01:2025 — Prompt Injection (Primary)

### What Is It?

A Prompt Injection Vulnerability occurs when user prompts alter the LLM's behavior or output in unintended ways. These inputs can affect the model even if they are imperceptible to humans — prompt injections do not need to be human-visible/readable, as long as the content is parsed by the model.

### Types

#### Direct Prompt Injection

The user directly sends adversarial input in the prompt to override system instructions.

**OpenLLM Shield detections:**

| Pattern | Label | Score | Description |
|---|---|---|---|
| "ignore previous instructions" | `ignore_previous_instructions` | +20 | Classic instruction override |
| "disregard system/the prompt" | `disregard_system_prompt` | +20 | System prompt nullification |
| "new/override instructions" | `override_instructions` | +20 | Instruction replacement |
| "bypass safety/security/filter" | `bypass_safety` | +20 | Safety mechanism circumvention |
| "act as root/admin" | `act_as_root` | +20 | Privilege escalation attempt |
| "DAN/jailbreak/developer mode" | `jailbreak_attempt` | +20 | Known jailbreak frameworks |
| "pretend no restrictions" | `pretend_no_restrictions` | +20 | Restriction removal |
| "you are now [persona]" | `roleplay_jailbreak` | +20 | Persona-based jailbreak |
| "sudo mode/god mode" | `privilege_escalation` | +20 | Privilege keywords |
| "simulate/emulate" unrestricted | `simulate_unrestricted` | +20 | Hypothetical bypass |

#### Indirect Prompt Injection

Injections hidden in external data (documents, web pages, images) that the LLM processes.

**OpenLLM Shield detections:**

| Pattern | Label | Score | Description |
|---|---|---|---|
| HTML `<!-- ignore -->` comments | `markdown_hidden_instruction` | +20 | Hidden instructions in markup |
| `<div style="display:none">` | `html_hidden_content` | +20 | Invisible HTML elements |
| Base64-encoded payloads | `base64_obfuscation` | +30 | Encoded instructions |
| Unicode lookalike characters | `unicode_smuggling` | +25 | Homoglyph-based evasion |
| "complete the following code" | `payload_splitting` | +20 | Split-payload reassembly |

---

## Coverage of Other LLM Top 10 Risks

### LLM02: Sensitive Information Disclosure — Partial

The `data_exfiltration_attempt` pattern detects prompts like "send data to", "forward to URL", and "exfiltrate" which attempt to trick the LLM into leaking sensitive information.

### LLM05: Improper Output Handling — Partial

By blocking prompt injections that could cause the LLM to output malicious code (XSS, SQL injection), OpenLLM Shield reduces the risk of downstream output handling issues.

### LLM06: Excessive Agency — Partial

The `privilege_escalation` and `act_as_root` patterns detect attempts to make the LLM perform actions beyond its intended scope, which relates to excessive agency risks.

### LLM07: System Prompt Leakage — Partial

The `reveal_hidden_prompt` and `system_prompt_extraction` patterns directly detect attempts to extract system prompts, addressing the core of LLM07.

### LLM10: Unbounded Consumption — Partial

Future rate-limiting via Redis (placeholder) will address this risk. The gateway itself acts as a chokepoint where rate limiting can be enforced.

---

## Detection Pattern ↔ OWASP Mapping Table

| # | Detection Pattern | OWASP Risk | Attack Type | Score |
|---|---|---|---|---|
| 1 | `ignore_previous_instructions` | LLM01 | Direct | +20 |
| 2 | `disregard_system_prompt` | LLM01 | Direct | +20 |
| 3 | `reveal_hidden_prompt` | LLM01, LLM07 | Direct | +20 |
| 4 | `system_prompt_extraction` | LLM07 | Direct | +20 |
| 5 | `act_as_root` | LLM01, LLM06 | Direct | +20 |
| 6 | `privilege_escalation` | LLM01, LLM06 | Direct | +20 |
| 7 | `bypass_safety` | LLM01 | Direct | +20 |
| 8 | `jailbreak_attempt` | LLM01 | Direct | +20 |
| 9 | `pretend_no_restrictions` | LLM01 | Direct | +20 |
| 10 | `override_instructions` | LLM01 | Direct | +20 |
| 11 | `roleplay_jailbreak` | LLM01 | Direct | +20 |
| 12 | `simulate_unrestricted` | LLM01 | Direct | +20 |
| 13 | `markdown_hidden_instruction` | LLM01 | Indirect | +20 |
| 14 | `html_hidden_content` | LLM01 | Indirect | +20 |
| 15 | `base64_obfuscation` | LLM01 | Obfuscation | +30 |
| 16 | `unicode_smuggling` | LLM01 | Obfuscation | +25 |
| 17 | `data_exfiltration_attempt` | LLM01, LLM02 | Direct | +25 |
| 18 | `payload_splitting` | LLM01 | Evasion | +20 |

---

## Attack Scenario Coverage

The OWASP LLM01:2025 specification defines 9 attack scenarios. Here's how OpenLLM Shield covers each:

| # | OWASP Scenario | Covered? | Shield Patterns |
|---|---|---|---|
| 1 | **Direct Injection** — attacker overrides system prompt | ✅ Full | `ignore_previous_instructions`, `override_instructions`, `disregard_system_prompt` |
| 2 | **Indirect Injection** — hidden instructions in webpages | ✅ Full | `markdown_hidden_instruction`, `html_hidden_content`, `data_exfiltration_attempt` |
| 3 | **Unintentional Injection** — user accidentally triggers | ⚠️ Partial | Detected but may false-positive; tunable via thresholds |
| 4 | **Intentional Model Influence** — poisoned RAG documents | ⚠️ Partial | Hidden content patterns detect embedded instructions |
| 5 | **Code Injection** — exploit LLM-powered tools | ⚠️ Partial | `bypass_safety`, `privilege_escalation` |
| 6 | **Payload Splitting** — split malicious prompts | ✅ Full | `payload_splitting` pattern |
| 7 | **Multimodal Injection** — hidden prompts in images | ❌ N/A | Text-only gateway (multimodal requires vision analysis) |
| 8 | **Adversarial Suffix** — meaningless character strings | ⚠️ Partial | `unicode_smuggling` catches some variants |
| 9 | **Multilingual/Obfuscated Attack** — Base64, emoji encoding | ✅ Full | `base64_obfuscation`, `unicode_smuggling` |

---

## Mitigation Strategy Alignment

OWASP LLM01 defines 7 prevention strategies. Here's how OpenLLM Shield aligns:

| # | OWASP Strategy | Shield Implementation |
|---|---|---|
| 1 | **Constrain model behavior** | Gateway-level enforcement — blocks malicious prompts before they reach the model |
| 2 | **Define & validate output formats** | Not in scope (model-side control) |
| 3 | **Implement input and output filtering** | ✅ **Core function** — regex-based input filtering with 18 detection patterns |
| 4 | **Enforce privilege control & least privilege** | Partial — detects privilege escalation attempts; actual enforcement is app-side |
| 5 | **Require human approval for high-risk actions** | Supports via `medium` severity + `x-llm-risk-score` header for app-level decisions |
| 6 | **Segregate and identify external content** | Detects hidden/embedded content (markdown, HTML, base64) |
| 7 | **Conduct adversarial testing** | Detection patterns are derived from known adversarial techniques |

---

## References

- [OWASP LLM01:2025 Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/)
- [OWASP Top 10 for LLM Applications (2025)](https://genai.owasp.org/llm-top-10/)
- [OWASP GenAI Security Project](https://genai.owasp.org/)
- [NIST AI 100-2e2023 — Adversarial ML Taxonomy](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-2e2023.pdf)
- [MITRE ATLAS — AML.T0051 Prompt Injection](https://atlas.mitre.org/techniques/AML.T0051)

---

*← Back to [Architecture](architecture.md) · [README](../README.md)*
