import json
import sys
from types import ModuleType


def test_once_prints_a_mocked_sensor_reading(ufh_mon, mock_w1thermsensor, capsys):
    args = ufh_mon.build_parser().parse_args(["--once"])

    ufh_mon.run(args)

    assert capsys.readouterr().out == "21.50 C\n"


def test_gsheet_uploads_a_timestamped_reading(ufh_mon, mock_w1thermsensor, monkeypatch):
    captured = {}

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

    def fake_urlopen(request, timeout):
        captured["request"] = request
        captured["timeout"] = timeout
        return Response()

    monkeypatch.setattr(ufh_mon, "urlopen", fake_urlopen)
    monkeypatch.setattr(
        ufh_mon,
        "google_access_token",
        lambda credentials_path: captured.setdefault("credentials_path", credentials_path) and "test-token",
    )
    args = ufh_mon.build_parser().parse_args(
        [
            "--once",
            "--gsheet",
            "https://docs.google.com/spreadsheets/d/spreadsheet-id/edit#gid=0",
            "--gsheet-credentials",
            "/secure/service-account.json",
        ]
    )

    ufh_mon.run(args)

    request = captured["request"]
    assert request.full_url.startswith(
        "https://sheets.googleapis.com/v4/spreadsheets/spreadsheet-id/values/Sheet1!A%3AC:append?"
    )
    assert request.get_header("Authorization") == "Bearer test-token"
    assert json.loads(request.data)["values"][0][1:] == [21.5, "C"]
    assert captured["credentials_path"] == "/secure/service-account.json"


def test_gsheet_requires_service_account_credentials(ufh_mon):
    args = ufh_mon.build_parser().parse_args(["--once", "--gsheet", "spreadsheet-id"])

    try:
        ufh_mon.run(args, sensor=object())
    except ValueError as error:
        assert "--gsheet requires --gsheet-credentials" in str(error)
    else:
        raise AssertionError("expected a missing-credentials error")


def test_google_access_token_refreshes_service_account_credentials(ufh_mon, monkeypatch):
    imported_request = object()
    captured = {}

    class FakeCredentials:
        token = None

        @classmethod
        def from_service_account_file(cls, path, scopes):
            captured["path"] = path
            captured["scopes"] = scopes
            return cls()

        def refresh(self, request):
            captured["request"] = request
            self.token = "refreshed-token"

    google = ModuleType("google")
    google_auth = ModuleType("google.auth")
    google_auth_transport = ModuleType("google.auth.transport")
    google_auth_requests = ModuleType("google.auth.transport.requests")
    google_auth_requests.Request = lambda: imported_request
    google_oauth2 = ModuleType("google.oauth2")
    google_service_account = ModuleType("google.oauth2.service_account")
    google_service_account.Credentials = FakeCredentials
    for name, module in {
        "google": google,
        "google.auth": google_auth,
        "google.auth.transport": google_auth_transport,
        "google.auth.transport.requests": google_auth_requests,
        "google.oauth2": google_oauth2,
        "google.oauth2.service_account": google_service_account,
    }.items():
        monkeypatch.setitem(sys.modules, name, module)

    assert ufh_mon.google_access_token("/secure/service-account.json") == "refreshed-token"
    assert captured == {
        "path": "/secure/service-account.json",
        "scopes": ["https://www.googleapis.com/auth/spreadsheets"],
        "request": imported_request,
    }
