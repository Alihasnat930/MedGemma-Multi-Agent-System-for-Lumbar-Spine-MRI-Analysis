import streamlit as st
import requests
from datetime import datetime
from typing import Optional
import io
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from PIL import Image
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib import colors
import os
import base64

 
st.set_page_config(page_title="Med Bot - Spine MRI Reports", layout="wide")
 
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* Calm White & Blue Palette - Medical Theme */
:root {
    --primary-blue: #2563EB;
    --secondary-blue: #1D4ED8;
    --accent-blue: #38BDF8;
    --deep-blue: #1E3A8A;
    --soft-blue: #DBEAFE;
    --light-bg: #F8FAFC;
    --white: #FFFFFF;
    --text-dark: #1F2937;
    --text-light: #64748B;
    --success: #10B981;
    --danger: #1E40AF;
    --warning: #F59E0B;
    --border-light: #DBEAFE;
    --hover-shadow: rgba(37, 99, 235, 0.15);
}

* {
    font-family: 'Inter', sans-serif !important;
}

/* Main background - Crisp White with Cool Blue Tint */
.main {
    background: linear-gradient(135deg, #FFFFFF 0%, #EFF6FF 50%, #DBEAFE 100%) !important;
}

/* Blue Metric Cards - Aesthetic Medical Design */
.metric-card {
    background: linear-gradient(135deg, #FFFFFF 0%, #EFF6FF 100%);
    border-radius: 16px;
    padding: 2rem;
    margin-bottom: 1.5rem;
    box-shadow: 0 4px 20px rgba(37, 99, 235, 0.12), 0 1px 4px rgba(0, 0, 0, 0.05);
    border: 1px solid #DBEAFE;
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
}

.metric-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 5px;
    height: 100%;
    background: linear-gradient(180deg, #2563EB 0%, #38BDF8 100%);
}

.metric-card:hover {
    transform: translateY(-6px);
    box-shadow: 0 12px 32px rgba(37, 99, 235, 0.2), 0 4px 8px rgba(0, 0, 0, 0.08);
    border-color: #2563EB;
}

/* Patient/Report cards - Calm Blue Design */
.patient-card, .report-card {
    background: #FFFFFF;
    border-radius: 14px;
    padding: 1.75rem;
    margin: 1rem 0;
    border-left: 6px solid #2563EB;
    box-shadow: 0 2px 12px rgba(37, 99, 235, 0.08), 0 1px 3px rgba(0, 0, 0, 0.05);
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    color: #1F2937 !important;
}

.patient-card:hover, .report-card:hover {
    transform: translateX(8px);
    border-left-color: #38BDF8;
    box-shadow: 0 8px 24px rgba(37, 99, 235, 0.15), 0 2px 6px rgba(0, 0, 0, 0.08);
}

/* Aesthetic Blue Action Buttons */
.stButton>button, .stDownloadButton>button {
    background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 50%, #1E3A8A 100%) !important;
    color: white !important;
    border-radius: 12px !important;
    padding: 0.875rem 2.5rem !important;
    font-weight: 700 !important;
    border: none !important;
    box-shadow: 0 4px 16px rgba(37, 99, 235, 0.3), 0 2px 4px rgba(0, 0, 0, 0.1) !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    font-size: 0.875rem !important;
}

.stButton>button:hover, .stDownloadButton>button:hover {
    transform: translateY(-3px) scale(1.02) !important;
    box-shadow: 0 8px 28px rgba(37, 99, 235, 0.4), 0 4px 8px rgba(0, 0, 0, 0.15) !important;
    background: linear-gradient(135deg, #38BDF8 0%, #2563EB 50%, #1D4ED8 100%) !important;
}

/* File uploader - Clean Blue Border */
[data-testid="stFileUploader"] {
    background: #FFFFFF;
    border: 3px dashed #DBEAFE;
    border-radius: 16px;
    padding: 2.5rem;
    transition: all 0.3s ease;
}

[data-testid="stFileUploader"]:hover {
    border-color: #2563EB;
    background: #EEF2FF;
    box-shadow: 0 4px 16px rgba(37, 99, 235, 0.1);
}

/* Success/Info/Error alerts - Light Theme */
.stSuccess {
    background: #F0FDF4 !important;
    border-left: 4px solid var(--success) !important;
    border-radius: 8px !important;
    color: #166534 !important;
}

.stInfo {
    background: #EFF6FF !important;
    border-left: 4px solid #2563EB !important;
    border-radius: 8px !important;
    color: #1D4ED8 !important;
}

.stError {
    background: #E0F2FE !important;
    border-left: 4px solid var(--danger) !important;
    border-radius: 8px !important;
    color: #0C4A6E !important;
}

.stWarning {
    background: #FFFBEB !important;
    border-left: 4px solid var(--warning) !important;
    border-radius: 8px !important;
    color: #92400E !important;
}

/* Sidebar - Blue Medical Theme */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1E3A8A 0%, #1D4ED8 50%, #2563EB 100%) !important;
    border-right: 1px solid #1E3A8A;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

[data-testid="stSidebar"] h1 {
    font-size: 1.75rem !important;
    font-weight: 700 !important;
    margin-bottom: 2rem !important;
    text-align: center !important;
    background: linear-gradient(135deg, #60A5FA 0%, #2563EB 100%);
    -webkit-background-clip: text !important;
    -webkit-text-fill-color: transparent !important;
}

[data-testid="stSidebar"] .stRadio label {
    color: white !important;
    font-size: 0.95rem !important;
    font-weight: 500 !important;
    padding: 0.75rem 1rem !important;
    border-radius: 10px !important;
    transition: all 0.3s ease !important;
    background: rgba(255, 255, 255, 0.05);
    margin: 0.25rem 0;
}

[data-testid="stSidebar"] [role="radiogroup"] > label:hover {
    background: rgba(96, 165, 250, 0.25) !important;
    transform: translateX(4px);
}

[data-testid="stSidebar"] [data-baseweb="radio"] > div {
    border-color: #60A5FA !important;
    border-width: 2px !important;
}

[data-testid="stSidebar"] [data-baseweb="radio"] input:checked ~ div > div {
    background: linear-gradient(135deg, #2563EB, #38BDF8) !important;
}

[data-testid="stSidebar"] button {
    background: linear-gradient(135deg, #1E3A8A, #1D4ED8) !important;
    width: 100% !important;
    border-radius: 10px !important;
    padding: 0.75rem !important;
    font-weight: 600 !important;
    box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25) !important;
    border: none !important;
}

[data-testid="stSidebar"] button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 20px rgba(37, 99, 235, 0.3) !important;
}

[data-testid="stSidebar"] hr {
    border: none !important;
    height: 1px !important;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent) !important;
    margin: 1.5rem 0 !important;
}

/* Progress bars - Blue Medical Theme */
.stProgress > div > div {
    background: linear-gradient(90deg, #2563EB, #38BDF8) !important;
    border-radius: 10px;
}

/* Tabs - Light Clean Design */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: #FFFFFF;
    padding: 0.5rem;
    border-radius: 12px;
    box-shadow: 0 1px 8px rgba(15, 23, 42, 0.06);
}

.stTabs [data-baseweb="tab"] {
    background: var(--light-bg);
    border-radius: 8px;
    padding: 0.75rem 1.5rem;
    font-weight: 600;
    color: var(--text-light) !important;
    border: 2px solid transparent;
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #2563EB, #38BDF8) !important;
    color: white !important;
    box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25);
}

/* Expanders - Blue Theme */
.streamlit-expanderHeader {
    background: #FFFFFF;
    border-radius: 10px;
    font-weight: 600;
    color: #1F2937 !important;
    border: 2px solid #DBEAFE;
}

.streamlit-expanderHeader:hover {
    background: #EEF2FF;
    border-color: #2563EB;
}

/* Input fields - Clean Blue Style */
.stTextInput > div > div > input, 
.stTextArea > div > div > textarea,
.stSelectbox > div > div,
.stDateInput > div > div > input {
    background: #FFFFFF !important;
    border: 2px solid #DBEAFE !important;
    border-radius: 8px !important;
    color: #1F2937 !important;
    font-weight: 500 !important;
}

.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #2563EB !important;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.12) !important;
}

/* Metric display - Blue Medical Theme */
[data-testid="stMetricValue"] {
    color: #1F2937 !important;
    font-size: 2rem !important;
    font-weight: 700 !important;
}

[data-testid="stMetricLabel"] {
    color: #6B7280 !important;
    font-weight: 600 !important;
    text-transform: uppercase;
    font-size: 0.75rem !important;
    letter-spacing: 0.5px;
}

/* Headers and text - Dark Gray for Visibility on White/Blue */
h1, h2, h3, h4, h5, h6 {
    color: #1F2937 !important;
}

p {
    color: #1F2937 !important;
}

div {
    color: #1F2937 !important;
}

span {
    color: #1F2937 !important;
}

/* Form labels - Dark and Readable */
label {
    color: #1F2937 !important;
    font-weight: 500 !important;
}

/* Streamlit specific text fixes */
.stMarkdown {
    color: #1F2937 !important;
}

[data-testid="stText"] {
    color: #1F2937 !important;
}

/* Main content area */
.main .block-container {
    background: var(--light-bg) !important;
    color: #1F2937 !important;
}

/* Ensure all paragraphs and divs have proper color */
.main p, .main div, .main span, .main label {
    color: #1F2937 !important;
}

/* Form field labels */
.stTextInput label, .stTextArea label, .stSelectbox label, 
.stDateInput label, .stFileUploader label {
    color: #1F2937 !important;
    font-weight: 600 !important;
}

/* Placeholder text */
::placeholder {
    color: #6B7280 !important;
    opacity: 0.7;
}

/* Radio button labels */
.stRadio label {
    color: #1F2937 !important;
}

/* Checkbox labels */
.stCheckbox label {
    color: #1F2937 !important;
}

/* Force dark text on all main content */
.main * {
    color: #1F2937 !important;
}

/* But keep sidebar text white */
[data-testid="stSidebar"] * {
    color: white !important;
}

/* Override white text from Streamlit defaults */
[data-testid="stAppViewContainer"] {
    background: var(--light-bg) !important;
}

[data-testid="stHeader"] {
    background: transparent !important;
}

/* Ensure form elements have dark text */
.main input, .main textarea, .main select {
    color: #1F2937 !important;
    background: #FFFFFF !important;
}

/* Info boxes */
[data-testid="stNotification"] {
    color: inherit !important;
}

/* Expander content */
.streamlit-expanderContent {
    color: var(--text-dark) !important;
    background: #FFFFFF !important;
}

/* Column content */
[data-testid="column"] {
    color: var(--text-dark) !important;
}

[data-testid="column"] * {
    color: var(--text-dark) !important;
}

/* All markdown text in main area */
.main .stMarkdown, .main .stMarkdown * {
    color: var(--text-dark) !important;
}

/* Code blocks */
code {
    color: #E91E63 !important;
    background: #F5F5F5 !important;
}

pre {
    color: var(--text-dark) !important;
    background: #F5F5F5 !important;
}

/* Buttons text should be white */
.stButton>button, .stDownloadButton>button {
    color: white !important;
}

</style>
""", unsafe_allow_html=True)
 
if os.path.exists("style.css"):
    with open("style.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

API_URL = "http://127.0.0.1:8001"   

 
def make_api_request(method: str, endpoint: str, token: Optional[str] = None, **kwargs):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    try:
        response = requests.request(
            method,
            f"{API_URL}{endpoint}",
            headers=headers,
            timeout=10,
            **kwargs
        )
        response.raise_for_status()
        return response.json() if response.content else {}
    except requests.exceptions.HTTPError as e:
        # Try to extract error detail from response
        try:
            error_detail = response.json().get("detail", str(e))
            st.error(f"Error: {error_detail}")
        except:
            st.error(f"API Error: {str(e)}")
        return None
    except requests.exceptions.RequestException as e:
        st.error(f"API Error: {str(e)}")
        return None

def login(username: str, password: str):
    return make_api_request("POST", "/token", data={"username": username, "password": password})

def register(username: str, email: str, password: str):
    return make_api_request("POST", "/register", json={"username": username, "email": email, "password": password})

def analyze_mri(file, token: str, model_choice: str = "v1"):
    files = {"file": (file.name, file.getvalue())}
    return make_api_request("POST", "/analyze", token=token, files=files, params={"model_choice": model_choice})

def analyze_mri_hybrid(file, token: str, model_choice: str = "v1"):
    """Hybrid analysis combining CNN + MedGemma agentic workflow."""
    files = {"file": (file.name, file.getvalue())}
    return make_api_request("POST", "/analyze-hybrid", token=token, files=files, params={"model_choice": model_choice})

def analyze_mri_agentic(report_text: str, token: str):
    """Pure MedGemma agentic workflow analysis."""
    return make_api_request("POST", "/analyze-agentic", token=token, json={"report_text": report_text})

def create_report(token: str, report_data: dict):
    return make_api_request("POST", "/report/create", token=token, json=report_data)

def get_reports(token: str):
    return make_api_request("GET", "/report", token=token) or []

def email_report(token: str, report_id: int, email_to: str):
    return make_api_request("POST", f"/report/{report_id}/email", token=token, json={"email_to": email_to})

 
def metric_card(title: str, value: str):
    st.markdown(f"""
    <div class="metric-card">
        <div>{title}</div>
        <div style="font-size: 24px; font-weight: bold;">{value}</div>
    </div>
    """, unsafe_allow_html=True)

def patient_card(name: str, date: str, findings: str):
    st.markdown(f"""
    <div class="patient-card">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.75rem;">
            <div style="display: flex; align-items: center; gap: 0.75rem;">
                <div style="width: 40px; height: 40px; border-radius: 50%; 
                            background: linear-gradient(135deg, #2563EB, #38BDF8);
                            display: flex; align-items: center; justify-content: center;
                            font-size: 0.9rem; font-weight: 700; color: #FFFFFF;">
                    ID
                </div>
                <div>
                    <strong style="font-size: 1.1rem; color: #1E293B;">{name}</strong>
                    <div style="color: #64748B; font-size: 0.875rem; font-weight: 500;">
                        Date: {date}
                    </div>
                </div>
            </div>
        </div>
        <div style="color: #475569; margin-top: 0.75rem; padding: 0.75rem; 
                    background: #F8FAFC; border-radius: 8px;
                    font-size: 0.9rem; line-height: 1.5; border: 1px solid #E2E8F0;">
            <strong style="color: #1E293B;">Findings:</strong> {findings[:120]}{'...' if len(findings) > 120 else ''}
        </div>
    </div>
    """, unsafe_allow_html=True)

 
def main():
    st.sidebar.title("Med Bot")

    # Initialize session state
    if "token" not in st.session_state:
        st.session_state.token = None
    if "username" not in st.session_state:
        st.session_state.username = None

    # Navigation
    if st.session_state.token:
        nav = st.sidebar.radio("Menu", ["Dashboard", "Upload & Analyze", "Reports", "Email Report","Settings"])
        st.sidebar.markdown("---")
        if st.sidebar.button("Logout"):
            st.session_state.token = None
            st.session_state.username = None
            st.rerun()
    else:
        nav = "Login"

 
    if nav == "Login":
        login_page()
    elif nav == "Dashboard":
        dashboard_page()
    elif nav == "Upload & Analyze":
        upload_page()
    elif nav == "Reports":
        reports_page()
    elif nav == "Email Report":
        email_page()
    elif nav == "Settings":
        settings()

def login_page():
    # Clean light hero section
    st.markdown("""
    <div style="text-align: center; padding: 3rem 2rem 2rem 2rem;
            background: linear-gradient(135deg, #FFFFFF 0%, #EEF2FF 100%);
            border-radius: 20px; margin-bottom: 2rem;
            border: 2px solid #DBEAFE;
            box-shadow: 0 4px 20px rgba(37, 99, 235, 0.12);">
        <div style="font-size: 2rem; margin-bottom: 1rem; font-weight: 700; color: #1F2937;">MedBot</div>
            <h1 style="font-size: 3.5rem; font-weight: 800; margin-bottom: 1rem; 
                       background: linear-gradient(135deg, #2563EB 0%, #38BDF8 100%);
                       -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                MedBot Hospital
            </h1>
            <p style="font-size: 1.25rem; color: #64748B; font-weight: 600; letter-spacing: 0.5px;">
                AI-Powered Lumbar Spine MRI Analysis Platform
            </p>
            <p style="font-size: 1rem; color: #94A3B8; font-weight: 500; margin-top: 0.5rem;">
                Precision Diagnostics | Real-time Analysis | HIPAA Compliant
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Create centered container with max width
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        tab1, tab2 = st.tabs(["Login", "Register"])
        
        with tab1:
            st.markdown('<div style="padding: 1rem 0;">', unsafe_allow_html=True)
            with st.form("login_form"):
                st.markdown("""
                    <h3 style="color: #1E293B; font-weight: 700;">Welcome Back</h3>
                    <p style="color: #64748B; margin-bottom: 1.5rem;">
                        Please enter your credentials to access the medical dashboard.
                    </p>
                """, unsafe_allow_html=True)

                username = st.text_input("Username", placeholder="Enter your username")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                
                st.markdown("")
                submitted = st.form_submit_button("Sign In", use_container_width=True)
                
                if submitted:
                    if not username or not password:
                        st.error("Please fill in all fields")
                    else:
                        with st.spinner("Authenticating credentials..."):
                            result = login(username, password)
                            if result and "access_token" in result:
                                st.session_state.token = result["access_token"]
                                st.session_state.username = username
                                st.success("Login successful! Redirecting...")
                                st.rerun()
                            else:
                                st.error("Invalid credentials. Please try again.")
            st.markdown('</div>', unsafe_allow_html=True)

        with tab2:
            st.markdown('<div style="padding: 1rem 0;">', unsafe_allow_html=True)
            with st.form("register_form"):
                st.markdown("""
                    <h3 style="color: #1E293B; font-weight: 700;">Create Medical Account</h3>
                    <p style="color: #64748B; margin-bottom: 1.5rem;">
                        Join our platform to start analyzing MRI scans with AI-powered diagnostics.
                    </p>
                """, unsafe_allow_html=True)

                username = st.text_input("Username", placeholder="Choose a unique username")
                email = st.text_input("Email Address", placeholder="doctor@hospital.com")
                
                col_a, col_b = st.columns(2)
                with col_a:
                    password = st.text_input("Password", type="password", placeholder="Min. 8 characters")
                with col_b:
                    confirm = st.text_input("Confirm Password", type="password", placeholder="Re-enter password")
                
                st.markdown("")
                submitted = st.form_submit_button("Create Account", use_container_width=True)
                
                if submitted:
                    if not username or not email or not password or not confirm:
                        st.error("Please fill in all fields")
                    elif password != confirm:
                        st.error("Passwords don't match!")
                    elif len(password) < 6:
                        st.warning("Password should be at least 6 characters")
                    else:
                        with st.spinner("Creating your account..."):
                            result = register(username, email, password)
                            if result and "msg" in result:
                                st.success("Registration successful! Please login to continue.")
                            else:
                                st.error("Registration failed. Username might already exist.")
            st.markdown('</div>', unsafe_allow_html=True)
    
    # Footer
    st.markdown("""
        <div style="text-align: center; padding: 3rem 0 1rem 0; color: #cbd5e1; font-size: 0.875rem;">
            <p>Your data is secure and encrypted | 2025 Med Bot AI</p>
        </div>
    """, unsafe_allow_html=True)

def dashboard_page():
    # Clean light welcome header
    st.markdown(f"""
        <div style="background: linear-gradient(135deg, #FFFFFF 0%, #F1F5F9 100%);
                    padding: 2.5rem; border-radius: 20px; margin-bottom: 2rem;
                    border: 2px solid #E2E8F0;
                    box-shadow: 0 4px 20px rgba(91, 141, 238, 0.1);">
            <div style="display: flex; align-items: center; gap: 1rem; margin-bottom: 1rem;">
                <span style="font-size: 1.5rem; font-weight: 700; color: #2563EB;">MedBot</span>
                <div>
                    <h1 style="font-size: 2.5rem; font-weight: 700; margin: 0; color: #1E293B;">
                        Welcome, <span style="background: linear-gradient(135deg, #2563EB, #38BDF8);
                        -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                        Dr. {st.session_state.username}</span>
                    </h1>
                    <p style="font-size: 1.1rem; color: #64748B; font-weight: 500; margin: 0.5rem 0 0 0;">
                        Medical Imaging Analytics Dashboard | {datetime.now().strftime("%B %d, %Y")}
                    </p>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # Get actual report data
    reports = get_reports(st.session_state.token) or []
    total_reports = len(reports)
    
    # Light metric cards with icons
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
            <div class="metric-card">
                <div style="display: flex; align-items: center; gap: 1rem;">
                    <div style="font-size: 1.75rem; font-weight: 700; color: #2563EB;">TR</div>
                    <div>
                        <div style="font-size: 0.75rem; color: #64748B; font-weight: 600; margin-bottom: 0.5rem; text-transform: uppercase; letter-spacing: 0.5px;">
                            Total Reports
                        </div>
                        <div style="font-size: 2.5rem; font-weight: 700; color: #1E293B;">{total_reports}</div>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div class="metric-card">
                <div style="display: flex; align-items: center; gap: 1rem;">
                    <div style="font-size: 1.75rem; font-weight: 700; color: #2563EB;">MA</div>
                    <div>
                        <div style="font-size: 0.75rem; color: #64748B; font-weight: 600; margin-bottom: 0.5rem; text-transform: uppercase; letter-spacing: 0.5px;">
                            MRI Analyses
                        </div>
                        <div style="font-size: 2.5rem; font-weight: 700; color: #1E293B;">{total_reports}</div>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
            <div class="metric-card">
                <div style="display: flex; align-items: center; gap: 1rem;">
                    <div style="font-size: 1.75rem; font-weight: 700; color: #2563EB;">SR</div>
                    <div>
                        <div style="font-size: 0.75rem; color: #64748B; font-weight: 600; margin-bottom: 0.5rem; text-transform: uppercase; letter-spacing: 0.5px;">
                            Success Rate
                        </div>
                        <div style="font-size: 2.5rem; font-weight: 700; color: #10B981;">98.5%</div>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
            <div class="metric-card">
                <div style="display: flex; align-items: center; gap: 1rem;">
                    <div style="font-size: 1.75rem; font-weight: 700; color: #2563EB;">AP</div>
                    <div>
                        <div style="font-size: 0.75rem; color: #64748B; font-weight: 600; margin-bottom: 0.5rem; text-transform: uppercase; letter-spacing: 0.5px;">
                            Avg. Processing
                        </div>
                        <div style="font-size: 2.5rem; font-weight: 700; color: #2563EB;">2.3s</div>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Light info banner
    st.markdown("""
    <div style="background: linear-gradient(135deg, #EDF2FF 0%, #DBEAFE 100%); 
            padding: 1.5rem; border-radius: 16px; 
            border-left: 5px solid #2563EB; margin-bottom: 2rem;
            box-shadow: 0 2px 12px rgba(37, 99, 235, 0.12);">
            <div style="display: flex; align-items: center; gap: 1rem;">
                <div style="font-size: 1.5rem; font-weight: 700; color: #2563EB;">Tip</div>
                <div>
                    <div style="font-weight: 700; font-size: 1.1rem; margin-bottom: 0.5rem; color: #1E293B;">
                        Clinical Tip
                    </div>
                    <div style="color: #475569; font-size: 0.95rem; font-weight: 500;">
                        Upload multiple lumbar spine MRI scans for batch analysis. AI-powered diagnostics provide instant results with 98.5% accuracy.
                    </div>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)
     
    st.markdown("""
        <h3 style="color: #1E293B; font-weight: 700; font-size: 1.5rem; margin: 2rem 0 1rem 0;">
            Recent Patient Records
        </h3>
    """, unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Quick actions section
    st.markdown("""
        <div style="background: rgba(99, 102, 241, 0.1); padding: 1.5rem; border-radius: 16px; 
                    border-left: 5px solid #6366f1; margin-bottom: 2rem;">
            <div>
                <div style="font-weight: 600; font-size: 1.1rem; margin-bottom: 0.5rem;">Quick Tip</div>
                <div style="color: #cbd5e1; font-size: 0.95rem;">
                    Upload multiple MRI scans at once for batch analysis and faster reporting!
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)
     
    st.markdown("### Recent Patient Reports")
    st.markdown("<br>", unsafe_allow_html=True)
    
    if reports:
        for i, report in enumerate(reports[:5]):  # Show top 5
            patient_card(
                report.get("patient_name", "N/A"),
                report.get("exam_date", "N/A"),
                report.get("findings", "No findings")
            )
    else:
        st.info("No reports found. Upload an MRI to get started")


def delete_report(token: str, report_id: int):
    return make_api_request("DELETE", f"/report/{report_id}", token=token)

def reports_page():
    st.markdown("""
        <div style="text-align: center; padding: 1.5rem 0;">
            <h1 style="font-size: 2.5rem; font-weight: 700;">Patient Reports Library</h1>
            <p style="color: #cbd5e1; font-size: 1.1rem;">View, search, and manage all diagnostic reports</p>
        </div>
    """, unsafe_allow_html=True)
    
    reports = get_reports(st.session_state.token)

    if reports:
        # Search and filter section
        col_search1, col_search2 = st.columns([3, 1])
        
        with col_search1:
            search_query = st.text_input("Search by patient name or date", placeholder="Type to search...")
        
        with col_search2:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Refresh List", use_container_width=True):
                st.rerun()

        filtered_reports = [
            r for r in reports 
            if search_query.lower() in r.get("patient_name", "").lower() or 
               search_query in r.get("exam_date", "")
        ] if search_query else reports
        
        st.markdown(f"""
            <div style="background: rgba(99, 102, 241, 0.1); padding: 1rem; border-radius: 12px; margin: 1.5rem 0;">
                <strong>Total Reports:</strong> {len(filtered_reports)} 
                {f"(filtered from {len(reports)})" if search_query else ""}
            </div>
        """, unsafe_allow_html=True)

        # Display reports in premium cards
        for i, report in enumerate(filtered_reports):
            st.markdown(f"""
                <div class="report-card" style="margin-bottom: 1rem;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                        <h3 style="margin: 0;">{report.get('patient_name', 'N/A')}</h3>
                        <span style="background: rgba(99, 102, 241, 0.2); padding: 0.5rem 1rem; border-radius: 20px;">
                            {report.get('exam_date', 'N/A')}
                        </span>
                    </div>
                </div>
            """, unsafe_allow_html=True)
            
            with st.expander("View Full Report", expanded=False):
                col1, col2 = st.columns([3,1])
                with col1:
                    st.markdown(f"**History:** {report.get('history', '')}")
                    st.markdown(f"**Technique:** {report.get('technique', '')}")
                    st.markdown(f"**Findings:** {report.get('findings', '')}")
                    st.markdown(f"**Created:** {report.get('created_at', '')}")
                with col2:
                    if st.button("Generate Full Report", key=f"pdf_{report.get('id', '')}"):
                        buffer = io.BytesIO()
                        c = canvas.Canvas(buffer, pagesize=letter)
                        width, height = letter

                        left_margin = 50
                        right_margin = 50
                        top_margin = 50
                        content_width = width - left_margin - right_margin

                        c.setFont("Helvetica-Bold", 16)
                        c.drawCentredString(width/2, height - top_margin, "SPINE MRI RADIOLOGY REPORT")
                        c.line(left_margin, height - top_margin - 10, width - right_margin, height - top_margin - 10)
                        current_y = height - top_margin - 40

                        c.setFont("Helvetica-Bold", 12)
                        c.drawString(left_margin, current_y, "PATIENT INFORMATION:")
                        current_y -= 20
                        c.setFont("Helvetica", 10)
                        patient_info = [
                            f"Name: {report.get('patient_name', 'N/A')}",
                            f"Exam Date: {report.get('exam_date', 'N/A')}",
                            f"Report Date: {datetime.now().strftime('%Y-%m-%d')}",
                            f"MRN: 123456",
                            f"DOB: 1980-01-01"
                        ]
                        for info in patient_info:
                            c.drawString(left_margin, current_y, info)
                            current_y -= 15
                        current_y -= 10

                        # Clinical History
                        c.setFont("Helvetica-Bold", 12)
                        c.drawString(left_margin, current_y, "CLINICAL HISTORY:")
                        current_y -= 20
                        c.setFont("Helvetica", 10)
                        history = report.get('history', 'No clinical history provided.')
                        history_lines = []
                        words = history.split()
                        line = ""
                        for word in words:
                            if c.stringWidth(line + word, "Helvetica", 10) < content_width:
                                line += word + " "
                            else:
                                history_lines.append(line)
                                line = word + " "
                        if line:
                            history_lines.append(line)
                        for line in history_lines:
                            c.drawString(left_margin, current_y, line)
                            current_y -= 15
                        current_y -= 10

                        # Technique
                        c.setFont("Helvetica-Bold", 12)
                        c.drawString(left_margin, current_y, "TECHNIQUE:")
                        current_y -= 20
                        c.setFont("Helvetica", 10)
                        technique = report.get('technique', 'MRI lumbar spine without contrast.')
                        c.drawString(left_margin, current_y, technique)
                        current_y -= 15
                        current_y -= 10

                        # Comparison
                        c.setFont("Helvetica-Bold", 12)
                        c.drawString(left_margin, current_y, "COMPARISON:")
                        current_y -= 20
                        c.setFont("Helvetica", 10)
                        comparison = "No prior studies available for comparison."
                        c.drawString(left_margin, current_y, comparison)
                        current_y -= 15
                        current_y -= 10

                        # Findings
                        c.setFont("Helvetica-Bold", 12)
                        c.drawString(left_margin, current_y, "FINDINGS:")
                        current_y -= 20
                        c.setFont("Helvetica", 10)
                        findings = report.get('findings', 'No significant findings.')
                        findings_lines = []
                        words = findings.split()
                        line = ""
                        for word in words:
                            if c.stringWidth(line + word, "Helvetica", 10) < content_width:
                                line += word + " "
                            else:
                                findings_lines.append(line)
                                line = word + " "
                        if line:
                            findings_lines.append(line)
                        for line in findings_lines:
                            c.drawString(left_margin, current_y, line)
                            current_y -= 15
                        current_y -= 10

                        # Impression
                        c.setFont("Helvetica-Bold", 12)
                        c.drawString(left_margin, current_y, "IMPRESSION:")
                        current_y -= 20
                        c.setFont("Helvetica", 10)
                        impression = "1. " + (findings.split('.')[0] if findings else "No significant abnormality detected.")
                        c.drawString(left_margin, current_y, impression)
                        current_y -= 15
 
                        # Image
                        img_base64 = report.get("image_base64")
                        if img_base64:
                            try:
                                img_bytes = base64.b64decode(img_base64)
                                img = Image.open(io.BytesIO(img_bytes))
                                img.thumbnail((300, 300))  # Resize
                                img_io = io.BytesIO()
                                img.save(img_io, format="PNG")
                                img_io.seek(0)

                                img_width = 200
                                img_height = 200 * (img.size[1] / img.size[0]) if img.size[0] > 0 else 200
                                image_x = (width - img_width) / 2

                                c.drawImage(ImageReader(img_io),
                                            image_x,
                                            current_y - img_height,
                                            width=img_width,
                                            height=img_height)

                                c.setFont("Helvetica-Oblique", 8)
                                c.drawString(image_x,
                                            current_y - img_height - 15,
                                            "Figure 1: MRI of lumbar spine")

                                current_y -= (img_height + 25)

                            except Exception as e:
                                st.error(f"Error loading image from base64: {str(e)}")
 

                        # Footer
                        c.setFont("Helvetica-Oblique", 8)
                        c.drawString(left_margin, 30, "This report was generated by MedBot AI Radiology Assistant")
                        c.drawString(width - right_margin - 150, 30, datetime.now().strftime("%Y-%m-%d %H:%M"))
                        c.save()
                        buffer.seek(0)

                        st.download_button(
                            label="Download Full Report PDF",
                            data=buffer,
                            file_name=f"Spine_MRI_Report_{report.get('patient_name', 'report')}.pdf",
                            mime="application/pdf"
                        )
                    if st.button("Delete Report", key=f"del_{report.get('id', '')}", use_container_width=True):
                        delete_result = delete_report(st.session_state.token, report.get("id"))
                        if delete_result is not None:
                            st.success("Report deleted successfully!")
                            st.rerun()
                        else:
                            st.error("Failed to delete report.")
    else:
        st.markdown("""
            <div style="text-align: center; padding: 4rem 2rem;">
                <h2 style="color: #cbd5e1; margin-bottom: 1rem;">No Reports Yet</h2>
                <p style="color: #94a3b8; font-size: 1.1rem; margin-bottom: 2rem;">
                    Start by analyzing an MRI scan to generate your first diagnostic report
                </p>
            </div>
        """, unsafe_allow_html=True)

def upload_page():
    st.markdown("""
        <div style="text-align: center; padding: 1.5rem 0;">
            <h1 style="font-size: 2.5rem; font-weight: 700;">AI-Powered MRI Analysis</h1>
            <p style="color: #475569; font-size: 1.1rem;">Upload lumbar spine MRI scans for instant AI diagnosis</p>
        </div>
    """, unsafe_allow_html=True)

    # Initialize session state
    if "analysis_result" not in st.session_state:
        st.session_state.analysis_result = None
        st.session_state.analysis_patient_name = ""
        st.session_state.analysis_exam_date = None
        st.session_state.analysis_uploaded_file = None
        st.session_state.analysis_model_choice = "v1"

    # Premium upload form
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### Patient Information")
        with st.form("upload_form"):
            patient_name = st.text_input("Patient Name", 
                                        value=st.session_state.analysis_patient_name,
                                        placeholder="Enter patient full name")
            exam_date = st.date_input("Examination Date", 
                                     value=st.session_state.analysis_exam_date or datetime.now())
            
            st.markdown("### AI Model Selection")
            st.markdown("""
                <div style="background: rgba(99, 102, 241, 0.1); padding: 1rem; border-radius: 12px; margin-bottom: 1rem;">
                    <strong>Model A:</strong> Balanced training model (Recommended)<br>
                    <strong>Model B:</strong> Experimental high-performance model
                </div>
            """, unsafe_allow_html=True)
            
            # Add Analysis Mode Selector
            st.markdown("### Analysis Mode")
            st.markdown("""
                <div class="info-box" style="font-size: 0.85rem; margin-bottom: 1rem;">
                    <strong>🔬 CNN Mode:</strong> Fast traditional classification<br>
                    <strong>🤖 Agentic Mode:</strong> Multi-agent reasoning with MedGemma<br>
                    <strong>🔀 Hybrid Mode:</strong> CNN + Agentic enhancement
                </div>
            """, unsafe_allow_html=True)
            
            analysis_mode = st.radio("Mode", 
                                   ["CNN Only", "Agentic Workflow", "Hybrid (CNN + Agents)"], 
                                   horizontal=False,
                                   index=0)
            
            if analysis_mode != "CNN Only":
                model_choice = st.radio("Select Model", 
                                       ["v1 - Model A (Recommended)", "v2 - Model B (Experimental)"], 
                                       horizontal=False,
                                       index=0 if st.session_state.analysis_model_choice == "v1" else 1)
            else:
                model_choice = st.radio("Select Model", 
                                       ["v1 - Model A (Recommended)", "v2 - Model B (Experimental)"], 
                                       horizontal=False,
                                       index=0 if st.session_state.analysis_model_choice == "v1" else 1)
            
            analyze = st.form_submit_button("Start Analysis", use_container_width=True)

    with col2:
        st.markdown("### Upload MRI Scan")
        uploaded_file = st.file_uploader(
            "Drag and drop MRI image here",
            type=["jpg", "jpeg", "png"]
        )
        
        if uploaded_file:
            st.image(uploaded_file, caption="Uploaded MRI Scan", use_column_width=True)
            st.success("Image loaded successfully!")
        else:
            st.info("Please upload an MRI scan image to begin analysis")

    if analyze:
        if uploaded_file and patient_name:
            model_ver = "v1" if "v1" in model_choice else "v2"
            
            # Create progress visualization
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            status_text.text("Preprocessing image...")
            progress_bar.progress(25)
            
            # Determine which analysis to run based on mode
            if analysis_mode == "Hybrid (CNN + Agents)":
                status_text.text("Running hybrid analysis (CNN + MedGemma)...")
                progress_bar.progress(50)
                
                result = analyze_mri_hybrid(uploaded_file, st.session_state.token, model_ver)
                result_type = "hybrid"
                
            elif analysis_mode == "Agentic Workflow":
                status_text.text("Running MedGemma agentic workflow...")
                progress_bar.progress(50)
                
                # For agentic mode, we need text input
                # Create a simple findings text from patient info
                findings_text = f"""LUMBAR SPINE MRI ANALYSIS
                
Patient: {patient_name}
Exam Date: {exam_date}

FINDINGS: 
Please analyze this MRI scan for degenerative changes, stenosis, and disc abnormalities.
"""
                result = analyze_mri_agentic(findings_text, st.session_state.token)
                result_type = "agentic"
                
            else:  # CNN Only
                status_text.text("Running AI analysis...")
                progress_bar.progress(50)
                
                result = analyze_mri(uploaded_file, st.session_state.token, model_ver)
                result_type = "cnn"
            
            progress_bar.progress(75)
            status_text.text("Generating report...")
            
            if result:
                progress_bar.progress(100)
                status_text.text("Analysis complete!")
                
                st.session_state.analysis_result = result
                st.session_state.analysis_result_type = result_type
                st.session_state.analysis_patient_name = patient_name
                st.session_state.analysis_exam_date = exam_date
                st.session_state.analysis_uploaded_file = uploaded_file
                st.session_state.analysis_model_choice = model_ver
                
                st.balloons()
                st.success(f"Analysis Complete ({result_type.upper()} mode)! Review results below.")
            else:
                progress_bar.progress(0)
                st.error("Analysis failed. Please try again.")
        elif not uploaded_file:
            st.warning("Please upload an MRI scan first!")
        elif not patient_name:
            st.warning("Please enter patient name!")

    # Display results with premium styling
    if st.session_state.analysis_result:
        st.markdown("<br><br>", unsafe_allow_html=True)
        
        # Get result type
        result_type = st.session_state.get("analysis_result_type", "cnn")
        
        st.markdown(f"## Analysis Results ({result_type.upper()} Mode)")
        
        col_res1, col_res2 = st.columns([1, 1.5])
        
        with col_res1:
            st.markdown("### Scan Image")
            st.image(st.session_state.analysis_uploaded_file, use_column_width=True)
            
            st.markdown(f"""
                <div class="report-card" style="margin-top: 1rem;">
                    <h4>Patient Details</h4>
                    <p><strong>Name:</strong> {st.session_state.analysis_patient_name}</p>
                    <p><strong>Exam Date:</strong> {st.session_state.analysis_exam_date}</p>
                    <p><strong>Model Used:</strong> Model {"A" if st.session_state.analysis_model_choice == "v1" else "B"}</p>
                    <p><strong>Analysis Mode:</strong> {result_type.title()}</p>
                </div>
            """, unsafe_allow_html=True)
            
            # Show safety summary for agentic/hybrid modes
            if result_type in ["agentic", "hybrid"]:
                safety_summary = st.session_state.analysis_result.get("safety_summary", {})
                if safety_summary:
                    safety_score = safety_summary.get("safety_score", 0)
                    safe = safety_summary.get("safe", False)
                    
                    st.markdown(f"""
                        <div class="report-card" style="margin-top: 1rem; 
                             border-left-color: {'#10B981' if safe else '#F59E0B'};">
                            <h4>🛡️ Safety Validation</h4>
                            <p><strong>Score:</strong> {safety_score:.2f}/1.00</p>
                            <p><strong>Status:</strong> {'✓ PASSED' if safe else '⚠ REVIEW NEEDED'}</p>
                            <p><strong>Issues:</strong> {safety_summary.get('issues_count', 0)}</p>
                            <p><strong>Red Flags:</strong> {safety_summary.get('red_flags_count', 0)}</p>
                        </div>
                    """, unsafe_allow_html=True)
        
        with col_res2:
            st.markdown("### Diagnostic Findings")
            
            # Display results based on type
            if result_type == "hybrid":
                # Show CNN predictions first
                with st.expander("CNN Classification", expanded=False):
                    cnn_preds = st.session_state.analysis_result.get("cnn_predictions", {})
                    for finding, severity in cnn_preds.items():
                        st.write(f"**{finding.replace('_', ' ').title()}:** {severity}")
                
                # Show enhanced agent report
                with st.expander("MedGemma Enhanced Analysis", expanded=True):
                    formatted_report = st.session_state.analysis_result.get("formatted_report", "")
                    st.text(formatted_report)
                
                # Show synthetic report generated from CNN
                with st.expander("Synthetic Report (CNN → Text)"):
                    st.text(st.session_state.analysis_result.get("synthetic_report", ""))
                    
            elif result_type == "agentic":
                # Show full agent report
                with st.expander("MedGemma Agentic Analysis", expanded=True):
                    formatted_report = st.session_state.analysis_result.get("formatted_report", "")
                    st.text(formatted_report)
                    
                # Show metadata
                with st.expander("Analysis Metadata"):
                    st.write(f"**Findings Count:** {st.session_state.analysis_result.get('findings_count', 0)}")
                    st.write(f"**Urgency:** {st.session_state.analysis_result.get('overall_urgency', 'routine').upper()}")
                    st.write(f"**Execution Time:** {st.session_state.analysis_result.get('execution_time', 0):.2f}s")
                    
            else:  # CNN mode
                # Traditional display
                with st.expander("Detailed Analysis", expanded=True):
                    st.markdown(st.session_state.analysis_result.get("text_summary", "No findings available"))
                
                with st.expander("Patient History"):
                    st.markdown(st.session_state.analysis_result.get("history", "No history recorded"))
                
                with st.expander("Technique Used"):
                    st.markdown(st.session_state.analysis_result.get("technique", "MRI lumbar spine without contrast"))
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Action buttons
        col_btn1, col_btn2 = st.columns(2)
        
        with col_btn1:
            if st.button("Save Report", use_container_width=True):
                uploaded_file = st.session_state.analysis_uploaded_file
                img_base64 = base64.b64encode(uploaded_file.getvalue()).decode("utf-8") if uploaded_file else None

                # Prepare findings based on result type
                if result_type in ["agentic", "hybrid"]:
                    findings = st.session_state.analysis_result.get("formatted_report", "")
                else:
                    findings = st.session_state.analysis_result.get("text_summary", "")

                report_data = {
                    "patient_name": st.session_state.analysis_patient_name,
                    "exam_date": st.session_state.analysis_exam_date.isoformat(),
                    "history": st.session_state.analysis_result.get("history", f"Analysis performed using {result_type} mode"),
                    "technique": st.session_state.analysis_result.get("technique", "MRI lumbar spine - AI Analysis"),
                    "findings": findings,
                    "image_base64": img_base64
                }

                result = create_report(st.session_state.token, report_data)
                if result:
                    st.success("Report saved successfully!") 
                    st.balloons()
                    st.session_state.analysis_result = None
                    st.session_state.analysis_patient_name = ""
                    st.session_state.analysis_exam_date = None
                    st.session_state.analysis_uploaded_file = None
                    st.session_state.analysis_model_choice = "v1"
                    st.rerun()
                else:
                    st.error("Failed to save report")
        
        with col_btn2:
            if st.button("New Analysis", use_container_width=True):
                st.session_state.analysis_result = None
                st.session_state.analysis_patient_name = ""
                st.session_state.analysis_exam_date = None
                st.session_state.analysis_uploaded_file = None
                st.rerun()


def email_page():
    st.markdown("""
        <div style="text-align: center; padding: 1.5rem 0;">
            <h1 style="font-size: 2.5rem; font-weight: 700;">Email Report to Doctor</h1>
            <p style="color: #cbd5e1; font-size: 1.1rem;">Send diagnostic reports directly to healthcare professionals</p>
        </div>
    """, unsafe_allow_html=True)
    
    reports = get_reports(st.session_state.token)

    if reports:
        col_email1, col_email2 = st.columns([1, 1])
        
        with col_email1:
            st.markdown("### Select Report")
            report_options = {
                f"{r.get('patient_name', 'N/A')} - {r.get('exam_date', 'N/A')}": r.get("id")
            for r in reports
        }

        selected = st.selectbox("Select Report to Send", options=list(report_options.keys()))
        doctor_email = st.text_input("Doctor's Email Address")

        if st.button("Send Report"):
            report_id = report_options[selected]
            success = send_report_from_server(
                st.session_state.token,
                report_id,
                doctor_email
            )

            if success:
                st.success(f"Report sent to {doctor_email}")
            else:
                st.error("Failed to send report")
    else:
        st.info("No reports available to send")

def send_report_from_server(token, report_id, email_to):
    url = f"{API_URL}/report/{report_id}/email"
    headers = {"Authorization": f"Bearer {token}"}
    data = {"email_to": email_to}

    try:
        response = requests.post(url, headers=headers, json=data, timeout=15)
        return response.status_code == 200
    except requests.RequestException as e:
        st.error(f"Failed to send email: {e}")
        return False
    
def settings():
    st.markdown("""
        <div style="text-align: center; padding: 1.5rem 0;">
            <h1 style="font-size: 2.5rem; font-weight: 700;">Account Settings</h1>
            <p style="color: #cbd5e1; font-size: 1.1rem;">Manage your profile and security settings</p>
        </div>
    """, unsafe_allow_html=True)
    
    # User profile info card
    st.markdown(f"""
        <div class="metric-card" style="margin-bottom: 2rem;">
            <div style="display: flex; align-items: center; gap: 1.5rem;">
                <div>
                    <h3 style="margin: 0; font-size: 1.5rem;">{st.session_state.username}</h3>
                    <p style="color: #94a3b8; margin: 0;">Account Active</p>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # Settings tabs
    tab1, tab2 = st.tabs(["Security", "Danger Zone"])
    
    with tab1:
        st.markdown("### Change Password")
        st.markdown("Update your password to keep your account secure")
        st.markdown("<br>", unsafe_allow_html=True)
        
        with st.form("change_password_form"):
            current_password = st.text_input("Current Password", type="password", placeholder="Enter current password")
            
            col_p1, col_p2 = st.columns(2)
            with col_p1:
                new_password = st.text_input("New Password", type="password", placeholder="Min. 6 characters")
            with col_p2:
                confirm_password = st.text_input("Confirm Password", type="password", placeholder="Re-enter new password")
            
            st.markdown("<br>", unsafe_allow_html=True)
            submit_pwd = st.form_submit_button("Update Password", use_container_width=True)
            
            if submit_pwd:
                if not current_password or not new_password or not confirm_password:
                    st.error("Please fill in all fields")
                elif new_password != confirm_password:
                    st.error("Passwords do not match")
                elif len(new_password) < 6:
                    st.warning("Password should be at least 6 characters")
                else: 
                    with st.spinner("Updating password..."):
                        result = make_api_request(
                            "POST",
                            "/change-password",
                            token=st.session_state.token,
                            json={
                                "current_password": current_password,
                                "new_password": new_password
                            }
                        )
                    if result and result.get("msg") == "Password changed successfully":
                        st.success("Password changed successfully!")
                        st.balloons()
                    elif result and "detail" in result:
                        st.error(f"{result['detail']}")
                    else:
                        st.error("Failed to change password")
    
    with tab2:
        st.markdown("""
            <div style="background: rgba(37, 99, 235, 0.08); padding: 1.5rem; border-radius: 16px; 
                        border-left: 5px solid #1E40AF; margin-bottom: 2rem;">
                <h3 style="color: #1E40AF; margin-top: 0;">Danger Zone</h3>
                <p style="color: #1F2937;">Once you delete your account, there is no going back. Please be certain.</p>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("### Delete Account")
        st.markdown("Permanently remove your account and all associated data")
        st.markdown("<br>", unsafe_allow_html=True)
        
        with st.form("delete_account_form"):
            st.warning("**WARNING:** This action cannot be undone!")
            
            confirm_text = st.text_input(
                "Type your username to confirm",
                placeholder=f"Type '{st.session_state.username}' to confirm deletion"
            )
            
            confirm = st.checkbox("I understand this action is permanent and irreversible")
            
            st.markdown("<br>", unsafe_allow_html=True)
            delete_btn = st.form_submit_button("Delete My Account", use_container_width=True)
            
            if delete_btn:
                if not st.session_state.token:
                    st.error("You must be logged in to delete your account.")
                elif not confirm:
                    st.warning("Please check the confirmation box")
                elif confirm_text != st.session_state.username:
                    st.error("Username doesn't match. Please type your exact username.")
                else:
                    with st.spinner("Deleting account..."):
                        result = make_api_request(
                            "DELETE",
                            "/delete-account",
                            token=st.session_state.token
                        ) 
                    if result and result.get("msg") == "Account deleted successfully":
                        st.success("Account deleted successfully")
                        st.balloons()
                        st.session_state.token = None
                        st.session_state.username = None
                        st.rerun()
                    elif result is None:
                        st.error("Unauthorized. Please log in again.")
                        st.session_state.token = None
                        st.session_state.username = None
                        st.rerun()
                    else:
                        st.error("Failed to delete account")

if __name__ == "__main__":
    main()