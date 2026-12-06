from gpiozero import Device, LED
from time import sleep

# Quick test for the Moon Watch light sensor.
# Prints the light level every second, so you can cover the sensor,
# turn on a lamp and watch the number change. Stop with Ctrl+C.

LIGHT_PIN = 17
SENSITIVITY_PIN = 22
SETTLE_TIME = 0.01
LABELS = {0: "Dark", 1: "Dim light (night light)", 2: "Lamp", 3: "Bright light"}

# gpiozero only sets up its pin factory when the first device is created,
# so we create the Moonlight LED first (same as owlmum_device.py does)
led = LED(26)
light_pin = Device.pin_factory.pin(LIGHT_PIN)
sensitivity_pin = Device.pin_factory.pin(SENSITIVITY_PIN)
light_pin.function = "input"


def set_sensitivity(mode):
    if mode == "high":
        light_pin.pull = "floating"
        sensitivity_pin.function = "input"
        sensitivity_pin.pull = "floating"
    elif mode == "medium":
        light_pin.pull = "down"
        sensitivity_pin.function = "input"
        sensitivity_pin.pull = "floating"
    else:
        light_pin.pull = "down"
        sensitivity_pin.function = "output"
        sensitivity_pin.state = False
    sleep(SETTLE_TIME)


def read_light_level():
    level = 0
    for mode, mode_level in (("high", 1), ("medium", 2), ("low", 3)):
        set_sensitivity(mode)
        if light_pin.state:
            level = mode_level
        else:
            break
    set_sensitivity("high")
    return level


print("Cover the sensor, then shine a lamp or phone torch on it. Ctrl+C to stop.")
try:
    while True:
        level = read_light_level()
        print(f"Level {level}: {LABELS[level]}")
        sleep(1)
except KeyboardInterrupt:
    set_sensitivity("high")
    print("Done.")
