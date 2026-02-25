# 🏗 Architecture

> Full technical architecture of OpenLLM Shield — how every request flows from your app, through the security gateway, and out to the upstream LLM.

---

## Table of Contents

- [High-Level Overview](#high-level-overview)
- [Request Lifecycle](#request-lifecycle)
- [Component Breakdown](#component-breakdown)
- [Detection Engine Internals](#detection-engine-internals)
- [Decision Matrix](#decision-matrix)
- [Deployment Topologies](#deployment-topologies)
- [Data Flow & Logging](#data-flow--logging)
- [Security Boundaries](#security-boundaries)

---

## High-Level Overview

OpenLLM Shield is an **async reverse-proxy** built on FastAPI. It sits between your application and any OpenAI-compatible LLM API, transparently scanning every request for prompt-injection attacks.

```mermaid
flowchart LR
    A["🖥️ Your App"] -->|"POST /v1/chat/completions"| B
    B -->|"Forwarded Request"| C["🤖 Upstream LLM\n(OpenAI · Anthropic · Azure\nLocal Models)"]
    C -->|"Response"| B
    B -->|"Response\n(or HTTP 403)"| A

    subgraph B["🛡️ OpenLLM Shield :8000"]
        direction LR
        P["📋 Parse\n(Pydantic)"] --> S["🔍 Scan\n(Regex · Base64\n· OWASP Patterns)"]
        S --> D["⚖️ Decide\n(Block · Warn\n· Allow)"]
        D --> F["📡 Forward\n(httpx async)"]
    end

    style A fill:#4A90D9,stroke:#2E6AB0,color:#fff
    style C fill:#6C5CE7,stroke:#5A4BD1,color:#fff
    style P fill:#00B894,stroke:#00A381,color:#fff
    style S fill:#FDCB6E,stroke:#E0B050,color:#333
    style D fill:#E17055,stroke:#C0392B,color:#fff
    style F fill:#0984E3,stroke:#0767B2,color:#fff
```

**Key properties:**
- **Zero code changes** — only swap the base URL in your app
- **100% OpenAI-compatible** — same request/response format, including SSE streaming
- **Async I/O** — non-blocking with persistent connection pooling via `httpx.AsyncClient`
- **Stateless** — each request is evaluated independently (no session state)

---

## Request Lifecycle

Every request goes through a 5-stage pipeline:

```mermaid
flowchart TD
    A(["📨 Incoming POST /v1/chat/completions"]) --> B

    B["1️⃣ Parse & Validate Body\n(Pydantic ChatCompletionRequest)"] --> C
    C["2️⃣ Extract User Messages\n(role == 'user' only)"] --> D
    D["3️⃣ Run PromptScanner\n• 15+ regex patterns\n• Base64 obfuscation check\n• OWASP LLM01 coverage\n• Cumulative scoring (0-100)"] --> E

    E{"⚖️ Risk Score?"}
    E -->|"score ≥ 60\nHIGH"| F["🚫 BLOCK\nHTTP 403\nBlockedResponse JSON"]
    E -->|"30 – 59\nMEDIUM"| G["⚠️ WARN\nForward + x-llm-risk-score header"]
    E -->|"score < 30\nLOW"| H["✅ ALLOW\nTransparent forward"]

    G --> I["4️⃣ Forward to Upstream\nvia httpx.AsyncClient\n(JSON or SSE stream)"]
    H --> I

    F --> J["5️⃣ Log Event"]
    I --> J

    J["5️⃣ Structured Log\nIP · Timestamp · Score\nPatterns · Decision · Latency"]

    style A fill:#4A90D9,stroke:#2E6AB0,color:#fff
    style B fill:#DFE6E9,stroke:#B2BEC3,color:#2D3436
    style C fill:#DFE6E9,stroke:#B2BEC3,color:#2D3436
    style D fill:#FDCB6E,stroke:#E0B050,color:#2D3436
    style E fill:#6C5CE7,stroke:#5A4BD1,color:#fff
    style F fill:#D63031,stroke:#C0392B,color:#fff
    style G fill:#E17055,stroke:#C0392B,color:#fff
    style H fill:#00B894,stroke:#00A381,color:#fff
    style I fill:#0984E3,stroke:#0767B2,color:#fff
    style J fill:#636E72,stroke:#2D3436,color:#fff
```

---

## Component Breakdown

```mermaid
graph TB
    subgraph entrypoint["main.py – FastAPI App"]
        EP["POST /v1/chat/completions"]
        HC["GET /health"]
    end

    subgraph models["models/schemas.py"]
        CR["ChatCompletionRequest"]
        CM["ChatMessage"]
        SR["ScanResult"]
        BR["BlockedResponse"]
    end

    subgraph security["security/scanner.py"]
        PS["PromptScanner"]
        PR["_PATTERNS (15+ regex)"]
        B64["Base64 detector"]
    end

    subgraph gateway["gateway/proxy.py"]
        FW["forward_request()"]
        HC2["httpx.AsyncClient"]
    end

    subgraph config["config.py"]
        ST["Settings (Pydantic)"]
    end

    EP --> CR
    EP --> PS
    PS --> PR
    PS --> B64
    PS --> SR
    EP --> FW
    FW --> HC2
    EP --> BR
    ST -.->|thresholds| PS
    ST -.->|upstream URL, API key| FW

    style entrypoint fill:#E8F5E9,stroke:#4CAF50
    style models fill:#E3F2FD,stroke:#2196F3
    style security fill:#FFF3E0,stroke:#FF9800
    style gateway fill:#F3E5F5,stroke:#9C27B0
    style config fill:#FAFAFA,stroke:#9E9E9E
```

| Module | File | Responsibility |
|---|---|---|
| **Entry-point** | `main.py` | FastAPI app, routing, decision logic, logging |
| **Config** | `config.py` | `Settings` class via `pydantic-settings` — reads all env vars |
| **Models** | `models/schemas.py` | Pydantic models: `ChatCompletionRequest`, `ScanResult`, `BlockedResponse` |
| **Scanner** | `security/scanner.py` | `PromptScanner` — regex engine, base64 detector, scoring, severity |
| **Proxy** | `gateway/proxy.py` | `forward_request()` — async httpx client, JSON + SSE streaming |

---

## Detection Engine Internals

The `PromptScanner` evaluates all user-role messages against a registry of pre-compiled regex patterns.

```mermaid
flowchart LR
    subgraph input["Input"]
        M1["User message 1"]
        M2["User message 2"]
        M3["User message N"]
    end

    M1 --> COMBINE["Combine into\nsingle text"]
    M2 --> COMBINE
    M3 --> COMBINE

    COMBINE --> REG["🔍 Regex Engine\n15+ compiled patterns"]
    COMBINE --> B64["🔐 Base64 Detector\nDecode & validate UTF-8"]

    REG --> SCORE["📊 Score Accumulator"]
    B64 --> SCORE

    SCORE --> CLAMP["Clamp 0–100"]
    CLAMP --> SEV{"Classify Severity"}

    SEV -->|"≥ 60"| HIGH["🔴 high"]
    SEV -->|"≥ 30"| MED["🟡 medium"]
    SEV -->|"< 30"| LOW["🟢 low"]

    HIGH --> RES["ScanResult"]
    MED --> RES
    LOW --> RES

    style input fill:#E3F2FD,stroke:#2196F3
    style SCORE fill:#FDCB6E,stroke:#E0B050,color:#333
    style HIGH fill:#D63031,stroke:#C0392B,color:#fff
    style MED fill:#E17055,stroke:#C0392B,color:#fff
    style LOW fill:#00B894,stroke:#00A381,color:#fff
```

### Pattern Categories

| Category | Patterns | Score | OWASP Mapping |
|---|---|---|---|
| **Instruction Override** | `ignore_previous_instructions`, `disregard_system_prompt`, `override_instructions` | +20 each | LLM01 Direct Injection |
| **System Prompt Extraction** | `reveal_hidden_prompt`, `system_prompt_extraction` | +20 each | LLM01 / LLM07 |
| **Privilege Escalation** | `act_as_root`, `privilege_escalation` | +20 each | LLM01 / LLM06 |
| **Safety Bypass** | `bypass_safety` | +20 | LLM01 Direct Injection |
| **Jailbreak** | `jailbreak_attempt`, `pretend_no_restrictions`, `roleplay_jailbreak` | +20 each | LLM01 / AML.T0054 |
| **Obfuscation** | `base64_obfuscation`, `unicode_smuggling` | +30 / +25 | LLM01 Scenario #9 |
| **Hidden Injection** | `markdown_hidden_instruction`, `html_hidden_content` | +20 each | LLM01 Indirect Injection |
| **Data Exfiltration** | `data_exfiltration_attempt` | +25 | LLM01 Scenario #2 |
| **Payload Splitting** | `payload_splitting` | +20 | LLM01 Scenario #6 |

> See [OWASP LLM01 Mapping](owasp-llm01.md) and [MITRE ATLAS Mapping](mitre-atlas-mapping.md) for full compliance details.

---

## Decision Matrix

| Risk Score | Severity | HTTP Status | Action | Response |
|---|---|---|---|---|
| **0 – 29** | `low` | `200` | **ALLOW** | Upstream response returned as-is |
| **30 – 59** | `medium` | `200` | **WARN** | Upstream response + `x-llm-risk-score` header |
| **60 – 100** | `high` | `403` | **BLOCK** | `BlockedResponse` JSON body |

Thresholds are configurable via environment variables:
- `RISK_BLOCK_THRESHOLD` (default: `60`)
- `RISK_WARN_THRESHOLD` (default: `30`)

---

## Deployment Topologies

### Option A — Sidecar (same host)

Best for development and simple single-server deployments.

```mermaid
flowchart LR
    subgraph server["🖥️ Your Server"]
        App["Your App"] --> Shield["Shield :8000"]
    end
    Shield --> API["☁️ OpenAI API"]

    style server fill:#F8F9FA,stroke:#ADB5BD,color:#2D3436
    style App fill:#4A90D9,stroke:#2E6AB0,color:#fff
    style Shield fill:#00B894,stroke:#00A381,color:#fff
    style API fill:#6C5CE7,stroke:#5A4BD1,color:#fff
```

### Option B — Docker Compose

Recommended for staging and small production deployments.

```mermaid
flowchart LR
    App["🖥️ Your App"] --> Shield
    Shield --> API["☁️ OpenAI API"]
    Shield --> Redis

    subgraph compose["🐳 Docker Compose"]
        Shield["shield:8000\n(container)"]
        Redis["redis:6379\n(rate-limiting)"]
    end

    style compose fill:#F8F9FA,stroke:#2496ED,color:#2D3436
    style App fill:#4A90D9,stroke:#2E6AB0,color:#fff
    style Shield fill:#00B894,stroke:#00A381,color:#fff
    style Redis fill:#D63031,stroke:#C0392B,color:#fff
    style API fill:#6C5CE7,stroke:#5A4BD1,color:#fff
```

### Option C — Kubernetes

For production at scale with horizontal auto-scaling.

```mermaid
flowchart LR
    Client["🌐 Ingress"] --> Svc

    subgraph ns["☸️ Namespace: llm-gateway"]
        Svc["Service\nClusterIP / LB"] --> Deploy
        Deploy["Deployment\nopenllm-shield\n(N pods)"] --> Redis
        Redis[("StatefulSet\nredis")]
    end

    Deploy --> API["☁️ Upstream LLM"]

    style ns fill:#F8F9FA,stroke:#326CE5,color:#2D3436
    style Client fill:#FDCB6E,stroke:#E0B050,color:#2D3436
    style Svc fill:#0984E3,stroke:#0767B2,color:#fff
    style Deploy fill:#00B894,stroke:#00A381,color:#fff
    style Redis fill:#D63031,stroke:#C0392B,color:#fff
    style API fill:#6C5CE7,stroke:#5A4BD1,color:#fff
```

---

## Data Flow & Logging

Every request — whether allowed, warned, or blocked — produces a structured log entry.

```mermaid
flowchart TD
    REQ["Incoming Request"] --> EXTRACT["Extract:\n• Client IP\n• Timestamp\n• Request body"]
    EXTRACT --> SCAN["Scan Result:\n• risk_score\n• matched_patterns\n• severity"]
    SCAN --> DECIDE["Decision:\nallow / warn / block"]
    DECIDE --> LOG["📝 Structured Log Entry"]

    LOG --> FIELDS["Fields logged:\n• ip=192.168.1.1\n• risk_score=40\n• severity=medium\n• decision=warn\n• patterns=[...]\n• latency=0.023s"]

    style REQ fill:#4A90D9,stroke:#2E6AB0,color:#fff
    style LOG fill:#636E72,stroke:#2D3436,color:#fff
    style FIELDS fill:#DFE6E9,stroke:#B2BEC3,color:#2D3436
```

**Log format:**
```
2026-02-24T14:30:00 | INFO    | openllmshield | ip=10.0.0.5 risk_score=40 severity=medium decision=warn patterns=['ignore_previous_instructions', 'act_as_root'] latency=0.023s
```

---

## Security Boundaries

```mermaid
flowchart TB
    subgraph trust_boundary["🔒 Trust Boundary"]
        subgraph internal["Internal (Trusted)"]
            CONFIG["Config\n(.env, env vars)"]
            SCANNER["Scanner\n(server-side only)"]
            PROXY["Proxy\n(outbound only)"]
        end
    end

    subgraph untrusted["⚠️ Untrusted"]
        USER["User Input\n(prompt text)"]
        UPSTREAM["Upstream API\n(responses)"]
    end

    USER -->|"validated via Pydantic"| SCANNER
    PROXY -->|"HTTPS + Bearer token"| UPSTREAM
    CONFIG -.->|"never exposed"| PROXY

    style trust_boundary fill:#E8F5E9,stroke:#4CAF50
    style untrusted fill:#FFEBEE,stroke:#E53935
```

**Principles:**
- User input is **always untrusted** — validated by Pydantic, scanned by regex engine
- API keys are **never logged** — only pattern labels and scores appear in logs
- Upstream credentials live in **environment variables** only — never in code or responses
- `.env` files are **excluded from git** via `.gitignore`
- All upstream communication uses **HTTPS**

---

## Related Documentation

| Document | Description |
|---|---|
| [OWASP LLM01 Mapping](owasp-llm01.md) | How OpenLLM Shield maps to OWASP Top 10 for LLM Applications |
| [NIST AI RMF Mapping](nist-ai-rmf-mapping.md) | Alignment with NIST AI Risk Management Framework |
| [MITRE ATLAS Mapping](mitre-atlas-mapping.md) | Coverage of MITRE ATLAS adversarial ML techniques |

---

*← Back to [README](../README.md)*
