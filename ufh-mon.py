#!/usr/bin/env python3
"""Print readings from a 1-wire thermometer and optionally log them to Google Sheets."""

import argparse
import json
import time
from datetime import datetime, timezone
from typing import Protocol
from urllib.error import HTTPError
from urllib.parse import quote, urlparse
from urllib.request import Request, urlopen


GOOGLE_SHEETS_SCOPE = "https://www.googleapis.com/auth/spreadsheets"
SHEETS_EPOCH = datetime(1899, 12, 30, tzinfo=timezone.utc)


class TemperatureSensor(Protocol):
    """The small portion of w1thermsensor used by this program."""

    def get_temperature(self) -> float: ...


def create_sensor() -> TemperatureSensor:
    """Create the hardware sensor only when a reading is actually requested."""
    from w1thermsensor import W1ThermSensor

    return W1ThermSensor()


def spreadsheet_id(sheet_url_or_id: str) -> str:
    """Return a spreadsheet ID from either a Sheets URL or a bare ID."""
    if "/spreadsheets/d/" not in sheet_url_or_id:
        return sheet_url_or_id

    path_parts = urlparse(sheet_url_or_id).path.split("/")
    try:
        return path_parts[path_parts.index("d") + 1]
    except (ValueError, IndexError) as error:
        raise ValueError("--gsheet must be a Google Sheets URL or spreadsheet ID") from error


def google_access_token(credentials_path: str) -> str:
    """Create and refresh an access token from a service-account JSON file."""
    from google.auth.transport.requests import Request as GoogleAuthRequest
    from google.oauth2.service_account import Credentials

    credentials = Credentials.from_service_account_file(
        credentials_path, scopes=[GOOGLE_SHEETS_SCOPE]
    )
    credentials.refresh(GoogleAuthRequest())
    if not credentials.token:
        raise RuntimeError("Google did not return an access token")
    return credentials.token


def sheets_datetime(timestamp: datetime) -> float:
    """Convert an aware datetime to the serial number Google Sheets uses for dates."""
    return (timestamp.astimezone(timezone.utc) - SHEETS_EPOCH).total_seconds() / 86400


def append_to_google_sheet(
    sheet_url_or_id: str, token: str, cell_range: str, temperature: float, timestamp: datetime
) -> None:
    """Append one timestamped temperature reading using the Google Sheets API."""
    sheet_id = spreadsheet_id(sheet_url_or_id)
    encoded_range = quote(cell_range, safe="!")
    endpoint = (
        f"https://sheets.googleapis.com/v4/spreadsheets/{sheet_id}/values/"
        f"{encoded_range}:append?valueInputOption=USER_ENTERED&insertDataOption=INSERT_ROWS"
    )
    payload = json.dumps(
        {"values": [[sheets_datetime(timestamp), round(temperature, 2), "C"]]}
    ).encode("utf-8")
    request = Request(
        endpoint,
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=15):
            pass
    except HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"Google Sheets API request failed ({error.code}): {details}"
        ) from error


def google_sheet_range(tab_name: str | None, cell_range: str | None) -> str:
    """Build an A1 range for a tab, quoting names that contain spaces or punctuation."""
    if tab_name:
        escaped_name = tab_name.replace("'", "''")
        return f"'{escaped_name}'!A:C"
    return cell_range or "A:C"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--interval", type=float, default=1.0, help="seconds between readings (default: 1)")
    parser.add_argument(
        "--gsheet",
        metavar="URL_OR_ID",
        help="Google Sheet URL or spreadsheet ID to append readings to",
    )
    parser.add_argument(
        "--gsheet-credentials",
        metavar="FILE",
        help="service-account JSON file",
    )
    destination = parser.add_mutually_exclusive_group()
    destination.add_argument(
        "--gsheet-tab",
        metavar="NAME",
        help="worksheet tab to append to (columns A through C)",
    )
    destination.add_argument(
        "--gsheet-range",
        metavar="RANGE",
        help="target A1 range for appended rows (default: A:C on the first tab)",
    )
    parser.add_argument(
        "--mock-temperature",
        type=float,
        metavar="CELSIUS",
        help="use a simulated temperature instead of reading the hardware sensor",
    )
    parser.add_argument("--once", action="store_true", help="take one reading, then exit")
    return parser


def run(args: argparse.Namespace, sensor: TemperatureSensor | None = None) -> None:
    if args.interval <= 0:
        raise ValueError("--interval must be greater than zero")
    access_token = ""
    cell_range = google_sheet_range(args.gsheet_tab, args.gsheet_range)
    if args.gsheet:
        if not args.gsheet_credentials:
            raise ValueError("--gsheet requires --gsheet-credentials")
        access_token = google_access_token(args.gsheet_credentials)

    if sensor is None and args.mock_temperature is None:
        sensor = create_sensor()
    while True:
        if args.mock_temperature is not None:
            temperature = args.mock_temperature
        else:
            assert sensor is not None
            temperature = sensor.get_temperature()
        captured_at = datetime.now(timezone.utc)
        print(f"{temperature:.2f} C")
        if args.gsheet:
            append_to_google_sheet(
                args.gsheet, access_token, cell_range, temperature, captured_at
            )
        if args.once:
            return
        time.sleep(args.interval)


def main() -> None:
    args = build_parser().parse_args()
    try:
        run(args)
    except (RuntimeError, ValueError) as error:
        build_parser().error(str(error))


if __name__ == "__main__":
    main()
