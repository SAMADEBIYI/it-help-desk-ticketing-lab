import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.sqlite")})
    runner = app.test_cli_runner()
    assert runner.invoke(args=["init-db"]).exit_code == 0
    assert runner.invoke(args=["seed-demo"]).exit_code == 0
    return app.test_client()


def new_ticket(client, **overrides):
    data = dict(title="Test", description="Details", category="Hardware", priority="Low")
    data.update(overrides)
    return client.post("/tickets/new", data=data)


def test_seed_is_idempotent(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "t.sqlite")})
    runner = app.test_cli_runner()
    runner.invoke(args=["init-db"])
    runner.invoke(args=["seed-demo"])
    assert "already loaded" in runner.invoke(args=["seed-demo"]).output
    assert client_titles(app).count("Wi-Fi outage in training room") == 1


def client_titles(app):
    return app.test_client().get("/").get_data(as_text=True)


def test_dashboard_and_filters(client):
    page = client.get("/").get_data(as_text=True)
    assert "Wi-Fi outage" in page
    assert "printer" not in client.get("/?category=Network").get_data(as_text=True)
    assert "Wi-Fi" not in client.get("/?status=In progress").get_data(as_text=True)


def test_create_ticket(client):
    response = new_ticket(client)
    assert response.status_code == 303
    assert client.get(response.headers["Location"]).status_code == 200


@pytest.mark.parametrize("overrides", [
    {"title": ""}, {"description": ""}, {"category": "Bogus"},
    {"priority": "Bogus"}, {"title": "a" * 121},
])
def test_create_ticket_rejects_invalid_input(client, overrides):
    assert new_ticket(client, **overrides).status_code == 400


def test_missing_ticket_returns_404(client):
    assert client.get("/tickets/9999").status_code == 404
    assert client.post("/tickets/9999", data={"priority": "Low", "status": "Open"}).status_code == 404


def test_resolve_requires_note_and_logs_history(client):
    url = new_ticket(client).headers["Location"]
    assert client.post(url, data={"priority": "Low", "status": "Resolved"}).status_code == 400
    assert client.post(url, data={"priority": "High", "status": "Resolved", "note": "fixed"}).status_code == 303
    page = client.get(url).get_data(as_text=True)
    assert "fixed" in page and "Resolved" in page


def test_resolved_ticket_can_only_reopen(client):
    url = new_ticket(client).headers["Location"]
    client.post(url, data={"priority": "Low", "status": "Resolved", "note": "done"})
    assert client.post(url, data={"priority": "Low", "status": "In progress"}).status_code == 400
    assert client.post(url, data={"priority": "Low", "status": "Open"}).status_code == 303


def test_html_is_escaped(client):
    new_ticket(client, title="<script>alert(1)</script>")
    assert "<script>alert(1)</script>" not in client.get("/").get_data(as_text=True)


def test_works_without_init_db(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "fresh" / "db.sqlite")})
    client = app.test_client()
    assert client.get("/").status_code == 200
    assert new_ticket(client).status_code == 303


def test_not_found_page_uses_site_layout(client):
    page = client.get("/tickets/9999").get_data(as_text=True)
    assert "Page not found" in page and "IT Help Desk Lab" in page
