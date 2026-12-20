import os
import urllib.parse
import streamlit as st
from google import genai

# --- CONFIGURATION ---
st.set_page_config(
    page_title="2026 Care Operations & Staffing Audit",
    page_icon="🏥",
    layout="centered",
)

PRIMARY_REFERRAL_LINK = "https://ontimeits.com/demo?via=home-care"
PRIMARY_REFERRAL_LINK = "https://YOUR_REFERRAL_LINK_HERE"

# Capture incoming referral tag from URL (?ref=AgencyName)
query_params = st.query_params
incoming_ref = query_params.get("ref", "Direct")

# --- HEADER ---
st.title("🏥 Free AI Care Operations & Overtime Leak Audit")
st.markdown(
    "Built for **Home Care Agencies**, **Healthcare Staffing Firms**, and **Adult Care Facilities**. "
    "Find out how much time and payroll you lose every month to manual scheduling, recruiting delays, and attendance gaps."
)

if incoming_ref != "Direct":
    st.info(f"🤝 Referred by partner: **{incoming_ref}**")

st.divider()

# --- STEP 1: INDUSTRY & METRICS ---
st.subheader("1. Select Your Facility or Agency Type")
industry = st.selectbox(
    "Primary Industry",
    [
        "Home Care Agency",
        "Healthcare Staffing Agency",
        "Adult Care Facility (Assisted Living / Memory Care)",
    ],
)

col1, col2 = st.columns(2)
with col1:
    staff_count = st.number_input(
        "Active Caregivers / Nurses / Staff", min_value=5, max_value=5000, value=45, step=5
    )
with col2:
    current_system = st.selectbox(
        "How do you currently manage schedules & payroll?",
        [
            "Spreadsheets / Paper / Manual Calls",
            "Basic Scheduling Software (No Payroll Sync)",
            "Legacy Healthcare Software (Hard to Use)",
            "All-in-One Modern Platform",
        ],
    )

bottleneck = st.multiselect(
    "What are your top 2 operational headaches right now?",
    [
        "Last-minute caregiver/nurse call-offs & open shifts",
        "High overtime costs & unbilled hours",
        "Slow recruiting & credentialing bottlenecks",
        "EVV / Attendance & clock-in compliance errors",
        "Hours wasted matching schedules to payroll",
    ],
    default=["Last-minute caregiver/nurse call-offs & open shifts"],
)

# --- STEP 2: LEAD CAPTURE ---
st.subheader("2. Where Should We Unlock Your Custom Report?")
c1, c2 = st.columns(2)
with c1:
    visitor_name = st.text_input("Your Name", placeholder="e.g., Sarah Jenkins")
with c2:
    agency_name = st.text_input("Agency / Facility Name", placeholder="e.g., CareFirst Home Health")

visitor_email = st.text_input("Work Email", placeholder="sarah@carefirst.com")

# --- STEP 3: GENERATE AI AUDIT ---
if st.button("🚀 Generate My Free AI Operations Audit", type="primary", use_container_width=True):
    if not visitor_name or not agency_name or not visitor_email:
        st.warning("Please enter your name, agency/facility name, and work email to unlock your report.")
    else:
        api_key = os.environ.get("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY", "")
        if not api_key:
            st.error("Admin setup needed: Add GEMINI_API_KEY in Streamlit Secrets.")
        else:
            with st.spinner("Analyzing staffing ratios, overtime leaks, and workflow bottlenecks..."):
                try:
                    client = genai.Client(api_key=api_key)
                    prompt = f"""
                    You are an expert healthcare operations consultant specializing in {industry}.
                    Create a concise, high-impact operational audit for:
                    - Contact: {visitor_name} at {agency_name}
                    - Industry: {industry}
                    - Staff Size: {staff_count} caregivers/nurses
                    - Current Setup: {current_system}
                    - Top Bottlenecks: {', '.join(bottleneck)}

                    Include:
                    1. Estimated Monthly Admin Hours & Overtime Leak (give realistic conservative ranges for {staff_count} staff).
                    2. Top 3 Actionable Fixes tailored specifically to {industry} (mention EVV/attendance, rapid shift filling, and automated payroll sync where relevant).
                    3. A 30-day quick-win roadmap.
                    Keep it punchy, practical, and easy to scan with bullet points.
                    """
                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt,
                    )

                    st.success(f"✅ Custom Audit Ready for {agency_name}!")
                    st.markdown(response.text)

                    st.divider()

                    # --- PRIMARY REFERRAL CTA ---
                    st.subheader("🎯 Ready to Plug These Leaks Automatically?")
                    st.write(
                        f"See how modern {industry} teams automate recruiting, scheduling, attendance, and payroll in one place."
                    )
                    # Appends tracking info to your referral link
                    tracked_link = f"{PRIMARY_REFERRAL_LINK}?utm_source=ai_portal&utm_medium={urllib.parse.quote(industry)}&ref={urllib.parse.quote(incoming_ref)}"
                    st.link_button("👉 Claim Your Free Demo & Custom Setup", tracked_link, type="primary")

                    # --- VIRAL REFERRAL GENERATOR FOR VISITOR ---
                    st.divider()
                    st.subheader("🎁 Know Another Agency Owner or Administrator?")
                    st.write("Share your personal partner link below so they can run their own free AI audit:")
                    base_url = "https://streamlit.app"
                    personal_share_url = f"{base_url}/?ref={urllib.parse.quote(agency_name)}"
                    st.code(personal_share_url, language="text")

                except Exception as e:
                    st.error(f"Could not generate report right now: {e}")
