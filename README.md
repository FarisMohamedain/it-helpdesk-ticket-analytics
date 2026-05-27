# IT Help Desk Ticket Analytics Dashboard

A business-focused analytics dashboard for reviewing IT help desk performance, support demand, SLA compliance, and operational bottlenecks.

This project simulates a company ticketing system and turns raw support ticket data into clear business insights. It is built for roles such as Business Analyst, IT Support Analyst, Systems Analyst, Data Analyst, and Operations Analyst.

## Project Overview

IT support teams receive tickets from multiple departments for issues such as login problems, VPN access, hardware requests, email problems, software installs, and network outages.

This dashboard helps managers understand:

- How many tickets are open, resolved, or overdue
- Which departments generate the most support requests
- Which issue categories take the longest to resolve
- Whether the team is meeting SLA expectations
- Which technicians are handling the highest workload
- How support performance changes over time

## Tools Used

- Python
- Pandas
- SQLite
- Streamlit
- Plotly
- VS Code

## Key Features

- Interactive dashboard with filters for department, priority, status, and issue category
- KPI cards for ticket volume, open tickets, SLA compliance, resolution time, and satisfaction
- Trend analysis by month
- SLA breach analysis
- Department and category breakdowns
- Technician workload review
- Searchable ticket table
- SQLite database generated from a realistic CSV dataset

## Business Value

The dashboard gives a support manager a quick way to identify operational problems. For example, if VPN tickets have low SLA compliance or one department is creating a high number of urgent requests, the business can use that insight to improve training, staffing, or system reliability.

## Project Structure

```text
it-ticket-dashboard/
├── app.py
├── build_database.py
├── generate_data.py
├── requirements.txt
├── README.md
└── data/
    ├── tickets.csv
    └── helpdesk.db
```

## How to Run

Create a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Generate the dataset:

```bash
python generate_data.py
```

Build the SQLite database:

```bash
python build_database.py
```

Run the dashboard:

```bash
streamlit run app.py
```

## Example Resume Bullet

Built an IT help desk analytics dashboard using Python, Pandas, SQLite, Streamlit, and Plotly to analyze support ticket volume, SLA compliance, resolution time, department trends, and technician workload.

## What I Learned

- How to clean and prepare operational data
- How to use SQLite for lightweight data storage
- How to create business KPIs from raw ticket records
- How to design a dashboard around real business questions
- How to communicate technical findings in a business-friendly way
