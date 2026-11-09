from gpiozero import LED, DigitalInputDevice, MotionSensor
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

DEVICE_NAME = "owlmum"
STATUS_TOPIC = f"sensors/{DEVICE_NAME}/status"
COMMAND_TOPIC = f"commands/{DEVICE_NAME}/moonlight"

TEMP_FILE = "/sys/bus/iio/devices/iio:device0/in_temp_input"
HUMIDITY_FILE = "/sys/bus/iio/devices/iio:device0/in_humidityrelative_input"

led = LED(26)
pir = MotionSensor(23)
light = DigitalInputDevice(17)


def main():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.username_pw_set(MQTT_USER, MQTT_PASSWORD)
    client.on_connect = on_connect
    client.on_message = on_message
    try:
        client.connect(MQTT_HOST, 1883)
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
        light.close()


def on_connect(client, userdata, flags, reason_code, properties):
    print(f"Connected to {MQTT_HOST}: {reason_code}")
    client.subscribe(COMMAND_TOPIC)


def on_message(client, userdata, message):
    command = message.payload.decode()
    print(f"Command received: moonlight {command}")
    if command == "on":
        led.on()
    elif command == "off":
        led.off()


def read_value(path):
    with open(path) as f:
        return int(f.read()) / 1000


def read_climate():
    try:
        return round(read_value(TEMP_FILE), 1), round(read_value(HUMIDITY_FILE), 1)
    except OSError:
        return None, None


def send_readings(client):
    temperature, humidity = None, None
    while True:
        new_temperature, new_humidity = read_climate()
        if new_temperature is not None:
            temperature, humidity = new_temperature, new_humidity
        reading = {
            "temperature": temperature,
            "humidity": humidity,
            "motion": int(pir.motion_detected),
            "light": "light" if light.value else "dark",
            "moonlight": led.is_lit
        }
        client.publish(STATUS_TOPIC, json.dumps(reading))
        print(reading)
        sleep(2)


if __name__ == "__main__":
    main()
