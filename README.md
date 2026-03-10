# Playwright Python POM Automation Framework

**UI Testing | Allure Reports | PDF Report | Email Notifications | Safe Execution**

A production-ready **Playwright + Python** test automation framework built using the **Page Object Model (POM)** design pattern. It validates the Sales & Pipeline Dashboard application with 24 automated test cases, generates rich Allure reports with screenshots, creates PDF summaries, and delivers results via email.

---

## Table of Contents

- [Framework Architecture](#framework-architecture)
- [Folder Structure](#folder-structure)
- [Tools & Technologies](#tools--technologies)
- [VS Code Extensions](#vs-code-extensions)
- [Design Patterns & Reusability](#design-patterns--reusability)
- [Test Cases](#test-cases)
- [Setup & Installation](#setup--installation)
- [How to Run Tests](#how-to-run-tests)
- [Reports](#reports)
- [Configuration](#configuration)

---

## Framework Architecture

```
┌─────────────────────────────────────────────────────────┐
│                      pytest (Runner)                    │
│                                                         │
│  ┌──────────┐    ┌──────────┐    ┌───────────────────┐  │
│  │  Tests   │───>│  Pages   │───>│  Playwright API   │  │
│  │ (TC01-24)│    │ (POM)    │    │  (Browser Engine) │  │
│  └──────────┘    └──────────┘    └───────────────────┘  │
│       │               │                                 │
│       v               v                                 │
│  ┌──────────┐    ┌──────────┐                           │
│  │  Allure  │    │  Utils   │                           │
│  │ Reports  │    │ (Helpers)│                           │
│  └──────────┘    └──────────┘                           │
│       │                                                 │
│       v                                                 │
│  ┌──────────────────────────────────┐                   │
│  │  PDF Generation + Email (SMTP)   │                   │
│  └──────────────────────────────────┘                   │
└─────────────────────────────────────────────────────────┘
```

**Flow:** Tests call Page Objects -> Page Objects interact with the browser via Playwright -> Results are captured in Allure -> PDF is generated from Allure JSON -> PDF is emailed via SMTP.

---

## Folder Structure

```
Chat_POM_Automation/
│
├── Pmt_playwright/                    # Main framework package
│   │
│   ├── pages/                         # Page Object classes
│   │   ├── __init__.py
│   │   ├── base_page.py              # Base class with reusable actions (wait, click, screenshot)
│   │   ├── login_page.py             # Login page actions (navigate, fill credentials, handle popups)
│   │   └── dashboard_page.py         # Dashboard page - all 24 test validations as methods
│   │
│   ├── tests/                         # Test files
│   │   ├── __init__.py
│   │   ├── test_dashboard_validations.py   # 24 individual pytest test cases (TC01-TC24)
│   │   └── global_dashboard_flow.py        # Single monolithic test (runs all validations sequentially)
│   │
│   ├── utils/                         # Utility modules
│   │   ├── __init__.py
│   │   ├── config.py                 # Base URL, credentials, timeout constants
│   │   └── helpers.py                # Logging, screenshots, result recording, safe-step wrapper
│   │
│   ├── conftest.py                   # pytest fixtures, PDF generation, email sending
│   └── __init__.py
│
├── reports/                           # Generated reports (auto-created)
│   ├── allure/                       # Raw Allure JSON results
│   ├── allure-report/                # Generated Allure HTML report
│   └── screenshots/                  # Step-level screenshots
│
├── pytest.ini                        # pytest configuration (test paths, markers, CLI options)
├── requirements.txt                  # Python dependencies
├── run.bat                           # One-click test runner (clean + run + report + open)
├── README.md                         # This file
└── .gitignore                        # Git ignore rules
```

---

## Tools & Technologies

| Category | Tool / Technology | Purpose |
|----------|-------------------|---------|
| **Language** | Python 3.13 | Core programming language |
| **Browser Automation** | Playwright | Fast, reliable cross-browser UI automation |
| **Test Framework** | pytest | Test runner with fixtures, markers, and hooks |
| **Reporting** | Allure Report | Rich HTML reports with steps, screenshots, and attachments |
| **PDF Generation** | ReportLab | Converts Allure results into a downloadable PDF report |
| **Image Processing** | Pillow (PIL) | Resizes screenshots for PDF embedding |
| **Email** | smtplib (SSL) | Sends PDF report via Gmail SMTP after execution |
| **Design Pattern** | Page Object Model (POM) | Separates UI locators/actions from test logic |
| **Version Control** | Git + GitHub | Source code management and collaboration |
| **Runner Script** | run.bat | One-click execution: clean -> test -> report -> open |

### Python Packages

```
playwright          # Browser automation engine
pytest              # Test framework
pytest-playwright   # Playwright-pytest integration (fixtures, CLI flags)
allure-pytest       # Allure reporting plugin for pytest
reportlab           # PDF generation library
Pillow              # Image resizing for PDF screenshots
```

---

## VS Code Extensions

These extensions are recommended for working with this project:

| Extension | Purpose |
|-----------|---------|
| **Python** (ms-python.python) | Python language support, IntelliSense, debugging |
| **Pylance** (ms-python.pylance) | Fast Python type checking and autocomplete |
| **Playwright Test for VS Code** | Run/debug Playwright tests from VS Code |
| **Python Test Explorer** | Discover and run pytest tests in sidebar |
| **GitLens** | Git blame, history, and branch visualization |
| **Allure Report** | View Allure reports within VS Code |

---

## Design Patterns & Reusability

### 1. Page Object Model (POM)

Each page in the application has a dedicated class. Tests never interact with raw selectors - they call clean, readable page methods instead.

```
BasePage (base_page.py)           <- Reusable core actions
    |
    ├── LoginPage (login_page.py) <- Login-specific methods
    └── DashboardPage (dashboard_page.py) <- All dashboard validations
```

**BasePage** provides 4 reusable methods inherited by all page classes:

| Method | Description |
|--------|-------------|
| `wait_for(selector, timeout)` | Wait for any element to appear |
| `click_xpath(xpath, timeout)` | Wait + click on element |
| `get_text(xpath, timeout)` | Wait + extract text from element |
| `screenshot(filename, name)` | Capture and attach screenshot to Allure |

### 2. Session-Scoped Login (Login Once, Run All)

The `session_page` fixture in `conftest.py` logs in **once** at the start and shares the same browser page across all 24 test cases. This avoids repeated logins and makes the suite significantly faster.

```python
@pytest.fixture(scope="session")
def session_page(browser):
    page = browser.new_page()
    login = LoginPage(page)
    login.goto_login_page(BASE_URL)
    login.login_global_user(GLOBAL_USER_EMAIL, GLOBAL_USER_PASSWORD)
    yield page
    page.close()
```

### 3. Shared Data Store Between Tests

The `annual_targets_store` fixture is a session-scoped dictionary that allows TC11-TC16 to capture values and TC17-TC19 to compare them.

```python
@pytest.fixture(scope="session")
def annual_targets_store():
    return {}  # Shared across all tests in the session
```

### 4. Reusable Helper Functions (utils/helpers.py)

| Helper | What It Does |
|--------|-------------|
| `log_message(msg, level)` | Prints to console + attaches to Allure report |
| `capture_and_attach(target, filename, name)` | Takes screenshot (page or element) + attaches to Allure |
| `record_result(condition, pass_msg, fail_msg, errors)` | Soft assertion - logs pass/fail without stopping the test |
| `safe_allure_step(name, errors, func)` | Wraps any step in try/except so test continues even if one step fails |

### 5. Soft Assertions (Test Never Stops Mid-Way)

Instead of hard `assert` that stops the test on first failure, the framework collects all errors in a list and fails once at the end with all failure messages combined:

```python
errors = []
dashboard.validate_hit_rate_non_zero(errors)     # Appends to errors if fails
dashboard.validate_top_distributors(errors)       # Continues even if above failed

if errors:
    pytest.fail(" | ".join(errors))               # Fails with ALL error messages
```

### 6. Centralized Configuration (utils/config.py)

All URLs, credentials, and timeouts are in one file - no hardcoded values scattered across tests.

### 7. Auto PDF Report + Email

After all tests complete, `conftest.py` hooks into `pytest_sessionfinish` to:
1. Parse Allure JSON results
2. Sort test cases by TC number (TC01 -> TC24)
3. Generate a PDF with summary table + step details + screenshots
4. Email the PDF via Gmail SMTP

---

## Test Cases

| # | Test Case | Validation |
|---|-----------|------------|
| TC01 | Main Dashboard Load | Verify Sales & Pipeline Dashboard loads correctly |
| TC02 | Hit Rate | Hit Rate percentage is non-zero |
| TC03 | Top Distributors | No demo/test distributors in the list |
| TC04 | Top DSRs | No demo/test DSRs in the list |
| TC05 | Previous Month KPI | Displayed month matches the expected previous month |
| TC06 | Pipeline Size | All pipeline values are within 7-digit limit |
| TC07 | OPCYI vs WON | OP CYI value equals WON Current Year Impact |
| TC08 | Annual vs Pipeline Target | Dashboard Annual Target matches Pipeline Sufficiency Target 2025 |
| TC09 | Report Dashboards | Pipeline, X-Sell, SPANCOP, and Movement dashboards load with data |
| TC10 | Sector vs Product Split | Sector Split volume matches Product Split volume |
| TC11 | Region Annual Target | Capture Region level target from Main Dashboard |
| TC12 | Cluster Annual Target | Capture Cluster level target from Main Dashboard |
| TC13 | Country Annual Target | Capture Country level target from Main Dashboard |
| TC14 | Region Dashboard View | Capture Region level target from Dashboard View |
| TC15 | Cluster Dashboard View | Capture Cluster level target from Dashboard View |
| TC16 | Country Dashboard View | Capture Country level target from Dashboard View |
| TC17 | Compare Region Targets | Main Dashboard vs Dashboard View - Region match |
| TC18 | Compare Cluster Targets | Main Dashboard vs Dashboard View - Cluster match |
| TC19 | Compare Country Targets | Main Dashboard vs Dashboard View - Country match |
| TC20 | Top Customers | View Sources sustainability value contains only digits |
| TC21 | Sector Split Names | No empty or invalid sector names |
| TC22 | Product Split Names | No empty or invalid product names |
| TC23 | Campaign Names | Campaign Report has no empty campaign names |
| TC24 | Usage Report | No demo users in DSM, DSR, DFLTS, and Shell usage tables |

---

## Setup & Installation

### Prerequisites

- Python 3.10 or higher
- Git
- Allure CLI (for viewing HTML reports)

### Step 1: Clone the Repository

```bash
git clone https://github.com/<your-username>/Chat_POM_Automation.git
cd Chat_POM_Automation
```

### Step 2: Create Virtual Environment

```bash
python -m venv .venv
```

### Step 3: Activate Virtual Environment

```bash
# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Install Playwright Browsers

```bash
playwright install
```

### Step 6: Install Allure CLI

Download from [Allure GitHub Releases](https://github.com/allure-framework/allure2/releases) and add to PATH.

---

## How to Run Tests

### Option 1: One-Click Runner (Windows)

```bash
run.bat
```

This will: Clean old reports -> Run all tests -> Generate Allure report -> Open in browser.

### Option 2: Run with pytest directly

```bash
# Run all tests with Allure results
pytest -v --alluredir=reports/allure

# Run a specific test case
pytest -v -k "test_hit_rate_non_zero" --alluredir=reports/allure

# Run in headless mode
pytest -v --alluredir=reports/allure --headless
```

### Option 3: Generate and View Allure Report

```bash
# Generate HTML report from results
allure generate reports/allure -o reports/allure-report --clean

# Open report in browser
allure open reports/allure-report
```

---

## Reports

### Allure HTML Report
- Rich interactive report with test steps, screenshots, and pass/fail status
- Located at `reports/allure-report/` after generation

### PDF Report
- Auto-generated after test execution via `conftest.py`
- Contains summary table (Total/Passed/Failed/Broken/Skipped) + test details with screenshots
- Output file: `Allure_Final_Report.pdf`

### Email Notification
- PDF report is automatically emailed via Gmail SMTP after execution
- Configure sender/receiver in `conftest.py`

---

## Configuration

### Application Settings (`utils/config.py`)

| Variable | Description |
|----------|-------------|
| `BASE_URL` | Application URL |
| `GLOBAL_USER_EMAIL` | Login email |
| `GLOBAL_USER_PASSWORD` | Login password |
| `DEFAULT_TIMEOUT` | Default wait timeout (60s) |
| `DASHBOARD_LOAD_TIMEOUT` | Dashboard load timeout (180s) |

### pytest Settings (`pytest.ini`)

| Setting | Value |
|---------|-------|
| `testpaths` | `Pmt_playwright/tests` |
| `markers` | `ui` - UI automation tests |
| `addopts` | `--headed --disable-warnings --clean-alluredir` |

### Email Settings (`conftest.py`)

| Variable | Description |
|----------|-------------|
| `SEND_EMAIL` | Toggle email on/off (`True`/`False`) |
| `SMTP_SERVER` | Gmail SMTP server |
| `SENDER_EMAIL` | Sender email address |
| `RECEIVER_EMAIL` | Recipient email (supports single or list) |

---

## Author

**Beno A** - QA Automation Engineer
