from pathlib import Path
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st

DB_PATH = Path("data/helpdesk.db")

st.set_page_config(
    page_title="IT Help Desk Analytics",
    page_icon="",
    layout="wide"
)

@st.cache_data
def load_data():
    if not DB_PATH.exists():
        st.error("Database not found. Run python generate_data.py, then python build_database.py.")
        st.stop()

    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql_query("SELECT * FROM tickets", conn)

    df["created_at"] = pd.to_datetime(df["created_at"])
    df["resolved_at"] = pd.to_datetime(df["resolved_at"])
    df["month"] = df["created_at"].dt.to_period("M").astype(str)
    return df

def format_percent(value):
    return f"{value:.1f}%"

def kpi_card(label, value, help_text=None):
    st.metric(label, value, help=help_text)

df = load_data()

st.title("IT Help Desk Ticket Analytics Dashboard")
st.caption("Operational view of ticket volume, SLA compliance, resolution time, support demand, and technician workload.")

with st.sidebar:
    st.header("Filters")

    departments = sorted(df["department"].dropna().unique())
    selected_departments = st.multiselect("Department", departments, default=departments)

    priorities = ["Low", "Medium", "High", "Urgent"]
    selected_priorities = st.multiselect("Priority", priorities, default=priorities)

    statuses = sorted(df["status"].dropna().unique())
    selected_statuses = st.multiselect("Status", statuses, default=statuses)

    categories = sorted(df["issue_category"].dropna().unique())
    selected_categories = st.multiselect("Issue Category", categories, default=categories)

    date_min = df["created_at"].min().date()
    date_max = df["created_at"].max().date()
    selected_dates = st.date_input("Created Date Range", [date_min, date_max])

filtered = df[
    df["department"].isin(selected_departments)
    & df["priority"].isin(selected_priorities)
    & df["status"].isin(selected_statuses)
    & df["issue_category"].isin(selected_categories)
].copy()

if len(selected_dates) == 2:
    start_date, end_date = selected_dates
    filtered = filtered[
        (filtered["created_at"].dt.date >= start_date)
        & (filtered["created_at"].dt.date <= end_date)
    ]

resolved = filtered[filtered["status"] == "Resolved"].copy()

total_tickets = len(filtered)
open_tickets = filtered[filtered["status"].isin(["Open", "In Progress", "Escalated"])].shape[0]
sla_compliance = resolved["sla_met"].mean() * 100 if not resolved.empty else 0
avg_resolution = resolved["resolution_hours"].mean() if not resolved.empty else 0
avg_satisfaction = resolved["customer_satisfaction"].dropna().mean() if not resolved.empty else 0

top_row = st.columns(5)
with top_row[0]:
    kpi_card("Total Tickets", f"{total_tickets:,}", "Tickets matching the selected filters")
with top_row[1]:
    kpi_card("Open Workload", f"{open_tickets:,}", "Tickets not yet resolved")
with top_row[2]:
    kpi_card("SLA Compliance", format_percent(sla_compliance), "Resolved tickets completed within SLA")
with top_row[3]:
    kpi_card("Avg Resolution Time", f"{avg_resolution:.1f} hrs", "Average hours to resolve completed tickets")
with top_row[4]:
    kpi_card("Avg Satisfaction", f"{avg_satisfaction:.1f}/5", "Average customer satisfaction for resolved tickets")

st.divider()

left, right = st.columns([1.15, 0.85])

with left:
    monthly = (
        filtered.groupby("month")
        .size()
        .reset_index(name="tickets")
        .sort_values("month")
    )

    fig = px.line(
        monthly,
        x="month",
        y="tickets",
        markers=True,
        title="Monthly Ticket Volume"
    )
    fig.update_layout(xaxis_title="Month", yaxis_title="Tickets")
    st.plotly_chart(fig, use_container_width=True)

with right:
    status_counts = (
        filtered["status"]
        .value_counts()
        .reset_index()
    )
    status_counts.columns = ["status", "tickets"]

    fig = px.pie(
        status_counts,
        names="status",
        values="tickets",
        title="Ticket Status Breakdown",
        hole=0.45
    )
    st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)

with left:
    dept_counts = (
        filtered.groupby("department")
        .size()
        .reset_index(name="tickets")
        .sort_values("tickets", ascending=True)
    )

    fig = px.bar(
        dept_counts,
        x="tickets",
        y="department",
        orientation="h",
        title="Tickets by Department"
    )
    fig.update_layout(xaxis_title="Tickets", yaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

with right:
    category_counts = (
        filtered.groupby("issue_category")
        .size()
        .reset_index(name="tickets")
        .sort_values("tickets", ascending=True)
    )

    fig = px.bar(
        category_counts,
        x="tickets",
        y="issue_category",
        orientation="h",
        title="Tickets by Issue Category"
    )
    fig.update_layout(xaxis_title="Tickets", yaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("SLA and Resolution Analysis")

sla_left, sla_right = st.columns(2)

with sla_left:
    if not resolved.empty:
        sla_by_category = (
            resolved.groupby("issue_category")["sla_met"]
            .mean()
            .mul(100)
            .reset_index(name="sla_compliance")
            .sort_values("sla_compliance", ascending=True)
        )

        fig = px.bar(
            sla_by_category,
            x="sla_compliance",
            y="issue_category",
            orientation="h",
            title="SLA Compliance by Issue Category"
        )
        fig.update_layout(xaxis_title="SLA Compliance %", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No resolved tickets match the selected filters.")

with sla_right:
    if not resolved.empty:
        resolution_by_category = (
            resolved.groupby("issue_category")["resolution_hours"]
            .mean()
            .reset_index()
            .sort_values("resolution_hours", ascending=True)
        )

        fig = px.bar(
            resolution_by_category,
            x="resolution_hours",
            y="issue_category",
            orientation="h",
            title="Average Resolution Time by Category"
        )
        fig.update_layout(xaxis_title="Hours", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No resolved tickets match the selected filters.")

st.subheader("Technician Workload")

tech = (
    filtered.groupby("assigned_to")
    .agg(
        tickets=("ticket_id", "count"),
        open_tickets=("status", lambda x: x.isin(["Open", "In Progress", "Escalated"]).sum()),
        avg_resolution_hours=("resolution_hours", "mean")
    )
    .reset_index()
    .sort_values("tickets", ascending=False)
)

tech["avg_resolution_hours"] = tech["avg_resolution_hours"].round(1)
st.dataframe(tech, use_container_width=True, hide_index=True)

st.subheader("Ticket Details")

search = st.text_input("Search tickets by ID, department, issue category, technician, priority, or status")

table = filtered.copy()

if search:
    search_text = search.lower().strip()
    table = table[
        table.astype(str)
        .apply(lambda row: row.str.lower().str.contains(search_text).any(), axis=1)
    ]

display_columns = [
    "ticket_id",
    "created_at",
    "department",
    "issue_category",
    "priority",
    "status",
    "assigned_to",
    "resolution_hours",
    "sla_hours",
    "sla_met",
    "customer_satisfaction"
]

table = table[display_columns].sort_values("created_at", ascending=False)

st.dataframe(table, use_container_width=True, hide_index=True)

csv = table.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Filtered Tickets",
    data=csv,
    file_name="filtered_tickets.csv",
    mime="text/csv"
)
