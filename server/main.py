import json
import os
import secrets
import time
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Form, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi_mqtt import FastMQTT, MQTTConfig
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware

import models
from database import Base, SessionLocal, engine, get_db
from security import check_password

#Global
MQTT_HOST = os.environ.get("MQTT_HOST", "mosquitto")
MQTT_USER = os.environ["MQTT_USER"]
MQTT_PASSWORD = os.environ["MQTT_PASSWORD"]
SESSION_SECRET = os.environ["SESSION_SECRET"]
HTTPS_ONLY = os.environ.get("HTTPS_ONLY", "false") == "true"

SAVE_EVERY = 60
OFFLINE_AFTER = 10

MIN_TEMP = 16
MAX_TEMP = 20
MIN_HUMIDITY = 30
MAX_HUMIDITY = 60

data = {
    "device_online": False,
    "temperature": None,
    "humidity": None,
    "motion": 0,
    "light": "dark",
    "moonlight": False,
    "warnings": []
}
last_seen = 0
last_saved = 0

mqtt_config = MQTTConfig(
    host=MQTT_HOST,
    port=1883,
    username=MQTT_USER,
    password=MQTT_PASSWORD
)
mqtt = FastMQTT(config=mqtt_config)

Base.metadata.create_all(bind=engine)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await mqtt.mqtt_startup()
    yield
    await mqtt.mqtt_shutdown()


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


def save_readings(device):
    with SessionLocal() as db:
        for name in ("temperature", "humidity", "motion"):
            if data[name] is not None:
                db.add(models.Reading(device=device, name=name, value=float(data[name])))
        db.add(models.Reading(device=device, name="light", value=1.0 if data["light"] == "light" else 0.0))
        db.commit()


@mqtt.subscribe("sensors/+/status")
async def sensor_status_handler(client, topic, payload, qos, properties):
    global last_seen, last_saved
    device = topic.split("/")[1]
    try:
        reading = json.loads(payload.decode())
    except ValueError:
        print(f"Ignored bad message from {topic}")
        return
    for key in ("temperature", "humidity", "motion", "light", "moonlight"):
        if key in reading:
            data[key] = reading[key]
    check_limits()
    last_seen = time.time()
    if last_seen - last_saved >= SAVE_EVERY:
        save_readings(device)
        last_saved = last_seen


def current_user(request: Request):
    return request.session.get("user")


def require_login(request: Request):
    if not current_user(request):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Please log in")


@app.get("/login")
async def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html", context={"error": None})


@app.post("/login")
async def login(request: Request, db: Annotated[Session, Depends(get_db)],
                username: str = Form(), password: str = Form()):
    user = db.execute(select(models.User).where(models.User.username == username)).scalars().first()
    if user and check_password(password, user.password_hash):
        request.session.clear()
        request.session["user"] = user.username
        return RedirectResponse("/", status_code=303)
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"error": "Wrong username or password"},
        status_code=status.HTTP_401_UNAUTHORIZED
    )


@app.get("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", status_code=303)


@app.get("/")
async def index(request: Request):
    if not current_user(request):
        return RedirectResponse("/login", status_code=303)
    return templates.TemplateResponse(request=request, name="index.html")


@app.get("/history")
async def history(request: Request, db: Annotated[Session, Depends(get_db)]):
    if not current_user(request):
        return RedirectResponse("/login", status_code=303)
    result = db.execute(
        select(models.Reading).order_by(models.Reading.datetimestamp.desc()).limit(100)
    )
    readings = result.scalars().all()
    return templates.TemplateResponse(request=request, name="history.html", context={"readings": readings})


@app.get("/keep_alive", dependencies=[Depends(require_login)])
async def keep_alive():
    data["device_online"] = time.time() - last_seen < OFFLINE_AFTER
    return data


@app.post("/status={name}-{action}", dependencies=[Depends(require_login)])
async def status_change(name: str, action: str):
    if name != "moonlight" or action not in ("on", "off"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Unknown command")
    mqtt.publish("commands/owlmum/moonlight", action)
    return "ok"
