import json
import time
from datetime import UTC, datetime, timedelta

from fastapi_mqtt import FastMQTT, MQTTConfig
from sqlalchemy import select

import models
from config import settings
from database import AsyncSessionLocal

SAVE_EVERY = 60
OFFLINE_AFTER = 10
CALIBRATION_TIMEOUT = 20
WAKE_COOLDOWN = timedelta(minutes=10)

MIN_TEMP = 16
MAX_TEMP = 20
MIN_HUMIDITY = 30
MAX_HUMIDITY = 60

LIGHT_LABELS = {0: "Dark", 1: "Dim light", 2: "Lamp", 3: "Bright light"}

mqtt_config = MQTTConfig(
    host=settings.mqtt_host,
    port=1883,
    username=settings.mqtt_user,
    password=settings.mqtt_password.get_secret_value()
)
mqtt = FastMQTT(config=mqtt_config)

# The latest state of each device, kept in memory and filled from MQTT
devices: dict[str, dict] = {}


def device_state(name):
    if name not in devices:
        devices[name] = {
            "temperature": None,
            "humidity": None,
            "motion": 0,
            "light_level": None,
            "moonlight": False,
            "calibrating": False,
            "calibration_started": 0,
            "calibration_result": None,
            "last_seen": 0,
            "last_saved": 0,
            "last_wake": None,
        }
    return devices[name]


def warnings_for(state):
    warnings = []
    temperature = state["temperature"]
    humidity = state["humidity"]
    if temperature is not None:
        if temperature < MIN_TEMP:
            warnings.append("The room is too cold")
        elif temperature > MAX_TEMP:
            warnings.append("The room is too warm")
    if humidity is not None:
        if humidity < MIN_HUMIDITY:
            warnings.append("The air is too dry")
        elif humidity > MAX_HUMIDITY:
            warnings.append("The air is too damp")
    return warnings


def public_state(device: models.Device):
    state = device_state(device.name)
    if state["calibrating"] and time.time() - state["calibration_started"] > CALIBRATION_TIMEOUT:
        state["calibrating"] = False
        state["calibration_result"] = {
            "ok": False,
            "message": "The device did not answer. Check that it is online and try again."
        }
    level = state["light_level"]
    if level is not None and level > 0 and level == device.night_light_level:
        light_label = "Bedside lamp on"
    else:
        light_label = LIGHT_LABELS.get(level, "Unknown")
    return {
        "device_online": time.time() - state["last_seen"] < OFFLINE_AFTER,
        "temperature": state["temperature"],
        "humidity": state["humidity"],
        "motion": state["motion"],
        "light_level": level,
        "light_label": light_label,
        "moonlight": state["moonlight"],
        "mode": device.mode,
        "night_light_level": device.night_light_level,
        "calibrating": state["calibrating"],
        "calibration_result": state["calibration_result"],
        "warnings": warnings_for(state),
    }


def is_wake_up(device: models.Device, old_motion, new_motion, old_level, new_level):
    if device.mode == "motion":
        return old_motion == 0 and new_motion == 1
    # Night light mode: the room was dark and now it is as bright as the
    # night light the parent measured, but not brighter. Brighter means a
    # grown-up turned on a lamp or the main light.
    night_level = device.night_light_level
    if night_level is None or old_level is None or new_level is None:
        return False
    return old_level == 0 and 0 < new_level <= night_level


async def save_calibration(db, device: models.Device, state, level):
    state["calibrating"] = False
    if level == 0:
        state["calibration_result"] = {
            "ok": False,
            "message": "The sensor did not see the night light. Move the sensor closer to it and try again."
        }
        return
    device.night_light_level = level
    device.calibrated_at = datetime.now(UTC)
    await db.commit()
    state["calibration_result"] = {
        "ok": True,
        "message": f"Night light saved. Its light level is {level} out of 3."
    }


@mqtt.subscribe("sensors/+/status")
async def sensor_status_handler(client, topic, payload, qos, properties):
    name = topic.split("/")[1]
    try:
        reading = json.loads(payload.decode())
    except ValueError:
        print(f"Ignored bad message from {topic}")
        return

    state = device_state(name)
    old_motion, old_level = state["motion"], state["light_level"]
    for key in ("temperature", "humidity", "motion", "light_level", "moonlight"):
        if key in reading:
            state[key] = reading[key]
    state["last_seen"] = time.time()

    async with AsyncSessionLocal() as db:
        result = await db.execute(select(models.Device).where(models.Device.name == name))
        device = result.scalars().first()
        if not device:
            return

        if "calibrated_level" in reading:
            await save_calibration(db, device, state, reading["calibrated_level"])

        now = datetime.now(UTC)
        if is_wake_up(device, old_motion, state["motion"], old_level, state["light_level"]):
            if state["last_wake"] is None or now - state["last_wake"] > WAKE_COOLDOWN:
                state["last_wake"] = now
                db.add(models.WakeEvent(source=device.mode, user_id=device.user_id, date_timestamp=now))
                await db.commit()

        if state["last_seen"] - state["last_saved"] >= SAVE_EVERY:
            state["last_saved"] = state["last_seen"]
            for sensor in ("temperature", "humidity", "light_level", "motion"):
                if state[sensor] is not None:
                    db.add(models.Reading(sensor=sensor, content=float(state[sensor]), user_id=device.user_id))
            await db.commit()
