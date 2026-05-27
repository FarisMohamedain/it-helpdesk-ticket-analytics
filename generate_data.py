from pathlib import Path
import random
import numpy as np
import pandas as pd

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

random.seed(24)
np.random.seed(24)

departments = [
    "Accounting",
    "Human Resources",
    "Sales",
    "Marketing",
    "Operations",
    "Customer Support",
    "IT",
    "Executive Office"
]

categories = {
    "Password Reset": {"sla": 8, "base_hours": 3},
    "Software Installation": {"sla": 24, "base_hours": 10},
    "Network Issue": {"sla": 12, "base_hours": 7},
    "Email Problem": {"sla": 12, "base_hours": 5},
    "Hardware Request": {"sla": 48, "base_hours": 25},
    "System Access": {"sla": 16, "base_hours": 8},
    "Database Error": {"sla": 10, "base_hours": 9},
    "VPN Issue": {"sla": 8, "base_hours": 6}
}

priorities = ["Low", "Medium", "High", "Urgent"]
priority_weights = [0.22, 0.45, 0.25, 0.08]

technicians = [
    "A. Johnson",
    "M. Patel",
    "D. Nguyen",
    "S. Carter",
    "L. Rodriguez",
    "K. Hassan"
]

statuses = ["Resolved", "Open", "In Progress", "Escalated"]

records = []
start_date = pd.Timestamp("2025-01-01")
end_date = pd.Timestamp("2025-12-31")
date_range_days = (end_date - start_date).days

for ticket_number in range(1, 751):
    category = random.choice(list(categories.keys()))
    department = random.choices(
        departments,
        weights=[0.10, 0.08, 0.16, 0.12, 0.18, 0.17, 0.12, 0.07],
        k=1
    )[0]

    priority = random.choices(priorities, weights=priority_weights, k=1)[0]
    created_at = start_date + pd.Timedelta(days=random.randint(0, date_range_days))
    created_at += pd.Timedelta(hours=random.randint(7, 18), minutes=random.choice([0, 15, 30, 45]))

    sla_hours = categories[category]["sla"]
    base_hours = categories[category]["base_hours"]

    priority_factor = {
        "Low": 1.35,
        "Medium": 1.00,
        "High": 0.78,
        "Urgent": 0.55
    }[priority]

    department_factor = {
        "Executive Office": 0.75,
        "Customer Support": 0.90,
        "Operations": 1.10
    }.get(department, 1.00)

    noise = np.random.gamma(shape=2.0, scale=3.0)
    resolution_hours = max(1, round((base_hours * priority_factor * department_factor) + noise, 1))

    if category in ["Network Issue", "Database Error", "VPN Issue"] and random.random() < 0.25:
        resolution_hours += random.randint(8, 26)

    status = random.choices(statuses, weights=[0.74, 0.10, 0.11, 0.05], k=1)[0]

    if status == "Resolved":
        resolved_at = created_at + pd.Timedelta(hours=resolution_hours)
        satisfaction = int(np.clip(round(5 - (resolution_hours / max(sla_hours, 1)) + np.random.normal(0.5, 0.7)), 1, 5))
    else:
        resolved_at = pd.NaT
        satisfaction = None

    sla_met = resolution_hours <= sla_hours if status == "Resolved" else False

    records.append({
        "ticket_id": f"TKT-{ticket_number:04d}",
        "created_at": created_at,
        "resolved_at": resolved_at,
        "department": department,
        "issue_category": category,
        "priority": priority,
        "status": status,
        "assigned_to": random.choice(technicians),
        "resolution_hours": resolution_hours if status == "Resolved" else None,
        "sla_hours": sla_hours,
        "sla_met": sla_met,
        "customer_satisfaction": satisfaction
    })

df = pd.DataFrame(records)
df.to_csv(DATA_DIR / "tickets.csv", index=False)

print(f"Created {DATA_DIR / 'tickets.csv'} with {len(df)} tickets.")
