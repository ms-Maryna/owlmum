import asyncio
import hashlib
import os
import secrets
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from gpiozero import LED, DigitalInputDevice, MotionSensor
from starlette.middleware.sessions import SessionMiddleware

BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR / ".env")

USERNAME = os.environ["OWLMUM_USERNAME"]
PASSWORD_HASH = os.environ["OWLMUM_PASSWORD_HASH"]
SESSION_SECRET = os.environ["OWLMUM_SESSION_SECRET"]

TEMP_FILE = "/sys/bus/iio/devices/iio:device0/in_temp_input"
HUMIDITY_FILE = "/sys/bus/iio/devices/iio:device0/in_humidityrelative_input"

MIN_TEMP = 16
MAX_TEMP = 20
MIN_HUMIDITY = 30
MAX_HUMIDITY = 60

data = {
    "temperature": None,
    "humidity": None,
    "motion": 0,
    "light": "dark",
    "moonlight": False,
    "warnings": [],
}

devices = {}


def read_value(path):
    with open(path) as f:
        return int(f.read()) / 1000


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


async def watch_room():
    while True:
        try:
            data["temperature"] = round(read_value(TEMP_FILE), 1)
            data["humidity"] = round(read_value(HUMIDITY_FILE), 1)
        except OSError:
            pass
        data["motion"] = devices["pir"].value
        data["light"] = "light" if devices["light"].value else "dark"
        data["moonlight"] = devices["led"].is_lit
        check_limits()
        await asyncio.sleep(2)


@asynccontextmanager
async def lifespan(app: FastAPI):
    devices["led"] = LED(26)
    devices["pir"] = MotionSensor(23)
    devices["light"] = DigitalInputDevice(17)
    task = asyncio.create_task(watch_room())
    yield
    task.cancel()
    for device in devices.values():
        device.close()


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(
    SessionMiddleware,
    secret_key=SESSION_SECRET,
    max_age=8 * 60 * 60,
    same_site="lax",
)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


def check_password(password):
    salt, saved_hash = PASSWORD_HASH.split("$")
    new_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt), 200_000
    ).hex()
    return secrets.compare_digest(new_hash, saved_hash)


def require_login(request: Request):
    if request.session.get("user") != USERNAME:
        raise HTTPException(status_code=401, detail="Please log in")


@app.get("/login")
async def login_page(request: Request):
    return templates.TemplateResponse(
        request=request, name="login.html", context={"error": None}
    )


@app.post("/login")
async def login(request: Request, username: str = Form(), password: str = Form()):
    right_user = secrets.compare_digest(username, USERNAME)
    right_password = check_password(password)
    if right_user and right_password:
        request.session.clear()
        request.session["user"] = USERNAME
        return RedirectResponse("/", status_code=303)
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"error": "Wrong username or password"},
        status_code=401,
    )


@app.get("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", status_code=303)


@app.get("/")
async def index(request: Request):
    if request.session.get("user") != USERNAME:
        return RedirectResponse("/login", status_code=303)
    return templates.TemplateResponse(
        request=request, name="index.html", context={"data": data}
    )


@app.get("/keep_alive", dependencies=[Depends(require_login)])
async def keep_alive():
    return data


@app.post("/status={name}-{action}", dependencies=[Depends(require_login)])
async def status(name: str, action: str):
    if name != "moonlight" or action not in ("on", "off"):
        raise HTTPException(status_code=404, detail="Unknown command")
    if action == "on":
        devices["led"].on()
    else:
        devices["led"].off()
    data["moonlight"] = devices["led"].is_lit
    return data
