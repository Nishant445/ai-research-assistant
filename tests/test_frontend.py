from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_dashboard_page():

    response = client.get("/dashboard")

    assert response.status_code == 200

    assert "text/html" in (response.headers["content-type"])

    assert "ResearchAI" in response.text


def test_dashboard_required_elements():

    response = client.get("/dashboard")

    required_ids = [
        "research-form",
        "research-topic",
        "generate-btn",
        "report-result",
        "loading-state",
        "history-view",
        "history-list",
        "history-search",
        "saved-report-view",
    ]

    for element_id in required_ids:

        assert f'id="{element_id}"' in response.text


def test_stylesheet_available():

    response = client.get("/static/css/styles.css")

    assert response.status_code == 200

    assert "text/css" in (response.headers["content-type"])


def test_application_javascript_available():

    response = client.get("/static/js/app.js")

    assert response.status_code == 200

    assert "generateResearch" in response.text

    assert "loadResearchHistory" in response.text


def test_markdown_javascript_available():

    response = client.get("/static/js/markdown.js")

    assert response.status_code == 200

    assert "function renderMarkdown" in response.text


def test_markdown_script_loading_order():

    response = client.get("/dashboard")

    html = response.text

    markdown_script = html.find("/static/js/markdown.js")

    app_script = html.find("/static/js/app.js")

    assert markdown_script != -1

    assert app_script != -1

    assert markdown_script < app_script


def test_missing_static_asset():

    response = client.get("/static/js/nonexistent.js")

    assert response.status_code == 404
