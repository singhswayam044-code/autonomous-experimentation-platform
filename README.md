# Autonomous Experimentation Platform

An AI-powered pipeline that automatically detects A/B test completions, runs statistical significance analysis, generates plain-English business reports using a local LLM, and verifies AI output for factual accuracy — with zero human intervention after deployment.

---

## The Problem This Solves

At most companies, A/B test analysis looks like this:

1. Experiment finishes
2. Analyst manually writes SQL queries
3. Analyst calculates significance in Excel
4. Analyst writes a report
5. Report reaches decision-makers 2–3 days later

**This platform compresses steps 2–5 into under 60 seconds, automatically.**

No analyst. No SQL. No Excel. No waiting.

---

## How It Works — Plain English

1. You drop a CSV file containing experiment results into the `/data` folder
2. The watcher detects it automatically (checks every 10 seconds)
3. The pipeline loads the data, runs a statistical significance test, and calculates p-values
4. A local AI model (Llama 3.2) writes a plain-English business report
5. A verification agent checks the AI's report for factual errors and hallucinations
6. The report is saved to `/reports` with any verification warnings appended
7. The experiment file is moved to `/processed` so it is never analyzed twice
8. The watcher resumes monitoring for the next experiment

Nobody types anything after step 1.

---

## Architecture

```
New experiment CSV lands in /data
          ↓
Watcher detects file (polls every 10 seconds)
          ↓
load_experiment_data() — reads CSV into labeled dictionaries
          ↓
run_significance_test() — two-proportion z-test from first principles
  → calculates: conversion rates, pooled proportion,
                standard error, z-score, p-value
          ↓
write_experiment_report() — Llama 3.2 via Ollama writes business report
          ↓
verify_report() — regex-based fact-checker validates AI claims
  → checks: conversion rates per group, p-value, significance conclusion
          ↓
Report saved to /reports (with verification notes if issues found)
          ↓
Experiment moved to /processed (prevents double-processing)
          ↓
Watcher resumes monitoring
```

---

## Key Features

| Feature | Detail |
|---|---|
| Fully autonomous | Drop a CSV, walk away — report appears automatically |
| Statistical rigor | Two-proportion z-test built from mathematical first principles |
| Local LLM | Llama 3.2 via Ollama — no API costs, no data leaves your machine |
| Verification loop | Automated fact-checking catches AI hallucinations before delivery |
| Graceful error handling | One bad experiment file never crashes the watcher |
| Audit logging | Every action timestamped and written to `/logs/watcher.log` |
| Idempotent processing | File movement pattern prevents duplicate analysis on restart |

---

## Tech Stack

| Component | Technology |
|---|---|
| Language | Python 3.13 |
| Statistics | scipy, math (standard library) |
| LLM | Llama 3.2 via Ollama (runs locally) |
| File watching | Custom polling loop with graceful shutdown |
| Verification | Regex-based numerical claim extraction |
| Version control | Git + GitHub |

---

## Project Structure

```
experiment-platform/
│
├── app/
│   ├── watcher.py              # Autonomous loop — detects and orchestrates pipeline
│   ├── significance_test.py    # Two-proportion z-test from first principles
│   ├── report_writer.py        # LLM report generation via Ollama
│   ├── verify_report.py        # Automated verification of AI output
│   ├── main.py                 # Single-run entry point for manual testing
│   ├── analyze_experiment.py   # Standalone conversion rate calculator
│   └── load_data.py            # CSV loader and data type converter
│
├── data/                       # Drop new experiment CSVs here
├── processed/                  # Completed experiments archived here
├── reports/                    # AI-generated reports saved here
├── logs/                       # Timestamped activity logs
├── requirements.txt
└── README.md
```

---

## Input Format

Drop any CSV file with these three columns into `/data`:

```csv
user_id,group,converted
1,A,0
2,A,1
3,B,1
4,B,0
```

- `group` — A is the control (old version), B is the variant (new version)
- `converted` — 1 means the user completed the desired action, 0 means they did not

The watcher detects the file automatically and generates a full report in `/reports`.

---

## Sample Output

```
[2026-07-26 12:06:06] Watcher started. Monitoring data folder for new experiments...
[2026-07-26 12:06:06] Checking every 10 seconds. Press Ctrl+C to stop.

[2026-07-26 12:06:06] New experiment detected: sample_experiment.csv
[2026-07-26 12:06:06] Loading data...
[2026-07-26 12:06:06] Running significance test...
[2026-07-26 12:06:06] P-value: 0.0578 | Significant: False
[2026-07-26 12:06:06] Writing AI report...
[2026-07-26 12:06:12] Verifying report...
[2026-07-26 12:06:12] Verification PASSED — report is accurate
[2026-07-26 12:06:12] Done processing sample_experiment.csv

[2026-07-26 12:06:22] No new experiments found. Waiting...
```

---

## Setup and Installation

### Prerequisites

- Python 3.10 or higher
- [Ollama](https://ollama.com) installed
- Llama 3.2 model downloaded

### Step 1 — Clone the repository

```bash
git clone https://github.com/singhswayam044-code/autonomous-experimentation-platform
cd autonomous-experimentation-platform
```

### Step 2 — Create and activate virtual environment

```bash
python -m venv venv

# Windows
.\venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Pull the LLM model

```bash
ollama pull llama3.2
```

### Step 5 — Run

```bash
# Start the autonomous watcher (recommended)
python app/watcher.py

# Or run the pipeline once manually
python app/main.py
```

---

## Statistical Methodology

This platform uses a **two-proportion z-test** to determine whether the difference in conversion rates between Group A and Group B is statistically significant or likely due to random chance.

The test is implemented from mathematical first principles — not as a single library call — so every step is transparent and explainable:

```
1. Calculate conversion rate for each group
   rate = conversions / total_users

2. Calculate pooled proportion (baseline assuming no real difference)
   pooled = (conv_A + conv_B) / (total_A + total_B)

3. Calculate standard error (expected random variation given sample sizes)
   standard_error = sqrt(pooled × (1 - pooled) × (1/n_A + 1/n_B))

4. Calculate z-score (how many standard deviations from "no difference")
   z_score = (rate_B - rate_A) / standard_error

5. Convert z-score to p-value using normal distribution CDF
   p_value = 2 × (1 - norm.cdf(|z_score|))

6. Compare p-value to threshold (0.05)
   p < 0.05 → statistically significant → difference is real
   p ≥ 0.05 → not significant → need more data
```

---

## The Verification Agent

LLMs can hallucinate — they sometimes report numbers that are not in the data, or draw incorrect conclusions. This platform includes an automated verification agent that catches these errors before reports reach stakeholders.

**What it checks:**
- Conversion rate for Group A: does the AI's reported percentage match the calculated value?
- Conversion rate for Group B: same check
- P-value: does the number the AI mentioned match the actual calculated p-value?
- Significance conclusion: did the AI correctly classify the result as significant or not?

**What happens when verification fails:**
The report is still saved — but an automated note is appended at the bottom flagging exactly which claims were incorrect and what the actual values are. This gives human reviewers full context rather than silently discarding or blindly trusting the report.

---

## Why Local LLM Instead of a Cloud API?

Two deliberate reasons:

1. **Quota reliability** — Cloud free tiers have daily request limits that break autonomous systems running continuously. A local model has no quota.

2. **Data privacy** — Experiment data often contains sensitive business metrics. Running the LLM locally means no data ever leaves the machine, which matters for companies with data privacy or compliance requirements.

The trade-off is inference speed — local models are slower than cloud APIs. For a non-real-time reporting use case, this is acceptable.

---

## Architectural Decisions

| Decision | Rationale |
|---|---|
| File-based triggering (CSV drop) | Simple, universal — works with any upstream system that can write a file |
| Polling every 10 seconds | Balances responsiveness with CPU usage; configurable via `CHECK_INTERVAL` constant |
| Move to /processed after analysis | Idempotent — prevents double-processing on restart without needing a database |
| Append verification notes to report | Transparent — human reviewers see exactly what was flagged and why |
| Graceful exception handling in watcher | Production pattern — one malformed file never kills the entire monitoring system |
| Timestamped logging to file | Audit trail — if something goes wrong at 3am, logs tell you exactly what happened |

---

## What I Would Add Next

- **Learning loop** — store successful past reports and use them as few-shot examples to improve future report quality over time
- **Slack/email notifications** — push reports to stakeholders immediately when generated
- **Multi-metric support** — analyze revenue, session length, and click-through simultaneously, not just a single binary conversion metric
- **Confidence intervals** — report the range of plausible true effects alongside the point estimate
- **Dashboard** — a simple web UI showing experiment history, p-values, and report status

---

## About the Author

**Swayam Singh** — Data Analyst & Analytics Engineer

B.Tech Computer Science, GGSIPU Delhi (2026)  
Experience: Data Analyst, Growth Analytics — Cience (US B2B)

Core stack: SQL · Python · Databricks · Delta Lake · Apache Spark · Power BI · dbt · A/B Testing · Statistical Analysis · LLM Integration

[LinkedIn](https://www.linkedin.com/in/swayam-singh-3a5795281/) | [GitHub](https://github.com/singhswayam044-code) | Singhswayam044@gmail.com

