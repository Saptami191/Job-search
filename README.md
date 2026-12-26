# Job Scout

[![PyPI](https://img.shields.io/pypi/v/job-scout-saptami191)](https://pypi.org/project/job-scout-saptami191/)

Job Scout is an extensible Python library and CLI for discovering, filtering,
ranking and exporting job listings. Use the stateless Python API in your own
projects, or the optional local CLI workflow for application preparation and
tracking in SQLite.

> **Alpha release:** v0.1.0 is available on [PyPI](https://pypi.org/project/job-scout-saptami191/).

> **Human approval gate:** Job Scout never submits applications automatically.
> Review generated materials and submit applications yourself through the
> employer's official portal.

## Python API — offline quickstart

The following example needs no network, credentials, database or profile.
These APIs are new in the upcoming v0.2.0 release.

```python
from job_scout import JobScout, filter_jobs, rank_jobs, export_json

class ExampleSource:
    def fetch(self):
        yield {"job_id": "demo:1", "title": "Python Engineer",
               "company": "Example", "description": "Python and SQL"}

jobs = JobScout().collect([ExampleSource()])
matches = filter_jobs(jobs, skills=["Python"])
for job, score in rank_jobs(matches, skills=["Python", "SQL"]):
    print(job.title, score)
export_json(matches, "jobs.json")
```

Exports refuse to overwrite existing files. Scores represent keyword coverage,
not hiring probability. See the provider examples below for live discovery.

## CLI workflow

```mermaid
flowchart TD
    A["Job sources<br/>CSV or alert text"] --> B["Import jobs"]
    B --> C["Deterministic guardrails<br/>and keyword scoring"]
    C -->|Rejected| X["Filtered out"]
    C -->|Eligible| D["AI screening<br/>or local heuristic scoring"]
    D --> E["SQLite database<br/>deduplication and status"]
    E --> F["Ranked reports<br/>CSV and Excel"]
    E --> G["Application dossier<br/>resume, answers, checklist"]
    G --> H["Human review"]
    H --> I["Manual submission<br/>on official employer portal"]
    H --> J["Status tracking<br/>saved, applied, interview, etc."]
```

## Installation

```bash
python -m pip install job-scout-saptami191
job-scout --help
```

The distribution name is `job-scout-saptami191`; the Python import package
remains `job_scout`, and the installed CLI command remains `job-scout`.

For development from a checkout, use an editable install instead:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
```

Optional features:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[llm]"
.\.venv\Scripts\python.exe -m pip install -e ".[browser]"
```

## Configuration

Create local configuration files from the sanitized examples:

```powershell
Copy-Item examples\config.example.json config.json
Copy-Item examples\candidate_profile.example.json candidate_profile.json
```

Edit:

- `config.json` for target titles, required and preferred skills, location
  preferences, experience limits, and guardrail settings.
- `candidate_profile.json` for verified contact details, education, experience,
  skills, work authorization, and factual screening answers.
- `.env` (optional) for an `OPENAI_API_KEY` or `GEMINI_API_KEY` when using
  deeper LLM-based matching.

Without an API key, screening uses the local heuristic evaluation path.

## Storage and privacy

By default, the package uses the current working directory as its home:

```text
config.json
candidate_profile.json
data/jobs.db
output/
output/applications/
.env
```

Set `JOB_SCOUT_HOME` to move this complete set of paths to another directory:

```powershell
$env:JOB_SCOUT_HOME = "C:\path\to\job-scout-home"
```

The package stores the configuration file, candidate profile, database, and
generated output under that directory. Keep personal profiles, API keys,
browser sessions, private job data, and generated application materials out of
source control.

## Typical workflow

### 1. Import jobs

The CSV should contain at least `job_id`, `title`, `company`, and a URL or
description. A sanitized example is provided at
`examples\jobs.example.csv`.

```powershell
.\.venv\Scripts\python.exe -m job_scout.cli import examples\jobs.example.csv
```

Import your own file with:

```powershell
.\.venv\Scripts\python.exe -m job_scout.cli import jobs.csv
```

Import evaluates deterministic guardrails and computes the initial keyword
relevance score.

### 2. Re-run guardrails

```powershell
.\.venv\Scripts\python.exe -m job_scout.cli guardrail
```

### 3. Screen jobs

Screen the highest-ranked eligible jobs:

```powershell
.\.venv\Scripts\python.exe -m job_scout.cli ai-screen --limit 10
```

Screen one job by ID:

```powershell
.\.venv\Scripts\python.exe -m job_scout.cli ai-screen --job-id "backend-in-001"
```

### 4. Prepare an application dossier

```powershell
.\.venv\Scripts\python.exe -m job_scout.cli prep "backend-in-001"
.\.venv\Scripts\python.exe -m job_scout.cli prep-top --limit 3
```

Generated dossiers are written under `output\applications\`. They are drafts
for human review and can include a tailored resume, screening-answer draft,
and approval checklist. Subjective or unverified answers are not submitted
automatically.

### 5. Generate reports

```powershell
.\.venv\Scripts\python.exe -m job_scout.cli report --limit 30
```

This generates `output\ranked_jobs.xlsx` and `output\ranked_jobs.csv`. Include
jobs with unknown country eligibility with:

```powershell
.\.venv\Scripts\python.exe -m job_scout.cli report --limit 30 --include-unknown
```

### 6. Update application status

```powershell
.\.venv\Scripts\python.exe -m job_scout.cli status `
  "backend-in-001" applied `
  --notes "Submitted on company portal"
```

The exact status values accepted by the CLI are:

```text
saved
screened
reviewing
ready_for_review
approved_by_human
applied
interview
rejected
closed
```

### 7. Open active jobs

```powershell
.\.venv\Scripts\python.exe -m job_scout.cli open --limit 5
```

### 8. Inspect a public listing URL

```powershell
.\.venv\Scripts\python.exe -m job_scout.cli inspect-url "https://example.com/job-page"
```

URL inspection is read-only. It does not click Apply or interact with an
employer portal.

## Daily workflow

Run the complete workflow with:

```powershell
.\.venv\Scripts\python.exe -m job_scout.cli daily
```

The `daily` command uses `jobs.csv` in the configured home directory and runs
these steps in order:

1. import new listings
2. re-evaluate guardrails
3. AI-screen up to five eligible jobs
4. prepare dossiers for up to three eligible jobs
5. generate the ranked report, including unknown eligibility states

The command does not submit applications.

## Supported sources and limitations

- CSV import is supported through the `import` command.
- Alert text can be parsed through `job_scout.alerts_ingest`, but the package
  does not connect directly to email, LinkedIn, Naukri, Indeed, or Wellfound.
- Browser support is optional and intended for read-only public listing
  inspection.
- Portal status synchronization is not implemented.
- CAPTCHA bypass, authentication bypass, unauthorized scraping, and automatic
  application submission are not provided.

## Windows Task Scheduler

The repository includes `daily_job_scout.bat` and `daily_job_scout.ps1` for
optional scheduling. If you schedule the workflow, configure the task's
working directory so that `jobs.csv` and the configured home directory resolve
as expected.

## Responsible use

Source adapters and listing inspection must comply with the relevant site's
terms of service, API rules, privacy requirements, rate limits, and applicable
law. Final application submission is intentionally a human action.

## License

This project is licensed under Apache-2.0.


## Upcoming development version: personalized discovery

These commands are available on the development branch, not necessarily in the published PyPI release.

```bash
job-scout init --role "Accountant" --country "United Kingdom" --skills "Excel,SQL" --experience 5
job-scout discover --source greenhouse --board COMPANY_TOKEN --role Accountant
job-scout report
```

Replace COMPANY_TOKEN with a public Greenhouse board token. Greenhouse requires no API key. For Adzuna, set ADZUNA_APP_ID and ADZUNA_APP_KEY in your environment and run:

```bash
job-scout discover --source adzuna --role Accountant --country gb --limit 20
```

Use a separate workspace for each profile. Initialization refuses to overwrite an existing config.json. Search country is not proof of work authorization; confirm eligibility and application links independently. No application is submitted automatically.

### Architecture

Source adapters implement JobSource.fetch() and feed the shared CLI ingestion pipeline, which applies screening and keyword scoring before storing listings in SQLite. Source IDs and exact listing URLs deduplicate repeated imports; tracking URL variants may remain. SQLite schema version 1 preserves existing records. Default URL inspection uses bounded HTTP GET requests without automatic redirects or browser navigation; DNS checks are not a complete SSRF defense and this CLI is not designed as a public URL-fetching service.


## Python library quickstart (development branch)

No database or profile is needed for the public discovery API.

```python
from job_scout import JobScout, GreenhouseSource, LeverSource

scout = JobScout()
jobs = scout.collect([
    GreenhouseSource("COMPANY_TOKEN", role="Engineer"),
    LeverSource("COMPANY_TOKEN", role="Engineer"),
], limit=50)
records = [job.to_dict() for job in jobs]
```

Replace each token with the appropriate public company board identifier. The two tokens need not be identical. Greenhouse and Lever require no credentials; Adzuna requires its API credentials and a supported country code. Board searches are not global job searches. Exact URL and source ID duplicates are removed in memory; tracking URL variants may remain. Source failures propagate to the caller. Listings do not establish candidate eligibility.

Custom adapters implement a fetch() method returning iterable dictionaries with job_id, title and company, plus optional metadata. The public API returns immutable Job records and never submits applications.
