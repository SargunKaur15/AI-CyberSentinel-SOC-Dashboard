# AI CyberSentinel SOC Dashboard

An AI-assisted Security Operations Center (SOC) dashboard that simulates Level-1 analyst
alert triage. Paste a SIEM alert or raw log, and the app extracts Indicators of Compromise
(IOCs), generates a structured triage summary with a severity rating, and produces a
downloadable incident report.

> Educational project. Runs on **simulated / sample security event data**, not production logs.

## Features

- **Alert triage** across sample phishing, brute-force, malware, and PowerShell alerts
- **IOC extraction** — IPs, URLs, and file hashes (MD5 / SHA-1 / SHA-256) via regex
- **AI triage summary** — structured JSON output: summary, severity, reason, recommended actions
- **Offline mode** — deterministic rule-based triage when no API key is set (no external calls)
- **Severity badge** — Critical / High / Medium / Low
- **Incident reports** — generate, download (TXT/JSON), and keep a session history

## Tech stack

Python · Streamlit · OpenAI API (optional) · Regex-based IOC parsing

## Getting started

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. (Optional) add an API key for live AI mode
cp .env.example .env      # then edit .env and paste your key

# 3. Run
streamlit run app.py
```

If no `OPENAI_API_KEY` is set, or "Offline AI Mode" is enabled in the sidebar,
the app runs fully offline using rule-based triage.

## How it works

1. **Input** — user pastes an alert/log (or picks a bundled sample).
2. **IOC extraction** (`ioc_extractor.py`) — regex pulls IPs, URLs, and hashes.
3. **Triage** — AI (or offline rules) returns a structured JSON verdict with severity
   and recommended containment actions.
4. **Report** — findings are compiled into a downloadable incident report and saved to history.

## Security note

The `.env` file holding your API key is git-ignored and must never be committed.
Use `.env.example` as the template.

## Author

Sargun Kaur — [LinkedIn](https://www.linkedin.com/in/sargun-kaur-587023264/) · [GitHub](https://github.com/SargunKaur15)
