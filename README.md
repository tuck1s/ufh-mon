
# ufh-mon

Temperature monitor for the flow side of underfloor heating.

## Pre-requisites

- Raspberry Pi, any model with GPIO connector
- DS18B20 thermal probe with 3 wires

The DS18B20 has three wires:

|Color|Purpose|GPIO pin|
|--|--|--|
|Black|Ground|6|
|Red|3v3 power|1|
|Yellow|DQ = bidirectional [1-Wire](https://en.wikipedia.org/wiki/1-Wire) data|7|

A pull-up resistor e.g. 4k7 is needed between the data line and 3v3. You can mount it on top of the in-line socket:

![pull-up](img/raspi-pullup.jpeg)

## Setup

Ensure that the "1-wire" interface is enabled on your Pi. This can be done with `sudo raspi-config`, Interfaces / 1-Wire.

![raspi-config](img/raspi-config.png)


```sh
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
```

Install the dependencies:

```sh
python -m pip install -r requirements.txt
```

On Windows PowerShell, activate the environment with:

```powershell
.venv\Scripts\Activate.ps1
```

## Run

Take one temperature reading:

```sh
python ufh-mon.py
```

Append each reading to a Google Sheet:

```sh
python ufh-mon.py --gsheet 'https://docs.google.com/spreadsheets/d/SPREADSHEET_ID/edit' \
  --gsheet-credentials /secure/path/service-account.json \
  --gsheet-tab 'Temperatures'
```

`--gsheet` accepts either the sheet URL or its spreadsheet ID. Pass the
service-account JSON file with `--gsheet-credentials`. `google-auth` obtains
and refreshes the access token automatically. Enable the Google Sheets API for
the service account's Google Cloud project, then share the target Sheet with
the service account's `client_email` as an Editor. Keep the JSON file private
and outside this repository.

`--gsheet-tab` selects a worksheet tab and appends to its columns A through C.
Rows contain a native Google Sheets date/time, temperature, and `C`. The
timestamp is recorded in UTC. Format column A as **Format → Number → Date time**
in Google Sheets so it displays as a readable date/time and works directly as a
time-series chart axis. If no tab is supplied, the first worksheet is used.
`--gsheet-range` is an alternative for a custom A1 range; it cannot be combined
with `--gsheet-tab`. Every invocation takes one reading and exits, which makes
it suitable for cron or systemd timers.

## Test without a Raspberry Pi

Use `--mock-temperature` to bypass the 1-wire sensor and use a fixed value.
This still writes to the specified Google Sheet, so combine it with `--once`
when checking credentials from a Mac or another development machine:

```sh
python ufh-mon.py --mock-temperature 21.5 \
  --gsheet 'https://docs.google.com/spreadsheets/d/SPREADSHEET_ID/edit' \
  --gsheet-credentials credentials/service-account.json \
  --gsheet-tab 'Temperatures'
```

## Schedule every minute with cron

1. Copy the included template and edit the four configuration values at the
   top: `UFH_MON_DIR`, `GOOGLE_SHEET_URL`, `GOOGLE_SHEET_TAB`, and
   `GOOGLE_CREDENTIALS`.

   ```sh
   cp cronfile cronfile.local
   nano cronfile.local
   ```

2. Install it for the current user, then confirm the installed schedule:

   ```sh
   crontab cronfile.local
   crontab -l
   ```

   The job runs once per minute. Its output and errors are appended to
   `ufh-mon.log` in the project directory; inspect it with `tail -f ufh-mon.log`.
   `cronfile.local` and the log are ignored by Git.


## Test

Run tests from the project root with the virtual environment activated:

```bash
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pytest
```
