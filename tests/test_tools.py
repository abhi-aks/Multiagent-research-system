"""Tests for tools.py that run without internet access or API keys.

The trick: replace requests.get with a fake function (monkeypatch),
so scrape_url processes HTML we control instead of a real web page.
"""
import tools


class FakeResponse:
    def __init__(self, text):
        self.text = text


def test_scrape_url_removes_scripts_and_navigation(monkeypatch):
    html = """
    <html><body>
      <nav>Menu Home About</nav>
      <script>var tracking = 1;</script>
      <p>Interest rates affect bond prices.</p>
      <footer>Copyright 2026</footer>
    </body></html>
    """
    monkeypatch.setattr(tools.requests, "get", lambda *a, **k: FakeResponse(html))

    text = tools.scrape_url.invoke("https://example.com")

    assert "Interest rates affect bond prices." in text
    assert "tracking" not in text
    assert "Menu" not in text
    assert "Copyright" not in text


def test_scrape_url_limits_output_to_3000_characters(monkeypatch):
    html = "<p>" + "a" * 10_000 + "</p>"
    monkeypatch.setattr(tools.requests, "get", lambda *a, **k: FakeResponse(html))

    assert len(tools.scrape_url.invoke("https://example.com")) == 3000


def test_scrape_url_returns_message_instead_of_crashing(monkeypatch):
    def broken_get(*a, **k):
        raise ConnectionError("network down")

    monkeypatch.setattr(tools.requests, "get", broken_get)

    assert tools.scrape_url.invoke("https://example.com").startswith("Could not scrape URL")