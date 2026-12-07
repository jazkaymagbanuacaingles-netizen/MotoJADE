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

RECORD_COLUMNS = [
    "Owner", "Plate", "Model", "Odometer (km)",
    "Oil", "Oil Remaining (km)",
    "Tires", "Tires Remaining (km)",
    "Battery", "Battery Remaining (months)",
    "Overall", "Checked On",
]

page_icon = LOGO if os.path.exists(LOGO) else "🏍️"
st.set_page_config(page_title="MotoJade", page_icon=page_icon, layout="wide")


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
    """Return (status, km remaining) for a part serviced by distance."""
    if pd.isna(interval_km) or interval_km <= 0:
        return "No data", None
    remaining = last_km + interval_km - current_km
    if remaining <= 0:
        return "Overdue", remaining
    elif remaining <= KM_WARN:
        return "Due Soon", remaining
    return "OK", remaining


def month_status(last_date, interval_months, today):
    """Return (status, months remaining) for a part serviced by time."""
    if pd.isna(interval_months) or interval_months <= 0:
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


def validate(owner, plate, odometer, last_oil_km, last_tire_km,
             oil_date, battery_date):
    """Return a list of error messages (empty list = all good)."""
    errors = []
    if not owner.strip():
        errors.append("Owner name is blank.")
    if not plate.strip():
        errors.append("Plate number is blank.")
    if odometer < 0 or last_oil_km < 0 or last_tire_km < 0:
        errors.append("Odometer readings cannot be negative.")
    if odometer == 0:
        errors.append("Please enter the current odometer reading.")
    if last_oil_km > odometer:
        errors.append("Last oil change reading is higher than the odometer.")
    if last_tire_km > odometer:
        errors.append("Last tire change reading is higher than the odometer.")
    if oil_date > date.today() or battery_date > date.today():
        errors.append("Service dates cannot be in the future.")
    return errors


def evaluate(model_row, odometer, last_oil_km, last_tire_km,
             oil_date, battery_date):
    """Compute the status of oil, tires, and battery for one motorcycle."""
    today = date.today()

    # Oil: whichever comes first (distance or time)
    oil_km_s, oil_km_left = km_status(odometer, last_oil_km, model_row["oil_km"])
    oil_mo_s, _ = month_status(oil_date, model_row["oil_months"], today)
    oil_status = worst([oil_km_s, oil_mo_s])

    tire_status, tire_left = km_status(odometer, last_tire_km, model_row["tire_km"])
    batt_status, batt_left = month_status(battery_date, model_row["battery_months"], today)

    return {
        "Oil": oil_status, "Oil Remaining (km)": oil_km_left,
        "Tires": tire_status, "Tires Remaining (km)": tire_left,
        "Battery": batt_status, "Battery Remaining (months)": batt_left,
        "Overall": worst([oil_status, tire_status, batt_status]),
    }


# ---------------------------------------------------------------
# Session state (keeps records while the app is open)
# ---------------------------------------------------------------
if "records" not in st.session_state:
    st.session_state.records = []

intervals = load_intervals()

# ---------------------------------------------------------------
# Header
# ---------------------------------------------------------------
if os.path.exists(LOGO):
    st.image(LOGO, width=320)
else:
    st.title("MotoJade")
st.caption("Motorcycle Maintenance Tracker: know when to change oil, tires, and battery.")

if intervals is None:
    st.error("intervals.csv was not found. Add it to the same folder as app.py.")
    st.stop()

tab_dash, tab_check, tab_records, tab_team = st.tabs(
    ["Dashboard", "Check Motorcycle", "Records", "About Team"]
)

# ---------------------------------------------------------------
# Tab 1: Dashboard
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

        st.markdown("**Priority units (most urgent first)**")
        priority = df.copy()
        priority["rank"] = priority["Overall"].map(STATUS_ORDER)
        priority = priority.sort_values("rank", ascending=False).drop(columns="rank")
        st.dataframe(priority, use_container_width=True, hide_index=True)

# ---------------------------------------------------------------
# Tab 2: Check Motorcycle (data entry)
# ---------------------------------------------------------------
with tab_check:
    st.subheader("Check a motorcycle")

    with st.form("check_form"):
        col_a, col_b = st.columns(2)
        owner = col_a.text_input("Owner name")
        plate = col_b.text_input("Plate number")
        model = st.selectbox("Motorcycle model", list(intervals.index))
        odometer = st.number_input("Current odometer (km)", min_value=0, step=100)

        st.markdown("**Last service records**")
        c1, c2 = st.columns(2)
        last_oil_km = c1.number_input("Odometer at last oil change (km)", min_value=0, step=100)
        oil_date = c2.date_input("Date of last oil change", value=date.today())
        c3, c4 = st.columns(2)
        last_tire_km = c3.number_input("Odometer at last tire change (km)", min_value=0, step=100)
        battery_date = c4.date_input("Date battery was installed", value=date.today())

        submitted = st.form_submit_button("Check & Save")

    if submitted:
        errors = validate(owner, plate, odometer, last_oil_km,
                          last_tire_km, oil_date, battery_date)
        if errors:
            for message in errors:
                st.error(message)
        else:
            row = intervals.loc[model]
            result = evaluate(row, odometer, last_oil_km, last_tire_km,
                              oil_date, battery_date)

            if "PLACEHOLDER" in str(row["source"]).upper():
                st.warning(
                    "The intervals for this model are placeholders. "
                    "Replace them with the values in the owner's manual."
                )

            icon = {"OK": "✅", "Due Soon": "⚠️", "Overdue": "🛑", "No data": "❔"}
            st.success(f"{model} ({plate.strip().upper()}): overall status {icon[result['Overall']]} {result['Overall']}")

            m1, m2, m3 = st.columns(3)
            m1.metric("Oil", result["Oil"], None if result["Oil Remaining (km)"] is None else f"{result['Oil Remaining (km)']:,.0f} km left")
            m2.metric("Tires", result["Tires"], None if result["Tires Remaining (km)"] is None else f"{result['Tires Remaining (km)']:,.0f} km left")
            m3.metric("Battery", result["Battery"], None if result["Battery Remaining (months)"] is None else f"{result['Battery Remaining (months)']} months left")
            st.caption(f"Source of intervals: {row['source']}")

            record = {
                "Owner": owner.strip(), "Plate": plate.strip().upper(),
                "Model": model, "Odometer (km)": int(odometer),
                "Checked On": date.today().isoformat(),
            }
            record.update(result)
            st.session_state.records.append(record)

# ---------------------------------------------------------------
# Tab 3: Records (search, filter, CSV export/import)
# ---------------------------------------------------------------
with tab_records:
    st.subheader("Records")
    df = pd.DataFrame(st.session_state.records, columns=RECORD_COLUMNS)

    search = st.text_input("Search owner, plate, or model")
    status_filter = st.multiselect(
        "Filter by overall status", ["OK", "Due Soon", "Overdue", "No data"]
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
        st.dataframe(shown, use_container_width=True, hide_index=True)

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

    st.markdown("**Reload saved records**")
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
    st.subheader("About MotoJade")
    st.write(
        "MotoJade is a motorcycle maintenance tracker. Enter your model and "
        "odometer, and it tells you when oil, tires, and battery need service, "
        "using the intervals from each owner's manual."
    )
    st.markdown("**BES 212: Computer Fundamentals and Programming**")
    st.markdown("BS Mechanical Engineering, North Eastern Mindanao State University - Bislig Campus")

    team = pd.DataFrame(
        [
            {"Member": "Dominic Ace Jamero", "Role": "Logic & Core Programmer"},
            {"Member": "Elvin P. Luardo", "Role": "UI/UX & Layout Lead"},
            {"Member": "Jazkay M. Caingles", "Role": "Data, Deployment & QA Lead"},
        ]
    )
    st.dataframe(team, hide_index=True, use_container_width=True)

    st.markdown("**Supported motorcycles**")
    st.write(", ".join(intervals.index))
