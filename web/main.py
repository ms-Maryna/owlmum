import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from gpiozero import LED, MotionSensor, DigitalInputDevice

TEMP_FILE = "/sys/bus/iio/devices/iio:device0/in_temp_input"
HUMIDITY_FILE = "/sys/bus/iio/devices/iio:device0/in_humidityrelative_input"

TEMP_MIN, TEMP_MAX = 16, 20
HUMIDITY_MIN, HUMIDITY_MAX = 30, 60

moonlight = None
pir = None
light = None

data = {
    "temperature": None,
    "humidity": None,
    "motion": 0,
    "light": "unknown",
    "moonlight": False,
    "warnings": [],
}


def read_value(path):
    with open(path) as f:
        return int(f.read()) / 1000


def check_limits():
    warnings = []
    temperature = data["temperature"]
    humidity = data["humidity"]
    if temperature is not None:
        if temperature < TEMP_MIN:
            warnings.append("The room is too cold")
        elif temperature > TEMP_MAX:
            warnings.append("The room is too warm")
    if humidity is not None:
        if humidity < HUMIDITY_MIN:
            warnings.append("The air is too dry")
        elif humidity > HUMIDITY_MAX:
            warnings.append("The air is too damp")
    data["warnings"] = warnings


async def watch_room():
    """Background task that reads all the sensors while the server runs"""
    try:
        while True:
            data["motion"] = 1 if pir.motion_detected else 0
            data["light"] = "light" if light.value else "dark"
            try:
                data["temperature"] = read_value(TEMP_FILE)
                data["humidity"] = read_value(HUMIDITY_FILE)
            except OSError:
                pass  # the DHT22 sometimes misses a reading
            check_limits()
            # Yield control back to FastAPI so it can process web requests
            await asyncio.sleep(2)
    except asyncio.CancelledError:
        pass


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Takes the GPIO pins when the server starts and frees them on exit"""
    global moonlight, pir, light
    moonlight = LED(26)
    pir = MotionSensor(23)
    light = DigitalInputDevice(17)
    task = asyncio.create_task(watch_room())
    yield
    task.cancel()
    moonlight.close()
    pir.close()
    light.close()


app = FastAPI(lifespan=lifespan)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.get("/")
async def index(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"data": data})


@app.get("/keep_alive")
async def keep_alive():
    return data


@app.post("/status={name}-{action}")
async def status(name: str, action: str):
    if name == "moonlight":
        if action == "on":
            moonlight.on()
            data["moonlight"] = True
        elif action == "off":
            moonlight.off()
            data["moonlight"] = False
    return data