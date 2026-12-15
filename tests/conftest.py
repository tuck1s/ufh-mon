import importlib.util
import sys
from types import SimpleNamespace
from pathlib import Path

import pytest


@pytest.fixture
def ufh_mon():
    """Load the hyphenated script as a module without requiring Pi hardware."""
    module_path = Path(__file__).parents[1] / "ufh-mon.py"
    spec = importlib.util.spec_from_file_location("ufh_mon", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def mock_w1thermsensor(monkeypatch, ufh_mon):
    """Mock the Pi-only w1thermsensor import with a controllable fake."""
    class FakeSensor:
        def __init__(self, temperature=21.5):
            self.temperature = temperature

        def get_temperature(self):
            return self.temperature

    fake_sensor = FakeSensor()
    monkeypatch.setitem(
        sys.modules,
        "w1thermsensor",
        SimpleNamespace(W1ThermSensor=lambda: fake_sensor),
    )
    return fake_sensor
