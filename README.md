# QA Automation Technical Assessment

Automated UI tests for the local mock data quality application using Python, pytest, and Playwright with the Python sync API.

## Project Structure

```text
.
+-- .gitignore
+-- README.md
+-- pytest.ini
+-- requirements.txt
+-- tests
    +-- conftest.py
    +-- test_data_issues.py
```

## Dependencies

- Python 3.9+
- pytest
- playwright
- pytest-playwright

## Install Dependencies

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install
```

Windows PowerShell activation:

```powershell
.\.venv\Scripts\Activate.ps1
```

## Start the Local App Server

Assessment layout command:

```bash
cd app
python -m http.server 8080
```

Open:

```text
http://localhost:8080/index.html
```

If the extracted application files are in the repository root instead of an `app/` directory, start the server from the repository root:

```powershell
.\.venv\Scripts\Activate.ps1
python -m http.server 8080
```

This repository copy has `index.html`, `app.html`, and `vf-container.html` in the repository root, so the root command above is the Windows command verified for this project.

## Run Tests

Run all tests:

```powershell
.\.venv\Scripts\Activate.ps1
pytest
```

Run the data issues test module:

```powershell
.\.venv\Scripts\Activate.ps1
pytest tests/test_data_issues.py
```

Run a single test:

```powershell
.\.venv\Scripts\Activate.ps1
pytest tests/test_data_issues.py::test_navigate_to_data_issues_grid
```

Run in headed mode:

```powershell
.\.venv\Scripts\Activate.ps1
pytest --headed
```

Run with slow motion:

```powershell
.\.venv\Scripts\Activate.ps1
pytest --slowmo 500
```

## Debug Failures

- Confirm the local server is running on `http://localhost:8080/index.html`.
- Run `pytest --headed --slowmo 500` to observe browser actions.
- The tests do not use `time.sleep()` and rely on Playwright auto-waiting for dynamic UI updates.
- Re-run a single failing test by node id, for example:

```bash
pytest tests/test_data_issues.py::test_edit_final_row_issue_value_by_sfid --headed --slowmo 500
```

- Review Playwright screenshots, videos, or traces if enabled through pytest-playwright options.

## Assumptions

- Tests always start from `http://localhost:8080/index.html`.
- The application is not modified by the test suite.
- The UI is loaded through nested iframes: `Application Container` and `GenericCRM Application`.
- Data issue cards are stable by `role=listitem` inside the `Data issue records` list.
- Individual records are stable by the `data-record-id` attribute.
- The Data Issues grid intentionally loads asynchronously with a random delay, so tests wait for the expected card count instead of using sleeps.
- The welcome modal appears on startup and is dismissed before navigating to the Data Issues grid.
- Application HTML files are left unchanged; all automation code lives under `tests/` plus root test configuration files.
