# 🛡️ Autonomous DevOps & Incident Triage Agent

An intelligent, fault-tolerant DevOps monitoring agent built with Python and **Google Gemini AI**. It continuously tails service logs in real time, diagnoses critical incidents using LLM reasoning with automatic model failover, and enables **Human-in-the-Loop** automated service recovery directly via Telegram interactive buttons.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Mock Service / App] -->|Writes real-time logs| B[(server.log)]
    B -->|Tail -f stream| C[Python Watchdog Agent]
    C -->|Detects ERROR / CRITICAL| D{Gemini AI Triage}
    D -->|Primary| E[gemini-3.5-flash-lite]
    D -->|Failover| F[gemini-2.5-flash-lite]
    E & F --> G[Root Cause & Fix Analysis]
    G -->|Sends alert + Inline Keyboard| H[Telegram Bot API]
    H -->|User clicks Restart| I[Subprocess Recovery]
    I -->|Restarts service| A
```
