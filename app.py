import os
from datetime import date

import pandas as pd
import streamlit as st

# ---------------------------------------------------------------
# MotoJade - Motorcycle Maintenance Tracker
# BES 212 Final Project (Python + Streamlit)
# ---------------------------------------------------------------

LOGO = "logo.png"
INTERVALS_FILE = "intervals.csv"
KM_WARN = 500          # "Due Soon" when this many km (or fewer) remain
MONTH_WARN = 1         # "Due Soon" when this many months (or fewer) remain
STATUS_ORDER = {"No data": 0, "OK": 1, "Due Soon": 2, "Overdue": 3}
SHOW_PRIVATE_DETAILS = True   # set False to hide birthdate/address/civil status/religion

RECORD_COLUMNS = [
    "Owner", "Plate", "Model", "Odometer (km)",
    "Oil", "Oil Remaining (km)",
    "Tires", "Tires Remaining (km)",
    "Battery", "Battery Remaining (months)",
    "Overall", "Checked On",
]

STATUS_COLORS = {
    "OK": ("#d4edda", "#155724"),
    "Due Soon": ("#fff3cd", "#856404"),
    "Overdue": ("#f8d7da", "#721c24"),
    "No data": ("#e2e3e5", "#383d41"),
}

TEAM = [
    {
        "name": "Dominic Ace Jamero",
        "role": "Logic & Core Programmer",
        "photo": "dominic.jpg",
        "birthdate": "April 18, 2007",
        "address": "Brgy. Kahayagan, Tagbina Surigao Del Sur",
        "civil": "Single",
        "religion": "Roman Catholic",
        "education": [
            ("Tertiary", "2025-2026", "Bachelor of Science in Mechanical Engineering, North Eastern Mindanao State University - Bislig Campus"),
            ("Secondary", "2023-2025", "Shielded Metal Arc Welding (SMAW), Tagbina National High School"),
            ("Secondary", "2019-2023", "Kahayagan National High School"),
            ("Primary", "2013-2019", "Kahayagan Elementary School"),
        ],
        "skills": [
            ("Scientific Computing (MATLAB or Python Basics)", "Plotting graphs, handling arrays, and solving linear equations from calculus and physics courses."),
            ("2D Drafting & Technical Blueprints (AutoCAD)", "Creating clean orthographic views (top, front, side) with proper dimensions and labels."),
            ("Spreadsheet Modeling (Excel / Google Sheets)", "Using conditional formulas, unit conversions, and trendlines to analyze experimental data."),
            ("Technical Presentation Skills (PowerPoint / Google Slides)", "Turning lab data and design concepts into clear, visual slides for class presentations."),
            ("Structured Analytical Problem Solving", ""),
        ],
        "hobbies": "Speedcubing (Rubik's Cube), recreational motorcycle riding, weightlifting & gym workouts",
    },
    {
        "name": "Elvin P. Luardo",
        "role": "UI/UX & Layout Lead",
        "photo": "elvin.jpg",
        "birthdate": "October 8, 2007",
        "address": "Brgy. Kahayagan, Tagbina Surigao Del Sur",
        "civil": "Single",
        "religion": "Roman Catholic",
        "education": [
            ("Tertiary", "2025-2026", "Bachelor of Science in Mechanical Engineering, North Eastern Mindanao State University - Bislig Campus"),
            ("Secondary", "2023-2025", "Shielded Metal Arc Welding (SMAW), Tagbina National High School"),
            ("Secondary", "2019-2023", "Kahayagan National High School"),
            ("Primary", "2013-2019", "Kahayagan Elementary School"),
        ],
        "skills": [
            ("Basic Computer Skills (Word, Excel, PowerPoint)", "Writing lab reports, making simple charts, and creating class presentations."),
            ("Basic Math & Physics Problem Solving", "Applying algebra, calculus, and basic physics formulas to solve engineering problems."),
            ("Introductory 3D Drawing (AutoCAD or SolidWorks Basics)", "Making simple 2D sketches and basic 3D shapes in beginner classes."),
            ("Teamwork & Communication", "Working well with classmates on group assignments and presenting ideas clearly."),
            ("Time Management & Organization", "Meeting assignment deadlines and keeping neat, accurate lab notes."),
        ],
        "hobbies": "Basketball, volleyball, and competitive/casual chess",
    },
    {
        "name": "Jazkay M. Caingles",
        "role": "Data, Deployment & QA Lead",
        "photo": "jazkay.jpg",
        "birthdate": "November 6, 2002",
        "address": "Purok 18 Sta Irene Prosperidad Agusan Del Sur",
        "civil": "Single",
        "religion": "Roman Catholic",
        "education": [
            ("Tertiary", "2025-2026", "Bachelor of Science in Mechanical Engineering, North Eastern Mindanao State University - Bislig Campus"),
            ("Tertiary", "2022-2025", "Bachelor of Science in Management Accounting, Caraga State University Cabadbaran Campus"),
            ("Secondary", "2019-2021", "Accountancy, Business and Management (ABM), Bayugan City Senior High School"),
            ("Secondary", "2015-2019", "Sta Irene National High School"),
            ("Primary", "2009-2015", "Sta Irene Central Elementary School"),
        ],
        "skills": [
            ("Basic 3D CAD Modeling (SolidWorks, AutoCAD, or Fusion 360)", "Sketching parts, creating simple 3D models, and reading basic engineering drawings."),
            ("Microsoft Excel & Data Graphing", "Organizing lab measurements, using formulas, and plotting clean charts for physics and chemistry labs."),
            ("Basic Coding & Problem Solving (Python or MATLAB)", "Writing simple scripts to automate math equations and solve engineering homework problems."),
            ("Hand Tools & Workshop Safety", "Safe use of calipers, rulers, drills, saws, or 3D printers from introductory shop classes or personal projects."),
            ("Technical Lab Report Writing & Teamwork", "Clearly documenting lab procedures, results, and working reliably in group projects."),
        ],
        "hobbies": "Motorcycle riding, weekend road trips, and outdoor photography",
    },
]

page_icon = LOGO if os.path.exists(LOGO) else "🏍️"
st.set_page_config(page_title="MotoJade", page_icon=page_icon, layout="wide")


# ---------------------------------------------------------------
# Design (custom CSS)
# ---------------------------------------------------------------
def inject_css():
    st.markdown(
        """
        <style>
        .block-container {padding-top: 1.2rem; max-width: 1100px;}
        .mj-hero {
            background: linear-gradient(135deg, #111111 0%, #2b0000 60%, #7a0000 100%);
            border-radius: 14px; padding: 18px 24px; color: #ffffff;
            border-bottom: 5px solid #e10600;
        }
        .mj-hero h3 {margin: 0 0 4px 0; color: #ffffff; font-size: 1.35rem;}
        .mj-hero p {margin: 0; color: #e9e9e9; font-size: 0.95rem;}
        div[data-testid="stMetric"] {
            background: #ffffff; border: 1px solid #e3e3e3;
            border-left: 6px solid #e10600; border-radius: 10px;
            padding: 12px 16px; box-shadow: 0 2px 6px rgba(0,0,0,0.08);
        }
        div[data-testid="stMetric"] label, div[data-testid="stMetric"] div {color: #111111 !important;}
        button[data-baseweb="tab"] {font-weight: 700; font-size: 1rem;}
        .mj-banner {
            border-radius: 10px; padding: 14px 18px; margin: 14px 0 10px 0;
            font-size: 1.05rem; font-weight: 700;
        }
        .mj-tile {
            background: #ffffff; border: 1px solid #e3e3e3; border-radius: 12px;
            padding: 14px 16px; box-shadow: 0 2px 6px rgba(0,0,0,0.08);
            border-top: 6px solid #cccccc; min-height: 150px;
        }
        .mj-tile .t-title {font-weight: 800; color: #111111; font-size: 1.05rem;}
        .mj-tile .t-badge {
            display: inline-block; border-radius: 999px; padding: 2px 12px;
            font-size: 0.8rem; font-weight: 700; margin: 6px 0;
        }
        .mj-tile .t-main {font-size: 1.25rem; font-weight: 800; color: #111111; margin-top: 4px;}
        .mj-tile .t-sub {font-size: 0.85rem; color: #555555; margin-top: 2px;}
        .mj-name {font-size: 1.4rem; font-weight: 800; margin: 0;}
        .mj-role {
            display: inline-block; background: #111111; color: #ffffff;
            border-left: 4px solid #e10600; padding: 3px 12px; border-radius: 4px;
            font-size: 0.85rem; font-weight: 600; margin: 4px 0 10px 0;
        }
        .mj-avatar {
            width: 100%; aspect-ratio: 1 / 1; border-radius: 12px;
            background: linear-gradient(135deg, #111111, #7a0000);
            color: #ffffff; display: flex; align-items: center;
            justify-content: center; font-size: 3rem; font-weight: 800;
        }
        .mj-footer {text-align: center; color: #888888; font-size: 0.8rem; margin-top: 30px;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def style_status(df):
    """Color the status cells (green / yellow / red) in a table."""
    def color(val):
        bg, fg = STATUS_COLORS.get(val, ("", ""))
        return f"background-color: {bg}; color: {fg}; font-weight: 600;" if bg else ""

    cols = [c for c in ["Oil", "Tires", "Battery", "Overall"] if c in df.columns]
    styler = df.style
    apply_fn = getattr(styler, "map", None) or styler.applymap
    return apply_fn(color, subset=cols)


# ---------------------------------------------------------------
# Data + logic functions
# ---------------------------------------------------------------
@st.cache_data
def load_intervals():
    """Read the service intervals (from each owner's manual) into a table."""
    try:
        return pd.read_csv(INTERVALS_FILE).set_index("model")
    except FileNotFoundError:
        return None


def months_between(start, end):
    """Whole months elapsed from start date to end date."""
    months = (end.year - start.year) * 12 + (end.month - start.month)
    if end.day < start.day:
        months -= 1
    return months


def km_status(current_km, last_km, interval_km):
    """Return (status, km remaining, due-at km) for a part serviced by distance.

    If the last service reading is unknown (None), the next service is the
    next multiple of the interval above the current odometer.
    """
    if pd.isna(interval_km) or interval_km <= 0:
        return "No data", None, None
    if last_km is None:
        due_at = (current_km // interval_km + 1) * interval_km
    else:
        due_at = last_km + interval_km
    remaining = due_at - current_km
    if remaining <= 0:
        return "Overdue", remaining, due_at
    elif remaining <= KM_WARN:
        return "Due Soon", remaining, due_at
    return "OK", remaining, due_at


def month_status(last_date, interval_months, today):
    """Return (status, months remaining) for a part serviced by time."""
    if last_date is None or pd.isna(interval_months) or interval_months <= 0:
        return "No data", None
    remaining = interval_months - months_between(last_date, today)
    if remaining <= 0:
        return "Overdue", remaining
    elif remaining <= MONTH_WARN:
        return "Due Soon", remaining
    return "OK", remaining


def worst(statuses):
    """Pick the most urgent status from a list."""
    return max(statuses, key=lambda s: STATUS_ORDER[s])


def validate(owner, plate, odometer, use_last, last_oil_km, last_tire_km,
             oil_date, battery_date):
    """Return a list of error messages (empty list = all good)."""
    errors = []
    if not owner.strip():
        errors.append("Please enter the owner's name.")
    if not plate.strip():
        errors.append("Please enter the plate number.")
    if odometer < 0:
        errors.append("The odometer cannot be negative.")
    elif odometer == 0:
        errors.append("Please enter the current odometer reading.")
    if use_last:
        if last_oil_km < 0 or last_tire_km < 0:
            errors.append("Service readings cannot be negative.")
        if last_oil_km > odometer:
            errors.append("Last oil change reading is higher than the odometer.")
        if last_tire_km > odometer:
            errors.append("Last tire change reading is higher than the odometer.")
        if oil_date > date.today() or battery_date > date.today():
            errors.append("Service dates cannot be in the future.")
    return errors


def evaluate(model_row, odometer, last_oil_km=None, last_tire_km=None,
             oil_date=None, battery_date=None):
    """Compute the status of oil, tires, and battery for one motorcycle."""
    today = date.today()

    # Oil: whichever comes first (distance or time)
    oil_km_s, oil_left, oil_due = km_status(odometer, last_oil_km, model_row["oil_km"])
    oil_mo_s, oil_mo_left = month_status(oil_date, model_row["oil_months"], today)
    tire_s, tire_left, tire_due = km_status(odometer, last_tire_km, model_row["tire_km"])
    batt_s, batt_left = month_status(battery_date, model_row["battery_months"], today)

    oil_status = worst([oil_km_s, oil_mo_s])
    return {
        "Oil": oil_status, "Oil Remaining (km)": oil_left,
        "Oil Due At (km)": oil_due, "Oil Months Left": oil_mo_left,
        "Tires": tire_s, "Tires Remaining (km)": tire_left, "Tires Due At (km)": tire_due,
        "Battery": batt_s, "Battery Remaining (months)": batt_left,
        "Overall": worst([oil_status, tire_s, batt_s]),
    }


def km_text(remaining):
    if remaining is None:
        return "No interval data"
    if remaining <= 0:
        return f"Overdue by {abs(remaining):,.0f} km"
    return f"{remaining:,.0f} km left"


def month_text(remaining):
    if remaining is None:
        return "Add install date to check"
    if remaining <= 0:
        return f"Overdue by {abs(remaining)} months"
    return f"{remaining} months left"


def tile(title, status, main, sub):
    """Draw one colored status tile (Oil / Tires / Battery)."""
    bg, fg = STATUS_COLORS[status]
    st.markdown(
        f"<div class='mj-tile' style='border-top-color:{fg};'>"
        f"<div class='t-title'>{title}</div>"
        f"<span class='t-badge' style='background:{bg};color:{fg};'>{status}</span>"
        f"<div class='t-main'>{main}</div>"
        f"<div class='t-sub'>{sub}</div></div>",
        unsafe_allow_html=True,
    )


def initials(name):
    parts = [p for p in name.replace(".", "").split() if p]
    return (parts[0][0] + parts[-1][0]).upper()


def show_member(member):
    """Draw one team member card (photo, details, education, skills, hobbies)."""
    with st.container(border=True):
        left, right = st.columns([1, 3])
        with left:
            if os.path.exists(member["photo"]):
                st.image(member["photo"], use_container_width=True)
            else:
                st.markdown(
                    f"<div class='mj-avatar'>{initials(member['name'])}</div>",
                    unsafe_allow_html=True,
                )
        with right:
            st.markdown(f"<p class='mj-name'>{member['name']}</p>", unsafe_allow_html=True)
            st.markdown(f"<span class='mj-role'>{member['role']}</span>", unsafe_allow_html=True)
            if SHOW_PRIVATE_DETAILS:
                st.markdown(
                    f"**Birthdate:** {member['birthdate']}  \n"
                    f"**Address:** {member['address']}  \n"
                    f"**Civil Status:** {member['civil']}  \n"
                    f"**Religion:** {member['religion']}"
                )
            st.markdown(f"**Hobbies:** {member['hobbies']}")

        with st.expander("Education"):
            for level, years, school in member["education"]:
                st.markdown(f"**{level}** ({years})  \n{school}")
        with st.expander("Skills"):
            for title, detail in member["skills"]:
                st.markdown(f"**{title}**" + (f": {detail}" if detail else ""))


# ---------------------------------------------------------------
# Session state (keeps records while the app is open)
# ---------------------------------------------------------------
if "records" not in st.session_state:
    st.session_state.records = []

inject_css()
intervals = load_intervals()

# ---------------------------------------------------------------
# Header
# ---------------------------------------------------------------
head_logo, head_text = st.columns([1, 2])
with head_logo:
    if os.path.exists(LOGO):
        st.image(LOGO, use_container_width=True)
    else:
        st.title("MotoJade")
with head_text:
    st.markdown(
        """
        <div class='mj-hero'>
            <h3>Know when your motorcycle needs service</h3>
            <p>Pick your model, enter your odometer, and get your oil, tire,
            and battery schedule based on the owner's manual.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

if intervals is None:
    st.error("intervals.csv was not found. Add it to the same folder as app.py.")
    st.stop()

tab_check, tab_dash, tab_records, tab_team = st.tabs(
    ["Check Motorcycle", "Dashboard", "Records", "About Team"]
)

# ---------------------------------------------------------------
# Tab 1: Check Motorcycle (data entry)
# ---------------------------------------------------------------
with tab_check:
    st.subheader("Check your motorcycle")

    col_a, col_b = st.columns(2)
    owner = col_a.text_input("Owner name")
    plate = col_b.text_input("Plate number")
    col_c, col_d = st.columns(2)
    model = col_c.selectbox("Motorcycle model", list(intervals.index))
    odometer = col_d.number_input("Current odometer (km)", min_value=0, step=100)

    with st.expander("Optional: I know my last service details (more accurate)"):
        use_last = st.checkbox("Use my last service details")
        o1, o2 = st.columns(2)
        last_oil_km = o1.number_input("Odometer at last oil change (km)", min_value=0, step=100)
        oil_date = o2.date_input("Date of last oil change", value=date.today())
        t1, t2 = st.columns(2)
        last_tire_km = t1.number_input("Odometer at last tire change (km)", min_value=0, step=100)
        battery_date = t2.date_input("Date battery was installed", value=date.today())

    if st.button("Check my motorcycle", type="primary"):
        errors = validate(owner, plate, odometer, use_last, last_oil_km,
                          last_tire_km, oil_date, battery_date)
        if errors:
            for message in errors:
                st.error(message)
        else:
            row = intervals.loc[model]
            if use_last:
                result = evaluate(row, odometer, last_oil_km, last_tire_km,
                                  oil_date, battery_date)
            else:
                result = evaluate(row, odometer)

            overall = result["Overall"]
            bg, fg = STATUS_COLORS[overall]
            needs = [p for p in ["Oil", "Tires", "Battery"]
                     if result[p] in ("Overdue", "Due Soon")]
            headline = ("Needs attention: " + ", ".join(needs)) if needs else "Everything looks good"
            st.markdown(
                f"<div class='mj-banner' style='background:{bg};color:{fg};'>"
                f"{plate.strip().upper()} &middot; {model} &middot; {headline}</div>",
                unsafe_allow_html=True,
            )

            t1c, t2c, t3c = st.columns(3)
            with t1c:
                oil_sub = f"Due at {result['Oil Due At (km)']:,.0f} km" if result["Oil Due At (km)"] is not None else ""
                if result["Oil Months Left"] is not None:
                    oil_sub += f" | {month_text(result['Oil Months Left'])}"
                tile("Engine Oil", result["Oil"], km_text(result["Oil Remaining (km)"]), oil_sub)
            with t2c:
                tire_sub = f"Due at {result['Tires Due At (km)']:,.0f} km" if result["Tires Due At (km)"] is not None else ""
                tile("Tires", result["Tires"], km_text(result["Tires Remaining (km)"]), tire_sub)
            with t3c:
                tile("Battery", result["Battery"], month_text(result["Battery Remaining (months)"]),
                     "Open the optional section above and enter the install date" if result["Battery"] == "No data" else "")

            if "PLACEHOLDER" in str(row["source"]).upper():
                st.warning("The intervals for this model are placeholders. "
                           "Replace them with the values in the owner's manual.")
            st.caption(f"Source of intervals: {row['source']}")

            st.session_state.records.append({
                "Owner": owner.strip(), "Plate": plate.strip().upper(),
                "Model": model, "Odometer (km)": int(odometer),
                "Oil": result["Oil"], "Oil Remaining (km)": result["Oil Remaining (km)"],
                "Tires": result["Tires"], "Tires Remaining (km)": result["Tires Remaining (km)"],
                "Battery": result["Battery"], "Battery Remaining (months)": result["Battery Remaining (months)"],
                "Overall": overall, "Checked On": date.today().isoformat(),
            })
            st.success("Saved to Records.")

# ---------------------------------------------------------------
# Tab 2: Dashboard
# ---------------------------------------------------------------
with tab_dash:
    st.subheader("Dashboard")
    df = pd.DataFrame(st.session_state.records, columns=RECORD_COLUMNS)

    if df.empty:
        st.info("No motorcycles checked yet. Go to the 'Check Motorcycle' tab.")
    else:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Motorcycles tracked", len(df))
        c2.metric("Overdue", int((df["Overall"] == "Overdue").sum()))
        c3.metric("Due soon", int((df["Overall"] == "Due Soon").sum()))
        c4.metric("OK", int((df["Overall"] == "OK").sum()))

        st.markdown("**Status summary**")
        counts = df["Overall"].value_counts().reindex(
            ["OK", "Due Soon", "Overdue", "No data"], fill_value=0
        )
        st.bar_chart(counts)

        st.markdown("**Most urgent first**")
        priority = df.copy()
        priority["rank"] = priority["Overall"].map(STATUS_ORDER)
        priority = priority.sort_values("rank", ascending=False).drop(columns="rank")
        st.dataframe(style_status(priority), use_container_width=True, hide_index=True)

# ---------------------------------------------------------------
# Tab 3: Records (search, filter, CSV export/import)
# ---------------------------------------------------------------
with tab_records:
    st.subheader("Records")
    df = pd.DataFrame(st.session_state.records, columns=RECORD_COLUMNS)

    f1, f2 = st.columns(2)
    search = f1.text_input("Search owner, plate, or model")
    status_filter = f2.multiselect(
        "Filter by status", ["OK", "Due Soon", "Overdue", "No data"]
    )

    shown = df
    if search.strip():
        text = search.strip().lower()
        mask = (
            shown["Owner"].astype(str).str.lower().str.contains(text, regex=False)
            | shown["Plate"].astype(str).str.lower().str.contains(text, regex=False)
            | shown["Model"].astype(str).str.lower().str.contains(text, regex=False)
        )
        shown = shown[mask]
    if status_filter:
        shown = shown[shown["Overall"].isin(status_filter)]

    if shown.empty:
        st.info("No records to show.")
    else:
        st.dataframe(style_status(shown), use_container_width=True, hide_index=True)

    col_d, col_c = st.columns(2)
    if not df.empty:
        col_d.download_button(
            "Download records (CSV)",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="motojade_records.csv",
            mime="text/csv",
        )
        if col_c.button("Clear all records"):
            st.session_state.records = []
            st.rerun()

    with st.expander("Load saved records from a CSV"):
        uploaded = st.file_uploader("Upload a MotoJade CSV", type="csv")
        if uploaded is not None:
            try:
                loaded = pd.read_csv(uploaded)
                missing = [c for c in RECORD_COLUMNS if c not in loaded.columns]
                if missing:
                    st.error("This CSV is missing columns: " + ", ".join(missing))
                elif st.button("Load these records"):
                    loaded = loaded[RECORD_COLUMNS].astype(object).where(loaded.notna(), None)
                    st.session_state.records.extend(loaded.to_dict("records"))
                    st.success(f"Loaded {len(loaded)} records.")
                    st.rerun()
            except Exception:
                st.error("Could not read that file. Please upload a valid CSV.")

# ---------------------------------------------------------------
# Tab 4: About Team
# ---------------------------------------------------------------
with tab_team:
    st.subheader("About the Team")
    st.write(
        "MotoJade was built for **BES 212: Computer Fundamentals and Programming** "
        "by three Mechanical Engineering students of North Eastern Mindanao "
        "State University - Bislig Campus."
    )
    for member in TEAM:
        show_member(member)

    with st.expander("Supported motorcycles"):
        st.write(", ".join(intervals.index))

st.markdown(
    "<div class='mj-footer'>MotoJade | BES 212 Final Project | NEMSU Bislig Campus</div>",
    unsafe_allow_html=True,
)

