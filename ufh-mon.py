#!/usr/bin/env python3
import time
from w1thermsensor import W1ThermSensor

sensor = W1ThermSensor()
while True:
    print(f"{sensor.get_temperature():.2f} C")
    time.sleep(1)