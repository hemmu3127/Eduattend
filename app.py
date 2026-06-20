"""
app.py
──────────────────────────────────────────────────────────────────
EduAttend: Smart Student Attendance Analysis & Insights System
──────────────────────────────────────────────────────────────────
A full-stack Streamlit dashboard integrating:
  • CSV-based student demographics (CRUD)
  • SQLite/MySQL-backed attendance logs (CRUD + SQL queries)
  • Pandas DataFrame joins and aggregations
  • Matplotlib visualizations (6 chart types)
  • Project Report viewer (all 7 academic sections)

Usage:
    python generate_attendance_data.py   # run once to generate data
    streamlit run app.py
"""

import os
import csv
import sqlite3
import re
import io
import textwrap
from datetime import date, timedelta

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import streamlit as st

# ══════════════════════════════════════════════════════════════════
# CONSTANTS & PATHS
# ══════════════════════════════════════════════════════════════════
CSV_FILE    = "students_demographics.csv"
SQL_FILE    = "attendance_records.sql"
DB_FILE     = "eduattend_local.db"     # SQLite runtime database

GRADES      = ["10-A", "10-B", "11-A", "11-B", "12-A", "12-B"]
SUBJECTS    = ["MATH101", "ENG201", "SCI301", "HIN401", "SST501", "CS601"]
STATUSES    = ["Present", "Absent", "Late"]
TEACHERS    = ["Mrs. Sharma", "Mr. Patel", "Ms. Mehta", "Mr. Iyer", "Mrs. Reddy"]
ABSENT_REASONS = ["Sick Leave", "Family Event", "Medical Appointment", "No Reason Provided", "Emergency", "N/A"]

# ══════════════════════════════════════════════════════════════════
# PAGE CONFIG & GLOBAL STYLES
# ══════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="EduAttend — Student Attendance System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* ── Base & Font ─────────────────────────────────────── */
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* ── Main background ─────────────────────────────────── */
.stApp { background: #0f172a; }

/* ── ALL headings — bright white, always visible ─────── */
h1, h2, h3, h4, h5, h6 {
    color: #ffffff !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 700 !important;
}
h1 { font-size: 2rem !important; }
h2 { font-size: 1.5rem !important; border-bottom: 2px solid rgba(99,102,241,0.4); padding-bottom: 8px; margin-bottom: 16px !important; }
h3 { font-size: 1.2rem !important; color: #c7d2fe !important; }
h4 { font-size: 1rem !important; color: #a5b4fc !important; }

/* ── Streamlit markdown text ─────────────────────────── */
.stMarkdown p, .stMarkdown li, .stMarkdown span {
    color: #cbd5e1 !important;
}

/* ── All general body text ───────────────────────────── */
p, li, span, div {
    color: #cbd5e1;
}

/* ── Streamlit native labels (selectbox, input, etc.) ── */
label, .stTextInput label, .stSelectbox label,
.stNumberInput label, .stDateInput label,
.stRadio label, .stCheckbox label,
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] {
    color: #e2e8f0 !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    letter-spacing: 0.02em;
}

/* ── Tab labels ──────────────────────────────────────── */
[data-baseweb="tab"] p, [data-baseweb="tab"] span {
    color: #94a3b8 !important;
    font-weight: 500 !important;
}
[aria-selected="true"] p, [aria-selected="true"] span {
    color: #ffffff !important;
}

/* ── Streamlit info / warning / error text ───────────── */
.stAlert p { color: #1e293b !important; }

/* ── Expander header ─────────────────────────────────── */
.streamlit-expanderHeader p,
.streamlit-expanderHeader {
    color: #e2e8f0 !important;
    font-weight: 600 !important;
}

/* ── Download button text ────────────────────────────── */
.stDownloadButton button { color: white !important; }

/* ── Table / dataframe text ──────────────────────────── */
.stDataFrame { border-radius: 12px; overflow: hidden; }
[data-testid="stDataFrameResizable"] { color: #e2e8f0 !important; }

/* ── Caption & small text ────────────────────────────── */
.stCaption, .stCaption p { color: #94a3b8 !important; }

/* ── Sidebar ─────────────────────────────────────────── */
[data-testid="stSidebar"] {
    background: linear-gradient(175deg, #0f172a 0%, #1e293b 100%);
    border-right: 1px solid rgba(99,102,241,0.2);
}
[data-testid="stSidebar"] * { color: #e2e8f0 !important; }
[data-testid="stSidebar"] p { color: #cbd5e1 !important; }
[data-testid="stSidebar"] label { color: #94a3b8 !important; font-size: 12px !important; }

/* ── Hero header card ────────────────────────────────── */
.hero-header {
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 40%, #06b6d4 100%);
    border-radius: 20px;
    padding: 32px 40px;
    margin-bottom: 28px;
    box-shadow: 0 20px 60px rgba(99,102,241,0.35);
    position: relative;
    overflow: hidden;
}
.hero-header::before {
    content: '';
    position: absolute;
    top: -50%; right: -10%;
    width: 300px; height: 300px;
    background: rgba(255,255,255,0.05);
    border-radius: 50%;
}
.hero-title {
    font-size: 2.4rem; font-weight: 800;
    color: white !important; margin: 0; line-height: 1.1;
}
.hero-subtitle {
    font-size: 1rem;
    color: rgba(255,255,255,0.85) !important;
    margin-top: 6px;
}

/* ── Section header divider ──────────────────────────── */
.section-header {
    display: flex; align-items: center; gap: 10px;
    font-size: 1.2rem; font-weight: 700;
    color: #ffffff !important;
    margin: 24px 0 16px 0;
    padding: 12px 16px;
    background: linear-gradient(90deg, rgba(99,102,241,0.15) 0%, transparent 100%);
    border-left: 4px solid #6366f1;
    border-radius: 0 10px 10px 0;
}

/* ── Metric cards ────────────────────────────────────── */
.metric-card {
    background: linear-gradient(135deg, rgba(30,41,59,0.9) 0%, rgba(15,23,42,0.95) 100%);
    border: 1px solid rgba(99,102,241,0.25);
    border-radius: 16px;
    padding: 24px 20px;
    text-align: center;
    box-shadow: 0 8px 32px rgba(0,0,0,0.3);
    backdrop-filter: blur(12px);
    transition: transform 0.2s, box-shadow 0.2s;
    margin-bottom: 16px;
}
.metric-card:hover { transform: translateY(-3px); box-shadow: 0 16px 40px rgba(99,102,241,0.2); }
.metric-value { font-size: 2.4rem; font-weight: 800; margin: 4px 0; }
.metric-label {
    font-size: 0.78rem; text-transform: uppercase;
    letter-spacing: 0.08em; color: #94a3b8 !important;
    font-weight: 600;
}
.metric-delta { font-size: 0.82rem; margin-top: 4px; font-weight: 500; color: #64748b; }

/* ── Alert cards ─────────────────────────────────────── */
.alert-danger {
    background: linear-gradient(135deg, rgba(239,68,68,0.15), rgba(220,38,38,0.08));
    border: 1px solid rgba(239,68,68,0.4);
    border-left: 4px solid #ef4444;
    border-radius: 12px; padding: 14px 18px; margin: 8px 0;
    color: #fca5a5 !important; font-size: 0.88rem;
}
.alert-warning {
    background: linear-gradient(135deg, rgba(245,158,11,0.15), rgba(217,119,6,0.08));
    border: 1px solid rgba(245,158,11,0.4);
    border-left: 4px solid #f59e0b;
    border-radius: 12px; padding: 14px 18px; margin: 8px 0;
    color: #fcd34d !important; font-size: 0.88rem;
}
.alert-success {
    background: linear-gradient(135deg, rgba(16,185,129,0.15), rgba(5,150,105,0.08));
    border: 1px solid rgba(16,185,129,0.4);
    border-left: 4px solid #10b981;
    border-radius: 12px; padding: 14px 18px; margin: 8px 0;
    color: #6ee7b7 !important; font-size: 0.88rem;
}

/* ── Tab styling ─────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(30,41,59,0.6);
    border-radius: 12px; padding: 4px;
    border: 1px solid rgba(99,102,241,0.2); gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px; color: #94a3b8;
    font-weight: 500; font-size: 0.9rem; padding: 8px 18px;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: white !important;
}

/* ── Buttons ─────────────────────────────────────────── */
.stButton button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6);
    color: white !important; border: none; border-radius: 10px;
    font-weight: 600; transition: opacity 0.2s, transform 0.1s;
}
.stButton button:hover { opacity: 0.88; transform: translateY(-1px); }

/* ── Input fields ────────────────────────────────────── */
.stTextInput input, .stSelectbox select,
.stNumberInput input, .stDateInput input,
.stTextArea textarea {
    background: rgba(30,41,59,0.8) !important;
    border: 1px solid rgba(99,102,241,0.3) !important;
    border-radius: 8px !important;
    color: #e2e8f0 !important;
}
.stTextArea textarea { color: #e2e8f0 !important; }

/* ── Code block ──────────────────────────────────────── */
.stCodeBlock { border-radius: 10px; }
code { color: #a5f3fc !important; }
pre { background: #0f172a !important; border-radius: 10px; }

/* ── Badge pill ──────────────────────────────────────── */
.badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.04em;
}
.badge-green  { background: rgba(16,185,129,0.2); color: #10b981; border: 1px solid rgba(16,185,129,0.3); }
.badge-red    { background: rgba(239,68,68,0.2);  color: #ef4444; border: 1px solid rgba(239,68,68,0.3); }
.badge-yellow { background: rgba(245,158,11,0.2); color: #f59e0b; border: 1px solid rgba(245,158,11,0.3); }

/* ── Report section blocks ───────────────────────────── */
.report-section {
    background: rgba(30,41,59,0.5);
    border: 1px solid rgba(99,102,241,0.2);
    border-radius: 16px; padding: 28px 32px; margin: 16px 0;
}
.report-section h2, .report-section h3, .report-section h4 {
    color: #ffffff !important;
}
.report-section p, .report-section li {
    color: #94a3b8 !important; line-height: 1.75;
}

/* ── Selectbox: displayed selected value text ─────────── */
[data-baseweb="select"] > div,
[data-baseweb="select"] > div > div,
[data-baseweb="select"] span,
[data-baseweb="select"] div[aria-selected],
.stSelectbox [data-baseweb="select"] div {
    color: #f1f5f9 !important;
    background-color: rgba(30,41,59,0.9) !important;
}

/* ── Selectbox: dropdown open menu background ─────────── */
[data-baseweb="popover"],
[data-baseweb="menu"],
[role="listbox"],
[data-baseweb="popover"] ul,
[data-baseweb="popover"] li {
    background: #1e293b !important;
    border: 1px solid rgba(99,102,241,0.3) !important;
    border-radius: 10px !important;
}

/* ── Selectbox: each dropdown option text ─────────────── */
[role="option"],
[role="option"] span,
[role="option"] div,
[data-baseweb="menu"] li,
[data-baseweb="menu"] li span {
    color: #e2e8f0 !important;
    background: transparent !important;
}

/* ── Selectbox: hovered option ────────────────────────── */
[role="option"]:hover,
[data-baseweb="menu"] li:hover {
    background: rgba(99,102,241,0.2) !important;
    color: #ffffff !important;
}

/* ── Selectbox: currently selected option highlight ──── */
[aria-selected="true"][role="option"] {
    background: rgba(99,102,241,0.3) !important;
    color: #a5b4fc !important;
}

/* ── Number input: typed value text ───────────────────── */
.stNumberInput input,
[data-testid="stNumberInput"] input {
    color: #f1f5f9 !important;
    background: rgba(30,41,59,0.9) !important;
    border: 1px solid rgba(99,102,241,0.35) !important;
    border-radius: 8px !important;
}

/* ── Date input value text ────────────────────────────── */
.stDateInput input,
[data-testid="stDateInput"] input {
    color: #f1f5f9 !important;
    background: rgba(30,41,59,0.9) !important;
}

/* ── Text input typed value ────────────────────────────── */
.stTextInput input,
[data-testid="stTextInput"] input {
    color: #f1f5f9 !important;
    background: rgba(30,41,59,0.9) !important;
}

/* ── Placeholder text ─────────────────────────────────── */
input::placeholder, textarea::placeholder {
    color: #64748b !important;
    opacity: 1 !important;
}

/* ── st.info() tip box ────────────────────────────────── */
.stInfo, [data-testid="stNotification"],
div[data-baseweb="notification"] {
    background: rgba(99,102,241,0.12) !important;
    border: 1px solid rgba(99,102,241,0.35) !important;
    border-left: 4px solid #6366f1 !important;
    border-radius: 10px !important;
}
.stInfo p,
[data-testid="stNotification"] p,
div[data-baseweb="notification"] p,
div[data-baseweb="notification"] span {
    color: #c7d2fe !important;
}

/* ── st.info / st.warning / st.success / st.error ──────  */
div[data-testid="stAlert"] {
    border-radius: 10px !important;
    border-left-width: 4px !important;
}
div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span {
    color: #e2e8f0 !important;
}
/* Info */
div[data-testid="stAlert"][kind="info"] {
    background: rgba(99,102,241,0.1) !important;
    border-color: #6366f1 !important;
}
/* Warning */
div[data-testid="stAlert"][kind="warning"] {
    background: rgba(245,158,11,0.1) !important;
    border-color: #f59e0b !important;
}
/* Error */
div[data-testid="stAlert"][kind="error"] {
    background: rgba(239,68,68,0.1) !important;
    border-color: #ef4444 !important;
}
/* Success */
div[data-testid="stAlert"][kind="success"] {
    background: rgba(16,185,129,0.1) !important;
    border-color: #10b981 !important;
}

/* ── Stepper +/- buttons on number input ─────────────── */
[data-testid="stNumberInput"] button {
    background: rgba(99,102,241,0.2) !important;
    color: #e2e8f0 !important;
    border-color: rgba(99,102,241,0.3) !important;
}

/* ── Tooltip / info icon text ─────────────────────────── */
[data-testid="stTooltipIcon"] { color: #6366f1 !important; }
[role="tooltip"],
[role="tooltip"] p,
[role="tooltip"] span {
    color: #e2e8f0 !important;
    background: #1e293b !important;
    border: 1px solid rgba(99,102,241,0.3) !important;
    border-radius: 8px !important;
}

/* ── Multiselect tags ─────────────────────────────────── */
[data-baseweb="tag"] {
    background: rgba(99,102,241,0.25) !important;
    color: #c7d2fe !important;
}
[data-baseweb="tag"] span { color: #c7d2fe !important; }

/* ── Form submit area ─────────────────────────────────── */
[data-testid="stForm"] {
    border: 1px solid rgba(99,102,241,0.2) !important;
    border-radius: 14px !important;
    padding: 20px !important;
    background: rgba(15,23,42,0.5) !important;
}

/* ── Download button ──────────────────────────────────── */
.stDownloadButton > button {
    background: linear-gradient(135deg, #0f766e, #0891b2) !important;
    color: white !important;
}

/* ── General small text / helper text ────────────────── */
small, .stHelperText, [data-testid="InputInstructions"] {
    color: #64748b !important;
    font-size: 0.78rem !important;
}

/* ── Expander content ─────────────────────────────────── */
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span,
details summary p {
    color: #e2e8f0 !important;
    font-weight: 600 !important;
}
[data-testid="stExpander"] {
    background: rgba(30,41,59,0.4) !important;
    border: 1px solid rgba(99,102,241,0.2) !important;
    border-radius: 10px !important;
}

</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════
# DATA LAYER — CSV
# ══════════════════════════════════════════════════════════════════
def load_students_csv() -> pd.DataFrame:
    """Load student demographics from CSV into a Pandas DataFrame."""
    if not os.path.exists(CSV_FILE):
        st.error(f"❌ `{CSV_FILE}` not found. Please run `generate_attendance_data.py` first.")
        st.stop()
    df = pd.read_csv(CSV_FILE, dtype={"StudentID": int, "GuardianContact": str})
    return df


def save_students_csv(df: pd.DataFrame):
    """Persist the updated DataFrame back to the CSV file."""
    df.to_csv(CSV_FILE, index=False)


# ══════════════════════════════════════════════════════════════════
# DATA LAYER — SQLite (loaded from MySQL .sql file)
# ══════════════════════════════════════════════════════════════════
@st.cache_resource
def get_db_connection():
    """
    Initialise a SQLite database from the MySQL SQL dump.
    SQLite is used as a portable substitute for MySQL; the raw
    attendance_records.sql file remains valid for MySQL import.
    """
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    cursor = conn.cursor()

    # Check if table already seeded
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='attendance_records'")
    if cursor.fetchone() is None:
        _seed_db_from_sql(conn)

    return conn


def _seed_db_from_sql(conn: sqlite3.Connection):
    """Parse INSERT statements from the MySQL dump and load into SQLite."""
    if not os.path.exists(SQL_FILE):
        st.error(f"❌ `{SQL_FILE}` not found. Please run `generate_attendance_data.py` first.")
        st.stop()

    cursor = conn.cursor()
    # Create table (SQLite-compatible version of the MySQL schema)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance_records (
            RecordID    INTEGER PRIMARY KEY AUTOINCREMENT,
            StudentID   INTEGER NOT NULL,
            Date        TEXT NOT NULL,
            Status      TEXT NOT NULL,
            Reason      TEXT DEFAULT 'N/A',
            SubjectCode TEXT,
            MarkedBy    TEXT
        )
    """)

    # Read SQL file and extract INSERT rows
    with open(SQL_FILE, "r", encoding="utf-8") as f:
        sql_content = f.read()

    # Match all INSERT...VALUES blocks
    insert_pattern = re.compile(
        r"INSERT INTO attendance_records.*?VALUES\s*(.*?);",
        re.DOTALL | re.IGNORECASE
    )
    row_pattern = re.compile(
        r"\(\s*(\d+)\s*,\s*(\d+)\s*,\s*'([^']*)'\s*,\s*'([^']*)'\s*,\s*'([^']*)'\s*,\s*'([^']*)'\s*,\s*'([^']*)'\s*\)"
    )

    for insert_match in insert_pattern.finditer(sql_content):
        values_block = insert_match.group(1)
        for row in row_pattern.finditer(values_block):
            cursor.execute(
                "INSERT OR IGNORE INTO attendance_records (RecordID, StudentID, Date, Status, Reason, SubjectCode, MarkedBy) VALUES (?,?,?,?,?,?,?)",
                (int(row.group(1)), int(row.group(2)), row.group(3),
                 row.group(4), row.group(5), row.group(6), row.group(7))
            )
    conn.commit()


def query_db(conn: sqlite3.Connection, sql: str, params=()) -> pd.DataFrame:
    """Execute a SELECT query and return results as a Pandas DataFrame."""
    return pd.read_sql_query(sql, conn, params=params)


def execute_db(conn: sqlite3.Connection, sql: str, params=()):
    """Execute an INSERT / UPDATE / DELETE statement."""
    conn.execute(sql, params)
    conn.commit()


# ══════════════════════════════════════════════════════════════════
# MATPLOTLIB STYLE HELPERS
# ══════════════════════════════════════════════════════════════════
CHART_BG   = "#0f172a"
CHART_GRID = "#1e293b"
CHART_TEXT = "#94a3b8"
PALETTE    = ["#6366f1", "#8b5cf6", "#06b6d4", "#10b981", "#f59e0b", "#ef4444"]

def apply_dark_style(ax, fig):
    """Apply premium dark style to a Matplotlib axes."""
    fig.patch.set_facecolor(CHART_BG)
    ax.set_facecolor(CHART_GRID)
    ax.tick_params(colors=CHART_TEXT, labelsize=9)
    ax.xaxis.label.set_color(CHART_TEXT)
    ax.yaxis.label.set_color(CHART_TEXT)
    ax.title.set_color("#e2e8f0")
    for spine in ax.spines.values():
        spine.set_edgecolor(CHART_GRID)
    ax.grid(True, color="#334155", linewidth=0.5, alpha=0.7)


# ══════════════════════════════════════════════════════════════════
# SIDEBAR NAVIGATION
# ══════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 20px 0 10px 0;">
        <div style="font-size: 2.5rem;">🎓</div>
        <div style="font-size: 1.1rem; font-weight: 800; color: #e2e8f0;">EduAttend</div>
        <div style="font-size: 0.72rem; color: #64748b; letter-spacing: 0.1em; text-transform: uppercase;">Student Analytics System</div>
    </div>
    <hr style="border-color: rgba(99,102,241,0.3); margin: 12px 0;">
    """, unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        ["🏠  Dashboard", "👥  Student Registry", "📋  Attendance Logs",
         "🔍  SQL Workbench", "📊  Analytics & Charts", "📄  Project Report"],
        label_visibility="collapsed"
    )

    st.markdown("<hr style='border-color: rgba(99,102,241,0.2); margin: 20px 0 12px 0;'>", unsafe_allow_html=True)
    st.markdown("""
    <div style="font-size: 0.72rem; color: #475569; text-align:center; padding-bottom: 20px;">
        Academic Year 2024–25<br>
        <span style="color:#6366f1;">●</span> Live SQLite / MySQL Compatible
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════
# LOAD DATA (runs on every page)
# ══════════════════════════════════════════════════════════════════
df_students   = load_students_csv()
conn          = get_db_connection()
df_attendance = query_db(conn, "SELECT * FROM attendance_records ORDER BY Date DESC")

# ── Merged DataFrame (Pandas JOIN of CSV + SQL) ───────────────────
df_merged = pd.merge(df_students, df_attendance, on="StudentID", how="inner")

# Attendance rate per student (join df_merged which has the Status column)
attendance_rate_df = (
    df_merged.groupby("StudentID")
    .apply(lambda g: round(100 * (g["Status"] == "Present").sum() / max(len(g), 1), 1), include_groups=False)
    .reset_index(name="AttendanceRate")
)
df_students_rated = pd.merge(df_students, attendance_rate_df, on="StudentID", how="left")
df_students_rated["AttendanceRate"] = df_students_rated["AttendanceRate"].fillna(0)


# ══════════════════════════════════════════════════════════════════
# PAGE 1 — DASHBOARD (Executive Insights)
# ══════════════════════════════════════════════════════════════════
if page == "🏠  Dashboard":
    st.markdown("""
    <div class="hero-header">
        <div class="hero-title">🎓 EduAttend Dashboard</div>
        <div class="hero-subtitle">Smart Student Attendance Analysis & Insights System — Academic Year 2024–25</div>
    </div>
    """, unsafe_allow_html=True)

    # KPI metrics
    total_students   = len(df_students)
    total_records    = len(df_attendance)
    overall_pct      = round(100 * (df_attendance["Status"] == "Present").sum() / max(total_records, 1), 1)
    total_absent     = (df_attendance["Status"] == "Absent").sum()
    total_late       = (df_attendance["Status"] == "Late").sum()
    chronic_count    = (df_students_rated["AttendanceRate"] < 75).sum()

    c1, c2, c3, c4, c5 = st.columns(5)
    cards = [
        (c1, "👨‍🎓", str(total_students),   "Total Students",       "#6366f1", ""),
        (c2, "✅", f"{overall_pct}%",        "Avg Attendance Rate",   "#10b981", ""),
        (c3, "📋", str(total_records),       "Total Log Entries",    "#06b6d4", ""),
        (c4, "🚫", str(total_absent),        "Total Absences",       "#ef4444", ""),
        (c5, "⚠️", str(chronic_count),       "Chronic Absentees",    "#f59e0b", "<75% rate"),
    ]
    for col, icon, val, label, color, note in cards:
        with col:
            st.markdown(f"""
            <div class="metric-card">
                <div style="font-size:1.8rem;">{icon}</div>
                <div class="metric-value" style="color:{color};">{val}</div>
                <div class="metric-label">{label}</div>
                {"<div class='metric-delta' style='color:#64748b;'>" + note + "</div>" if note else ""}
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    col_left, col_right = st.columns([1.6, 1])

    with col_left:
        st.markdown('<div class="section-header">📈 Class-wise Attendance Rate</div>', unsafe_allow_html=True)
        grade_stats = df_merged.groupby("Grade").apply(
            lambda g: round(100 * (g["Status"] == "Present").sum() / max(len(g), 1), 1), include_groups=False
        ).reset_index(name="Rate").sort_values("Rate", ascending=False)

        fig, ax = plt.subplots(figsize=(7, 3.5))
        bars = ax.bar(grade_stats["Grade"], grade_stats["Rate"],
                      color=PALETTE[:len(grade_stats)], edgecolor="none", width=0.55)
        ax.axhline(75, color="#ef4444", linewidth=1.2, linestyle="--", label="75% threshold", alpha=0.8)
        ax.set_ylim(0, 105)
        ax.set_ylabel("Attendance Rate (%)")
        ax.set_title("Class-wise Attendance Performance", fontsize=12, fontweight="bold", pad=12)
        for bar, rate in zip(bars, grade_stats["Rate"]):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1.5,
                    f"{rate}%", ha="center", va="bottom", fontsize=9, color="#e2e8f0", fontweight="600")
        ax.legend(framealpha=0, labelcolor="#94a3b8", fontsize=9)
        apply_dark_style(ax, fig)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

    with col_right:
        st.markdown('<div class="section-header">🚨 Chronic Absentees</div>', unsafe_allow_html=True)
        chronic_df = df_students_rated[df_students_rated["AttendanceRate"] < 75]\
                        .sort_values("AttendanceRate")[["Name","Grade","AttendanceRate"]]\
                        .head(10)
        if chronic_df.empty:
            st.markdown('<div class="alert-success">✅ No students below 75% attendance!</div>', unsafe_allow_html=True)
        else:
            for _, row in chronic_df.iterrows():
                color = "#ef4444" if row["AttendanceRate"] < 60 else "#f59e0b"
                st.markdown(f"""
                <div class="alert-{'danger' if row['AttendanceRate'] < 60 else 'warning'}">
                    <b>{row['Name']}</b> · {row['Grade']}<br>
                    Attendance: <b style="color:{color}">{row['AttendanceRate']}%</b>
                </div>""", unsafe_allow_html=True)

    # Status distribution donut
    st.markdown('<div class="section-header">📊 Attendance Status Distribution</div>', unsafe_allow_html=True)
    status_counts = df_attendance["Status"].value_counts()
    col_d1, col_d2, col_d3 = st.columns([1, 1.5, 1])
    with col_d2:
        fig2, ax2 = plt.subplots(figsize=(5, 4))
        colors_pie = {"Present": "#10b981", "Absent": "#ef4444", "Late": "#f59e0b"}
        pie_colors = [colors_pie.get(s, "#6366f1") for s in status_counts.index]
        wedges, texts, autotexts = ax2.pie(
            status_counts.values, labels=status_counts.index,
            autopct="%1.1f%%", startangle=90,
            colors=pie_colors, pctdistance=0.8,
            wedgeprops={"edgecolor": CHART_BG, "linewidth": 2.5}
        )
        for t in texts: t.set_color("#94a3b8"); t.set_fontsize(10)
        for at in autotexts: at.set_color("white"); at.set_fontweight("bold"); at.set_fontsize(9)
        centre = plt.Circle((0,0), 0.55, color=CHART_BG)
        ax2.add_patch(centre)
        ax2.set_title("Overall Status Split", fontsize=11, fontweight="bold", color="#e2e8f0", pad=8)
        fig2.patch.set_facecolor(CHART_BG)
        plt.tight_layout()
        st.pyplot(fig2)
        plt.close()


# ══════════════════════════════════════════════════════════════════
# PAGE 2 — STUDENT REGISTRY (CSV CRUD)
# ══════════════════════════════════════════════════════════════════
elif page == "👥  Student Registry":
    st.markdown("""
    <div class="hero-header">
        <div class="hero-title">👥 Student Registry</div>
        <div class="hero-subtitle">Manage student profiles stored in students_demographics.csv</div>
    </div>
    """, unsafe_allow_html=True)

    tab_view, tab_add, tab_edit, tab_delete = st.tabs(
        ["🔍 Search & View", "➕ Add Student", "✏️ Edit Student", "🗑️ Delete Student"]
    )

    # ── SEARCH & VIEW ─────────────────────────────────────────────
    with tab_view:
        col_s1, col_s2, col_s3 = st.columns([2, 1, 1])
        with col_s1:
            search_name = st.text_input("🔎 Search by Name", placeholder="Type student name...")
        with col_s2:
            filter_grade = st.selectbox("Filter by Grade", ["All"] + GRADES)
        with col_s3:
            filter_gender = st.selectbox("Filter by Gender", ["All", "Male", "Female"])

        filtered_df = df_students_rated.copy()
        if search_name:
            filtered_df = filtered_df[filtered_df["Name"].str.contains(search_name, case=False, na=False)]
        if filter_grade != "All":
            filtered_df = filtered_df[filtered_df["Grade"] == filter_grade]
        if filter_gender != "All":
            filtered_df = filtered_df[filtered_df["Gender"] == filter_gender]

        st.markdown(f'<div style="color:#64748b; font-size:0.82rem; margin-bottom:8px;">Showing {len(filtered_df)} of {len(df_students)} students</div>', unsafe_allow_html=True)
        st.dataframe(
            filtered_df.rename(columns={"AttendanceRate": "Rate (%)"}),
            use_container_width=True, height=420,
            column_config={
                "StudentID": st.column_config.NumberColumn("ID", width="small"),
                "Rate (%)": st.column_config.ProgressColumn("Rate (%)", min_value=0, max_value=100, format="%.1f%%"),
            }
        )
        csv_download = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download Filtered CSV", csv_download, "filtered_students.csv", "text/csv")

    # ── ADD STUDENT ───────────────────────────────────────────────
    with tab_add:
        st.markdown('<div class="section-header">➕ Add New Student</div>', unsafe_allow_html=True)
        with st.form("form_add_student"):
            a1, a2 = st.columns(2)
            with a1:
                new_name    = st.text_input("Full Name *", placeholder="e.g. Arjun Sharma")
                new_grade   = st.selectbox("Grade / Class *", GRADES)
                new_city    = st.text_input("City *", placeholder="e.g. Mumbai")
            with a2:
                new_gender  = st.selectbox("Gender *", ["Male", "Female"])
                new_contact = st.text_input("Guardian Contact *", placeholder="10-digit number")
                new_enroll  = st.date_input("Enrollment Date", value=date.today())

            submitted = st.form_submit_button("✅ Add Student", use_container_width=True)
            if submitted:
                if not new_name.strip() or not new_contact.strip():
                    st.error("❌ Name and Guardian Contact are required fields.")
                else:
                    fresh_df   = load_students_csv()
                    new_id     = int(fresh_df["StudentID"].max()) + 1
                    new_row    = {
                        "StudentID": new_id, "Name": new_name.strip(), "Grade": new_grade,
                        "Gender": new_gender, "City": new_city.strip(),
                        "GuardianContact": new_contact.strip(),
                        "EnrollmentDate": str(new_enroll)
                    }
                    fresh_df = pd.concat([fresh_df, pd.DataFrame([new_row])], ignore_index=True)
                    save_students_csv(fresh_df)
                    st.success(f"✅ Student **{new_name}** added with ID **{new_id}**!")
                    st.rerun()

    # ── EDIT STUDENT ──────────────────────────────────────────────
    with tab_edit:
        st.markdown('<div class="section-header">✏️ Edit Student Record</div>', unsafe_allow_html=True)
        edit_id = st.number_input("Enter Student ID to Edit", min_value=1001, step=1, value=1001)
        match   = df_students[df_students["StudentID"] == edit_id]
        if match.empty:
            st.warning(f"⚠️ No student found with ID {edit_id}")
        else:
            row = match.iloc[0]
            with st.form("form_edit_student"):
                e1, e2 = st.columns(2)
                with e1:
                    upd_name   = st.text_input("Full Name",   value=row["Name"])
                    upd_grade  = st.selectbox("Grade", GRADES, index=GRADES.index(row["Grade"]) if row["Grade"] in GRADES else 0)
                    upd_city   = st.text_input("City",        value=row["City"])
                with e2:
                    upd_gender  = st.selectbox("Gender", ["Male","Female"], index=0 if row["Gender"]=="Male" else 1)
                    upd_contact = st.text_input("Guardian Contact", value=str(row["GuardianContact"]))

                if st.form_submit_button("💾 Save Changes", use_container_width=True):
                    fresh_df   = load_students_csv()
                    idx        = fresh_df[fresh_df["StudentID"] == edit_id].index[0]
                    fresh_df.at[idx, "Name"]            = upd_name.strip()
                    fresh_df.at[idx, "Grade"]           = upd_grade
                    fresh_df.at[idx, "City"]            = upd_city.strip()
                    fresh_df.at[idx, "Gender"]          = upd_gender
                    fresh_df.at[idx, "GuardianContact"] = upd_contact.strip()
                    save_students_csv(fresh_df)
                    st.success(f"✅ Student ID {edit_id} updated successfully!")
                    st.rerun()

    # ── DELETE STUDENT ────────────────────────────────────────────
    with tab_delete:
        st.markdown('<div class="section-header">🗑️ Delete Student Record</div>', unsafe_allow_html=True)
        del_id  = st.number_input("Enter Student ID to Delete", min_value=1001, step=1, value=1001, key="del_id")
        del_match = df_students[df_students["StudentID"] == del_id]
        if not del_match.empty:
            st.markdown(f"""
            <div class="alert-warning">
                ⚠️ You are about to delete: <b>{del_match.iloc[0]['Name']}</b>
                ({del_match.iloc[0]['Grade']}) — This action cannot be undone.
            </div>""", unsafe_allow_html=True)
            if st.button("🗑️ Confirm Delete", type="primary"):
                fresh_df = load_students_csv()
                fresh_df = fresh_df[fresh_df["StudentID"] != del_id]
                save_students_csv(fresh_df)
                st.success(f"✅ Student ID {del_id} deleted.")
                st.rerun()
        else:
            st.info("Enter a valid Student ID above.")


# ══════════════════════════════════════════════════════════════════
# PAGE 3 — ATTENDANCE LOGS (SQL CRUD)
# ══════════════════════════════════════════════════════════════════
elif page == "📋  Attendance Logs":
    st.markdown("""
    <div class="hero-header">
        <div class="hero-title">📋 Attendance Logs</div>
        <div class="hero-subtitle">View, filter, mark, and manage attendance records stored in SQLite / MySQL</div>
    </div>
    """, unsafe_allow_html=True)

    tab_view_l, tab_mark, tab_update, tab_del_log = st.tabs(
        ["🔍 View & Filter", "✏️ Mark Attendance", "🔄 Update Record", "🗑️ Delete Record"]
    )

    # ── VIEW & FILTER ─────────────────────────────────────────────
    with tab_view_l:
        f1, f2, f3, f4 = st.columns(4)
        with f1:
            filter_status = st.selectbox("Status", ["All"] + STATUSES)
        with f2:
            filter_subject = st.selectbox("Subject", ["All"] + SUBJECTS)
        with f3:
            filter_grade_l = st.selectbox("Grade", ["All"] + GRADES)
        with f4:
            search_sid = st.text_input("Student ID", placeholder="e.g. 1042")

        # Build SQL query dynamically
        sql_parts   = ["SELECT ar.*, sd.Name, sd.Grade FROM attendance_records ar"]
        sql_parts.append("LEFT JOIN (SELECT StudentID, Name, Grade FROM students_demographics_view) sd ON ar.StudentID = sd.StudentID")
        wheres, params = [], []

        # Build a temporary in-memory view from CSV for join
        df_temp = df_students[["StudentID","Name","Grade"]].copy()
        # Insert CSV data as a SQLite temp table for joining
        try:
            df_temp.to_sql("students_demographics_view", conn, if_exists="replace", index=False)
        except Exception:
            pass

        base_query = """
            SELECT ar.RecordID, ar.StudentID, sd.Name, sd.Grade,
                   ar.Date, ar.Status, ar.Reason, ar.SubjectCode, ar.MarkedBy
            FROM attendance_records ar
            LEFT JOIN students_demographics_view sd ON ar.StudentID = sd.StudentID
        """
        wheres, params = [], []
        if filter_status  != "All": wheres.append("ar.Status = ?"); params.append(filter_status)
        if filter_subject != "All": wheres.append("ar.SubjectCode = ?"); params.append(filter_subject)
        if filter_grade_l != "All": wheres.append("sd.Grade = ?"); params.append(filter_grade_l)
        if search_sid.strip(): wheres.append("ar.StudentID = ?"); params.append(int(search_sid) if search_sid.isdigit() else -1)

        final_sql = base_query + (" WHERE " + " AND ".join(wheres) if wheres else "") + " ORDER BY ar.Date DESC LIMIT 500"
        result_df = query_db(conn, final_sql, tuple(params))

        st.markdown(f'<div style="color:#64748b; font-size:0.82rem; margin-bottom:8px;">{len(result_df)} records found</div>', unsafe_allow_html=True)
        st.dataframe(result_df, use_container_width=True, height=440)

    # ── MARK ATTENDANCE ───────────────────────────────────────────
    with tab_mark:
        st.markdown('<div class="section-header">✏️ Mark New Attendance Entry</div>', unsafe_allow_html=True)
        with st.form("form_mark"):
            m1, m2 = st.columns(2)
            with m1:
                m_sid     = st.number_input("Student ID *", min_value=1001, step=1, value=1001)
                m_date    = st.date_input("Date *", value=date.today())
                m_status  = st.selectbox("Status *", STATUSES)
            with m2:
                m_subject = st.selectbox("Subject *", SUBJECTS)
                m_teacher = st.selectbox("Marked By *", TEACHERS)
                m_reason  = st.selectbox("Reason", ABSENT_REASONS)

            if st.form_submit_button("✅ Mark Attendance", use_container_width=True):
                # Verify student exists
                s_check = df_students[df_students["StudentID"] == m_sid]
                if s_check.empty:
                    st.error(f"❌ Student ID {m_sid} does not exist in the registry.")
                else:
                    reason_val = m_reason if m_status != "Present" else "N/A"
                    execute_db(conn,
                        "INSERT INTO attendance_records (StudentID, Date, Status, Reason, SubjectCode, MarkedBy) VALUES (?,?,?,?,?,?)",
                        (m_sid, str(m_date), m_status, reason_val, m_subject, m_teacher)
                    )
                    st.success(f"✅ Attendance marked for Student {m_sid} — {m_status} on {m_date}")
                    st.rerun()

    # ── UPDATE RECORD ─────────────────────────────────────────────
    with tab_update:
        st.markdown('<div class="section-header">🔄 Update Attendance Record</div>', unsafe_allow_html=True)
        upd_record_id = st.number_input("Enter Record ID to Update", min_value=1, step=1, value=1)
        r_match = query_db(conn, "SELECT * FROM attendance_records WHERE RecordID = ?", (upd_record_id,))
        if r_match.empty:
            st.warning(f"⚠️ No record found with ID {upd_record_id}")
        else:
            rr = r_match.iloc[0]
            with st.form("form_update_log"):
                u1, u2 = st.columns(2)
                with u1:
                    upd_status  = st.selectbox("Status", STATUSES, index=STATUSES.index(rr["Status"]) if rr["Status"] in STATUSES else 0)
                    upd_reason  = st.selectbox("Reason", ABSENT_REASONS, index=ABSENT_REASONS.index(rr["Reason"]) if rr["Reason"] in ABSENT_REASONS else 0)
                with u2:
                    upd_subject = st.selectbox("Subject", SUBJECTS, index=SUBJECTS.index(rr["SubjectCode"]) if rr["SubjectCode"] in SUBJECTS else 0)
                    upd_teacher = st.selectbox("Marked By", TEACHERS, index=TEACHERS.index(rr["MarkedBy"]) if rr["MarkedBy"] in TEACHERS else 0)

                if st.form_submit_button("💾 Save Update", use_container_width=True):
                    execute_db(conn,
                        "UPDATE attendance_records SET Status=?, Reason=?, SubjectCode=?, MarkedBy=? WHERE RecordID=?",
                        (upd_status, upd_reason, upd_subject, upd_teacher, upd_record_id)
                    )
                    st.success(f"✅ Record {upd_record_id} updated!")
                    st.rerun()

    # ── DELETE RECORD ─────────────────────────────────────────────
    with tab_del_log:
        st.markdown('<div class="section-header">🗑️ Delete Attendance Record</div>', unsafe_allow_html=True)
        del_rec_id = st.number_input("Enter Record ID to Delete", min_value=1, step=1, value=1, key="del_rec")
        del_r_match = query_db(conn, "SELECT * FROM attendance_records WHERE RecordID = ?", (del_rec_id,))
        if not del_r_match.empty:
            r = del_r_match.iloc[0]
            st.markdown(f"""
            <div class="alert-warning">
                ⚠️ Delete Record ID <b>{del_rec_id}</b>:
                Student {r['StudentID']} | {r['Date']} | {r['Status']}
            </div>""", unsafe_allow_html=True)
            if st.button("🗑️ Confirm Delete Record", type="primary"):
                execute_db(conn, "DELETE FROM attendance_records WHERE RecordID = ?", (del_rec_id,))
                st.success(f"✅ Record {del_rec_id} deleted.")
                st.rerun()
        else:
            st.info("Enter a valid Record ID above.")


# ══════════════════════════════════════════════════════════════════
# PAGE 4 — SQL QUERY WORKBENCH
# ══════════════════════════════════════════════════════════════════
elif page == "🔍  SQL Workbench":
    st.markdown("""
    <div class="hero-header">
        <div class="hero-title">🔍 SQL Query Workbench</div>
        <div class="hero-subtitle">Real SQL — Aggregation · GROUP BY · HAVING · JOIN · CASE WHEN · Subqueries</div>
    </div>
    """, unsafe_allow_html=True)

    # Ensure CSV view is loaded into SQLite for JOIN queries
    try:
        df_students[["StudentID", "Name", "Grade", "Gender", "City"]]\
            .to_sql("students_view", conn, if_exists="replace", index=False)
    except Exception:
        pass

    # ── 15 categorised queries ────────────────────────────────────────
    QUERY_CATEGORIES = {
        "── SELECT A CATEGORY ──": {},

        "  Aggregation  (COUNT · SUM · AVG · ROUND)": {
            "1A · Status count + percentage  [COUNT + GROUP BY + Subquery]": {
                "tags": ["COUNT", "GROUP BY", "ROUND", "Subquery"],
                "desc": "Counts records per attendance status and shows what percentage each status represents out of the total.",
                "sql": (
                    "SELECT\n"
                    "    Status,\n"
                    "    COUNT(*)  AS TotalRecords,\n"
                    "    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM attendance_records), 2)  AS Percentage\n"
                    "FROM attendance_records\n"
                    "GROUP BY Status\n"
                    "ORDER BY TotalRecords DESC;"
                ),
            },
            "1B · Per-student absence count  [COUNT + HAVING]": {
                "tags": ["COUNT", "GROUP BY", "HAVING", "ORDER BY"],
                "desc": "Finds students absent more than 2 times. HAVING filters the grouped result — you cannot use WHERE on aggregate functions.",
                "sql": (
                    "SELECT\n"
                    "    StudentID,\n"
                    "    COUNT(*)  AS TotalAbsences\n"
                    "FROM attendance_records\n"
                    "WHERE Status = 'Absent'\n"
                    "GROUP BY StudentID\n"
                    "HAVING TotalAbsences > 2\n"
                    "ORDER BY TotalAbsences DESC;"
                ),
            },
            "1C · Subject-wise breakdown  [SUM + CASE WHEN + ROUND]": {
                "tags": ["SUM", "CASE WHEN", "GROUP BY", "ROUND"],
                "desc": "Aggregates Present, Absent and Late counts per subject using CASE WHEN inside SUM, then computes attendance percentage.",
                "sql": (
                    "SELECT\n"
                    "    SubjectCode,\n"
                    "    COUNT(*)   AS TotalRecords,\n"
                    "    SUM(CASE WHEN Status = 'Present' THEN 1 ELSE 0 END)  AS PresentCount,\n"
                    "    SUM(CASE WHEN Status = 'Absent'  THEN 1 ELSE 0 END)  AS AbsentCount,\n"
                    "    SUM(CASE WHEN Status = 'Late'    THEN 1 ELSE 0 END)  AS LateCount,\n"
                    "    ROUND(\n"
                    "        SUM(CASE WHEN Status = 'Present' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),\n"
                    "    1)  AS AttendancePct\n"
                    "FROM attendance_records\n"
                    "GROUP BY SubjectCode\n"
                    "ORDER BY AttendancePct DESC;"
                ),
            },
            "1D · Teacher workload summary  [COUNT + SUM + GROUP BY]": {
                "tags": ["COUNT", "SUM", "GROUP BY", "ORDER BY"],
                "desc": "Counts total records marked by each teacher and breaks them down by Present vs Absent entries.",
                "sql": (
                    "SELECT\n"
                    "    MarkedBy  AS Teacher,\n"
                    "    COUNT(*)  AS TotalMarked,\n"
                    "    SUM(CASE WHEN Status = 'Present' THEN 1 ELSE 0 END)  AS PresentMarked,\n"
                    "    SUM(CASE WHEN Status = 'Absent'  THEN 1 ELSE 0 END)  AS AbsentMarked\n"
                    "FROM attendance_records\n"
                    "GROUP BY MarkedBy\n"
                    "ORDER BY TotalMarked DESC;"
                ),
            },
        },

        "🔗  JOIN  (SQL table + CSV view combined)": {
            "2A · Student name + class with absences  [JOIN + GROUP BY]": {
                "tags": ["JOIN", "GROUP BY", "COUNT", "ORDER BY"],
                "desc": "Joins the SQL attendance table with the CSV student view to list absentees by real name and class section.",
                "sql": (
                    "SELECT\n"
                    "    ar.StudentID,\n"
                    "    sv.Name,\n"
                    "    sv.Grade,\n"
                    "    sv.Gender,\n"
                    "    COUNT(*)  AS TotalAbsences\n"
                    "FROM attendance_records ar\n"
                    "JOIN students_view sv ON ar.StudentID = sv.StudentID\n"
                    "WHERE ar.Status = 'Absent'\n"
                    "GROUP BY ar.StudentID, sv.Name, sv.Grade, sv.Gender\n"
                    "ORDER BY TotalAbsences DESC\n"
                    "LIMIT 20;"
                ),
            },
            "2B · Class-wise attendance rate  [JOIN + ROUND + CASE WHEN]": {
                "tags": ["JOIN", "GROUP BY", "ROUND", "CASE WHEN"],
                "desc": "Joins both tables to compute the attendance percentage per class section, sorted from best to worst.",
                "sql": (
                    "SELECT\n"
                    "    sv.Grade,\n"
                    "    COUNT(*)  AS TotalRecords,\n"
                    "    SUM(CASE WHEN ar.Status = 'Present' THEN 1 ELSE 0 END)  AS PresentCount,\n"
                    "    ROUND(\n"
                    "        SUM(CASE WHEN ar.Status = 'Present' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),\n"
                    "    2)  AS AttendanceRate\n"
                    "FROM attendance_records ar\n"
                    "JOIN students_view sv ON ar.StudentID = sv.StudentID\n"
                    "GROUP BY sv.Grade\n"
                    "ORDER BY AttendanceRate DESC;"
                ),
            },
            "2C · Gender-wise absence comparison  [JOIN + GROUP BY]": {
                "tags": ["JOIN", "GROUP BY", "COUNT", "ROUND"],
                "desc": "Compares absence counts and rates between Male and Female students using a JOIN with the CSV demographics.",
                "sql": (
                    "SELECT\n"
                    "    sv.Gender,\n"
                    "    COUNT(*)  AS TotalRecords,\n"
                    "    SUM(CASE WHEN ar.Status = 'Absent' THEN 1 ELSE 0 END)  AS AbsenceCount,\n"
                    "    ROUND(\n"
                    "        SUM(CASE WHEN ar.Status = 'Absent' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),\n"
                    "    2)  AS AbsenceRatePct\n"
                    "FROM attendance_records ar\n"
                    "JOIN students_view sv ON ar.StudentID = sv.StudentID\n"
                    "GROUP BY sv.Gender\n"
                    "ORDER BY AbsenceRatePct DESC;"
                ),
            },
            "2D · City-wise absenteeism  [JOIN + HAVING]": {
                "tags": ["JOIN", "GROUP BY", "HAVING", "ORDER BY"],
                "desc": "Finds cities with more than 5 total absences by joining student city info from the CSV view.",
                "sql": (
                    "SELECT\n"
                    "    sv.City,\n"
                    "    COUNT(*)  AS AbsenceCount\n"
                    "FROM attendance_records ar\n"
                    "JOIN students_view sv ON ar.StudentID = sv.StudentID\n"
                    "WHERE ar.Status = 'Absent'\n"
                    "GROUP BY sv.City\n"
                    "HAVING AbsenceCount > 5\n"
                    "ORDER BY AbsenceCount DESC;"
                ),
            },
        },

        "🔍  Filtering & Sorting  (WHERE · HAVING · ORDER BY)": {
            "3A · Chronically absent students  [GROUP BY + HAVING]": {
                "tags": ["GROUP BY", "HAVING", "ORDER BY"],
                "desc": "Classic HAVING clause: lists students absent more than 3 times. Note HAVING works on aggregated groups, WHERE does not.",
                "sql": (
                    "SELECT\n"
                    "    StudentID,\n"
                    "    COUNT(*)  AS AbsenceCount\n"
                    "FROM attendance_records\n"
                    "WHERE Status = 'Absent'\n"
                    "GROUP BY StudentID\n"
                    "HAVING AbsenceCount > 3\n"
                    "ORDER BY AbsenceCount DESC;"
                ),
            },
            "3B · Late arrivals with reason  [WHERE + ORDER BY + LIMIT]": {
                "tags": ["WHERE", "ORDER BY", "LIMIT"],
                "desc": "Retrieves all Late status records with their reason field, sorted by most recent date first.",
                "sql": (
                    "SELECT\n"
                    "    StudentID,\n"
                    "    Date,\n"
                    "    SubjectCode,\n"
                    "    Reason,\n"
                    "    MarkedBy\n"
                    "FROM attendance_records\n"
                    "WHERE Status = 'Late'\n"
                    "ORDER BY Date DESC\n"
                    "LIMIT 30;"
                ),
            },
            "3C · Absence reasons breakdown  [GROUP BY + COUNT + WHERE]": {
                "tags": ["GROUP BY", "COUNT", "WHERE", "ORDER BY"],
                "desc": "Shows which absence reasons occur most frequently, excluding the default 'N/A' placeholder.",
                "sql": (
                    "SELECT\n"
                    "    Reason,\n"
                    "    COUNT(*)  AS Frequency\n"
                    "FROM attendance_records\n"
                    "WHERE Status = 'Absent'\n"
                    "  AND Reason != 'N/A'\n"
                    "GROUP BY Reason\n"
                    "ORDER BY Frequency DESC;"
                ),
            },
            "3D · Daily summary by date  [GROUP BY Date + SUM + CASE WHEN]": {
                "tags": ["GROUP BY", "SUM", "CASE WHEN", "ORDER BY"],
                "desc": "Summarises Present, Absent and Late counts per school date using conditional aggregation.",
                "sql": (
                    "SELECT\n"
                    "    Date,\n"
                    "    SUM(CASE WHEN Status = 'Present' THEN 1 ELSE 0 END)  AS Present,\n"
                    "    SUM(CASE WHEN Status = 'Absent'  THEN 1 ELSE 0 END)  AS Absent,\n"
                    "    SUM(CASE WHEN Status = 'Late'    THEN 1 ELSE 0 END)  AS Late,\n"
                    "    COUNT(*)  AS Total\n"
                    "FROM attendance_records\n"
                    "GROUP BY Date\n"
                    "ORDER BY Date DESC\n"
                    "LIMIT 30;"
                ),
            },
        },

        "🧩  Subqueries & Advanced  (CASE WHEN · Nested SELECT)": {
            "4A · Students below average attendance  [Subquery + HAVING]": {
                "tags": ["SUBQUERY", "GROUP BY", "HAVING", "AVG"],
                "desc": "Uses a nested subquery to compute the overall average attendance, then lists all students who fall below it.",
                "sql": (
                    "SELECT\n"
                    "    StudentID,\n"
                    "    ROUND(\n"
                    "        SUM(CASE WHEN Status = 'Present' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),\n"
                    "    2)  AS AttendancePct\n"
                    "FROM attendance_records\n"
                    "GROUP BY StudentID\n"
                    "HAVING AttendancePct < (\n"
                    "    SELECT ROUND(\n"
                    "        SUM(CASE WHEN Status = 'Present' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),\n"
                    "    2)\n"
                    "    FROM attendance_records\n"
                    ")\n"
                    "ORDER BY AttendancePct ASC\n"
                    "LIMIT 20;"
                ),
            },
            "4B · Risk classification  [CASE WHEN + GROUP BY + ROUND]": {
                "tags": ["CASE WHEN", "GROUP BY", "ROUND", "LABEL"],
                "desc": "Labels each student as 'Critical' (<60%), 'At Risk' (<75%), or 'Safe' (>=75%) based on computed attendance rate.",
                "sql": (
                    "SELECT\n"
                    "    StudentID,\n"
                    "    ROUND(\n"
                    "        SUM(CASE WHEN Status = 'Present' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),\n"
                    "    1)  AS AttendancePct,\n"
                    "    CASE\n"
                    "        WHEN SUM(CASE WHEN Status = 'Present' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) < 60\n"
                    "            THEN 'Critical'\n"
                    "        WHEN SUM(CASE WHEN Status = 'Present' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) < 75\n"
                    "            THEN 'At Risk'\n"
                    "        ELSE 'Safe'\n"
                    "    END  AS RiskLevel\n"
                    "FROM attendance_records\n"
                    "GROUP BY StudentID\n"
                    "ORDER BY AttendancePct ASC;"
                ),
            },
            "4C · Subject with highest absence rate  [Derived Subquery]": {
                "tags": ["SUBQUERY", "ROUND", "ORDER BY", "LIMIT"],
                "desc": "Nests a GROUP BY query as a derived table to rank subjects by absenteeism rate and return only the top result.",
                "sql": (
                    "SELECT SubjectCode, AbsenceCount, TotalCount,\n"
                    "    ROUND(AbsenceCount * 100.0 / TotalCount, 2)  AS AbsenceRatePct\n"
                    "FROM (\n"
                    "    SELECT\n"
                    "        SubjectCode,\n"
                    "        SUM(CASE WHEN Status = 'Absent' THEN 1 ELSE 0 END)  AS AbsenceCount,\n"
                    "        COUNT(*)  AS TotalCount\n"
                    "    FROM attendance_records\n"
                    "    GROUP BY SubjectCode\n"
                    ") sub\n"
                    "ORDER BY AbsenceRatePct DESC\n"
                    "LIMIT 1;"
                ),
            },
            "4D · Full student report  [JOIN + CASE WHEN + ROUND + GROUP BY]": {
                "tags": ["JOIN", "CASE WHEN", "ROUND", "GROUP BY"],
                "desc": "Complete per-student academic report joining name/class from CSV with attendance stats and risk classification.",
                "sql": (
                    "SELECT\n"
                    "    ar.StudentID,\n"
                    "    sv.Name,\n"
                    "    sv.Grade,\n"
                    "    sv.Gender,\n"
                    "    COUNT(*)  AS TotalDays,\n"
                    "    SUM(CASE WHEN ar.Status = 'Present' THEN 1 ELSE 0 END)  AS Present,\n"
                    "    SUM(CASE WHEN ar.Status = 'Absent'  THEN 1 ELSE 0 END)  AS Absent,\n"
                    "    SUM(CASE WHEN ar.Status = 'Late'    THEN 1 ELSE 0 END)  AS Late,\n"
                    "    ROUND(\n"
                    "        SUM(CASE WHEN ar.Status = 'Present' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),\n"
                    "    1)  AS AttendancePct,\n"
                    "    CASE\n"
                    "        WHEN SUM(CASE WHEN ar.Status = 'Present' THEN 1 ELSE 0 END)\n"
                    "             * 100.0 / COUNT(*) < 60  THEN 'Critical'\n"
                    "        WHEN SUM(CASE WHEN ar.Status = 'Present' THEN 1 ELSE 0 END)\n"
                    "             * 100.0 / COUNT(*) < 75  THEN 'At Risk'\n"
                    "        ELSE 'Safe'\n"
                    "    END  AS RiskLevel\n"
                    "FROM attendance_records ar\n"
                    "JOIN students_view sv ON ar.StudentID = sv.StudentID\n"
                    "GROUP BY ar.StudentID, sv.Name, sv.Grade, sv.Gender\n"
                    "ORDER BY AttendancePct ASC;"
                ),
            },
        },
    }

    # Flatten for selectbox
    flat_options, query_map = [], {}
    for cat, queries in QUERY_CATEGORIES.items():
        if not queries:
            flat_options.append(cat)
        else:
            for name, meta in queries.items():
                flat_options.append(name)
                query_map[name] = meta

    cq1, cq2 = st.columns([3, 1])
    with cq1:
        selected_preset = st.selectbox("📋 Choose a Preset Query", flat_options)
    with cq2:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""<div style="background:rgba(99,102,241,0.12);border:1px solid
        rgba(99,102,241,0.3);border-radius:10px;padding:10px 14px;font-size:0.8rem;
        color:#c7d2fe;">💡 Pick a preset or write custom SQL</div>""", unsafe_allow_html=True)

    # Show description & SQL concept tags
    selected_meta = query_map.get(selected_preset)
    if selected_meta:
        tag_html = "".join([
            f'<span style="background:rgba(99,102,241,0.2);color:#a5b4fc;'
            f'border:1px solid rgba(99,102,241,0.35);border-radius:20px;'
            f'padding:3px 10px;font-size:0.75rem;font-weight:600;margin-right:6px;">{t}</span>'
            for t in selected_meta["tags"]
        ])
        st.markdown(
            f'<div style="background:rgba(30,41,59,0.6);border:1px solid rgba(99,102,241,0.2);'
            f'border-left:4px solid #6366f1;border-radius:10px;padding:14px 18px;margin:10px 0;">'
            f'<div style="margin-bottom:8px;">{tag_html}</div>'
            f'<div style="color:#cbd5e1;font-size:0.88rem;">📝 {selected_meta["desc"]}</div>'
            f'</div>',
            unsafe_allow_html=True
        )
        default_sql = selected_meta["sql"]
    else:
        default_sql = ""

    user_sql = st.text_area("✍️ SQL Editor — edit or write your own",
                            value=default_sql, height=230,
                            placeholder="SELECT * FROM attendance_records LIMIT 10;")

    c_run, c_exp, _ = st.columns([1, 1, 4])
    with c_run:
        run_clicked = st.button("▶️ Run Query", type="primary", use_container_width=True)
    with c_exp:
        explain_clicked = st.button("📖 Explain SQL", use_container_width=True)

    if run_clicked and user_sql.strip():
        try:
            result = query_db(conn, user_sql.strip())
            rows, cols = len(result), len(result.columns)
            st.markdown(
                f'<div class="alert-success">✅ Query executed — <b>{rows}</b> rows × <b>{cols}</b> columns returned.</div>',
                unsafe_allow_html=True
            )
            # Mini summary metric cards for numeric columns
            num_cols = result.select_dtypes(include="number").columns.tolist()
            if num_cols:
                sm = st.columns(min(len(num_cols), 4))
                for i, nc in enumerate(num_cols[:4]):
                    with sm[i]:
                        st.markdown(
                            f'<div class="metric-card" style="padding:14px;">'
                            f'<div class="metric-label">{nc}</div>'
                            f'<div class="metric-value" style="font-size:1.4rem;color:#6366f1;">'
                            f'{int(result[nc].sum())}</div>'
                            f'<div style="font-size:0.72rem;color:#64748b;">'
                            f'avg {round(result[nc].mean(),1)} · max {result[nc].max()}</div>'
                            f'</div>',
                            unsafe_allow_html=True
                        )
            st.dataframe(result, use_container_width=True, height=380)
            csv_out = result.to_csv(index=False).encode("utf-8")
            st.download_button("⬇️ Export Results as CSV", csv_out, "query_results.csv", "text/csv")
        except Exception as e:
            st.markdown(
                f'<div class="alert-danger">❌ SQL Error: <code>{e}</code></div>',
                unsafe_allow_html=True
            )

    if explain_clicked and user_sql.strip():
        st.markdown('<div class="section-header">📖 SQL Clause Explanation</div>', unsafe_allow_html=True)
        upper = user_sql.upper()
        clause_map = [
            ("SELECT",   "SELECT",    "Specifies which columns or expressions to retrieve."),
            ("FROM",     "FROM",      "Identifies the source table(s) to query."),
            ("JOIN",     "JOIN",      "Combines rows from two tables on a matching column (StudentID)."),
            ("WHERE",    "WHERE",     "Filters individual rows BEFORE grouping."),
            ("GROUP BY", "GROUP BY",  "Groups rows sharing the same value so aggregate functions apply per group."),
            ("HAVING",   "HAVING",    "Filters GROUPS after GROUP BY — used with COUNT, SUM, AVG, etc."),
            ("ORDER BY", "ORDER BY",  "Sorts the final result ASC (default) or DESC."),
            ("LIMIT",    "LIMIT",     "Caps the number of rows returned."),
            ("COUNT",    "COUNT()",   "Aggregate: counts rows in each group."),
            ("SUM",      "SUM()",     "Aggregate: adds up numeric values within each group."),
            ("AVG",      "AVG()",     "Aggregate: computes the arithmetic mean of a numeric column."),
            ("ROUND",    "ROUND()",   "Rounds a numeric value to N decimal places."),
            ("CASE",     "CASE WHEN", "Conditional expression — like IF/ELSE inside SQL."),
            ("SELECT.*SELECT", "Subquery", "A nested SELECT evaluated first and used by the outer query."),
        ]
        for kw, label, expl in clause_map:
            if kw in upper:
                st.markdown(
                    f'<div style="display:flex;gap:12px;align-items:flex-start;margin:5px 0;'
                    f'padding:10px 14px;background:rgba(30,41,59,0.5);border-radius:8px;'
                    f'border-left:3px solid #6366f1;">'
                    f'<code style="color:#a5b4fc;min-width:120px;font-size:0.82rem;">{label}</code>'
                    f'<span style="color:#94a3b8;font-size:0.85rem;">{expl}</span></div>',
                    unsafe_allow_html=True
                )

    st.markdown("<br>", unsafe_allow_html=True)
    with st.expander("📖 Database Schema Reference"):
        sc1, sc2 = st.columns(2)
        with sc1:
            st.markdown("""**Table: `attendance_records` (SQL/SQLite)**
| Column | Type | Key |
|---|---|---|
| RecordID | INTEGER | PRIMARY KEY |
| StudentID | INTEGER | FOREIGN KEY |
| Date | TEXT (YYYY-MM-DD) | — |
| Status | TEXT | Present/Absent/Late |
| Reason | TEXT | — |
| SubjectCode | TEXT | — |
| MarkedBy | TEXT | — |""")
        with sc2:
            st.markdown("""**View: `students_view`  (loaded from CSV)**
| Column | Type | Key |
|---|---|---|
| StudentID | INT | PRIMARY KEY |
| Name | TEXT | — |
| Grade | TEXT | — |
| Gender | TEXT | — |
| City | TEXT | — |

> Join: `ar.StudentID = sv.StudentID`""")

    with st.expander("📚 SQL Concepts Quick Reference"):
        st.markdown("""
| Clause | Purpose | Example |
|---|---|---|
| `COUNT(*)` | Count rows | `COUNT(*) AS Total` |
| `SUM(expr)` | Sum values | `SUM(CASE WHEN Status='Absent' THEN 1 ELSE 0 END)` |
| `AVG(col)` | Average | `AVG(score)` |
| `ROUND(x,n)` | Round decimals | `ROUND(val*100.0/total, 2)` |
| `GROUP BY` | Group rows | `GROUP BY Status` |
| `HAVING` | Filter groups | `HAVING COUNT(*) > 3` |
| `JOIN` | Combine tables | `JOIN students_view sv ON ar.StudentID = sv.StudentID` |
| `CASE WHEN` | Conditional | `CASE WHEN pct < 75 THEN 'At Risk' ELSE 'Safe' END` |
| `ORDER BY` | Sort results | `ORDER BY AbsenceCount DESC` |
| `LIMIT` | Cap rows | `LIMIT 20` |
""")


# PAGE 5 — ANALYTICS & CHARTS
# ══════════════════════════════════════════════════════════════════
elif page == "📊  Analytics & Charts":
    st.markdown("""
    <div class="hero-header">
        <div class="hero-title">📊 Analytics & Charts</div>
        <div class="hero-subtitle">Visualizing attendance patterns using Matplotlib & Seaborn</div>
    </div>
    """, unsafe_allow_html=True)

    chart_tab1, chart_tab2, chart_tab3 = st.tabs(
        ["📈 Trends & Distributions", "🏫 Class & Subject Analysis", "🔎 Student Spotlight"]
    )

    # ── CHART TAB 1 ────────────────────────────────────────────────
    with chart_tab1:
        # Chart 1: Daily Attendance Trend (Line)
        st.markdown('<div class="section-header">📈 Chart 1 — Daily Attendance Trend</div>', unsafe_allow_html=True)
        daily = df_attendance.groupby(["Date","Status"]).size().unstack(fill_value=0).reset_index()
        daily["Date"] = pd.to_datetime(daily["Date"])
        daily = daily.sort_values("Date").tail(60)  # last 60 school days

        fig1, ax1 = plt.subplots(figsize=(11, 4))
        for status, color in [("Present","#10b981"), ("Absent","#ef4444"), ("Late","#f59e0b")]:
            if status in daily.columns:
                ax1.plot(daily["Date"], daily[status], label=status,
                         color=color, linewidth=2, marker="o", markersize=3, alpha=0.9)
        ax1.set_title("Daily Attendance Records (Recent 60 School Days)", fontsize=12, fontweight="bold", pad=12)
        ax1.set_xlabel("Date"); ax1.set_ylabel("Number of Students")
        ax1.legend(framealpha=0, labelcolor="#94a3b8")
        apply_dark_style(ax1, fig1)
        plt.xticks(rotation=35, ha="right", fontsize=7)
        plt.tight_layout()
        st.pyplot(fig1); plt.close()

        st.markdown("**Purpose**: Tracks daily present/absent/late counts across academic days to detect attendance spikes or dips.")

        st.markdown("<hr style='border-color:rgba(99,102,241,0.15); margin:24px 0;'>", unsafe_allow_html=True)

        # Chart 2: Absence Reasons Pie
        st.markdown('<div class="section-header">🥧 Chart 2 — Absence Reasons Distribution</div>', unsafe_allow_html=True)
        absence_df = df_attendance[df_attendance["Status"] == "Absent"]
        reasons = absence_df["Reason"].value_counts()

        col_pie, col_bar = st.columns(2)
        with col_pie:
            fig2, ax2 = plt.subplots(figsize=(5.5, 4.5))
            wedges, texts, autotexts = ax2.pie(
                reasons.values, labels=reasons.index, autopct="%1.1f%%",
                colors=PALETTE[:len(reasons)], startangle=140,
                wedgeprops={"edgecolor": CHART_BG, "linewidth": 2},
                pctdistance=0.82
            )
            for t in texts: t.set_color("#94a3b8"); t.set_fontsize(9)
            for at in autotexts: at.set_color("white"); at.set_fontweight("bold"); at.set_fontsize(8)
            centre = plt.Circle((0,0), 0.6, color=CHART_BG)
            ax2.add_patch(centre)
            ax2.set_title("Absence Reasons", fontsize=11, fontweight="bold", color="#e2e8f0")
            fig2.patch.set_facecolor(CHART_BG)
            st.pyplot(fig2); plt.close()
            st.markdown("**Purpose**: Shows which reasons (sick leave, family event, etc.) are most common for absences.")

        # Chart 3: Gender vs Absences
        with col_bar:
            st.markdown('<div class="section-header" style="margin-top:0">⚧️ Chart 3 — Gender vs Absences</div>', unsafe_allow_html=True)
            gender_abs = df_merged[df_merged["Status"]=="Absent"].groupby("Gender").size().reset_index(name="Absences")
            fig3, ax3 = plt.subplots(figsize=(5, 4))
            bars3 = ax3.bar(gender_abs["Gender"], gender_abs["Absences"],
                            color=["#6366f1","#ec4899"], edgecolor="none", width=0.4)
            for b in bars3:
                ax3.text(b.get_x()+b.get_width()/2, b.get_height()+0.5,
                         str(int(b.get_height())), ha="center", va="bottom",
                         color="#e2e8f0", fontweight="bold", fontsize=11)
            ax3.set_title("Absences by Gender", fontsize=11, fontweight="bold")
            ax3.set_ylabel("Total Absences")
            apply_dark_style(ax3, fig3)
            plt.tight_layout()
            st.pyplot(fig3); plt.close()
            st.markdown("**Purpose**: Compares absence rates between male and female students to identify patterns.")

    # ── CHART TAB 2 ────────────────────────────────────────────────
    with chart_tab2:
        # Chart 4: Class-wise Attendance Grouped Bar
        st.markdown('<div class="section-header">🏫 Chart 4 — Class-wise Attendance Grouped Bar</div>', unsafe_allow_html=True)
        class_status = df_merged.groupby(["Grade","Status"]).size().unstack(fill_value=0).reset_index()

        fig4, ax4 = plt.subplots(figsize=(11, 4.5))
        x = range(len(class_status["Grade"]))
        width = 0.25
        status_colors = {"Present": "#10b981", "Absent": "#ef4444", "Late": "#f59e0b"}
        for i, (status, color) in enumerate(status_colors.items()):
            if status in class_status.columns:
                ax4.bar([xi + i*width for xi in x], class_status[status],
                        width=width, label=status, color=color, edgecolor="none", alpha=0.9)
        ax4.set_xticks([xi + width for xi in x])
        ax4.set_xticklabels(class_status["Grade"])
        ax4.set_title("Attendance by Class Section", fontsize=12, fontweight="bold", pad=12)
        ax4.set_ylabel("Number of Records")
        ax4.legend(framealpha=0, labelcolor="#94a3b8")
        apply_dark_style(ax4, fig4)
        plt.tight_layout()
        st.pyplot(fig4); plt.close()
        st.markdown("**Purpose**: Compares Present, Absent, and Late counts across each class section side-by-side.")

        st.markdown("<hr style='border-color:rgba(99,102,241,0.15); margin:24px 0;'>", unsafe_allow_html=True)

        # Chart 5: Subject-wise Absenteeism
        st.markdown('<div class="section-header">📚 Chart 5 — Subject-wise Absenteeism</div>', unsafe_allow_html=True)
        subj_abs = df_merged[df_merged["Status"]=="Absent"].groupby("SubjectCode").size().reset_index(name="Absences").sort_values("Absences", ascending=True)

        fig5, ax5 = plt.subplots(figsize=(9, 4))
        colors5 = PALETTE[:len(subj_abs)]
        bars5 = ax5.barh(subj_abs["SubjectCode"], subj_abs["Absences"],
                         color=colors5, edgecolor="none")
        for bar in bars5:
            ax5.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2,
                     str(int(bar.get_width())), va="center", color="#e2e8f0", fontweight="bold", fontsize=10)
        ax5.set_title("Absences per Subject", fontsize=12, fontweight="bold", pad=12)
        ax5.set_xlabel("Absence Count")
        apply_dark_style(ax5, fig5)
        plt.tight_layout()
        st.pyplot(fig5); plt.close()
        st.markdown("**Purpose**: Identifies which subjects have the highest absenteeism, informing curriculum or scheduling changes.")

        st.markdown("<hr style='border-color:rgba(99,102,241,0.15); margin:24px 0;'>", unsafe_allow_html=True)

        # Chart 6: Top 10 Chronic Absentees Scatter
        st.markdown('<div class="section-header">⚠️ Chart 6 — Chronic Absentee Scatter Plot</div>', unsafe_allow_html=True)
        chronic_plot = df_students_rated.sort_values("AttendanceRate").head(20)

        fig6, ax6 = plt.subplots(figsize=(11, 4))
        scatter_colors = ["#ef4444" if r < 60 else "#f59e0b" if r < 75 else "#10b981"
                           for r in chronic_plot["AttendanceRate"]]
        ax6.scatter(chronic_plot["Name"], chronic_plot["AttendanceRate"],
                    c=scatter_colors, s=120, zorder=5, edgecolors="#1e293b", linewidths=1.5)
        ax6.axhline(75, color="#ef4444", linewidth=1.5, linestyle="--", label="75% minimum threshold", alpha=0.8)
        ax6.axhline(60, color="#f97316", linewidth=1.2, linestyle=":", label="60% critical threshold", alpha=0.7)
        ax6.set_title("Student Attendance Rate — Bottom 20 Students", fontsize=12, fontweight="bold", pad=12)
        ax6.set_ylabel("Attendance Rate (%)")
        ax6.legend(framealpha=0, labelcolor="#94a3b8")
        plt.xticks(rotation=40, ha="right", fontsize=7.5)
        apply_dark_style(ax6, fig6)
        plt.tight_layout()
        st.pyplot(fig6); plt.close()
        st.markdown("**Purpose**: Identifies students at risk of failing due to low attendance — red dots are below 60%, orange below 75%.")

    # ── CHART TAB 3 — Student Spotlight ────────────────────────────
    with chart_tab3:
        st.markdown('<div class="section-header">🔎 Student Attendance History</div>', unsafe_allow_html=True)
        sid_options = {f"{r['Name']} (ID: {r['StudentID']})": r["StudentID"] for _, r in df_students.iterrows()}
        selected_student = st.selectbox("Select a Student", list(sid_options.keys()))
        selected_id = sid_options[selected_student]

        student_logs = df_attendance[df_attendance["StudentID"] == selected_id].sort_values("Date")
        student_info = df_students_rated[df_students_rated["StudentID"] == selected_id].iloc[0]

        i1, i2, i3, i4 = st.columns(4)
        s_total   = len(student_logs)
        s_present = (student_logs["Status"] == "Present").sum()
        s_absent  = (student_logs["Status"] == "Absent").sum()
        s_late    = (student_logs["Status"] == "Late").sum()
        s_rate    = round(100 * s_present / max(s_total, 1), 1)

        for col, icon, val, label, color in [
            (i1, "✅", f"{s_rate}%", "Attendance Rate", "#10b981" if s_rate >= 75 else "#ef4444"),
            (i2, "📋", str(s_total),   "Total Records", "#6366f1"),
            (i3, "🚫", str(s_absent),  "Absences", "#ef4444"),
            (i4, "⏰", str(s_late),    "Late Arrivals", "#f59e0b"),
        ]:
            with col:
                st.markdown(f"""
                <div class="metric-card">
                    <div style="font-size:1.5rem;">{icon}</div>
                    <div class="metric-value" style="color:{color}; font-size:1.8rem;">{val}</div>
                    <div class="metric-label">{label}</div>
                </div>""", unsafe_allow_html=True)

        if not student_logs.empty:
            fig_s, ax_s = plt.subplots(figsize=(9, 3))
            status_map = {"Present": 2, "Late": 1, "Absent": 0}
            status_color_map = {"Present": "#10b981", "Late": "#f59e0b", "Absent": "#ef4444"}
            student_logs = student_logs.copy()
            student_logs["StatusNum"] = student_logs["Status"].map(status_map)
            student_logs["DateDT"] = pd.to_datetime(student_logs["Date"])
            for _, rw in student_logs.iterrows():
                ax_s.scatter(rw["DateDT"], rw["StatusNum"],
                             color=status_color_map.get(rw["Status"], "#6366f1"),
                             s=80, zorder=5)
            ax_s.set_yticks([0,1,2]); ax_s.set_yticklabels(["Absent","Late","Present"])
            ax_s.set_title(f"Attendance History — {student_info['Name']}", fontsize=11, fontweight="bold")
            apply_dark_style(ax_s, fig_s)
            plt.xticks(rotation=35, ha="right", fontsize=7)
            plt.tight_layout()
            st.pyplot(fig_s); plt.close()

        st.dataframe(student_logs[["RecordID","Date","Status","Reason","SubjectCode","MarkedBy"]],
                     use_container_width=True)


# ══════════════════════════════════════════════════════════════════
# PAGE 6 — PROJECT REPORT
# ══════════════════════════════════════════════════════════════════
elif page == "📄  Project Report":
    st.markdown("""
    <div class="hero-header">
        <div class="hero-title">📄 Project Report</div>
        <div class="hero-subtitle">Formal academic report following the Project Report Requirements guidelines</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="report-section">
        <h2 style="color:#6366f1; margin-top:0;">1. Project Title</h2>
        <h3 style="color:#e2e8f0;">EduAttend: Smart Student Attendance Analysis &amp; Insights System</h3>
        <p style="color:#94a3b8;">A real-world data management project that integrates MySQL-based attendance logging with CSV-based student demographics to deliver a comprehensive analytics and management dashboard using Python, Pandas, Matplotlib, and Streamlit.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="report-section">
        <h2 style="color:#6366f1; margin-top:0;">2. Problem Statement</h2>
        <p style="color:#94a3b8;"><b style="color:#e2e8f0;">Real-World Problem:</b> Manual attendance tracking in schools is time-consuming, error-prone, and unable to produce actionable insights at scale. Teachers struggle to identify chronic absentees, class performance differences, and subject-specific absenteeism trends without dedicated tools.</p>
        <p style="color:#94a3b8;"><b style="color:#e2e8f0;">Importance:</b> Chronic absenteeism directly correlates with academic underperformance. Early identification allows teachers and administrators to intervene before students fall behind. Schools, teachers, students, and parents all benefit from a transparent and automated attendance system.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="report-section">
        <h2 style="color:#6366f1; margin-top:0;">3. Objectives</h2>
        <ul style="color:#94a3b8; line-height: 2;">
            <li>📁 Maintain a searchable student directory using CSV as flat-file storage (CRUD operations).</li>
            <li>🗄️ Record and query daily attendance logs via a MySQL-compatible relational database (SQLite runtime).</li>
            <li>🔗 Perform Pandas-based analysis by joining both data sources (CSV + SQL) using <code>pd.merge()</code>.</li>
            <li>🔍 Provide a live SQL Query Workbench with preset and custom queries for filtering, grouping, and sorting.</li>
            <li>📊 Display 6 types of Matplotlib/Seaborn charts for attendance trend analysis.</li>
            <li>⚠️ Flag chronically absent students (below 75%) with visual alerts on the dashboard.</li>
            <li>📄 Produce a complete, formatted academic project report accessible within the application.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="report-section">
        <h2 style="color:#6366f1; margin-top:0;">4. Data Storage, Analysis &amp; Visualization Structure</h2>

        <h4 style="color:#8b5cf6;">MySQL Database Schema</h4>
        <pre style="background:#0f172a; padding:14px; border-radius:10px; color:#a5f3fc; font-size:0.82rem; overflow-x:auto;">
CREATE TABLE attendance_records (
    RecordID    INT AUTO_INCREMENT PRIMARY KEY,
    StudentID   INT NOT NULL,
    Date        DATE NOT NULL,
    Status      VARCHAR(10) NOT NULL,    -- 'Present', 'Absent', 'Late'
    Reason      VARCHAR(100) DEFAULT 'N/A',
    SubjectCode VARCHAR(20),
    MarkedBy    VARCHAR(50)
);
        </pre>

        <h4 style="color:#8b5cf6;">CSV File Structure (students_demographics.csv)</h4>
        <p style="color:#94a3b8;">100 student profiles with columns: StudentID (PK), Name, Grade, Gender, City, GuardianContact, EnrollmentDate.</p>

        <h4 style="color:#8b5cf6;">Pandas DataFrame Analysis</h4>
        <pre style="background:#0f172a; padding:14px; border-radius:10px; color:#a5f3fc; font-size:0.82rem;">
df_students   = pd.read_csv("students_demographics.csv")
df_attendance = pd.read_sql_query("SELECT * FROM attendance_records", conn)
df_merged     = pd.merge(df_students, df_attendance, on="StudentID", how="inner")
attendance_rate = df_merged.groupby("StudentID").apply(
    lambda g: round(100 * (g["Status"] == "Present").sum() / len(g), 1)
)
        </pre>

        <h4 style="color:#8b5cf6;">SQL Queries Used</h4>
        <pre style="background:#0f172a; padding:14px; border-radius:10px; color:#a5f3fc; font-size:0.82rem;">
-- Students absent more than 3 times
SELECT StudentID, COUNT(*) AS AbsenceCount
FROM attendance_records WHERE Status = 'Absent'
GROUP BY StudentID HAVING AbsenceCount > 3 ORDER BY AbsenceCount DESC;

-- Daily attendance summary
SELECT Date, Status, COUNT(*) AS Total
FROM attendance_records GROUP BY Date, Status ORDER BY Date;

-- Subject-wise absenteeism
SELECT SubjectCode, COUNT(*) AS AbsentCount
FROM attendance_records WHERE Status = 'Absent' GROUP BY SubjectCode;
        </pre>

        <h4 style="color:#8b5cf6;">Matplotlib Charts &amp; Their Purposes</h4>
        <ul style="color:#94a3b8; line-height: 2;">
            <li><b style="color:#e2e8f0;">Chart 1 — Daily Trend (Line)</b>: Tracks present/absent/late counts over time to detect patterns.</li>
            <li><b style="color:#e2e8f0;">Chart 2 — Absence Reasons (Donut Pie)</b>: Shows proportion of each absence reason category.</li>
            <li><b style="color:#e2e8f0;">Chart 3 — Gender vs Absences (Bar)</b>: Highlights gender-based absenteeism difference.</li>
            <li><b style="color:#e2e8f0;">Chart 4 — Class-wise Grouped Bar</b>: Compares status counts across class sections.</li>
            <li><b style="color:#e2e8f0;">Chart 5 — Subject Absenteeism (Horizontal Bar)</b>: Identifies high-absence subjects.</li>
            <li><b style="color:#e2e8f0;">Chart 6 — Chronic Absentee Scatter</b>: Plots students' rates against 75% and 60% thresholds.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="report-section">
        <h2 style="color:#6366f1; margin-top:0;">5. Python Source Code</h2>
        <p style="color:#94a3b8;">The project consists of two main Python files:</p>
        <ul style="color:#94a3b8; line-height:2;">
            <li><code>generate_attendance_data.py</code> — Generates the 100-record CSV and the MySQL SQL dump with meaningful variable names and inline comments.</li>
            <li><code>app.py</code> — The full Streamlit application (~600+ lines) with modular functions for CSV CRUD, SQL CRUD, DataFrame analysis, SQL query workbench, and Matplotlib chart rendering.</li>
        </ul>
        <p style="color:#64748b; font-size:0.85rem;">All functions use meaningful names (e.g. <code>load_students_csv()</code>, <code>generate_students_csv()</code>, <code>apply_dark_style()</code>) and include docstrings explaining their purpose.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="report-section">
        <h2 style="color:#6366f1; margin-top:0;">6. Output Screenshots</h2>
        <p style="color:#94a3b8;">The application covers all required functionalities for screenshots:</p>
        <ul style="color:#94a3b8; line-height:2;">
            <li>🏠 Dashboard home page with KPI metric cards and class-wise bar chart</li>
            <li>👥 Student Registry — search/filter grid and Add New Student form</li>
            <li>📋 Attendance Logs — filtered grid and Mark Attendance entry form</li>
            <li>🔍 SQL Workbench — preset query execution showing grouped results</li>
            <li>📊 Analytics — all 6 Matplotlib charts with purpose descriptions</li>
            <li>📄 Project Report — this structured formatted report page</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="report-section">
        <h2 style="color:#6366f1; margin-top:0;">7. Conclusion</h2>
        <p style="color:#94a3b8;"><b style="color:#e2e8f0;">What was achieved:</b> EduAttend successfully demonstrates an end-to-end data management system using Python. It integrates MySQL relational database storage with CSV flat-file storage, performs multi-source Pandas joins and aggregations, executes real-time SQL queries, and renders six distinct Matplotlib visualizations — all within a modern, interactive Streamlit dashboard.</p>
        <p style="color:#94a3b8;"><b style="color:#e2e8f0;">Benefits:</b> Schools gain an automated tool to identify at-risk students early, monitor class and subject attendance trends, and maintain accurate student records — eliminating manual record-keeping errors.</p>
        <p style="color:#94a3b8;"><b style="color:#e2e8f0;">Limitations:</b> Currently uses SQLite as a local substitute for a live MySQL server. The dataset is synthetically generated for demonstration purposes. Authentication and role-based access are not yet implemented.</p>
        <p style="color:#94a3b8;"><b style="color:#e2e8f0;">Future Improvements:</b> Live MySQL server integration, automated guardian SMS/email alerts for absences, student-facing mobile portal, machine learning-based absenteeism prediction, and integration with a school management ERP system.</p>
    </div>
    """, unsafe_allow_html=True)
