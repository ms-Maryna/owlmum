import json
import os
import time
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import Depends, FastAPI, Form, HTTPException, Request, status
from fastapi.exception_handlers import http_exception_handler, request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi_mqtt import FastMQTT, MQTTConfig
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.sessions import SessionMiddleware

import models
from database import AsyncSessionLocal, Base, engine, get_db
from schemas import AlertResponse, ReadingResponse
from security import check_password

#Global
MQTT_HOST = os.environ.get("MQTT_HOST", "mosquitto")
MQTT_USER = os.environ["MQTT_USER"]
MQTT_PASSWORD = os.environ["MQTT_PASSWORD"]
SESSION_SECRET = os.environ["SESSION_SECRET"]
HTTPS_ONLY = os.environ.get("HTTPS_ONLY", "false") == "true"

DEVICE = "owlmum"
SAVE_EVERY = 60
OFFLINE_AFTER = 10
ALERT_COOLDOWN = timedelta(minutes=5)

MIN_TEMP = 16
MAX_TEMP = 20
MIN_HUMIDITY = 30
MAX_HUMIDITY = 60

LIGHT_LABELS = {0: "Dark", 1: "Dim light", 2: "Lamp", 3: "Bright light"}

data = {
    "device_online": False,
    "temperature": None,
    "humidity": None,
    "light_level": None,
    "light_label": "Unknown",
    "moonlight": False,
    "night_light_level": None,
    "calibrating": False,
    "calibration_result": None,
    "warnings": [],
    "latest_alert": None
}
last_seen = 0
last_saved = 0
last_alert_time = None
calibration_started = 0
CALIBRATION_TIMEOUT = 20

mqtt_config = MQTTConfig(
    host=MQTT_HOST,
    port=1883,
    username=MQTT_USER,
    password=MQTT_PASSWORD
)
mqtt = FastMQTT(config=mqtt_config)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Startup
    os.makedirs("data", exist_ok=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await load_night_light_level()
    await mqtt.mqtt_startup()
    yield
    # Shutdown
    await mqtt.mqtt_shutdown()
    await engine.dispose()


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(
    SessionMiddleware,
    secret_key=SESSION_SECRET,
    max_age=8 * 60 * 60,
    same_site="lax",
    https_only=HTTPS_ONLY
)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


async def load_night_light_level():
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(models.DeviceSetting).where(models.DeviceSetting.device == DEVICE)
        )
        setting = result.scalars().first()
        if setting:
            data["night_light_level"] = setting.night_light_level


def light_label(level):
    if level is None:
        return "Unknown"
    if level > 0 and level == data["night_light_level"]:
        return "Night light"
    return LIGHT_LABELS.get(level, "Unknown")


def check_limits():
    warnings = []
    temperature = data["temperature"]
    humidity = data["humidity"]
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
    data["warnings"] = warnings


def night_light_turned_on(old_level, new_level):
    # The child turned on the night light: the room was dark and now it is
    # as bright as the calibrated night light, but not brighter. A brighter
    # level means a grown-up turned on the main light, so there is no alert.
    night_level = data["night_light_level"]
    if night_level is None or old_level is None:
        return False
    return old_level == 0 and 0 < new_level <= night_level


async def save_alert(device, message):
    global last_alert_time
    now = datetime.now(UTC)
    if last_alert_time and now - last_alert_time < ALERT_COOLDOWN:
        return
    last_alert_time = now
    async with AsyncSessionLocal() as db:
        db.add(models.Alert(device=device, message=message, datetimestamp=now))
        await db.commit()
    data["latest_alert"] = {"message": message, "time": now.isoformat()}


async def save_calibration(device, level):
    data["calibrating"] = False
    if level == 0:
        data["calibration_result"] = {
            "ok": False,
            "message": "The sensor did not see the night light. Move the sensor closer to it and try again."
        }
        return
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(models.DeviceSetting).where(models.DeviceSetting.device == device)
        )
        setting = result.scalars().first()
        if not setting:
            setting = models.DeviceSetting(device=device)
            db.add(setting)
        setting.night_light_level = level
        setting.calibrated_at = datetime.now(UTC)
        await db.commit()
    data["night_light_level"] = level
    data["calibration_result"] = {
        "ok": True,
        "message": f"Night light saved. Its light level is {level} out of 3."
    }


async def save_readings(device):
    async with AsyncSessionLocal() as db:
        for name in ("temperature", "humidity", "light_level"):
            if data[name] is not None:
                db.add(models.Reading(device=device, name=name, value=float(data[name])))
        await db.commit()


@mqtt.subscribe("sensors/+/status")
async def sensor_status_handler(client, topic, payload, qos, properties):
    global last_seen, last_saved
    device = topic.split("/")[1]
    try:
        reading = json.loads(payload.decode())
    except ValueError:
        print(f"Ignored bad message from {topic}")
        return

    old_level = data["light_level"]
    for key in ("temperature", "humidity", "light_level", "moonlight"):
        if key in reading:
            data[key] = reading[key]
    data["light_label"] = light_label(data["light_level"])
    check_limits()

    if "calibrated_level" in reading:
        await save_calibration(device, reading["calibrated_level"])

    if data["light_level"] is not None and night_light_turned_on(old_level, data["light_level"]):
        await save_alert(device, "Your child turned on the night light")

    last_seen = time.time()
    if last_seen - last_saved >= SAVE_EVERY:
        await save_readings(device)
        last_saved = last_seen


def current_user(request: Request):
    return request.session.get("user")


def require_login(request: Request):
    if not current_user(request):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Please log in")


@app.get("/login", include_in_schema=False)
async def login_page(request: Request):
    return templates.TemplateResponse(request, "login.html", {"error": None, "title": "Log in"})


@app.post("/login", include_in_schema=False)
async def login(request: Request, db: Annotated[AsyncSession, Depends(get_db)],
                username: str = Form(), password: str = Form()):
    result = await db.execute(select(models.User).where(models.User.username == username))
    user = result.scalars().first()
    if user and check_password(password, user.password_hash):
        request.session.clear()
        request.session["user"] = user.username
        return RedirectResponse("/", status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse(
        request,
        "login.html",
        {"error": "Wrong username or password", "title": "Log in"},
        status_code=status.HTTP_401_UNAUTHORIZED
    )


@app.get("/logout", include_in_schema=False)
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", status_code=status.HTTP_303_SEE_OTHER)


@app.get("/", include_in_schema=False, name="home")
async def home(request: Request):
    if not current_user(request):
        return RedirectResponse("/login", status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse(
        request, "index.html", {"user": current_user(request), "title": "Dashboard"}
    )


@app.get("/history", include_in_schema=False, name="history")
async def history(request: Request, db: Annotated[AsyncSession, Depends(get_db)]):
    if not current_user(request):
        return RedirectResponse("/login", status_code=status.HTTP_303_SEE_OTHER)
    result = await db.execute(
        select(models.Reading).order_by(models.Reading.datetimestamp.desc()).limit(100)
    )
    readings = result.scalars().all()
    result = await db.execute(
        select(models.Alert).order_by(models.Alert.datetimestamp.desc()).limit(20)
    )
    alerts = result.scalars().all()
    return templates.TemplateResponse(
        request,
        "history.html",
        {"user": current_user(request), "readings": readings, "alerts": alerts,
         "light_labels": LIGHT_LABELS, "title": "History"}
    )


@app.get("/keep_alive", dependencies=[Depends(require_login)])
async def keep_alive():
    data["device_online"] = time.time() - last_seen < OFFLINE_AFTER
    if data["calibrating"] and time.time() - calibration_started > CALIBRATION_TIMEOUT:
        data["calibrating"] = False
        data["calibration_result"] = {
            "ok": False,
            "message": "The device did not answer. Check that it is online and try again."
        }
    return data


@app.post("/status={name}-{action}", dependencies=[Depends(require_login)])
async def status_change(name: str, action: str):
    global calibration_started
    if name == "moonlight" and action in ("on", "off"):
        mqtt.publish("commands/owlmum/moonlight", action)
        return "ok"
    if name == "calibrate" and action == "start":
        data["calibrating"] = True
        data["calibration_result"] = None
        calibration_started = time.time()
        mqtt.publish("commands/owlmum/calibrate", "start")
        return "ok"
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Unknown command")


@app.get("/api/readings", response_model=list[ReadingResponse], dependencies=[Depends(require_login)])
async def get_readings(db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(
        select(models.Reading).order_by(models.Reading.datetimestamp.desc()).limit(100)
    )
    return result.scalars().all()


@app.get("/api/alerts", response_model=list[AlertResponse], dependencies=[Depends(require_login)])
async def get_alerts(db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(
        select(models.Alert).order_by(models.Alert.datetimestamp.desc()).limit(20)
    )
    return result.scalars().all()


@app.exception_handler(StarletteHTTPException)
async def general_http_exception_handler(request: Request, exception: StarletteHTTPException):
    if request.url.path.startswith("/api") or request.url.path in ("/keep_alive",) \
            or request.url.path.startswith("/status="):
        return await http_exception_handler(request, exception)
    message = (
        exception.detail
        if exception.detail
        else "An error occurred. Please check your request and try again"
    )
    return templates.TemplateResponse(
        request,
        "error.html",
        {
            "status_code": exception.status_code,
            "title": exception.status_code,
            "message": message,
        },
        status_code=exception.status_code,
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exception: RequestValidationError):
    if request.url.path.startswith("/api"):
        return await request_validation_exception_handler(request, exception)
    return templates.TemplateResponse(
        request,
        "error.html",
        {
            "status_code": status.HTTP_422_UNPROCESSABLE_CONTENT,
            "title": status.HTTP_422_UNPROCESSABLE_CONTENT,
            "message": "Invalid request. Please check your input and try again",
        },
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
    )
