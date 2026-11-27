"""
InsightQuest v2 - Logical Reasoning & Data Interpretation Learning App
Mini Project 2B | Logic and Data Interpretation - II (LDI-II)
Department of AI & Data Science, A. C. Patil College of Engineering, Kharghar

Run:   pip install -r requirements.txt
       streamlit run app.py

12 topics: Clocks, Calendars, Types of Data, Tabulation, Bar Graph, Pie Chart,
Line Graph, Scatter Diagram, Histogram, Caselet DI, Web-Based DI, Missing Data DI.

Features: notes + shortcuts, static practice, UNLIMITED generated practice,
timed mock tests with negative marking, daily challenge, analytics, bookmarks,
formula sheet, leaderboard, interactive solvers, login + saved progress.
"""
import calendar
import datetime as dt
import hashlib
import html as _html
import json
import os
import random
import time
from fractions import Fraction

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from cycler import cycler

# ----------------------------------------------------------------------------
# CONFIG - edit the team details here
# ----------------------------------------------------------------------------
GUIDE = "Prof. Siddharth Bhore"
TEAM = [("Riya Koli", 47), ("Shashank Mahindrakar", 50),
        ("Yogeshwari Sonavane", 47), ("Poorva Kharade", 43)]
LETTERS = "ABCD"
DAILY_GOAL = 10  # questions per day
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)
USERS_FILE = os.path.join(DATA_DIR, "users.json")
PROG_FILE = os.path.join(DATA_DIR, "progress.json")

st.set_page_config(page_title="InsightQuest", page_icon="🧠", layout="wide",
                   initial_sidebar_state="expanded")

plt.rcParams.update({
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.prop_cycle": cycler(color=["#4f46e5", "#06b6d4", "#f59e0b", "#ef4444", "#10b981", "#8b5cf6"]),
    "axes.grid": False, "font.size": 9, "figure.dpi": 110,
})

CSS = """
<style>
:root{--brand:#4f46e5;--brand2:#06b6d4;--ink:#0f172a;--muted:#64748b;--line:#e5e7eb}
.block-container{padding-top:1.4rem;padding-bottom:3rem;max-width:1180px}
.hero{display:flex;flex-wrap:wrap;gap:16px;justify-content:space-between;align-items:center;
 background:linear-gradient(120deg,#4f46e5 0%,#7c3aed 55%,#06b6d4 100%);color:#fff;border-radius:22px;
 padding:26px 30px;margin-bottom:18px;box-shadow:0 12px 32px rgba(79,70,229,.28)}
.hero h1{margin:0;padding:0;font-size:1.9rem;color:#fff}
.hero p{margin:.3rem 0 0;opacity:.93;color:#fff}
.hero-r{display:flex;gap:10px;flex-wrap:wrap}
.pill{background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.4);border-radius:999px;
 padding:6px 14px;font-weight:700;font-size:.88rem;color:#fff;white-space:nowrap}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin:6px 0 18px}
.kpi{background:#fff;border:1px solid var(--line);border-radius:16px;padding:14px 16px;
 box-shadow:0 2px 10px rgba(15,23,42,.05)}
.kpi .i{font-size:1.25rem}.kpi .v{font-size:1.6rem;font-weight:800;color:var(--ink);line-height:1.25}
.kpi .l{color:var(--muted);font-size:.74rem;font-weight:700;text-transform:uppercase;letter-spacing:.05em}
.badge,.chip{display:inline-block;padding:2px 11px;border-radius:999px;font-size:.76rem;font-weight:700}
.chip{background:#eef2ff;color:#3730a3;margin-left:6px}
.b-Beginner{background:#dcfce7;color:#166534}.b-Intermediate{background:#fef3c7;color:#92400e}
.b-Advanced{background:#fee2e2;color:#991b1b}
.opt{border:1.5px solid var(--line);background:#fff;border-radius:12px;padding:10px 14px;margin:6px 0}
.opt-correct{background:#dcfce7;border-color:#22c55e;color:#14532d;font-weight:600}
.opt-wrong{background:#fee2e2;border-color:#ef4444;color:#7f1d1d;font-weight:600}
.sol{background:#eff6ff;border-left:4px solid #3b82f6;border-radius:8px;padding:10px 14px;margin:10px 0}
.tip{background:#fffbeb;border-left:4px solid #f59e0b;border-radius:8px;padding:8px 14px;margin:6px 0}
.rank{font-size:1.3rem}
div[data-testid="stVerticalBlockBorderWrapper"]{border-radius:16px}
.stButton>button,.stDownloadButton>button{border-radius:12px;font-weight:700;transition:all .15s}
.stButton>button:hover{transform:translateY(-1px);box-shadow:0 6px 14px rgba(79,70,229,.2)}
.stTabs [data-baseweb="tab-list"]{gap:6px;overflow-x:auto}
.stTabs [data-baseweb="tab"]{border-radius:10px 10px 0 0;padding:8px 14px;font-weight:600;white-space:nowrap}
@media(max-width:640px){.hero{padding:18px;border-radius:16px}.hero h1{font-size:1.4rem}
 .block-container{padding-left:.8rem;padding-right:.8rem}.kpi .v{font-size:1.3rem}}
#MainMenu{visibility:hidden}footer{visibility:hidden}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# STORAGE (JSON files) + AUTHENTICATION
# ----------------------------------------------------------------------------
def _load(path):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def _save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)


def hash_pw(pw, salt_hex):
    return hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt_hex), 100_000).hex()


def sign_up(name, email, pw):
    email = email.strip().lower()
    if not name.strip() or "@" not in email:
        return "Enter a valid name and email."
    if len(pw) < 6:
        return "Password must be at least 6 characters."
    users = _load(USERS_FILE)
    if email in users:
        return "This email is already registered. Please log in."
    salt = os.urandom(16).hex()
    users[email] = {"name": name.strip(), "salt": salt, "hash": hash_pw(pw, salt)}
    _save(USERS_FILE, users)
    return None


def log_in(email, pw):
    email = email.strip().lower()
    u = _load(USERS_FILE).get(email)
    if not u or hash_pw(pw, u["salt"]) != u["hash"]:
        return None
    return email


def _norm(p):
    """Make sure a progress dict has every field (also migrates v1 data)."""
    p.setdefault("notes", [])
    p.setdefault("answers", {})
    p.setdefault("gen", {})          # topic -> [attempted, correct] for generated questions
    p.setdefault("bookmarks", [])
    p.setdefault("days", {})         # date -> questions practiced
    p.setdefault("daily", {})        # date -> {"score": .., "picks": [..]}
    p.setdefault("tests", [])
    p["tests"] = [t if isinstance(t, dict) else
                  {"date": "", "score": t / 10, "max": 10, "pct": t, "time": 0, "topics": {}}
                  for t in p["tests"]]
    return p


def get_prog():
    return _norm(_load(PROG_FILE).get(st.session_state.user, {}))


def save_prog(prog):
    allp = _load(PROG_FILE)
    allp[st.session_state.user] = prog
    _save(PROG_FILE, allp)


# ----------------------------------------------------------------------------
# CHART HELPERS (charts are drawn from data, so teachers can change the data)
# ----------------------------------------------------------------------------
def fig_bar(labels, values, title="", ylabel=""):
    fig, ax = plt.subplots(figsize=(5, 3))
    bars = ax.bar(labels, values, color="#4f46e5")
    ax.bar_label(bars, padding=2)
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    return fig


def fig_pie(labels, values, title=""):
    fig, ax = plt.subplots(figsize=(4.2, 3.4))
    ax.pie(values, labels=labels, autopct="%1.1f%%", startangle=90)
    ax.set_title(title)
    ax.axis("equal")
    return fig


def fig_line(x, series, title="", ylabel=""):
    fig, ax = plt.subplots(figsize=(5, 3))
    for name, ys in series.items():
        ax.plot(x, ys, marker="o", label=name)
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.grid(alpha=0.3)
    if len(series) > 1:
        ax.legend()
    return fig


def fig_scatter(x, y, xl="", yl="", title="", fit=False):
    fig, ax = plt.subplots(figsize=(5, 3))
    ax.scatter(x, y, color="#4f46e5")
    if fit and len(x) >= 2:
        m, c = np.polyfit(x, y, 1)
        xs = np.linspace(min(x), max(x), 50)
        ax.plot(xs, m * xs + c, "r--", label=f"y = {m:.2f}x + {c:.2f}")
        ax.legend()
    ax.set_xlabel(xl)
    ax.set_ylabel(yl)
    ax.set_title(title)
    ax.grid(alpha=0.3)
    return fig


def fig_hist(labels, freqs, title=""):
    fig, ax = plt.subplots(figsize=(5, 3))
    bars = ax.bar(labels, freqs, width=1.0, color="#4f46e5", edgecolor="white")  # bars touch
    ax.bar_label(bars, padding=2)
    ax.set_xlabel("Class interval")
    ax.set_ylabel("Frequency")
    ax.set_title(title)
    return fig


def show_fig(fig):
    st.pyplot(fig)
    plt.close(fig)


def render_chart(c):
    k = c["kind"]
    if k == "table":
        st.dataframe(pd.DataFrame(c["data"]), hide_index=True)
    elif k == "bar":
        show_fig(fig_bar(c["labels"], c["values"], c.get("title", ""), c.get("ylabel", "")))
    elif k == "pie":
        show_fig(fig_pie(c["labels"], c["values"], c.get("title", "")))
    elif k == "line":
        show_fig(fig_line(c["x"], c["series"], c.get("title", ""), c.get("ylabel", "")))
    elif k == "scatter":
        show_fig(fig_scatter(c["x"], c["y"], c.get("xl", ""), c.get("yl", ""), c.get("title", "")))
    elif k == "hist":
        show_fig(fig_hist(c["labels"], c["freqs"], c.get("title", "")))
    elif k == "web":  # combined graph + table
        a, b = st.columns(2)
        with a:
            show_fig(fig_pie(c["pie"]["labels"], c["pie"]["values"], c["pie"].get("title", "")))
        with b:
            st.dataframe(pd.DataFrame(c["data"]), hide_index=True)


# ----------------------------------------------------------------------------
# QUESTION BANK  (3 per topic: Beginner / Intermediate / Advanced). Extend freely.
# ----------------------------------------------------------------------------
def Q(topic, level, q, opts, ans, sol, chart=None, context=None):
    return dict(topic=topic, level=level, q=q, options=opts, ans=ans, sol=sol,
                chart=chart, context=context)


QUESTIONS = [
    # ---- 1. Clocks
    Q("Clocks", "Beginner", "Angle between the hands at 3:00?",
      ["90°", "60°", "120°", "180°"], 0, "|30×3 − 5.5×0| = 90°. Correct: A."),
    Q("Clocks", "Intermediate", "Angle between the hands at 3:30?",
      ["60°", "75°", "90°", "105°"], 1, "|30×3 − 5.5×30| = |90 − 165| = 75°. Correct: B."),
    Q("Clocks", "Advanced", "At what time between 4 and 5 o'clock do the hands coincide?",
      ["20 min past 4", "21 9/11 min past 4", "22 min past 4", "24 min past 4"], 1,
      "Hands coincide when 30H = 5.5M → M = 120/5.5 = 240/11 = 21 9/11 min. Correct: B."),
    # ---- 2. Calendars
    Q("Calendars", "Beginner", "1 January 2000 was a Saturday. What day was 1 January 2001?",
      ["Sunday", "Monday", "Tuesday", "Saturday"], 1,
      "Year 2000 is a leap year: 366 days = 52 weeks + 2 odd days. Saturday + 2 = Monday. Correct: B."),
    Q("Calendars", "Intermediate", "How many odd days are there in 100 years?",
      ["0", "1", "5", "3"], 2,
      "100 years = 76 ordinary + 24 leap years → 76 + 48 = 124 odd days; 124 mod 7 = 5. Correct: C."),
    Q("Calendars", "Advanced", "27 Nov 2026 is a Friday. What day will 27 Nov 2028 be?",
      ["Saturday", "Sunday", "Monday", "Tuesday"], 2,
      "27 Nov 2026→2027: 365 days = +1. 27 Nov 2027→2028 includes 29 Feb 2028: 366 days = +2. "
      "Total +3: Friday + 3 = Monday. Correct: C."),
    # ---- 3. Types of Data
    Q("Types of Data", "Beginner", "The number of children in a family is which type of data?",
      ["Qualitative", "Quantitative - discrete", "Quantitative - continuous", "Nominal"], 1,
      "It is a count (0, 1, 2 …), so it is discrete quantitative data. Correct: B."),
    Q("Types of Data", "Intermediate", "The heights of students (in cm) are which type of data?",
      ["Qualitative", "Discrete", "Continuous", "Nominal"], 2,
      "Height can take any value in a range (e.g. 160.4 cm), so it is continuous. Correct: C."),
    Q("Types of Data", "Advanced", "Customer rating as Poor / Fair / Good / Excellent is measured on which scale?",
      ["Nominal", "Ordinal", "Interval", "Ratio"], 1,
      "The categories have a natural order but unequal gaps, so the scale is ordinal. Correct: B."),
    # ---- 4. Tabulation
    Q("Tabulation", "Beginner", "What are the total sales of all regions in Q2?",
      ["345", "355", "365", "375"], 1, "150 + 110 + 95 = 355. Correct: B.",
      chart=dict(kind="table", data={"Region": ["North", "South", "East"], "Q1": [120, 100, 90],
                                     "Q2": [150, 110, 95], "Q3": [130, 140, 105]})),
    Q("Tabulation", "Intermediate", "Which region has the highest total sales over Q1-Q3?",
      ["North", "South", "East", "North and South tie"], 0,
      "North = 400, South = 350, East = 290. Correct: A.",
      chart=dict(kind="table", data={"Region": ["North", "South", "East"], "Q1": [120, 100, 90],
                                     "Q2": [150, 110, 95], "Q3": [130, 140, 105]})),
    Q("Tabulation", "Advanced", "Percentage increase in South's sales from Q1 to Q3?",
      ["30%", "35%", "40%", "45%"], 2, "(140 − 100)/100 × 100 = 40%. Correct: C.",
      chart=dict(kind="table", data={"Region": ["North", "South", "East"], "Q1": [120, 100, 90],
                                     "Q2": [150, 110, 95], "Q3": [130, 140, 105]})),
    # ---- 5. Bar Graph
    Q("Bar Graph", "Beginner", "In which year was the profit highest?",
      ["2023", "2024", "2025", "2022"], 2, "The tallest bar is 2025 (80). Correct: C.",
      chart=dict(kind="bar", labels=["2021", "2022", "2023", "2024", "2025"],
                 values=[30, 45, 60, 50, 80], title="Profit (₹ lakh)")),
    Q("Bar Graph", "Intermediate", "What is the average yearly profit (₹ lakh)?",
      ["51", "52", "53", "55"], 2, "(30+45+60+50+80)/5 = 265/5 = 53. Correct: C.",
      chart=dict(kind="bar", labels=["2021", "2022", "2023", "2024", "2025"],
                 values=[30, 45, 60, 50, 80], title="Profit (₹ lakh)")),
    Q("Bar Graph", "Advanced", "Percentage increase in profit from 2022 to 2023?",
      ["25%", "33.33%", "40%", "50%"], 1, "(60 − 45)/45 × 100 = 33.33%. Correct: B.",
      chart=dict(kind="bar", labels=["2021", "2022", "2023", "2024", "2025"],
                 values=[30, 45, 60, 50, 80], title="Profit (₹ lakh)")),
    # ---- 6. Pie Chart
    Q("Pie Chart", "Beginner", "Monthly salary is ₹60,000. How much is saved?",
      ["₹15,000", "₹18,000", "₹20,000", "₹12,000"], 1, "30% of 60,000 = ₹18,000. Correct: B.",
      chart=dict(kind="pie", labels=["Rent", "Food", "Transport", "Savings", "Others"],
                 values=[25, 20, 10, 30, 15], title="Expenditure (%)")),
    Q("Pie Chart", "Intermediate", "What is the central angle of the 'Rent' sector?",
      ["72°", "90°", "108°", "120°"], 1, "25% of 360° = 90°. Correct: B.",
      chart=dict(kind="pie", labels=["Rent", "Food", "Transport", "Savings", "Others"],
                 values=[25, 20, 10, 30, 15], title="Expenditure (%)")),
    Q("Pie Chart", "Advanced", "Food + Others exceed Transport by how much (salary ₹60,000)?",
      ["₹12,000", "₹15,000", "₹18,000", "₹9,000"], 1,
      "(20 + 15 − 10)% = 25% of 60,000 = ₹15,000. Correct: B.",
      chart=dict(kind="pie", labels=["Rent", "Food", "Transport", "Savings", "Others"],
                 values=[25, 20, 10, 30, 15], title="Expenditure (%)")),
    # ---- 7. Line Graph
    Q("Line Graph", "Beginner", "What were the sales of Product A in April?",
      ["25", "28", "30", "35"], 1, "Read the A-line at April: 28. Correct: B.",
      chart=dict(kind="line", x=["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
                 series={"A": [20, 25, 30, 28, 35, 40], "B": [15, 22, 24, 30, 32, 33]},
                 title="Monthly sales (units)")),
    Q("Line Graph", "Intermediate", "In which month is the gap (A − B) largest?",
      ["Jan", "Mar", "May", "Jun"], 3,
      "Differences: 5, 3, 6, −2, 3, 7 → largest in June. Correct: D.",
      chart=dict(kind="line", x=["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
                 series={"A": [20, 25, 30, 28, 35, 40], "B": [15, 22, 24, 30, 32, 33]},
                 title="Monthly sales (units)")),
    Q("Line Graph", "Advanced", "Percentage growth of Product A from Jan to Jun?",
      ["75%", "100%", "50%", "125%"], 1, "(40 − 20)/20 × 100 = 100%. Correct: B.",
      chart=dict(kind="line", x=["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
                 series={"A": [20, 25, 30, 28, 35, 40], "B": [15, 22, 24, 30, 32, 33]},
                 title="Monthly sales (units)")),
    # ---- 8. Scatter Diagram
    Q("Scatter Diagram", "Beginner", "What type of correlation does the scatter diagram show?",
      ["Positive", "Negative", "Zero", "Cannot be said"], 0,
      "As study hours rise, marks rise → positive correlation. Correct: A.",
      chart=dict(kind="scatter", x=[1, 2, 3, 4, 5, 6, 7, 8], y=[35, 42, 50, 55, 63, 68, 77, 85],
                 xl="Study hours", yl="Marks")),
    Q("Scatter Diagram", "Intermediate", "What marks did the student who studied 5 hours score?",
      ["55", "60", "63", "68"], 2, "Read the point at x = 5: y = 63. Correct: C.",
      chart=dict(kind="scatter", x=[1, 2, 3, 4, 5, 6, 7, 8], y=[35, 42, 50, 55, 63, 68, 77, 85],
                 xl="Study hours", yl="Marks")),
    Q("Scatter Diagram", "Advanced", "Following the trend (≈ +7 marks per hour), the best estimate for 9 hours is:",
      ["70", "80", "92", "100"], 2, "85 + 7 = 92 (trend extrapolation). Correct: C.",
      chart=dict(kind="scatter", x=[1, 2, 3, 4, 5, 6, 7, 8], y=[35, 42, 50, 55, 63, 68, 77, 85],
                 xl="Study hours", yl="Marks")),
    # ---- 9. Histogram
    Q("Histogram", "Beginner", "Which is the modal class?",
      ["0-10", "10-20", "20-30", "30-40"], 2, "The tallest bar (12) is the 20-30 class. Correct: C.",
      chart=dict(kind="hist", labels=["0-10", "10-20", "20-30", "30-40"], freqs=[4, 8, 12, 6])),
    Q("Histogram", "Intermediate", "Total frequency?",
      ["26", "28", "30", "32"], 2, "4 + 8 + 12 + 6 = 30. Correct: C.",
      chart=dict(kind="hist", labels=["0-10", "10-20", "20-30", "30-40"], freqs=[4, 8, 12, 6])),
    Q("Histogram", "Advanced", "Cumulative frequency up to the class 20-30?",
      ["12", "20", "24", "30"], 2, "4 + 8 + 12 = 24. Correct: C.",
      chart=dict(kind="hist", labels=["0-10", "10-20", "20-30", "30-40"], freqs=[4, 8, 12, 6])),
    # ---- 10. Caselet DI
    Q("Caselet DI", "Beginner", "How many boys are in the class?",
      ["24", "30", "36", "40"], 2, "Girls = 40% of 60 = 24, so boys = 60 − 24 = 36. Correct: C.",
      context="A class has 60 students; 40% are girls. 25% of the boys and 50% of the girls play cricket."),
    Q("Caselet DI", "Intermediate", "How many students play cricket?",
      ["18", "21", "24", "27"], 1, "Boys: 25% of 36 = 9. Girls: 50% of 24 = 12. Total = 21. Correct: B.",
      context="A class has 60 students; 40% are girls. 25% of the boys and 50% of the girls play cricket."),
    Q("Caselet DI", "Advanced", "What percentage of the cricket players are girls?",
      ["50%", "57.14%", "60%", "42.86%"], 1, "12 / 21 × 100 = 57.14%. Correct: B.",
      context="A class has 60 students; 40% are girls. 25% of the boys and 50% of the girls play cricket."),
    # ---- 11. Web-Based DI
    Q("Web-Based DI", "Beginner", "What is the revenue (₹ crore) from Product Y?",
      ["60", "70", "80", "50"], 1, "Total = 70+50+40+40 = 200. Y = 35% of 200 = 70. Correct: B.",
      chart=dict(kind="web", pie=dict(labels=["X", "Y", "Z"], values=[40, 35, 25], title="Revenue by product (%)"),
                 data={"Region": ["North", "South", "East", "West"], "Revenue (₹ cr)": [70, 50, 40, 40]})),
    Q("Web-Based DI", "Intermediate", "If all of West's revenue is from Z, what % of Z's revenue is that?",
      ["60%", "70%", "80%", "90%"], 2, "Z = 25% of 200 = 50. West/Z = 40/50 = 80%. Correct: C.",
      chart=dict(kind="web", pie=dict(labels=["X", "Y", "Z"], values=[40, 35, 25], title="Revenue by product (%)"),
                 data={"Region": ["North", "South", "East", "West"], "Revenue (₹ cr)": [70, 50, 40, 40]})),
    Q("Web-Based DI", "Advanced", "North's revenue exceeds Product Z's revenue by what percent of Z?",
      ["20%", "30%", "40%", "50%"], 2, "(70 − 50)/50 × 100 = 40%. Correct: C.",
      chart=dict(kind="web", pie=dict(labels=["X", "Y", "Z"], values=[40, 35, 25], title="Revenue by product (%)"),
                 data={"Region": ["North", "South", "East", "West"], "Revenue (₹ cr)": [70, 50, 40, 40]})),
    # ---- 12. Missing Data DI
    Q("Missing Data DI", "Beginner", "Find the missing Selling Price of item B.",
      ["340", "350", "360", "370"], 2, "SP = CP + Profit = 300 + 60 = 360. Correct: C.",
      chart=dict(kind="table", data={"Item": ["A", "B", "C"], "Cost Price": ["200", "300", "?"],
                                     "Selling Price": ["250", "?", "450"], "Profit": ["50", "60", "90"]})),
    Q("Missing Data DI", "Intermediate", "Find the missing Cost Price of item C.",
      ["340", "350", "360", "380"], 2, "CP = SP − Profit = 450 − 90 = 360. Correct: C.",
      chart=dict(kind="table", data={"Item": ["A", "B", "C"], "Cost Price": ["200", "300", "?"],
                                     "Selling Price": ["250", "?", "450"], "Profit": ["50", "60", "90"]})),
    Q("Missing Data DI", "Advanced", "Overall profit percentage on the total cost of A, B and C?",
      ["20%", "23.26%", "25%", "28%"], 1,
      "Total CP = 200+300+360 = 860; total profit = 200; 200/860 × 100 = 23.26%. Correct: B.",
      chart=dict(kind="table", data={"Item": ["A", "B", "C"], "Cost Price": ["200", "300", "?"],
                                     "Selling Price": ["250", "?", "450"], "Profit": ["50", "60", "90"]})),
]


# ----------------------------------------------------------------------------
# INTERACTIVE SOLVERS (one per topic)
# ----------------------------------------------------------------------------
def draw_clock(h, m):
    fig, ax = plt.subplots(figsize=(3.2, 3.2))
    ax.add_patch(plt.Circle((0, 0), 1, fill=False, lw=2))
    for n in range(1, 13):
        a = np.radians(n * 30)
        ax.text(0.85 * np.sin(a), 0.85 * np.cos(a), str(n), ha="center", va="center", fontsize=9)
    ha_ = np.radians((h % 12) * 30 + m * 0.5)
    ma_ = np.radians(m * 6)
    ax.plot([0, 0.5 * np.sin(ha_)], [0, 0.5 * np.cos(ha_)], lw=4, color="#1e3a8a")
    ax.plot([0, 0.75 * np.sin(ma_)], [0, 0.75 * np.cos(ma_)], lw=2, color="#dc2626")
    ax.set_xlim(-1.1, 1.1)
    ax.set_ylim(-1.1, 1.1)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig


def tool_clock():
    c1, c2 = st.columns(2)
    h = c1.slider("Hour (H)", 1, 12, 3)
    m = c2.slider("Minute (M)", 0, 59, 30)
    theta = abs(30 * h - 5.5 * m)
    small = min(theta, 360 - theta)
    a, b = st.columns([1, 2])
    with a:
        show_fig(draw_clock(h, m))
    with b:
        st.latex(rf"\theta = |30H - 5.5M| = |30\times{h} - 5.5\times{m}| = {theta:g}^\circ")
        st.success(f"Angle between the hands: **{small:g}°** (reflex angle {360 - small:g}°)")
        x = Fraction(60 * (h % 12), 11)
        whole = int(x)
        frac = x - whole
        txt = f"{whole}" if frac == 0 else f"{whole} {frac}"
        st.info(f"Hands coincide between {h} and {h % 12 + 1} at **{txt} minutes past {h}**  (M = 60H/11).")


def tool_calendar():
    d = st.date_input("Pick a date", dt.date.today(), min_value=dt.date(1900, 1, 1),
                      max_value=dt.date(2100, 12, 31))
    leap = calendar.isleap(d.year)
    c1, c2, c3 = st.columns(3)
    c1.metric("Day of the week", d.strftime("%A"))
    c2.metric("Leap year?", "Yes" if leap else "No")
    c3.metric("Odd days in this year", (366 if leap else 365) % 7)
    st.code(calendar.month(d.year, d.month))
    st.markdown("**Days between two dates**")
    e = st.date_input("Second date", d + dt.timedelta(days=100), key="cal2",
                      min_value=dt.date(1900, 1, 1), max_value=dt.date(2100, 12, 31))
    diff = abs((e - d).days)
    st.info(f"{diff} days = {diff // 7} weeks + **{diff % 7} odd day(s)**.")


def tool_types():
    st.markdown("Upload a CSV to auto-detect the type of every column, or use the sample.")
    up = st.file_uploader("CSV file", type="csv", key="types_up")
    df = pd.read_csv(up) if up else pd.DataFrame({
        "Name": ["Asha", "Ravi", "Meena", "Karan", "Neha"],
        "Grade": ["Good", "Fair", "Excellent", "Poor", "Good"],
        "Children": [0, 2, 1, 3, 2],
        "Height_cm": [160.5, 172.1, 158.2, 180.4, 165.0],
        "City": ["Pune", "Thane", "Pune", "Mumbai", "Thane"]})
    st.dataframe(df, hide_index=True)
    rows = []
    for col in df.columns:
        s = df[col]
        if pd.api.types.is_numeric_dtype(s):
            kind = "Quantitative - discrete" if pd.api.types.is_integer_dtype(s) else "Quantitative - continuous"
        else:
            kind = "Qualitative - categorical" if s.nunique() <= max(5, len(s) // 2) else "Qualitative - identifier"
        rows.append({"Column": col, "Detected type": kind, "Unique values": s.nunique()})
    st.dataframe(pd.DataFrame(rows), hide_index=True)


def tool_tab():
    up = st.file_uploader("Upload CSV (optional)", type="csv", key="tab_up")
    df = pd.read_csv(up) if up else pd.DataFrame({
        "Region": ["North", "South", "East"], "Q1": [120, 100, 90],
        "Q2": [150, 110, 95], "Q3": [130, 140, 105]})
    df = st.data_editor(df, num_rows="dynamic", key="tab_ed")
    num = df.select_dtypes("number")
    if num.empty:
        st.warning("Add some numeric columns.")
        return
    out = df.copy()
    out["Row total"] = num.sum(axis=1)
    out["Row share %"] = (out["Row total"] / out["Row total"].sum() * 100).round(2)
    st.markdown("**Totals and share of each row**")
    st.dataframe(out, hide_index=True)
    st.markdown("**Column totals / averages**")
    st.dataframe(pd.DataFrame({"Total": num.sum(), "Average": num.mean().round(2),
                               "Max": num.max(), "Min": num.min()}))


def _two_col_editor(key, default):
    df = st.data_editor(pd.DataFrame(default), num_rows="dynamic", key=key)
    df = df.dropna()
    return df


def tool_bar():
    df = _two_col_editor("bar_ed", {"Category": ["2021", "2022", "2023", "2024", "2025"],
                                    "Value": [30.0, 45.0, 60.0, 50.0, 80.0]})
    if df.empty:
        return
    show_fig(fig_bar(df["Category"].astype(str), df["Value"], "Bar graph"))
    mx, mn = df.loc[df["Value"].idxmax()], df.loc[df["Value"].idxmin()]
    c1, c2, c3 = st.columns(3)
    c1.metric("Highest", f"{mx['Category']} ({mx['Value']:g})")
    c2.metric("Lowest", f"{mn['Category']} ({mn['Value']:g})")
    c3.metric("Average", f"{df['Value'].mean():.2f}")
    cats = df["Category"].astype(str).tolist()
    a, b = st.columns(2)
    f = a.selectbox("From", cats, 0)
    t = b.selectbox("To", cats, min(1, len(cats) - 1))
    v1 = float(df[df["Category"].astype(str) == f]["Value"].iloc[0])
    v2 = float(df[df["Category"].astype(str) == t]["Value"].iloc[0])
    if v1:
        st.info(f"Change from {f} to {t}: **{(v2 - v1) / v1 * 100:+.2f}%**")


def tool_pie():
    df = _two_col_editor("pie_ed", {"Category": ["Rent", "Food", "Transport", "Savings", "Others"],
                                    "Value": [25.0, 20.0, 10.0, 30.0, 15.0]})
    if df.empty or df["Value"].sum() <= 0:
        return
    total_amt = st.number_input("Total amount represented by the whole pie (optional)", 0.0, value=60000.0)
    tot = df["Value"].sum()
    out = df.copy()
    out["Percentage"] = (df["Value"] / tot * 100).round(2)
    out["Central angle (°)"] = (df["Value"] / tot * 360).round(2)
    out["Amount"] = (df["Value"] / tot * total_amt).round(2)
    a, b = st.columns(2)
    with a:
        show_fig(fig_pie(df["Category"], df["Value"], "Pie chart"))
    with b:
        st.dataframe(out, hide_index=True)


def tool_line():
    df = st.data_editor(pd.DataFrame({"Month": ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
                                      "A": [20.0, 25, 30, 28, 35, 40], "B": [15.0, 22, 24, 30, 32, 33]}),
                        num_rows="dynamic", key="line_ed").dropna()
    ser = [c for c in df.columns if c != "Month"]
    if df.empty or not ser:
        return
    show_fig(fig_line(df["Month"].astype(str), {c: df[c] for c in ser}, "Line graph"))
    growth = df[ser].pct_change().mul(100).round(2)
    growth.insert(0, "Month", df["Month"].values)
    st.markdown("**Period-on-period growth (%)**")
    st.dataframe(growth, hide_index=True)
    for c in ser:
        i = df[c].idxmax()
        st.write(f"Peak of **{c}**: {df.loc[i, c]:g} in {df.loc[i, 'Month']}; "
                 f"overall change {(df[c].iloc[-1] - df[c].iloc[0]) / df[c].iloc[0] * 100:+.2f}%")


def tool_scatter():
    df = st.data_editor(pd.DataFrame({"x (Study hours)": [1.0, 2, 3, 4, 5, 6, 7, 8],
                                      "y (Marks)": [35.0, 42, 50, 55, 63, 68, 77, 85]}),
                        num_rows="dynamic", key="sc_ed").dropna()
    if len(df) < 2:
        st.warning("Need at least 2 points.")
        return
    x, y = df.iloc[:, 0].to_numpy(), df.iloc[:, 1].to_numpy()
    r = np.corrcoef(x, y)[0, 1]
    m, c = np.polyfit(x, y, 1)
    show_fig(fig_scatter(x, y, df.columns[0], df.columns[1], "Scatter diagram", fit=True))
    strength = "strong" if abs(r) >= 0.7 else "moderate" if abs(r) >= 0.4 else "weak"
    direction = "positive" if r > 0 else "negative" if r < 0 else "no"
    st.success(f"Correlation coefficient r = **{r:.3f}** → {strength} {direction} correlation.")
    xp = st.number_input("Predict y for x =", value=float(x.max() + 1))
    st.info(f"Regression line y = {m:.3f}x + {c:.3f}  →  predicted y = **{m * xp + c:.2f}**")


def tool_hist():
    txt = st.text_area("Enter raw data (comma separated)",
                       "2, 5, 8, 9, 11, 13, 14, 15, 17, 19, 21, 22, 23, 24, 25, 26, 27, 28, 29, 31, 33, 35, 36, 38")
    bins = st.slider("Number of classes", 2, 10, 4)
    try:
        data = [float(v) for v in txt.replace("\n", ",").split(",") if v.strip()]
    except ValueError:
        st.error("Please enter numbers only.")
        return
    if len(data) < 2:
        return
    freq, edges = np.histogram(data, bins=bins)
    labels = [f"{edges[i]:.0f}-{edges[i + 1]:.0f}" for i in range(bins)]
    show_fig(fig_hist(labels, freq, "Histogram"))
    tab = pd.DataFrame({"Class": labels, "Frequency (f)": freq, "Cumulative f": np.cumsum(freq)})
    st.dataframe(tab, hide_index=True)
    st.info(f"Total Σf = **{freq.sum()}**   |   Modal class = **{labels[int(np.argmax(freq))]}**   |   "
            f"Mean = {np.mean(data):.2f}   |   Median = {np.median(data):.2f}")


def tool_caselet():
    st.markdown("**Percentage caselet solver** - a group of people split into two categories (e.g. boys / girls).")
    c1, c2 = st.columns(2)
    total = c1.number_input("Total number", 1, 100000, 60)
    pa = c2.slider("Category A share of total (%)", 0, 100, 40)
    c3, c4 = st.columns(2)
    ra = c3.slider("% of A with the attribute", 0, 100, 50)
    rb = c4.slider("% of B with the attribute", 0, 100, 25)
    a = total * pa / 100
    b = total - a
    xa, xb = a * ra / 100, b * rb / 100
    st.dataframe(pd.DataFrame({"Group": ["A", "B", "Total"], "Size": [a, b, total],
                               "With attribute": [xa, xb, xa + xb],
                               "Without": [a - xa, b - xb, total - xa - xb]}).round(2), hide_index=True)
    if xa + xb:
        st.info(f"Share of A among those with the attribute = **{xa / (xa + xb) * 100:.2f}%**; "
                f"overall percentage with the attribute = {(xa + xb) / total * 100:.2f}%")


def tool_web():
    st.markdown("Edit the table and the pie shares; the solver combines them like a web-based DI set.")
    a, b = st.columns(2)
    with a:
        reg = st.data_editor(pd.DataFrame({"Region": ["North", "South", "East", "West"],
                                           "Revenue": [70.0, 50, 40, 40]}), num_rows="dynamic", key="web_r").dropna()
    with b:
        prod = st.data_editor(pd.DataFrame({"Product": ["X", "Y", "Z"], "Share %": [40.0, 35, 25]}),
                              num_rows="dynamic", key="web_p").dropna()
    if reg.empty or prod.empty:
        return
    if abs(prod["Share %"].sum() - 100) > 0.01:
        st.warning(f"Product shares add up to {prod['Share %'].sum():g}%, not 100%.")
    total = reg["Revenue"].sum()
    prod = prod.assign(**{"Revenue (derived)": (prod["Share %"] / 100 * total).round(2)})
    c1, c2 = st.columns(2)
    with c1:
        show_fig(fig_bar(reg["Region"], reg["Revenue"], "Revenue by region"))
    with c2:
        show_fig(fig_pie(prod["Product"], prod["Share %"], "Revenue by product"))
    st.dataframe(prod, hide_index=True)
    st.info(f"Total revenue (from the table) = **{total:g}**; each product's revenue = share × total.")


def tool_missing():
    st.markdown("Leave a cell empty to mark it missing. Rule used: **Profit = Selling Price − Cost Price**.")
    df = pd.DataFrame({"Item": ["A", "B", "C"], "Cost Price": [200.0, 300.0, np.nan],
                       "Selling Price": [250.0, np.nan, 450.0], "Profit": [50.0, 60.0, 90.0]})
    ed = st.data_editor(df, num_rows="dynamic", key="miss_ed")
    if st.button("Solve missing values"):
        out = ed.copy()
        cols = ["Cost Price", "Selling Price", "Profit"]
        for i, r in out.iterrows():
            miss = [c for c in cols if pd.isna(r[c])]
            if len(miss) == 1:
                m = miss[0]
                if m == "Cost Price":
                    out.at[i, m] = r["Selling Price"] - r["Profit"]
                elif m == "Selling Price":
                    out.at[i, m] = r["Cost Price"] + r["Profit"]
                else:
                    out.at[i, m] = r["Selling Price"] - r["Cost Price"]
            elif len(miss) > 1:
                st.warning(f"Row {r['Item']}: more than one value missing - cannot solve.")
        out["Profit %"] = (out["Profit"] / out["Cost Price"] * 100).round(2)
        st.dataframe(out, hide_index=True)
        st.info(f"Overall profit % = **{out['Profit'].sum() / out['Cost Price'].sum() * 100:.2f}%**")


# ----------------------------------------------------------------------------
# TOPICS: icon, concept notes, solver
# ----------------------------------------------------------------------------
TOPICS = {
    "Clocks": ("🕒", """
**Key ideas**
- Minute hand moves 6° per minute; hour hand moves 0.5° per minute (30° per hour).
- Angle between hands: **θ = |30H − 5.5M|** (if θ > 180°, use 360° − θ).
- Hands coincide **11 times** in 12 hours, and are opposite 11 times.
- Hands coincide between H and H+1 at **M = 60H/11** minutes past H.
- Hands are at right angles 22 times in 12 hours (44 times a day).

**Example:** At 3:30 → |90 − 165| = 75°.
""", tool_clock),
    "Calendars": ("📅", """
**Key ideas**
- Ordinary year = 365 days = 52 weeks + **1 odd day**; leap year = **2 odd days**.
- Leap year: divisible by 4; century years only if divisible by 400.
- Odd days: 100 years → **5**, 200 → **3**, 300 → **1**, 400 → **0**.
- Day of week = (odd days up to the date) mod 7, counting from a known reference date.
- Odd days in months: Jan 3, Feb 0/1, Mar 3, Apr 2, May 3, Jun 2, Jul 3, Aug 3, Sep 2, Oct 3, Nov 2, Dec 3.

**Example:** 1 Jan 2000 = Saturday → 1 Jan 2001 = Monday (366 days, +2).
""", tool_calendar),
    "Types of Data": ("🗂️", """
**Key ideas**
- **Qualitative (categorical):** nominal (no order - colour, city) and ordinal (ordered - grade, rating).
- **Quantitative (numerical):** discrete (counts - children, cars) and continuous (measurements - height, time).
- Scales: nominal < ordinal < interval < ratio.
- Primary data is collected first-hand; secondary data comes from existing sources.
""", tool_types),
    "Tabulation": ("📋", """
**Key ideas**
- Read row/column headings and **units** first.
- Row total = sum across; column total = sum down.
- Percentage = part ÷ whole × 100; **% change = (new − old) ÷ old × 100**.
- Average = total ÷ number of items; ratio compares two quantities (a : b).
""", tool_tab),
    "Bar Graph": ("📊", """
**Key ideas**
- Bars compare categories; the **bar height** (or length) is the value. Check the scale on the axis.
- Bars are separated by gaps (unlike a histogram).
- Typical questions: highest / lowest, difference, ratio, average, % increase.
- Multiple/grouped bars compare several series side by side.
""", tool_bar),
    "Pie Chart": ("🥧", """
**Key ideas**
- A pie shows parts of a whole = **100% = 360°**.
- Central angle = (value ÷ total) × 360°.
- Value of a sector = (percentage ÷ 100) × total amount.
- 1% = 3.6°.
""", tool_pie),
    "Line Graph": ("📈", """
**Key ideas**
- A line graph shows **trends over time**; read values at points on the line.
- Steeper line = faster change; flat line = no change.
- % growth = (later − earlier) ÷ earlier × 100; compare multiple lines for gaps and crossovers.
""", tool_line),
    "Scatter Diagram": ("🔵", """
**Key ideas**
- Each point is a pair (x, y); the pattern shows the **relationship between two variables**.
- Positive correlation: both rise together; negative: one rises as the other falls; none: no pattern.
- Correlation coefficient r lies between −1 and +1; the line of best fit is used for prediction.
- Correlation does not imply causation. Beware of outliers.
""", tool_scatter),
    "Histogram": ("📶", """
**Key ideas**
- Bars **touch** because classes are continuous; **frequency = bar height** (equal class widths).
- Modal class = tallest bar. Total = **Σf**. Cumulative frequency = running total.
- Class width = upper limit − lower limit; class mark = (lower + upper) ÷ 2.
""", tool_hist),
    "Caselet DI": ("📰", """
**Key ideas**
- Data is given in a **paragraph**; convert it into a table first.
- Work step by step: total → groups → percentages of groups.
- Watch the base: "% of boys" is not "% of the class".
- Check that the parts add up to the total.
""", tool_caselet),
    "Web-Based DI": ("🌐", """
**Key ideas**
- Two or more charts/tables describe the **same data set** and must be combined.
- Find the link (usually a total or a common category) between the sources.
- Derive missing numbers: revenue of a product = share % × total revenue.
- Keep units consistent across sources.
""", tool_web),
    "Missing Data DI": ("🧩", """
**Key ideas**
- Some cells are blank; use the **relationships** between values to fill them.
- Examples: Profit = SP − CP; Total = sum of parts; Average × n = Sum.
- Solve rows/columns with only one unknown first, then use the results for the rest.
""", tool_missing),
}



# ----------------------------------------------------------------------------
# PROGRESS HELPERS
# ----------------------------------------------------------------------------
TARGET_SECS = {"Beginner": 30, "Intermediate": 60, "Advanced": 90}


def today():
    return dt.date.today().isoformat()


def topic_stats(prog, topic):
    n = sum(1 for q in QUESTIONS if q["topic"] == topic)
    att = sum(1 for i in range(n) if f"{topic}|{i}" in prog["answers"])
    cor = sum(1 for i in range(n) if prog["answers"].get(f"{topic}|{i}", {}).get("correct"))
    return n, att, cor


def topic_done(prog, topic):
    n, att, _ = topic_stats(prog, topic)
    return topic in prog["notes"] and att == n


def topic_totals(prog):
    """topic -> [attempted, correct] across static bank + generated + mock tests."""
    tot = {t: [0, 0] for t in TOPICS}
    for t in TOPICS:
        _, a, c = topic_stats(prog, t)
        g = prog["gen"].get(t, [0, 0])
        tot[t][0] += a + g[0]
        tot[t][1] += c + g[1]
    for ts in prog["tests"]:
        for t, v in ts.get("topics", {}).items():
            if t in tot:
                tot[t][0] += v[0]
                tot[t][1] += v[1]
    return tot


def record(prog, topic, correct):
    """Record one generated-question attempt."""
    g = prog["gen"].setdefault(topic, [0, 0])
    g[0] += 1
    g[1] += int(bool(correct))
    prog["days"][today()] = prog["days"].get(today(), 0) + 1


def streak(prog):
    d = dt.date.today()
    if prog["days"].get(d.isoformat(), 0) == 0:
        d -= dt.timedelta(days=1)
    s = 0
    while prog["days"].get(d.isoformat(), 0) > 0:
        s += 1
        d -= dt.timedelta(days=1)
    return s


# ----------------------------------------------------------------------------
# UNLIMITED QUESTION GENERATORS (random data every time, answers computed)
# ----------------------------------------------------------------------------
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def num_opts(rng, ans, step, fmt=lambda v: f"{v:g}", nonneg=True, maxv=None):
    ans = round(float(ans), 2)
    cands = [ans]
    pool = [-3, -2, -1, 1, 2, 3, 4, -4]
    rng.shuffle(pool)
    for m in pool:
        v = round(ans + m * step, 2)
        if (v >= 0 or not nonneg) and (maxv is None or v <= maxv) and v not in cands:
            cands.append(v)
        if len(cands) == 4:
            break
    k = 1
    while len(cands) < 4:
        v = round(ans + (4 + k) * step, 2)
        if maxv is not None and v > maxv:
            v = round(ans - (4 + k) * step, 2)
        cands.append(v)
        k += 1
    cands = cands[:4]
    rng.shuffle(cands)
    return [fmt(v) for v in cands], cands.index(ans)


def str_opts(rng, ans, distractors):
    opts = [ans]
    for d in distractors:
        if d not in opts:
            opts.append(d)
    opts = opts[:4]
    rng.shuffle(opts)
    return opts, opts.index(ans)


def mixed(fr):
    w = fr.numerator // fr.denominator
    r = fr - w
    return f"{w}" if r == 0 else (f"{w} {r}" if w else f"{r}")


def pct_fmt(v):
    return f"{v:g}%"


def gen_clocks(rng):
    if rng.random() < 0.7:
        h = rng.randint(1, 12)
        m = rng.choice(list(range(0, 60, 5)) + [rng.randint(1, 59)])
        th = abs(30 * h - 5.5 * m)
        a = min(th, 360 - th)
        opts, i = num_opts(rng, a, 7.5, lambda v: f"{v:g}°", maxv=180)
        sol = f"θ = |30×{h} − 5.5×{m}| = {th:g}°."
        if th > 180:
            sol += f" Since {th:g}° > 180°, the angle = 360° − {th:g}° = {a:g}°."
        return Q("Clocks", "Beginner" if m % 15 == 0 else "Intermediate",
                 f"What is the angle between the hands of a clock at {h}:{m:02d}?", opts, i, sol)
    h = rng.randint(1, 10)
    x = Fraction(60 * h, 11)
    ans = f"{mixed(x)} min past {h}"
    dis = [f"{mixed(Fraction(60 * (h + 1), 11))} min past {h}",
           f"{mixed(Fraction(60 * (h - 1), 11)) if h > 1 else mixed(Fraction(60 * (h + 2), 11))} min past {h}",
           f"{5 * h} min past {h}", f"{5 * h + 1} min past {h}"]
    opts, i = str_opts(rng, ans, dis)
    return Q("Clocks", "Advanced", f"At what time between {h} and {h + 1} o'clock do the hands coincide?",
             opts, i, f"Coincide when 30H = 5.5M → M = 60H/11 = 60×{h}/11 = {mixed(x)} minutes past {h}.")


def gen_calendars(rng):
    if rng.random() < 0.75:
        d = dt.date(1990, 1, 1) + dt.timedelta(days=rng.randint(0, 365 * 70))
        ans = WEEKDAYS[d.weekday()]
        n = (d - dt.date(2000, 1, 1)).days
        r = n % 7
        opts, i = str_opts(rng, ans, rng.sample([w for w in WEEKDAYS if w != ans], 3))
        return Q("Calendars", "Intermediate", f"What day of the week was/is {d.strftime('%d %B %Y')}?", opts, i,
                 f"1 Jan 2000 was a Saturday. Day difference to {d.strftime('%d %b %Y')} = {n}; "
                 f"{n} mod 7 = {r}; Saturday + {r} = {ans}.")
    y = rng.choice([100, 200, 300, 400, 500, 600, 700, 800])
    leaps = y // 4 - y // 100 + y // 400
    odd = (y + leaps) % 7
    others = rng.sample([v for v in range(7) if v != odd], 3)
    opts, i = str_opts(rng, str(odd), [str(v) for v in others])
    return Q("Calendars", "Beginner", f"How many odd days are there in {y} years?", opts, i,
             f"{y} years contain {leaps} leap years. Odd days = ({y} + {leaps}) mod 7 = {odd}.")


TYPE_BANK = [
    ("The number of cars in a parking lot", "Quantitative - discrete"),
    ("Time taken to run 100 m", "Quantitative - continuous"),
    ("Blood group of patients", "Qualitative - nominal"),
    ("Satisfaction level: low / medium / high", "Qualitative - ordinal"),
    ("Temperature of a city in °C", "Quantitative - continuous"),
    ("Number of goals scored in a match", "Quantitative - discrete"),
    ("Colour of cars sold", "Qualitative - nominal"),
    ("Position in a race (1st, 2nd, 3rd)", "Qualitative - ordinal"),
    ("Weight of newborn babies", "Quantitative - continuous"),
    ("Number of students absent today", "Quantitative - discrete"),
    ("Mother tongue of employees", "Qualitative - nominal"),
    ("Education level: school / graduate / postgraduate", "Qualitative - ordinal"),
    ("Distance travelled by a bus", "Quantitative - continuous"),
    ("Number of defective items in a batch", "Quantitative - discrete"),
]
TYPE_CHOICES = ["Qualitative - nominal", "Qualitative - ordinal",
                "Quantitative - discrete", "Quantitative - continuous"]


def gen_types(rng):
    desc, ans = rng.choice(TYPE_BANK)
    opts = TYPE_CHOICES[:]
    rng.shuffle(opts)
    why = {"Quantitative - discrete": "it is a count (whole numbers).",
           "Quantitative - continuous": "it is measured and can take any value in a range.",
           "Qualitative - nominal": "it is a category with no natural order.",
           "Qualitative - ordinal": "it is a category with a natural order."}[ans]
    return Q("Types of Data", "Beginner", f"“{desc}” is which type of data?", opts, opts.index(ans),
             f"It is {ans}, because {why}")


def gen_tab(rng):
    while True:
        regs = rng.sample(["North", "South", "East", "West", "Central"], 3)
        data = {"Region": regs}
        for qn in ["Q1", "Q2", "Q3"]:
            data[qn] = [rng.randrange(80, 200, 5) for _ in regs]
        totals = [data["Q1"][i] + data["Q2"][i] + data["Q3"][i] for i in range(3)]
        if totals.count(max(totals)) == 1:
            break
    chart = dict(kind="table", data=data)
    t = rng.choice(["col", "best", "pct"])
    if t == "col":
        qn = rng.choice(["Q1", "Q2", "Q3"])
        ans = sum(data[qn])
        opts, i = num_opts(rng, ans, 10, lambda v: f"{v:g}")
        return Q("Tabulation", "Beginner", f"What is the total sales of all regions in {qn}?", opts, i,
                 f"{' + '.join(map(str, data[qn]))} = {ans}.", chart)
    if t == "best":
        ans = regs[totals.index(max(totals))]
        opts, i = str_opts(rng, ans, [r for r in regs if r != ans] + ["None of these"])
        return Q("Tabulation", "Intermediate", "Which region has the highest total sales over Q1-Q3?", opts, i,
                 "Totals: " + ", ".join(f"{r} = {v}" for r, v in zip(regs, totals)) + f". Highest: {ans}.", chart)
    j = rng.randrange(3)
    a, b = data["Q1"][j], data["Q3"][j]
    ans = round((b - a) / a * 100, 2)
    opts, i = num_opts(rng, ans, 5, pct_fmt, nonneg=False)
    return Q("Tabulation", "Advanced", f"Percentage change in {regs[j]}'s sales from Q1 to Q3 (− means decrease)?",
             opts, i, f"({b} − {a})/{a} × 100 = {ans:g}%.", chart)


def gen_bar(rng):
    while True:
        y0 = rng.randint(2015, 2022)
        labels = [str(y0 + k) for k in range(5)]
        vals = [rng.randrange(20, 100, 5) for _ in labels]
        if vals.count(max(vals)) == 1:
            break
    title = rng.choice(["Profit (₹ lakh)", "Sales (units '000)", "Production (tonnes)"])
    chart = dict(kind="bar", labels=labels, values=vals, title=title)
    t = rng.choice(["avg", "max", "pct"])
    if t == "avg":
        ans = round(sum(vals) / 5, 2)
        opts, i = num_opts(rng, ans, 2)
        return Q("Bar Graph", "Intermediate", "What is the average yearly value shown in the graph?", opts, i,
                 f"({' + '.join(map(str, vals))})/5 = {sum(vals)}/5 = {ans:g}.", chart)
    if t == "max":
        ans = labels[vals.index(max(vals))]
        opts, i = str_opts(rng, ans, rng.sample([l for l in labels if l != ans], 3))
        return Q("Bar Graph", "Beginner", "In which year is the value the highest?", opts, i,
                 f"The tallest bar is {ans} ({max(vals)}).", chart)
    k = rng.randrange(4)
    ans = round((vals[k + 1] - vals[k]) / vals[k] * 100, 2)
    opts, i = num_opts(rng, ans, 5, pct_fmt, nonneg=False)
    return Q("Bar Graph", "Advanced", f"Percentage change from {labels[k]} to {labels[k + 1]} (− means decrease)?",
             opts, i, f"({vals[k + 1]} − {vals[k]})/{vals[k]} × 100 = {ans:g}%.", chart)


def gen_pie(rng):
    cats = rng.sample(["Rent", "Food", "Transport", "Savings", "Education", "Medical", "Utilities", "Others"], 5)
    parts = [5] * 5
    for _ in range(15):
        parts[rng.randrange(5)] += 5
    total = rng.choice([40000, 48000, 60000, 72000, 80000, 90000])
    chart = dict(kind="pie", labels=cats, values=parts, title="Expenditure (%)")
    t = rng.choice(["angle", "amt", "diff"])
    i0 = rng.randrange(5)
    if t == "angle":
        ans = round(parts[i0] * 3.6, 2)
        opts, i = num_opts(rng, ans, 9, lambda v: f"{v:g}°")
        return Q("Pie Chart", "Beginner", f"What is the central angle of the '{cats[i0]}' sector?", opts, i,
                 f"{parts[i0]}% of 360° = {ans:g}°.", chart)
    fmt = lambda v: f"₹{v:,.0f}"
    if t == "amt":
        ans = parts[i0] * total / 100
        opts, i = num_opts(rng, ans, total * 0.05, fmt)
        return Q("Pie Chart", "Intermediate", f"Total income is ₹{total:,}. How much is spent on '{cats[i0]}'?",
                 opts, i, f"{parts[i0]}% of {total:,} = ₹{ans:,.0f}.", chart)
    ans = (max(parts) - min(parts)) * total / 100
    opts, i = num_opts(rng, ans, total * 0.05, fmt)
    return Q("Pie Chart", "Advanced",
             f"Total income is ₹{total:,}. How much more is spent on the largest sector than the smallest?",
             opts, i, f"({max(parts)}% − {min(parts)}%) of {total:,} = ₹{ans:,.0f}.", chart)


def gen_line(rng):
    while True:
        a, b = [rng.randrange(20, 40, 5)], [rng.randrange(15, 35, 5)]
        for _ in range(5):
            a.append(max(10, a[-1] + rng.choice([-5, 0, 5, 5, 10])))
            b.append(max(10, b[-1] + rng.choice([-5, 0, 5, 5, 10])))
        diffs = [x - y for x, y in zip(a, b)]
        if diffs.count(max(diffs)) == 1:
            break
    chart = dict(kind="line", x=MONTHS, series={"A": a, "B": b}, title="Monthly sales (units)")
    t = rng.choice(["growth", "gap", "avg"])
    if t == "growth":
        ans = round((a[-1] - a[0]) / a[0] * 100, 2)
        opts, i = num_opts(rng, ans, 10, pct_fmt, nonneg=False)
        return Q("Line Graph", "Advanced", "Percentage growth of Product A from Jan to Jun?", opts, i,
                 f"({a[-1]} − {a[0]})/{a[0]} × 100 = {ans:g}%.", chart)
    if t == "gap":
        ans = MONTHS[diffs.index(max(diffs))]
        opts, i = str_opts(rng, ans, rng.sample([m for m in MONTHS if m != ans], 3))
        return Q("Line Graph", "Intermediate", "In which month is the lead of A over B the largest?", opts, i,
                 "A − B per month: " + ", ".join(map(str, diffs)) + f" → largest in {ans}.", chart)
    ans = round(sum(b) / 6, 2)
    opts, i = num_opts(rng, ans, 2)
    return Q("Line Graph", "Beginner", "What is the average monthly sales of Product B?", opts, i,
             f"({' + '.join(map(str, b))})/6 = {sum(b)}/6 = {ans:g}.", chart)


def gen_scatter(rng):
    xs = list(range(1, 9))
    slope = rng.choice([-4, -3, 3, 4, 5, 6])
    base = rng.randint(30, 60) if slope > 0 else rng.randint(70, 100)
    ys = [int(base + slope * x + rng.randint(-2, 2)) for x in xs]
    xl, yl = ("Hours", "Score") if slope > 0 else ("Price", "Demand")
    chart = dict(kind="scatter", x=xs, y=ys, xl=xl, yl=yl)
    t = rng.choice(["corr", "read", "diff"])
    if t == "corr":
        ans = "Positive" if slope > 0 else "Negative"
        opts, i = str_opts(rng, ans, [v for v in ["Positive", "Negative", "Zero", "Cannot be said"] if v != ans])
        return Q("Scatter Diagram", "Beginner", "What type of correlation does the scatter diagram show?", opts, i,
                 f"y {'rises' if slope > 0 else 'falls'} as x increases → {ans.lower()} correlation.", chart)
    if t == "read":
        x = rng.randint(1, 8)
        opts, i = num_opts(rng, ys[x - 1], 3)
        return Q("Scatter Diagram", "Beginner", f"What is the value of {yl} when {xl} = {x}?", opts, i,
                 f"Read the point at x = {x}: y = {ys[x - 1]}.", chart)
    x1, x2 = sorted(rng.sample(xs, 2))
    ans = ys[x2 - 1] - ys[x1 - 1]
    opts, i = num_opts(rng, ans, 3, nonneg=False)
    return Q("Scatter Diagram", "Intermediate", f"Change in {yl} when {xl} goes from {x1} to {x2}?", opts, i,
             f"{ys[x2 - 1]} − {ys[x1 - 1]} = {ans}.", chart)


def gen_hist(rng):
    while True:
        start, k = rng.choice([0, 10, 20]), rng.choice([4, 5])
        labels = [f"{start + j * 10}-{start + (j + 1) * 10}" for j in range(k)]
        f = [rng.randint(3, 15) for _ in range(k)]
        if f.count(max(f)) == 1:
            break
    chart = dict(kind="hist", labels=labels, freqs=f)
    t = rng.choice(["total", "modal", "cum"])
    if t == "total":
        opts, i = num_opts(rng, sum(f), 2)
        return Q("Histogram", "Beginner", "What is the total frequency?", opts, i,
                 f"{' + '.join(map(str, f))} = {sum(f)}.", chart)
    if t == "modal":
        ans = labels[f.index(max(f))]
        opts, i = str_opts(rng, ans, rng.sample([l for l in labels if l != ans], 3))
        return Q("Histogram", "Beginner", "Which is the modal class?", opts, i,
                 f"The tallest bar ({max(f)}) is the class {ans}.", chart)
    j = rng.randint(1, k - 2)
    ans = sum(f[:j + 1])
    opts, i = num_opts(rng, ans, 2)
    return Q("Histogram", "Intermediate", f"What is the cumulative frequency up to the class {labels[j]}?", opts, i,
             f"{' + '.join(map(str, f[:j + 1]))} = {ans}.", chart)


def gen_caselet(rng):
    while True:
        T = rng.choice([60, 80, 100, 120, 150, 200, 240])
        pa, ra, rb = rng.choice([20, 25, 30, 40, 50, 60, 75]), rng.choice([20, 25, 40, 50, 60, 75]), \
            rng.choice([10, 20, 25, 40, 50, 60])
        a, b = T * pa / 100, T - T * pa / 100
        xa, xb = a * ra / 100, b * rb / 100
        if all(float(v).is_integer() for v in (a, b, xa, xb)) and xa + xb > 0:
            break
    A, B = rng.choice([("boys", "girls"), ("men", "women"), ("males", "females")])
    attr = rng.choice(["play cricket", "own a smartphone", "use the library"])
    ctx = f"A group has {T} members; {pa}% of them are {A}. {ra}% of the {A} and {rb}% of the {B} {attr}."
    t = rng.choice(["total", "share", "without"])
    if t == "total":
        ans = int(xa + xb)
        opts, i = num_opts(rng, ans, 3)
        return Q("Caselet DI", "Intermediate", f"How many members of the group {attr}?", opts, i,
                 f"{A}: {int(a)} × {ra}% = {int(xa)}; {B}: {int(b)} × {rb}% = {int(xb)}. Total = {ans}.", context=ctx)
    if t == "share":
        ans = round(xa / (xa + xb) * 100, 2)
        opts, i = num_opts(rng, ans, 5, pct_fmt)
        return Q("Caselet DI", "Advanced", f"What percentage of those who {attr} are {A}?", opts, i,
                 f"{int(xa)} / {int(xa + xb)} × 100 = {ans:g}%.", context=ctx)
    ans = int(b - xb)
    opts, i = num_opts(rng, ans, 3)
    return Q("Caselet DI", "Beginner", f"How many {B} in the group do NOT {attr}?", opts, i,
             f"{B}: {int(b)}; those who {attr}: {int(xb)}; others = {int(b)} − {int(xb)} = {ans}.", context=ctx)


def gen_web(rng):
    T = rng.choice([200, 240, 300, 400])
    rp = [10] * 4
    for _ in range(12):
        rp[rng.randrange(4)] += 5
    reg = rng.sample(["North", "South", "East", "West", "Central"], 4)
    rev = [T * p // 100 for p in rp]
    pp = [15] * 3
    for _ in range(11):
        pp[rng.randrange(3)] += 5
    prods = ["X", "Y", "Z"]
    chart = dict(kind="web", pie=dict(labels=prods, values=pp, title="Revenue by product (%)"),
                 data={"Region": reg, "Revenue (₹ cr)": rev})
    ctx = "The pie chart shows each product's share of total revenue; the table shows revenue by region."
    k, j = rng.randrange(3), rng.randrange(4)
    prev = T * pp[k] // 100
    t = rng.choice(["prod", "pct", "diff"])
    if t == "prod":
        opts, i = num_opts(rng, prev, 10)
        return Q("Web-Based DI", "Beginner", f"What is the revenue (₹ crore) from Product {prods[k]}?", opts, i,
                 f"Total = {' + '.join(map(str, rev))} = {T}. {pp[k]}% of {T} = {prev}.", chart, ctx)
    if t == "pct":
        ans = round(rev[j] / prev * 100, 2)
        opts, i = num_opts(rng, ans, 5, pct_fmt)
        return Q("Web-Based DI", "Advanced",
                 f"{reg[j]}'s revenue is what percent of Product {prods[k]}'s revenue?", opts, i,
                 f"Product {prods[k]} = {pp[k]}% of {T} = {prev}. {rev[j]}/{prev} × 100 = {ans:g}%.", chart, ctx)
    ans = abs(prev - rev[j])
    opts, i = num_opts(rng, ans, 10)
    return Q("Web-Based DI", "Intermediate",
             f"By how much (₹ crore) does Product {prods[k]}'s revenue differ from {reg[j]}'s revenue?", opts, i,
             f"Product {prods[k]} = {pp[k]}% of {T} = {prev}; |{prev} − {rev[j]}| = {ans}.", chart, ctx)


def gen_missing(rng):
    cp = [rng.randrange(100, 500, 10) for _ in range(3)]
    pr = [rng.randrange(20, 100, 10) for _ in range(3)]
    sp = [c + p for c, p in zip(cp, pr)]
    chart = dict(kind="table", data={
        "Item": ["A", "B", "C"],
        "Cost Price": [str(cp[0]), "?", str(cp[2])],
        "Selling Price": ["?", str(sp[1]), str(sp[2])],
        "Profit": [str(pr[0]), str(pr[1]), "?"]})
    # row A: SP hidden; row B: CP hidden; row C: Profit hidden
    t = rng.choice(["cell", "tp", "pct"])
    if t == "cell":
        r = rng.randrange(3)
        name, ans, sol = [("Selling Price of A", sp[0], f"SP = CP + Profit = {cp[0]} + {pr[0]} = {sp[0]}."),
                          ("Cost Price of B", cp[1], f"CP = SP − Profit = {sp[1]} − {pr[1]} = {cp[1]}."),
                          ("Profit on C", pr[2], f"Profit = SP − CP = {sp[2]} − {cp[2]} = {pr[2]}.")][r]
        opts, i = num_opts(rng, ans, 10)
        return Q("Missing Data DI", "Beginner", f"Find the missing value: {name}.", opts, i, sol, chart)
    if t == "tp":
        opts, i = num_opts(rng, sum(pr), 10)
        return Q("Missing Data DI", "Intermediate", "Find the total profit on A, B and C.", opts, i,
                 f"Profit on C = {sp[2]} − {cp[2]} = {pr[2]}. Total = {pr[0]} + {pr[1]} + {pr[2]} = {sum(pr)}.", chart)
    ans = round(sum(pr) / sum(cp) * 100, 2)
    opts, i = num_opts(rng, ans, 2.5, pct_fmt)
    return Q("Missing Data DI", "Advanced", "Find the overall profit percentage on the total cost of A, B and C.",
             opts, i, f"CP of B = {sp[1]} − {pr[1]} = {cp[1]}. Total CP = {sum(cp)}, total profit = {sum(pr)}. "
                      f"{sum(pr)}/{sum(cp)} × 100 = {ans:g}%.", chart)


GENERATORS = {"Clocks": gen_clocks, "Calendars": gen_calendars, "Types of Data": gen_types,
              "Tabulation": gen_tab, "Bar Graph": gen_bar, "Pie Chart": gen_pie, "Line Graph": gen_line,
              "Scatter Diagram": gen_scatter, "Histogram": gen_hist, "Caselet DI": gen_caselet,
              "Web-Based DI": gen_web, "Missing Data DI": gen_missing}

# ----------------------------------------------------------------------------
# SHORTCUTS, QUICK TABLES, EXAM STRATEGY
# ----------------------------------------------------------------------------
SHORTCUTS = {
    "Clocks": ["Hour hand: 30°/hour = 0.5°/min. Minute hand: 6°/min. Relative speed = 5.5°/min.",
               "Hands coincide every 65 5/11 min (720/11) and are at right angles 22 times in 12 hours.",
               "In 12 hours the hands coincide 11 times and are opposite 11 times.",
               "Angle = |30H − 5.5M|; if it exceeds 180°, subtract it from 360°."],
    "Calendars": ["Century odd days: 100 yrs = 5, 200 = 3, 300 = 1, 400 = 0.",
                  "Leap year: divisible by 4, but a century year must be divisible by 400.",
                  "1 Jan moves forward by 1 weekday each year, and by 2 after a leap year.",
                  "In a non-leap year these months start on the same day: Jan-Oct, Feb-Mar-Nov, Apr-Jul, Sep-Dec."],
    "Types of Data": ["Count → discrete; measure → continuous.",
                      "Categories with an order → ordinal; without order → nominal.",
                      "Ratio scale has a true zero (height, weight); temperature in °C is interval."],
    "Tabulation": ["Read headings and units (thousands / lakhs / crore) before anything else.",
                   "% change = (new − old) ÷ old × 100; the base is always the OLD value.",
                   "If answer options are far apart, estimate with rounded numbers instead of exact sums."],
    "Bar Graph": ["Check whether the axis starts at zero; truncated axes distort ratios.",
                  "If options differ widely, estimate bar heights instead of calculating exactly.",
                  "Compare fractions by cross-multiplication rather than dividing."],
    "Pie Chart": ["1% = 3.6°, 10% = 36°, 25% = 90°.", "Angle ratio = value ratio.",
                  "Sector value = (angle ÷ 360) × total."],
    "Line Graph": ["Steeper slope = faster change; compare slopes visually first.",
                   "Highest % growth is not always highest absolute growth: a small base inflates %.",
                   "Look for crossover points to answer 'when did A overtake B' quickly."],
    "Scatter Diagram": ["r close to ±1 → strong relationship; close to 0 → weak.",
                        "Outliers can distort correlation.",
                        "Predict only within the observed range (interpolation); extrapolation is risky."],
    "Histogram": ["Total = Σf; modal class = tallest bar when class widths are equal.",
                  "Class mark = (lower + upper) ÷ 2. Mean ≈ Σ(f × class mark) ÷ Σf.",
                  "Median class = first class where cumulative frequency ≥ n/2."],
    "Caselet DI": ["Convert the paragraph into a table first, then solve.",
                   "Start from the total and move down: group → sub-group.",
                   "Know fractions: 25% = 1/4, 20% = 1/5, 12.5% = 1/8, 33.33% = 1/3."],
    "Web-Based DI": ["Find the link between the sources (a total or a common category).",
                     "Derive the missing table once, then answer all questions from it.",
                     "Keep units consistent when combining sources."],
    "Missing Data DI": ["Solve the row/column with only one blank first.",
                        "Missing term = Average × n − sum of known terms.",
                        "Use identities: Profit = SP − CP, Total = sum of parts."],
}

FRACTIONS = pd.DataFrame({
    "Fraction": ["1/2", "1/3", "1/4", "1/5", "1/6", "1/7", "1/8", "1/9", "1/10", "1/11", "1/12", "1/15", "1/16", "1/20"],
    "Percentage": ["50%", "33.33%", "25%", "20%", "16.67%", "14.28%", "12.5%", "11.11%", "10%", "9.09%", "8.33%",
                   "6.67%", "6.25%", "5%"]})
SQUARES = pd.DataFrame({"n": range(11, 31), "n²": [n * n for n in range(11, 31)],
                        "n³": [n ** 3 for n in range(11, 31)]})
STRATEGY = [
    "Spend 30-60 seconds scanning a DI set; solve the questions that need the least calculation first.",
    "Approximate when the answer options are far apart; calculate exactly only when they are close.",
    "Always check units and the axis scale (thousands, lakhs, truncated axes).",
    "With −0.25 marking, a blind guess has almost zero expected gain; if you can eliminate even one "
    "option, guessing pays.",
    "Target times used in this app: Beginner 30 s, Intermediate 60 s, Advanced 90 s per question.",
    "Review wrong answers the same day - the 'Review incorrect' tab and Bookmarks are built for this.",
]

# ----------------------------------------------------------------------------
# UI HELPERS
# ----------------------------------------------------------------------------
def hero(title, sub="", right=""):
    st.markdown(f"<div class='hero'><div><h1>{title}</h1><p>{sub}</p></div>"
                f"<div class='hero-r'>{right}</div></div>", unsafe_allow_html=True)


def kpis(items):
    cards = "".join(f"<div class='kpi'><div class='i'>{i}</div><div class='v'>{v}</div>"
                    f"<div class='l'>{l}</div></div>" for i, v, l in items)
    st.markdown(f"<div class='kpis'>{cards}</div>", unsafe_allow_html=True)


def qheader(q):
    st.markdown(f"<span class='badge b-{q['level']}'>{q['level']}</span>"
                f"<span class='chip'>{q['topic']}</span>", unsafe_allow_html=True)


def render_q_body(q):
    if q.get("context"):
        st.info(q["context"])
    if q.get("chart"):
        render_chart(q["chart"])
    st.markdown(f"#### {q['q']}")


def show_options(q, sel):
    for i, o in enumerate(q["options"]):
        cls = "opt-correct" if i == q["ans"] else ("opt-wrong" if i == sel else "")
        mark = " ✓" if i == q["ans"] else (" ✗" if i == sel else "")
        st.markdown(f"<div class='opt {cls}'><b>{LETTERS[i]}.</b> {_html.escape(str(o))}{mark}</div>",
                    unsafe_allow_html=True)


def solution_box(q):
    st.markdown(f"<div class='sol'><b>Solution:</b> {_html.escape(q['sol'])}</div>", unsafe_allow_html=True)


def q_uid(q):
    raw = q["topic"] + q["q"] + "|".join(map(str, q["options"])) + str(q.get("context")) + \
          json.dumps(q.get("chart"), default=str)
    return hashlib.md5(raw.encode()).hexdigest()[:12]


def _clean(q):
    return json.loads(json.dumps(q, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


def is_bookmarked(q):
    uid = q_uid(q)
    return any(b["uid"] == uid for b in get_prog()["bookmarks"])


def toggle_bookmark(q):
    prog = get_prog()
    uid = q_uid(q)
    if any(b["uid"] == uid for b in prog["bookmarks"]):
        prog["bookmarks"] = [b for b in prog["bookmarks"] if b["uid"] != uid]
    else:
        b = _clean(q)
        b["uid"] = uid
        prog["bookmarks"].append(b)
    save_prog(prog)


def bm_button(q, key):
    st.button("★ Bookmarked" if is_bookmarked(q) else "☆ Bookmark", key=key,
              on_click=toggle_bookmark, args=(q,))


def questions_form(qs, prefix, label):
    """Exam-style form: returns the list of picks when submitted, else None."""
    with st.form(f"form_{prefix}"):
        picks = []
        for n, q in enumerate(qs, 1):
            with st.container(border=True):
                qheader(q)
                if q.get("context"):
                    st.info(q["context"])
                if q.get("chart"):
                    render_chart(q["chart"])
                st.markdown(f"**Q{n}. {q['q']}**")
                picks.append(st.radio("Options", range(4), index=None, key=f"{prefix}_{n}",
                                      label_visibility="collapsed",
                                      format_func=lambda i, q=q: f"{LETTERS[i]}. {q['options'][i]}"))
        ok = st.form_submit_button(label, type="primary")
    return picks if ok else None


def score_picks(qs, picks, neg=0.0):
    sc, per = 0.0, {}
    for q, p in zip(qs, picks):
        v = per.setdefault(q["topic"], [0, 0, 0])  # attempted, correct, total
        v[2] += 1
        if p is None:
            continue
        v[0] += 1
        if p == q["ans"]:
            sc += 1
            v[1] += 1
        else:
            sc -= neg
    return round(sc, 2), per


def review_list(qs, picks):
    for n, (q, p) in enumerate(zip(qs, picks), 1):
        ok = p == q["ans"]
        icon = "✅" if ok else ("⚪" if p is None else "❌")
        with st.expander(f"{icon} Q{n}. [{q['topic']}] {q['q']}"):
            if q.get("context"):
                st.info(q["context"])
            if q.get("chart"):
                render_chart(q["chart"])
            show_options(q, p)
            solution_box(q)


def accuracy_chart(per_topic):
    """per_topic: {topic: [attempted, correct, ...]} -> horizontal accuracy bars."""
    rows = [(t, v[1] / v[0] * 100) for t, v in per_topic.items() if v[0]]
    if not rows:
        st.caption("No attempts yet.")
        return
    rows.sort(key=lambda r: r[1])
    fig, ax = plt.subplots(figsize=(6, 0.42 * len(rows) + 0.9))
    cols = ["#ef4444" if v < 50 else "#f59e0b" if v < 75 else "#10b981" for _, v in rows]
    bars = ax.barh([r[0] for r in rows], [r[1] for r in rows], color=cols)
    ax.bar_label(bars, fmt="%.0f%%", padding=3)
    ax.set_xlim(0, 112)
    ax.set_xlabel("Accuracy (%)")
    show_fig(fig)


def countdown(remaining_secs):
    code = """
    <div style="font-family:system-ui,sans-serif;display:flex;justify-content:space-between;align-items:center;
      background:linear-gradient(120deg,#4f46e5,#06b6d4);color:#fff;padding:10px 20px;border-radius:14px">
      <div style="font-weight:700">⏱ Time left</div>
      <div id="t" style="font-size:28px;font-weight:800;font-variant-numeric:tabular-nums">--:--</div></div>
    <script>
      const end = Date.now() + __REM__ * 1000;
      const el = document.getElementById('t');
      const iv = setInterval(() => {
        let s = Math.max(0, Math.round((end - Date.now()) / 1000));
        el.textContent = String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0');
        if (s <= 60) el.style.color = '#fecaca';
        if (s <= 0) {
          clearInterval(iv);
          try {
            const b = [...window.parent.document.querySelectorAll('button')]
              .find(x => x.innerText.includes('Submit test'));
            if (b) b.click();
          } catch (e) {}
        }
      }, 500);
    </script>"""
    components.html(code.replace("__REM__", str(max(0, int(remaining_secs)))), height=70)


def team_block():
    with st.container(border=True):
        st.markdown(f"**Under the guidance of {GUIDE}**")
        cols = st.columns(len(TEAM))
        for c, (n, r) in zip(cols, TEAM):
            c.markdown(f"👤 **{n}**  \n<small>Roll no. {r}</small>", unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# LOGIN
# ----------------------------------------------------------------------------
def page_login():
    hero("🧠 InsightQuest", "Crack Logical Reasoning & Data Interpretation for placements and competitive exams",
         "<span class='pill'>12 topics</span><span class='pill'>♾️ Unlimited practice</span>"
         "<span class='pill'>⏱ Timed mocks</span>")
    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.markdown("### Everything you need in one place")
        st.markdown("- 📘 Concept notes and **exam shortcuts** for every topic\n"
                    "- ♾️ **Unlimited** auto-generated practice with worked solutions\n"
                    "- ⏱ **Timed mock tests** with negative marking\n"
                    "- 🔥 **Daily challenge** and streak tracking\n"
                    "- 📈 Analytics that expose your weak topics\n"
                    "- ⭐ Bookmarks, 🧾 formula sheet and 🏆 leaderboard")
        team_block()
    with c2:
        with st.container(border=True):
            t1, t2 = st.tabs(["Log in", "Sign up"])
            with t1:
                with st.form("login"):
                    e = st.text_input("Email")
                    p = st.text_input("Password", type="password")
                    if st.form_submit_button("Log in", type="primary"):
                        u = log_in(e, p)
                        if u:
                            st.session_state.user = u
                            st.rerun()
                        else:
                            st.error("Invalid email or password.")
            with t2:
                with st.form("signup"):
                    n = st.text_input("Name")
                    e = st.text_input("Email", key="su_email")
                    p = st.text_input("Password (min 6 characters)", type="password", key="su_pw")
                    if st.form_submit_button("Create account", type="primary"):
                        err = sign_up(n, e, p)
                        st.error(err) if err else st.success("Account created! Please log in.")


# ----------------------------------------------------------------------------
# DASHBOARD
# ----------------------------------------------------------------------------
def open_topic(t):
    st.session_state.topic = t
    st.session_state.nav = "📚 Topics"


def goto(page):
    st.session_state.nav = page


def page_dashboard():
    prog = get_prog()
    tot = topic_totals(prog)
    name = _load(USERS_FILE)[st.session_state.user]["name"].split()[0]
    done = sum(topic_done(prog, t) for t in TOPICS)
    att = sum(a for a, _ in tot.values())
    cor = sum(c for _, c in tot.values())
    tests = prog["tests"]
    best = f"{max(t['pct'] for t in tests):.0f}%" if tests else "–"
    td = prog["days"].get(today(), 0)
    hero(f"Hello, {name}! 👋", "Consistency beats cramming - keep your streak alive.",
         f"<span class='pill'>🔥 {streak(prog)}-day streak</span><span class='pill'>🎯 {td}/{DAILY_GOAL} today</span>")
    st.progress(min(td / DAILY_GOAL, 1.0), text=f"Daily goal: {td} of {DAILY_GOAL} questions")
    kpis([("✅", f"{done}/{len(TOPICS)}", "Topics completed"),
          ("🎯", f"{cor / att * 100:.0f}%" if att else "–", "Accuracy"),
          ("✍️", att, "Questions solved"),
          ("📝", len(tests), "Tests taken"),
          ("🏅", best, "Best test score")])
    # recommendation
    weak = sorted([(c / a, t) for t, (a, c) in tot.items() if a >= 3 and c / a < 0.6])
    fresh = [t for t, (a, _) in tot.items() if a == 0]
    if weak:
        st.warning(f"📌 Focus area: **{weak[0][1]}** (accuracy {weak[0][0] * 100:.0f}%). "
                   "Revise its tricks, then try unlimited practice.")
    elif fresh:
        st.info(f"🚀 Start with **{fresh[0]}** - you haven't attempted it yet.")
    else:
        st.success("🌟 Great work! Try a timed mock test to test your speed.")
    b1, b2, b3 = st.columns(3)
    b1.button("🎯 Practice Arena", on_click=goto, args=("🎯 Practice Arena",), use_container_width=True)
    b2.button("📝 Take a mock test", on_click=goto, args=("📝 Mock Test",), use_container_width=True)
    b3.button("🔥 Daily challenge", on_click=goto, args=("🔥 Daily Challenge",), use_container_width=True)
    st.subheader("Your topics")
    names = list(TOPICS)
    for row in range(0, len(names), 4):
        cols = st.columns(4)
        for col, t in zip(cols, names[row:row + 4]):
            n, a_static, _ = topic_stats(prog, t)
            a, c = tot[t]
            with col, st.container(border=True):
                st.markdown(f"### {TOPICS[t][0]} {names.index(t) + 1}. {t}")
                st.progress(a_static / n if n else 0)
                note = "✓ Notes · " if t in prog["notes"] else ""
                st.caption(f"{note}{a_static}/{n} core · {a} solved" + (f" · {c / a * 100:.0f}% acc" if a else ""))
                st.button("Open →", key=f"open_{t}", on_click=open_topic, args=(t,))
    st.divider()
    team_block()


# ----------------------------------------------------------------------------
# TOPICS PAGE  (notes, static practice, unlimited practice, review, solver)
# ----------------------------------------------------------------------------
def go_q(topic, delta, n):
    k = f"qi_{topic}"
    st.session_state[k] = max(0, min(n - 1, st.session_state.get(k, 0) + delta))


def practice_tab(topic):
    prog = get_prog()
    qs = [q for q in QUESTIONS if q["topic"] == topic]
    n = len(qs)
    qi = st.session_state.setdefault(f"qi_{topic}", 0)
    q = qs[qi]
    key = f"{topic}|{qi}"
    ans = prog["answers"].get(key)
    _, att, _ = topic_stats(prog, topic)
    st.caption(f"Question {qi + 1} of {n} · attempted {att}/{n}")
    qheader(q)
    render_q_body(q)
    if ans is None:
        choice = st.radio("Options", range(4), index=None, key=f"r_{key}", label_visibility="collapsed",
                          format_func=lambda i: f"{LETTERS[i]}. {q['options'][i]}")
        if st.button("Check answer", key=f"chk_{key}", type="primary"):
            if choice is None:
                st.warning("Select an option first.")
            else:
                prog["answers"][key] = {"sel": choice, "correct": choice == q["ans"]}
                prog["days"][today()] = prog["days"].get(today(), 0) + 1
                save_prog(prog)
                st.rerun()
    else:
        show_options(q, ans["sel"])
        st.markdown(f"**{'✅ Correct' if ans['correct'] else '❌ Incorrect'}** - answer {LETTERS[q['ans']]}")
        solution_box(q)
    c1, c2, c3, _ = st.columns([1, 1, 1, 3])
    c1.button("← Prev", key=f"pv_{topic}", on_click=go_q, args=(topic, -1, n), disabled=qi == 0)
    c2.button("Next →", key=f"nx_{topic}", on_click=go_q, args=(topic, 1, n), disabled=qi == n - 1)
    with c3:
        bm_button(q, f"bm_{key}")
    st.caption("Want more? Open the ♾️ Unlimited tab for endless fresh questions.")


def review_tab(topic):
    prog = get_prog()
    qs = [q for q in QUESTIONS if q["topic"] == topic]
    wrong = [(i, q) for i, q in enumerate(qs)
             if f"{topic}|{i}" in prog["answers"] and not prog["answers"][f"{topic}|{i}"]["correct"]]
    if not wrong:
        st.success("No incorrect answers to review in this topic. 🎉")
    for i, q in wrong:
        with st.container(border=True):
            st.markdown(f"**{q['q']}**")
            sel = prog["answers"][f"{topic}|{i}"]["sel"]
            st.write(f"Your answer: {LETTERS[sel]}. {q['options'][sel]}  |  "
                     f"Correct: {LETTERS[q['ans']]}. {q['options'][q['ans']]}")
            solution_box(q)
    if st.button("Reset my core-question answers for this topic", key=f"rst_{topic}"):
        for i in range(len(qs)):
            prog["answers"].pop(f"{topic}|{i}", None)
        save_prog(prog)
        st.session_state[f"qi_{topic}"] = 0
        st.rerun()


# --- unlimited practice (shared by the Topics tab and the Practice Arena)
def new_arena(scope, carry=(0, 0, 0)):
    t = random.choice(list(GENERATORS)) if scope == "__mixed__" else scope
    return {"q": GENERATORS[t](random.Random()), "t0": time.time(), "sel": None,
            "id": random.randint(0, 10 ** 9), "n": carry[0], "c": carry[1], "s": carry[2]}


def arena_next(scope):
    a = st.session_state[f"arena_{scope}"]
    st.session_state[f"arena_{scope}"] = new_arena(scope, (a["n"], a["c"], a["s"]))


def arena_widget(scope):
    sk = f"arena_{scope}"
    if sk not in st.session_state:
        st.session_state[sk] = new_arena(scope)
    a = st.session_state[sk]
    q = a["q"]
    st.caption(f"Session: {a['n']} attempted · {a['c']} correct · 🔥 run of {a['s']}")
    with st.container(border=True):
        qheader(q)
        render_q_body(q)
        if a["sel"] is None:
            choice = st.radio("Options", range(4), index=None, key=f"ar_{scope}_{a['id']}",
                              label_visibility="collapsed",
                              format_func=lambda i: f"{LETTERS[i]}. {q['options'][i]}")
            c1, c2, _ = st.columns([1, 1, 3])
            if c1.button("Check answer", key=f"arc_{scope}_{a['id']}", type="primary"):
                if choice is None:
                    st.warning("Select an option first.")
                else:
                    ok = choice == q["ans"]
                    a.update(sel=choice, dt=time.time() - a["t0"], n=a["n"] + 1, c=a["c"] + int(ok),
                             s=a["s"] + 1 if ok else 0)
                    prog = get_prog()
                    record(prog, q["topic"], ok)
                    save_prog(prog)
                    st.rerun()
            c2.button("Skip ⏭", key=f"ars_{scope}_{a['id']}", on_click=arena_next, args=(scope,))
            st.caption(f"⏱ Target time: {TARGET_SECS[q['level']]} s")
        else:
            show_options(q, a["sel"])
            ok = a["sel"] == q["ans"]
            fast = a["dt"] <= TARGET_SECS[q["level"]]
            st.markdown(f"**{'✅ Correct' if ok else '❌ Incorrect'}** · ⏱ {a['dt']:.0f}s "
                        f"(target {TARGET_SECS[q['level']]}s) {'⚡ fast!' if fast else '🐢 try to speed up'}")
            solution_box(q)
            c1, c2, _ = st.columns([1, 1, 3])
            c1.button("Next question →", key=f"arn_{scope}_{a['id']}", on_click=arena_next, args=(scope,),
                      type="primary")
            with c2:
                bm_button(q, f"arb_{scope}_{a['id']}")


def page_topics():
    hero("📚 Topics", "Notes · shortcuts · practice · unlimited questions · interactive solvers")
    topic = st.selectbox("Choose a topic", list(TOPICS), key="topic",
                         format_func=lambda t: f"{TOPICS[t][0]}  {t}")
    t1, t2, t3, t4, t5 = st.tabs(["📘 Notes & tricks", "✍️ Practice", "♾️ Unlimited", "🔁 Review", "🛠️ Solver"])
    with t1:
        st.markdown(TOPICS[topic][1])
        st.markdown("**⚡ Exam shortcuts**")
        for tip in SHORTCUTS[topic]:
            st.markdown(f"<div class='tip'>{_html.escape(tip)}</div>", unsafe_allow_html=True)
        prog = get_prog()
        if topic in prog["notes"]:
            st.success("✓ Notes read")
        elif st.button("Mark notes as read", key=f"nr_{topic}"):
            prog["notes"].append(topic)
            save_prog(prog)
            st.rerun()
    with t2:
        practice_tab(topic)
    with t3:
        arena_widget(topic)
    with t4:
        review_tab(topic)
    with t5:
        TOPICS[topic][2]()


# ----------------------------------------------------------------------------
# PRACTICE ARENA (mixed or single topic, unlimited)
# ----------------------------------------------------------------------------
def page_arena():
    hero("🎯 Practice Arena", "Endless fresh questions with instant solutions - build speed and accuracy")
    opts = ["__mixed__"] + list(TOPICS)
    scope = st.selectbox("Topic", opts, key="arena_scope",
                         format_func=lambda t: "🎲 Mixed (all topics)" if t == "__mixed__" else f"{TOPICS[t][0]}  {t}")
    arena_widget(scope)


# ----------------------------------------------------------------------------
# MOCK TEST  (timed, negative marking)
# ----------------------------------------------------------------------------
def page_test():
    hero("📝 Mock Test", "Timed, exam-style practice with negative marking and a topic-wise report")
    mt = st.session_state.get("mt")
    if mt is None:
        with st.container(border=True):
            topics = st.multiselect("Topics", list(TOPICS), default=list(TOPICS))
            c1, c2, c3 = st.columns(3)
            n = c1.select_slider("Number of questions", [5, 10, 15, 20, 25, 30], 10)
            mins = c2.number_input("Time limit (minutes)", 1, 120, n)
            neg = c3.selectbox("Negative marking", [0, 0.25, 0.33, 0.5], index=1,
                               format_func=lambda v: "None" if v == 0 else f"−{v} per wrong answer")
            if st.button("🚀 Start test", type="primary", disabled=not topics):
                rng = random.Random()
                pool = [q for q in QUESTIONS if q["topic"] in topics]
                rng.shuffle(pool)
                qs = pool[:n // 2]
                i = 0
                while len(qs) < n:
                    qs.append(GENERATORS[topics[i % len(topics)]](rng))
                    i += 1
                rng.shuffle(qs)
                st.session_state.mt = {"qs": qs, "t0": time.time(), "limit": int(mins * 60), "neg": neg,
                                       "done": False, "id": rng.randint(0, 10 ** 9)}
                st.rerun()
        st.caption("Each test mixes questions from the core bank with freshly generated ones. "
                   "Correct = +1, wrong = −penalty, skipped = 0.")
        return
    qs = mt["qs"]
    if not mt["done"]:
        remaining = mt["limit"] - (time.time() - mt["t0"])
        countdown(remaining)
        if remaining <= 0:
            st.error("⏰ Time is up! Submit your test now.")
        picks = questions_form(qs, f"mt{mt['id']}", "Submit test")
        if picks is not None:
            sc, per = score_picks(qs, picks, mt["neg"])
            elapsed = min(time.time() - mt["t0"], mt["limit"])
            prog = get_prog()
            prog["tests"].append({"date": today(), "score": sc, "max": len(qs), "time": round(elapsed),
                                  "pct": round(max(sc, 0) / len(qs) * 100, 1), "neg": mt["neg"],
                                  "topics": {t: [v[0], v[1]] for t, v in per.items()}})
            prog["days"][today()] = prog["days"].get(today(), 0) + sum(v[0] for v in per.values())
            save_prog(prog)
            mt.update(done=True, picks=picks, score=sc, per=per, elapsed=elapsed)
            st.rerun()
        return
    # results
    sc, per, picks = mt["score"], mt["per"], mt["picks"]
    att = sum(v[0] for v in per.values())
    cor = sum(v[1] for v in per.values())
    kpis([("🏅", f"{sc:g}/{len(qs)}", "Score"), ("🎯", f"{cor / att * 100:.0f}%" if att else "–", "Accuracy"),
          ("✍️", f"{att}/{len(qs)}", "Attempted"), ("⏱", f"{int(mt['elapsed'] // 60)}m {int(mt['elapsed'] % 60)}s",
                                                     "Time taken"),
          ("⚡", f"{mt['elapsed'] / max(att, 1):.0f}s", "Avg per attempted")])
    st.subheader("Topic-wise accuracy")
    accuracy_chart(per)
    st.subheader("Review")
    review_list(qs, picks)
    if st.button("Take another test", type="primary"):
        del st.session_state["mt"]
        st.rerun()


# ----------------------------------------------------------------------------
# DAILY CHALLENGE (same 10 questions for everyone each day)
# ----------------------------------------------------------------------------
def daily_questions(day):
    rng = random.Random(day.toordinal())
    topics = list(GENERATORS)
    rng.shuffle(topics)
    return [GENERATORS[t](rng) for t in topics[:DAILY_GOAL]]


def page_daily():
    prog = get_prog()
    hero("🔥 Daily Challenge", "10 fresh questions every day - the same set for every learner",
         f"<span class='pill'>🔥 {streak(prog)}-day streak</span>")
    qs = daily_questions(dt.date.today())
    res = prog["daily"].get(today())
    if res:
        st.success(f"Today's challenge completed: **{res['score']}/{len(qs)}**. Come back tomorrow!")
        review_list(qs, res["picks"])
        return
    picks = questions_form(qs, f"daily{today()}", "Submit challenge")
    if picks is not None:
        sc, per = score_picks(qs, picks, 0)
        for t, v in per.items():
            g = prog["gen"].setdefault(t, [0, 0])
            g[0] += v[0]
            g[1] += v[1]
        prog["days"][today()] = prog["days"].get(today(), 0) + sum(v[0] for v in per.values())
        prog["daily"][today()] = {"score": int(sc), "picks": picks}
        save_prog(prog)
        st.rerun()


# ----------------------------------------------------------------------------
# ANALYTICS
# ----------------------------------------------------------------------------
def page_analytics():
    prog = get_prog()
    tot = topic_totals(prog)
    hero("📈 Analytics", "Know exactly where to spend your next hour")
    df = pd.DataFrame([{"Topic": t, "Attempted": a, "Correct": c,
                        "Accuracy %": round(c / a * 100, 1) if a else None} for t, (a, c) in tot.items()])
    t1, t2, t3 = st.tabs(["Topic accuracy", "Mock test trend", "Activity"])
    with t1:
        accuracy_chart(tot)
        weak = df[(df["Attempted"] >= 3) & (df["Accuracy %"] < 60)]["Topic"].tolist()
        strong = df[(df["Attempted"] >= 3) & (df["Accuracy %"] >= 80)]["Topic"].tolist()
        untouched = df[df["Attempted"] == 0]["Topic"].tolist()
        if weak:
            st.error("Weak topics (below 60%): " + ", ".join(weak))
        if strong:
            st.success("Strong topics (80%+): " + ", ".join(strong))
        if untouched:
            st.info("Not attempted yet: " + ", ".join(untouched))
        st.dataframe(df, hide_index=True)
        st.download_button("⬇ Download report (CSV)", df.to_csv(index=False), "insightquest_report.csv", "text/csv")
    with t2:
        tests = prog["tests"]
        if not tests:
            st.info("Take a mock test to see your score trend.")
        else:
            show_fig(fig_line([f"T{i + 1}" for i in range(len(tests))], {"Score %": [t["pct"] for t in tests]},
                              "Mock test score trend", "%"))
            st.dataframe(pd.DataFrame([{"Test": i + 1, "Date": t["date"], "Score": f"{t['score']:g}/{t['max']}",
                                        "Score %": t["pct"], "Time (s)": t["time"]}
                                       for i, t in enumerate(tests)]), hide_index=True)
    with t3:
        days = [(dt.date.today() - dt.timedelta(days=i)) for i in range(13, -1, -1)]
        vals = [prog["days"].get(d.isoformat(), 0) for d in days]
        show_fig(fig_bar([d.strftime("%d %b") for d in days], vals, "Questions solved - last 14 days"))
        st.metric("Current streak", f"{streak(prog)} days")


# ----------------------------------------------------------------------------
# BOOKMARKS
# ----------------------------------------------------------------------------
def page_bookmarks():
    hero("⭐ Bookmarks", "Questions you saved for revision")
    prog = get_prog()
    if not prog["bookmarks"]:
        st.info("Nothing here yet. Use ☆ Bookmark under any question to save it.")
        return
    for k, b in enumerate(prog["bookmarks"]):
        with st.expander(f"[{b['topic']}] {b['q']}  ·  {b['level']}"):
            if b.get("context"):
                st.info(b["context"])
            if b.get("chart"):
                render_chart(b["chart"])
            show_options(b, None)
            solution_box(b)
            st.button("Remove bookmark", key=f"rmbm_{k}_{b['uid']}", on_click=toggle_bookmark, args=(b,))


# ----------------------------------------------------------------------------
# FORMULA SHEET
# ----------------------------------------------------------------------------
def formula_text():
    out = ["# InsightQuest - Formula & Shortcut Sheet\n"]
    for t, (icon, notes, _) in TOPICS.items():
        out.append(f"\n## {t}\n{notes.strip()}\n\n**Exam shortcuts**\n" + "\n".join(f"- {s}" for s in SHORTCUTS[t]))
    out.append("\n\n## Fraction - percentage table\n" +
               "\n".join(f"- {a} = {b}" for a, b in zip(FRACTIONS["Fraction"], FRACTIONS["Percentage"])))
    out.append("\n\n## Exam strategy\n" + "\n".join(f"- {s}" for s in STRATEGY))
    return "\n".join(out)


def page_formulas():
    hero("🧾 Formula Sheet", "Notes, shortcuts, quick tables and exam strategy - all in one place")
    t1, t2, t3 = st.tabs(["Topic-wise tricks", "Quick tables", "Exam strategy"])
    with t1:
        for t, (icon, notes, _) in TOPICS.items():
            with st.expander(f"{icon} {t}"):
                st.markdown(notes)
                for s in SHORTCUTS[t]:
                    st.markdown(f"<div class='tip'>{_html.escape(s)}</div>", unsafe_allow_html=True)
        try:
            st.download_button("⬇ Download sheet (Markdown)", formula_text(), "formula_sheet.md", "text/markdown")
        except Exception:
            pass
    with t2:
        a, b = st.columns(2)
        a.markdown("**Fraction ↔ percentage**")
        a.dataframe(FRACTIONS, hide_index=True)
        b.markdown("**Squares and cubes (11-30)**")
        b.dataframe(SQUARES, hide_index=True)
    with t3:
        for s in STRATEGY:
            st.markdown(f"<div class='tip'>{_html.escape(s)}</div>", unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# LEADERBOARD
# ----------------------------------------------------------------------------
def page_leaderboard():
    hero("🏆 Leaderboard", "Ranked by best mock-test score, then number of questions solved")
    users, allp = _load(USERS_FILE), _load(PROG_FILE)
    rows = []
    for email, u in users.items():
        p = _norm(allp.get(email, {}))
        tot = topic_totals(p)
        att, cor = sum(a for a, _ in tot.values()), sum(c for _, c in tot.values())
        rows.append({"Name": u["name"], "Best test %": max([t["pct"] for t in p["tests"]], default=0),
                     "Tests": len(p["tests"]), "Solved": att,
                     "Accuracy %": round(cor / att * 100) if att else 0, "Streak": streak(p)})
    if not rows:
        st.info("No learners yet.")
        return
    df = pd.DataFrame(rows).sort_values(["Best test %", "Solved"], ascending=False).reset_index(drop=True)
    medals = ["🥇", "🥈", "🥉"]
    df.insert(0, "Rank", [medals[i] if i < 3 else str(i + 1) for i in range(len(df))])
    st.dataframe(df.head(25), hide_index=True)
    st.caption("Only names and scores are shown.")


# ----------------------------------------------------------------------------
# MAIN
# ----------------------------------------------------------------------------
NAV = {"🏠 Dashboard": page_dashboard, "📚 Topics": page_topics, "🎯 Practice Arena": page_arena,
       "📝 Mock Test": page_test, "🔥 Daily Challenge": page_daily, "📈 Analytics": page_analytics,
       "⭐ Bookmarks": page_bookmarks, "🧾 Formula Sheet": page_formulas, "🏆 Leaderboard": page_leaderboard}


def main():
    if "user" not in st.session_state:
        page_login()
        return
    prog = get_prog()
    with st.sidebar:
        st.markdown("## 🧠 InsightQuest")
        st.caption(st.session_state.user)
        st.progress(min(prog["days"].get(today(), 0) / DAILY_GOAL, 1.0),
                    text=f"🔥 {streak(prog)}-day streak · today {prog['days'].get(today(), 0)}/{DAILY_GOAL}")
        st.session_state.setdefault("nav", "🏠 Dashboard")
        st.radio("Navigate", list(NAV), key="nav")
        if st.button("Log out"):
            st.session_state.clear()
            st.rerun()
    NAV[st.session_state.nav]()


main()
