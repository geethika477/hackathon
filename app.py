import streamlit as st
import re
from urllib.parse import urlparse

# ---------------- UI SETTINGS ----------------
st.set_page_config(page_title="ScamSense AI", page_icon="🛡️", layout="centered")

st.markdown("""
<style>
body {
    background-color: #0e1117;
}
.main {
    background-color: #0e1117;
}
h1, h2, h3, h4 {
    color: #00ffd5;
}
.stTextArea textarea {
    background-color: #1c1f26;
    color: white;
}
.stButton button {
    background-color: #00ffd5;
    color: black;
    font-weight: bold;
    border-radius: 10px;
}
.card {
    background-color: #1c1f26;
    padding: 20px;
    border-radius: 15px;
    margin-top: 20px;
    box-shadow: 0px 0px 15px rgba(0,255,213,0.2);
}
</style>
""", unsafe_allow_html=True)

st.title("🛡️ ScamSense AI")
st.subheader("Detect scams in URLs, messages, emails, OTPs & calls")

# ---------------- SCAM ANALYSIS LOGIC ----------------

def analyze_text(text):
    risk = 0
    reasons = []

    text_lower = text.lower()

    scam_keywords = [
        "urgent", "verify now", "account suspended", "click here",
        "limited time", "free reward", "otp", "win", "congratulations",
        "bank blocked", "update your info", "login immediately",
        "gift card", "wire transfer", "crypto", "refund", "support team",
        "password", "reset now", "security alert"
    ]

    for word in scam_keywords:
        if word in text_lower:
            risk += 0.08
            reasons.append(f"Contains suspicious phrase: '{word}'")

    if "http" in text_lower:
        urls = re.findall(r'(https?://\S+)', text_lower)
        for url in urls:
            parsed = urlparse(url)
            if any(x in parsed.netloc for x in ["bit.ly", "tinyurl", "shorturl"]):
                risk += 0.2
                reasons.append("Uses a URL shortener")

            if "-" in parsed.netloc or parsed.netloc.count('.') > 3:
                risk += 0.15
                reasons.append("URL looks complex or deceptive")

            if not parsed.netloc.endswith((".com", ".org", ".in", ".net", ".edu")):
                risk += 0.15
                reasons.append("Unusual domain extension")

    if re.search(r"\d{6}", text):
        risk += 0.25
        reasons.append("Contains OTP-like 6 digit number")

    if "call" in text_lower and "now" in text_lower:
        risk += 0.1
        reasons.append("Creates urgency")

    risk = min(risk, 1.0)
    return risk, reasons

# ---------------- APP UI ----------------

st.markdown("<div class='card'>", unsafe_allow_html=True)

input_type = st.selectbox("Select Input Type", ["URL", "Email", "Message", "OTP", "Phone Call Text"])

user_input = st.text_area("Paste the content here 👇", height=150)

if st.button("🔍 Analyze for Scam"):
    if user_input.strip() == "":
        st.warning("Please enter something to analyze.")
    else:
        score, reasons = analyze_text(user_input)

        st.markdown("### 🧠 Scam Risk Score")
        st.progress(score)

        if score > 0.7:
            st.error(f"🚨 HIGH RISK — Likely a Scam ({score:.2f})")
        elif score > 0.4:
            st.warning(f"⚠️ MEDIUM RISK — Be Careful ({score:.2f})")
        else:
            st.success(f"✅ LOW RISK — Looks Safe ({score:.2f})")

        if reasons:
            st.markdown("### 🔎 Why this might be risky:")
            for r in reasons:
                st.write("•", r)

st.markdown("</div>", unsafe_allow_html=True)

st.markdown("---")
st.caption("ScamSense AI – Built for AI Buildathon 🚀")
