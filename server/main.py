import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exception_handlers import http_exception_handler, request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException

from database import Base, engine
from live import mqtt
from routers import device, reading, user


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Startup
    os.makedirs("data", exist_ok=True)
    os.makedirs("media/profile_pics", exist_ok=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    # On a laptop there may be no MQTT broker. The website still runs,
    # it just shows the device as offline.
    try:
        await mqtt.mqtt_startup()
        mqtt_started = True
    except OSError as error:
        print(f"MQTT broker not reachable ({error}). Running without live data.")
        mqtt_started = False
    yield
    # Shutdown
    if mqtt_started:
        await mqtt.mqtt_shutdown()
    await engine.dispose()


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)

os.makedirs("media/profile_pics", exist_ok=True)
app.mount("/media", StaticFiles(directory="media"), name="media")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

app.include_router(user.router, prefix="/api/user", tags=["user"])
app.include_router(device.router, prefix="/api/device", tags=["device"])
app.include_router(reading.router, prefix="/api/reading", tags=["reading"])


def page(name, template, title):
    async def handler(request: Request):
        return templates.TemplateResponse(request, template, {"title": title})
    app.add_api_route(f"/{name}" if name != "home" else "/", handler,
                      methods=["GET"], include_in_schema=False, name=name)


# Public website
page("home", "home.html", None)
page("about", "about.html", "About us")
page("demo", "demo.html", "Try the demo")
page("login", "login.html", "Log in")
page("register", "register.html", "Create an account")

# The app (each page checks the login token with JavaScript and the API checks it again)
page("dashboard", "dashboard.html", "Dashboard")
page("history", "history.html", "History")
page("settings", "settings.html", "Settings")
page("account", "account.html", "My profile")


@app.exception_handler(StarletteHTTPException)
async def general_http_exception_handler(request: Request, exception: StarletteHTTPException):
    if request.url.path.startswith("/api"):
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
