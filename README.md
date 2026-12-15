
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
pip install -e ".[dev]"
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


## Test

Run tests from the project root with the virtual environment activated:

```bash
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pytest
pytest --slow
```
