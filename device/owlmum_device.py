from gpiozero import LED, Device, MotionSensor
from time import sleep
from pathlib import Path
import json
import os
import sys

from dotenv import load_dotenv
import paho.mqtt.client as mqtt

load_dotenv(Path(__file__).parent / ".env")

MQTT_HOST = os.environ["MQTT_HOST"]
MQTT_USER = os.environ["MQTT_USER"]
MQTT_PASSWORD = os.environ["MQTT_PASSWORD"]
# 8883 is MQTT over TLS, so the readings are encrypted on the way to the server
MQTT_PORT = int(os.environ.get("MQTT_PORT", "8883"))

DEVICE_NAME = "owlmum"
STATUS_TOPIC = f"sensors/{DEVICE_NAME}/status"
MOONLIGHT_TOPIC = f"commands/{DEVICE_NAME}/moonlight"
CALIBRATE_TOPIC = f"commands/{DEVICE_NAME}/calibrate"

TEMP_FILE = "/sys/bus/iio/devices/iio:device0/in_temp_input"
HUMIDITY_FILE = "/sys/bus/iio/devices/iio:device0/in_humidityrelative_input"

LIGHT_PIN = 17
SENSITIVITY_PIN = 22
SETTLE_TIME = 0.01
CALIBRATION_SAMPLES = 6

led = LED(26)
pir = MotionSensor(23)
light_pin = Device.pin_factory.pin(LIGHT_PIN)
sensitivity_pin = Device.pin_factory.pin(SENSITIVITY_PIN)
light_pin.function = "input"

calibrate_requested = False


def main():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.username_pw_set(MQTT_USER, MQTT_PASSWORD)
    client.on_connect = on_connect
    client.on_message = on_message
    if MQTT_PORT == 8883:
        # Checks the server's Let's Encrypt certificate with the Pi's own trusted certificates
        client.tls_set()
    try:
        client.connect(MQTT_HOST, MQTT_PORT)
        client.loop_start()
        send_readings(client)
    except KeyboardInterrupt:
        print("Exiting...")
        sys.exit(0)
    finally:
        client.loop_stop()
        client.disconnect()
        led.close()
        pir.close()
        light_pin.close()
        sensitivity_pin.close()


def on_connect(client, userdata, flags, reason_code, properties):
    print(f"Connected to {MQTT_HOST}: {reason_code}")
    client.subscribe(MOONLIGHT_TOPIC)
    client.subscribe(CALIBRATE_TOPIC)


def on_message(client, userdata, message):
    global calibrate_requested
    command = message.payload.decode()
    if message.topic == MOONLIGHT_TOPIC:
        print(f"Command received: moonlight {command}")
        if command == "on":
            led.on()
        elif command == "off":
            led.off()
    elif message.topic == CALIBRATE_TOPIC and command == "start":
        print("Command received: calibrate the night light")
        calibrate_requested = True


def set_sensitivity(mode):
    # high:   only the 100k resistor, so even a dim night light reads as light
    # medium: the Pi's own pull down resistor (about 50k) is added
    # low:    the 10k resistor is also connected to ground through GPIO22,
    #         so only a bright main light still reads as light
    if mode == "high":
        light_pin.pull = "floating"
        sensitivity_pin.function = "input"
        sensitivity_pin.pull = "floating"
    elif mode == "medium":
        light_pin.pull = "down"
        sensitivity_pin.function = "input"
        sensitivity_pin.pull = "floating"
    elif mode == "low":
        light_pin.pull = "down"
        sensitivity_pin.function = "output"
        sensitivity_pin.state = False
    sleep(SETTLE_TIME)


def read_light_level():
    # Returns 0 (dark), 1 (dim, for example a night light),
    # 2 (a lamp) or 3 (bright, for example the main light)
    level = 0
    for mode, mode_level in (("high", 1), ("medium", 2), ("low", 3)):
        set_sensitivity(mode)
        if light_pin.state:
            level = mode_level
        else:
            break
    set_sensitivity("high")
    return level


def measure_night_light():
    samples = []
    for _ in range(CALIBRATION_SAMPLES):
        samples.append(read_light_level())
        sleep(0.5)
    level = max(set(samples), key=samples.count)
    print(f"Night light level: {level} (samples {samples})")
    return level


def read_value(path):
    with open(path) as f:
        return int(f.read()) / 1000


def read_climate():
    try:
        return round(read_value(TEMP_FILE), 1), round(read_value(HUMIDITY_FILE), 1)
    except OSError:
        return None, None


def send_readings(client):
    global calibrate_requested
    temperature, humidity = None, None
    while True:
        new_temperature, new_humidity = read_climate()
        if new_temperature is not None:
            temperature, humidity = new_temperature, new_humidity
        reading = {
            "temperature": temperature,
            "humidity": humidity,
            "motion": int(pir.motion_detected),
            "light_level": read_light_level(),
            "moonlight": led.is_lit
        }
        if calibrate_requested:
            calibrate_requested = False
            reading["calibrated_level"] = measure_night_light()
        client.publish(STATUS_TOPIC, json.dumps(reading))
        print(reading)
        sleep(2)


if __name__ == "__main__":
    main()
