# IT Help Desk Ticketing Lab

[![Tests](https://github.com/SAMADEBIYI/it-help-desk-ticketing-lab/actions/workflows/tests.yml/badge.svg)](https://github.com/SAMADEBIYI/it-help-desk-ticketing-lab/actions/workflows/tests.yml)

A small ticketing system for logging, triaging and resolving IT incidents, built with Flask and SQLite.

![Logging a ticket, resolving it with a note, and filtering the queue](docs/demo.gif)

## What it does

- Log an incident with a title, description, category (Hardware, Software, Network) and priority (Critical to Low).
- Move a ticket through Open, In progress and Resolved. Resolving requires a note that explains the fix, and a resolved ticket can only be reopened.
- Keep an activity history on every ticket that records each status change, priority change and note, with a timestamp.
- Track the workload on a dashboard: active ticket counts, a category by priority breakdown, and a queue you can filter by category, priority and status.

## Screenshots

![Ticket dashboard](docs/screenshots/dashboard.png)

![Ticket detail page](docs/screenshots/ticket-detail.png)

<p>
<img src="docs/screenshots/new-ticket.png" alt="New ticket form" width="64%">
&nbsp;
<img src="docs/screenshots/mobile.png" alt="Dashboard on a phone" width="30%">
</p>

## How it is built

- `create_app()` builds the Flask app and accepts test settings, so every test runs against its own temporary database.
- The database is SQLite, queried with plain, parameterised SQL. `tickets` holds the current state of each ticket and `history` holds the audit trail. A small `lab_metadata` table records whether the demo data has been loaded. The schema uses `CREATE TABLE IF NOT EXISTS`, so the app sets up its own database on first use.
- A `TRANSITIONS` table in `app.py` lists which status changes are allowed. The server enforces it, and the update form only offers those options.
- Each save reads the ticket, checks the change against its current status and writes it inside one `BEGIN IMMEDIATE` transaction, so the rules are always checked against the latest state.
- The server checks titles, descriptions, categories and priorities before saving, and returns a 400 with a message when something is wrong. Jinja escapes all user text, so HTML typed into a ticket title is displayed as plain text.
- Pages are server-rendered Jinja templates with one stylesheet and no JavaScript framework. On a phone the queue table turns into stacked rows.

## Tests

14 pytest tests cover ticket creation, input validation, the resolve-needs-a-note rule, the reopen-only rule for resolved tickets, filters, idempotent demo data, HTML escaping, 404 handling, and starting without a database. GitHub Actions runs them on Python 3.11, 3.12 and 3.13 on every push.

## Run locally

Use Python 3.11 or newer. Run these commands from the project root.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows PowerShell, use `py -m venv .venv` and `.venv\Scripts\Activate.ps1`.

```sh
python -m flask --app app init-db
python -m flask --app app seed-demo
python -m flask --app app run --host 127.0.0.1
```

Open http://127.0.0.1:5000. If port 5000 is already taken (the macOS AirPlay Receiver uses it), add `--port 5001` to the run command and open http://127.0.0.1:5001 instead.

The optional `seed-demo` command adds three sample incidents: a Wi-Fi outage, a reception printer failure and an account lockout. Running it again does not add duplicates. Tickets are stored in `instance/helpdesk.sqlite`.

To run the tests:

```sh
python -m pip install pytest
python -m pytest
```

## Project layout

```text
app.py              Flask app: routes, database access, workflow rules
templates/          Jinja templates for the dashboard, ticket and form pages
static/style.css    All styling, including the phone layout
tests/test_app.py   pytest suite
docs/               Demo GIF and screenshots
```

## Limitations

This is a single-user lab meant to run on your own computer. It has no sign-in, no ticket assignment and no protection against cross-site requests, so it should not be put on a shared network or the internet as it is. Adding user accounts, assigning tickets to technicians and searching ticket text would be the next steps toward a tool a team could use.

## License

MIT. See [LICENSE](LICENSE).
