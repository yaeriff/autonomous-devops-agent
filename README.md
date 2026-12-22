# 🛡️ Autonomous DevOps & Incident Triage Agent

An intelligent, fault-tolerant DevOps monitoring agent built with Python and **Google Gemini AI**. It continuously tails service logs in real time, diagnoses critical incidents using LLM reasoning with automatic model failover, and enables **Human-in-the-Loop** automated service recovery directly via Telegram interactive buttons.

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    A[Mock Service / App] -->|Writes real-time logs| B[(server.log)]
    B -->|Tail -f stream| C[Python Watchdog Agent]
    C -->|Detects ERROR / CRITICAL| D{Gemini AI Triage}
    D -->|Primary: gemini-3.5-flash-lite| E[Root Cause & Fix Analysis]
    D -.->|Failover: gemini-2.5-flash-lite| E
    E -->|Sends alert + Inline Keyboard| F[Telegram Bot API]
    F -->|User clicks 'Restart'| G[Subprocess Recovery Tool]
    G -->|Restarts service| A
```
