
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
|Yellow|Bidirectional "1-wire" data|7|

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

Print temperatures continuously:

```sh
python ufh-mon.py
```

Append each reading to a Google Sheet:

```sh
python ufh-mon.py --gsheet 'https://docs.google.com/spreadsheets/d/SPREADSHEET_ID/edit' \
  --gsheet-credentials /secure/path/service-account.json
```

`--gsheet` accepts either the sheet URL or its spreadsheet ID. Pass the
service-account JSON file with `--gsheet-credentials`, or set its path in
`GOOGLE_APPLICATION_CREDENTIALS`. `google-auth` obtains and refreshes the
access token automatically. Enable the Google Sheets API for the service
account's Google Cloud project, then share the target Sheet with the service
account's `client_email` as an Editor. Keep the JSON file private and outside
this repository.

Rows are appended to `Sheet1!A:C` as UTC timestamp, temperature, and `C`. Use
`--gsheet-range` to choose another A1 range. `--once` takes one reading and
exits, which is convenient for cron or systemd timers.


## Test

Run tests from the project root with the virtual environment activated:

```bash
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pytest
pytest --slow
```
