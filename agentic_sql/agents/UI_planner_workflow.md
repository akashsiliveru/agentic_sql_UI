# UI Planner Architecture & Workflow

## Overview

The **UI Planner** is responsible for converting SQL query results into a structured dashboard plan that can be rendered by the frontend.

It combines **rule-based intelligence** with **LLM reasoning** to automatically determine the best dashboard layout, KPIs, charts, tables, and insights.

---

# Architecture

```
               SQL Query Results
      (Question + SQL + Result Data)
                    │
                    ▼
             UIPlanner.generate()
                    │
      ┌─────────────┴─────────────┐
      │                           │
      ▼                           ▼
LLM Available?               No LLM / Failure
      │                           │
      ▼                           ▼
LLM Dashboard Planner      Rule-Based Planner
      │                           │
      └─────────────┬─────────────┘
                    ▼
          Normalize Components
                    │
                    ▼
          Validate Components
                    │
                    ▼
            Order Components
                    │
                    ▼
          Final OpenUI Plan
```

---

# Workflow

```
Input
  │
  ▼
Detect Primary Chart
  │
  ▼
Analyze Columns
  │
  ▼
Build Prompt
  │
  ▼
Generate Dashboard Plan
  │
  ▼
Normalize Components
  │
  ▼
Validate Components
  │
  ▼
Order Components
  │
  ▼
Return OpenUI Plan
```

---

# Step 1 — Input

The planner receives five inputs.

```python
question
sql
columns
sample_rows
insight
```

Example

```
Question:
Show contribution of each customer to total revenue.

SQL:
SELECT customer_name,
SUM(total_amount)
FROM sales_invoice
GROUP BY customer_name

Columns:
customer_name
total_amount

Sample Rows:
[
  {
    "customer_name":"ABC Ltd",
    "total_amount":250000
  }
]
```

---

# Step 2 — Detect Primary Visualization

Before calling the LLM, the planner predicts the most suitable chart using keyword matching.

```
Question
      │
      ▼
_detect_primary_chart()
      │
      ▼
Primary Chart
```

### Pie Chart

Keywords

```
distribution
percentage
share
contribution
composition
breakdown
```

↓

```
pie_chart
```

---

### Line Chart

Keywords

```
trend
monthly
daily
weekly
yearly
growth
history
```

↓

```
line_chart
```

---

### Horizontal Bar Chart

Keywords

```
top
highest
lowest
rank
best
worst
```

↓

```
horizontal_bar_chart
```

---

### Vertical Bar Chart

Keywords

```
compare
comparison
versus
across
between
```

↓

```
bar_chart
```

---

If no keywords are detected

```
auto
```

---

# Step 3 — Analyze Result Columns

The planner analyzes every SQL result column dynamically.

Instead of only sending

```
customer_name
total_amount
```

it generates metadata like

```json
{
  "name":"customer_name",
  "type":"string",
  "role":"category",
  "semantic":"entity"
}
```

```json
{
  "name":"total_amount",
  "type":"number",
  "role":"measure",
  "semantic":"currency"
}
```

---

## Metadata Includes

```
Column Name

Data Type

Role

Semantic Meaning

Statistics
```

---

### Data Types

```
string

number

date

boolean
```

---

### Roles

```
category

measure

time

attribute
```

---

### Semantic Types

```
currency

measure

count

entity

identifier

email

date
```

---

### Statistics

The planner computes

```
Null Count

Unique Count

Cardinality

Variance

Distribution

Sample Values
```

These statistics help determine the best fields for KPIs and charts.

---

# Step 4 — Build Prompt

The planner builds a structured prompt containing:

```
User Question

Primary Chart

SQL

Column Metadata

Sample Data

Insight

Dashboard Rules

Allowed Components
```

Example

```
Primary Chart

pie_chart

This chart type is FINAL.

The FIRST visualization MUST use this chart.
```

This guides the LLM to generate the expected visualization.

---

# Step 5 — Generate Dashboard Plan

If an OpenAI API key is configured, the planner sends the prompt to the LLM.

The LLM returns only JSON.

Example

```json
{
  "layout":"dashboard",
  "title":"Revenue Dashboard",
  "components":[
    {
      "type":"metric_card"
    },
    {
      "type":"pie_chart"
    },
    {
      "type":"table"
    },
    {
      "type":"insight"
    }
  ]
}
```

---

# Step 6 — Normalize Components

The planner standardizes the LLM output.

Example

LLM returns

```json
{
  "type":"pie_chart",
  "x":"customer_name",
  "y":"total_amount"
}
```

Planner converts it into

```json
{
  "type":"pie_chart",
  "name":"customer_name",
  "value":"total_amount"
}
```

If required fields are missing, the planner automatically selects the best-ranked category and numeric columns.

---

# Step 7 — Validate Components

Each component is validated.

Allowed components

```
metric_card

kpi_card

pie_chart

bar_chart

horizontal_bar_chart

line_chart

table

data_table

insight
```

Invalid components are removed.

---

# Step 8 — Verify Primary Chart

The planner compares

```
Detected Chart
```

with

```
LLM Returned Chart
```

Example

```
Detected:
line_chart

LLM Returned:
bar_chart
```

A warning is logged if they don't match, helping identify incorrect chart selection.

---

# Step 9 — Order Dashboard Components

The planner sorts components into a consistent layout.

```
KPI Cards

↓

Charts

↓

Table

↓

Insight
```

---

# Step 10 — Rule-Based Fallback

If the LLM is unavailable or returns invalid JSON, the planner automatically generates a dashboard.

Fallback process

```
Find Numeric Columns
        │
        ▼
Find Category Columns
        │
        ▼
Detect Chart Intent
        │
        ▼
Generate KPI Cards
        │
        ▼
Generate Primary Chart
        │
        ▼
Generate Results Table
        │
        ▼
Generate Insight
```

This ensures the application always returns a usable dashboard.

---

# Complete UI Planner Flow

```
Question
    │
    ▼
Detect Primary Chart
    │
    ▼
Analyze Columns
    │
    ▼
Generate Metadata
    │
    ▼
Build Prompt
    │
    ▼
Call OpenAI
    │
    ▼
Receive Dashboard JSON
    │
    ▼
Normalize Components
    │
    ▼
Validate Components
    │
    ▼
Verify Primary Chart
    │
    ▼
Order Components
    │
    ▼
Return OpenUI Plan
```

---

# Key Features

- **Hybrid Planning:** Uses LLM-based planning with a rule-based fallback.
- **Automatic Chart Detection:** Selects the primary visualization based on the user's query.
- **Dynamic Metadata Generation:** Infers column types, roles, semantics, and statistics from SQL results.
- **Component Validation:** Ensures only supported dashboard components are returned.
- **Automatic Normalization:** Fixes missing or incorrect chart fields.
- **Consistent Layout:** Orders KPIs, charts, tables, and insights for a uniform dashboard experience.
- **Fault Tolerance:** Falls back to a rule-based dashboard if the LLM fails.

---

# Output

The final output is an **OpenUI Dashboard Plan**.

```json
{
  "layout": "dashboard",
  "title": "Revenue Dashboard",
  "components": [
    {
      "type": "metric_card"
    },
    {
      "type": "pie_chart"
    },
    {
      "type": "table"
    },
    {
      "type": "insight"
    }
  ]
}
```

This JSON is passed to the next stage of the pipeline (DSL Generator/Renderer) for visualization.