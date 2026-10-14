from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from gpiozero import LED

moonlight = None

data = {"moonlight": False}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Takes the GPIO pin when the server starts and frees it on exit"""
    global moonlight
    moonlight = LED(26)
    yield
    moonlight.close()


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