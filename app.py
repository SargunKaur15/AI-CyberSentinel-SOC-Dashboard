import streamlit as st
from dotenv import load_dotenv
load_dotenv()

import os, json
from datetime import datetime
from openai import OpenAI
from openai import RateLimitError, AuthenticationError, APIConnectionError
from ioc_extractor import extract_iocs

st.set_page_config(page_title="AI SOC Dashboard", page_icon="🛡️", layout="wide")

# =======================
# CSS (Image-like Dashboard)
# =======================
st.markdown("""
<style>

/* Background */
.stApp {
    background:
        radial-gradient(circle at 15% 20%, rgba(0,255,255,0.12), transparent 42%),
        radial-gradient(circle at 85% 10%, rgba(255,0,255,0.10), transparent 45%),
        linear-gradient(180deg, #050814 0%, #091024 55%, #050814 100%);
    color: white;
    font-family: 'Segoe UI', sans-serif;
}

/* Remove default padding */
.block-container { padding-top: 1.0rem; }

/* Header neon */
.hero {
    padding: 18px 22px;
    border-radius: 22px;
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.12);
    box-shadow: 0 16px 60px rgba(0,0,0,0.55);
    position: relative;
    overflow: hidden;
    margin-bottom: 14px;
}
.hero:before {
    content: "";
    position: absolute;
    top: -80px; left: -100px;
    width: 340px; height: 340px;
    background: radial-gradient(circle, rgba(0,255,255,0.38), transparent 62%);
    filter: blur(6px);
    animation: glowMove 6s ease-in-out infinite;
}
.hero:after {
    content: "";
    position: absolute;
    bottom: -100px; right: -120px;
    width: 380px; height: 380px;
    background: radial-gradient(circle, rgba(255,0,255,0.28), transparent 65%);
    filter: blur(6px);
    animation: glowMove2 7s ease-in-out infinite;
}
@keyframes glowMove {
    0%,100%{ transform: translate(0px,0px); }
    50%{ transform: translate(60px, 40px); }
}
@keyframes glowMove2 {
    0%,100%{ transform: translate(0px,0px); }
    50%{ transform: translate(-60px, -40px); }
}

.title {
    font-size: 2.2rem;
    font-weight: 900;
    letter-spacing: 0.6px;
    margin: 0;
    text-align:center;
}
.subtitle {
    text-align:center;
    color: rgba(255,255,255,0.75);
    font-size: 1.05rem;
    margin-top: 6px;
}

/* Glass cards */
.card {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 18px;
    padding: 14px 16px;
    box-shadow: 0 14px 40px rgba(0,0,0,0.35);
}

/* Buttons */
div.stButton > button {
    border-radius: 14px !important;
    padding: 10px 16px !important;
    font-weight: 800 !important;
    border: 1px solid rgba(255,255,255,0.16) !important;
    background: linear-gradient(135deg, rgba(0,255,255,0.22), rgba(255,0,255,0.14)) !important;
    color: white !important;
    transition: 0.2s ease-in-out;
}
div.stButton > button:hover {
    transform: translateY(-1px);
    border: 1px solid rgba(255,255,255,0.25) !important;
    box-shadow: 0 14px 44px rgba(0,255,255,0.10);
}

/* inputs */
textarea {
    border-radius: 14px !important;
    background: rgba(10, 16, 30, 0.75) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    color: white !important;
}
div[data-baseweb="select"] > div {
    background: rgba(10, 16, 30, 0.70) !important;
    border-radius: 14px !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    color: white !important;
}

/* code blocks */
pre {
    border-radius: 14px !important;
    background: rgba(0,0,0,0.45) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    padding: 14px !important;
    font-size: 0.92rem !important;
}

/* badge */
.badge {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    padding: 10px 16px;
    border-radius: 999px;
    font-weight: 900;
    letter-spacing: 0.8px;
    border: 1px solid rgba(255,255,255,0.18);
    box-shadow: 0 12px 28px rgba(0,0,0,0.25);
    margin-top: 10px;
}
.badge.high { background: rgba(255, 110, 0, 0.25); }
.badge.critical { background: rgba(255, 0, 70, 0.25); }
.badge.medium { background: rgba(255, 215, 0, 0.18); }
.badge.low { background: rgba(0, 255, 120, 0.14); }

.small-muted { color: rgba(255,255,255,0.70); font-size: 0.95rem; }

</style>
""", unsafe_allow_html=True)

# =======================
# Sidebar navigation (like image)
# =======================
st.sidebar.markdown("## ☰ Navigation")
page = st.sidebar.radio("", ["Home", "Analyzer", "Reports"], index=1)

st.sidebar.markdown("---")
offline_mode = st.sidebar.checkbox("Offline AI Mode", value=True)
st.sidebar.caption("Tip: Offline mode avoids quota issues.")

# =======================
# Header like image
# =======================
st.markdown("""
<div class="hero">
    <div class="title">AI SOC Dashboard</div>
    <div class="subtitle">SOC Alert Triage • IOC Extraction • AI Summary • Severity Badge • Incident Reports</div>
    <div class="subtitle small-muted">Minor Project (Pro Dashboard Edition) • 2026-ready</div>
</div>
""", unsafe_allow_html=True)

# =======================
# Sample data (for demo)
# =======================
SAMPLE_ALERTS = {
    "Select a sample alert...": "",
    "Phishing Email": """Subject: Urgent - Verify Your Account
From: security-team@micros0ft-support.com
To: victim@gmail.com

Dear user,
Your account will be suspended. Please verify immediately:
http://micros0ft-support-security.com/login
""",
    "Brute Force (4625)": """EventID 4625 Failed Logon
Account Name: admin
Source Network Address: 185.22.11.9
Workstation Name: WIN10-PC
Attempts: 47 in 3 minutes
""",
    "PowerShell Suspicious": """Sysmon EventID 1 - Process Create
Image: C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe
CommandLine: powershell.exe -ExecutionPolicy Bypass -EncodedCommand SQBFAFgA...
Hash: 44d88612fea8a8f36de82e1278abb02f
"""
}

if "reports" not in st.session_state:
    st.session_state.reports = []
if "alert_text" not in st.session_state:
    st.session_state.alert_text = ""

def offline_ai(alert_type: str, alert_text: str, iocs: dict):
    sev = "High" if alert_type in ["Phishing", "Brute Force"] else "Critical"
    return json.dumps({
        "summary": f"{alert_type} alert analyzed. Found {len(iocs.get('urls', []))} URL(s), {len(iocs.get('ips', []))} IP(s), {len(iocs.get('hashes', []))} hash(es).",
        "severity": sev,
        "reason": "Suspicious behavior patterns detected targeting credentials/endpoint.",
        "iocs_found": iocs,
        "recommended_actions": [
            "Alert user & isolate affected endpoint",
            "Block malicious URL/IP on proxy/firewall",
            "Run endpoint scan (EDR/AV)",
            "Reset password and enable MFA",
            "Monitor related logs for lateral movement"
        ]
    }, indent=2)

def severity_badge(sev: str):
    sev_l = (sev or "").lower()
    if sev_l == "critical":
        return '<div class="badge critical">🟥 <span>CRITICAL</span></div>'
    if sev_l == "high":
        return '<div class="badge high">🟧 <span>HIGH</span></div>'
    if sev_l == "medium":
        return '<div class="badge medium">🟨 <span>MEDIUM</span></div>'
    return '<div class="badge low">🟩 <span>LOW</span></div>'

# =======================
# HOME
# =======================
if page == "Home":
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("📌 What this dashboard does")
    st.write("""
    ✅ Paste SOC alert/logs  
    ✅ Extract IOCs (IP/URL/Hash)  
    ✅ AI generates triage JSON  
    ✅ Severity badge  
    ✅ Report download + history
    """)
    st.markdown("</div>", unsafe_allow_html=True)

# =======================
# ANALYZER (Image-like layout)
# =======================
if page == "Analyzer":
    top1, top2, top3 = st.columns([1.1, 1.1, 0.8])
    with top1:
        alert_type = st.selectbox("🧩 Alert Type", ["Phishing", "Brute Force", "Malware", "PowerShell"])
    with top2:
        selected = st.selectbox("🎯 Sample Alerts", list(SAMPLE_ALERTS.keys()))
    with top3:
        if st.button("🧹 Clear"):
            st.session_state.alert_text = ""

    if selected != "Select a sample alert...":
        st.session_state.alert_text = SAMPLE_ALERTS[selected]

    st.session_state.alert_text = st.text_area("📌 Paste SIEM Alert / Logs", height=200, value=st.session_state.alert_text)

    if st.button("🚀 Analyze Alert", use_container_width=True):
        iocs = extract_iocs(st.session_state.alert_text)

        # LAYOUT (left column with 2 cards, right column full triage card)
        left, right = st.columns([1.15, 1.0])

        with left:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader("1️⃣ Extracted IOCs")
            st.code(json.dumps(iocs, indent=2), language="json")
            st.download_button("⬇️ Download IOCs (JSON)", data=json.dumps(iocs, indent=2),
                               file_name="iocs.json", mime="application/json")
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader("3️⃣ Incident Report")
            st.write("Generate & download incident report.")
            st.markdown("</div>", unsafe_allow_html=True)

        with right:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader("2️⃣ AI Triage Result")

            # AI Output
            if offline_mode or not os.getenv("OPENAI_API_KEY"):
                ai_text = offline_ai(alert_type, st.session_state.alert_text, iocs)
            else:
                try:
                    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
                    response = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[
                            {"role": "system", "content": "Return STRICT JSON only with keys: summary,severity,reason,iocs_found,recommended_actions"},
                            {"role": "user", "content": f"Type:{alert_type}\nAlert:\n{st.session_state.alert_text}\nIOCs:{iocs}"}
                        ],
                        temperature=0.2
                    )
                    ai_text = response.choices[0].message.content
                except (RateLimitError, AuthenticationError, APIConnectionError):
                    ai_text = offline_ai(alert_type, st.session_state.alert_text, iocs)

            st.code(ai_text, language="json")

            try:
                sev = json.loads(ai_text).get("severity", "High")
            except:
                sev = "High"

            st.markdown(severity_badge(sev), unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

        # Build report now
        report = f"""
=============================
      INCIDENT REPORT
=============================

Generated On: {datetime.now()}
Alert Type: {alert_type}

--- RAW ALERT/LOGS ---
{st.session_state.alert_text}

--- EXTRACTED IOCs ---
{iocs}

--- AI TRIAGE RESULT ---
{ai_text}
""".strip()

        # Attach to incident report section button
        with left:
            st.download_button("⬇️ Download Report (TXT)", data=report,
                               file_name="incident_report.txt", mime="text/plain",
                               use_container_width=True)

        # save history
        st.session_state.reports.append({
            "time": str(datetime.now()),
            "alert_type": alert_type,
            "severity": sev,
            "report": report
        })

# =======================
# REPORTS
# =======================
if page == "Reports":
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("📂 Reports History")
    if not st.session_state.reports:
        st.info("No reports found. Generate one in Analyzer.")
    else:
        for i, r in enumerate(reversed(st.session_state.reports), 1):
            st.markdown("---")
            st.write(f"**#{i}** | {r['time']} | {r['alert_type']} | Severity: **{r['severity']}**")
            st.download_button(f"⬇️ Download Report #{i}", data=r["report"],
                               file_name=f"incident_report_{i}.txt")
    st.markdown("</div>", unsafe_allow_html=True)
