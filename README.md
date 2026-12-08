<p align="center">
  <img src="docs/images/owlmum-logo.svg" alt="OwlMum logo" width="140">
</p>

# OwlMum

**A night watcher for children aged 3 to 10 that does not use a camera.**

OwlMum sits in a child's bedroom and tells a parent, on their phone,
when the child wakes up and whether the room is too warm, too cold, too
dry or too damp. The parent can also turn on a soft night light from
the phone, without opening the door.

- Live website: https://owlmum.online
- Author: Maryna Hordiienko
- Module: Internet of Things, BSc (Hons) in Computing in Software
  Development, Dundalk Institute of Technology, 2026/27
- GitHub Repository: https://github.com/ms-Maryna/owlmum

<p align="center">
  <img src="server/static/images/owlmum-owl.jpg" alt="The OwlMum prototype: a black owl on a starry box" width="300">
</p>

## The idea

A mother owl stays awake at night, sees in the dark and watches over
her nest without disturbing it. OwlMum does the same for a sleeping
child. The name comes from the mother owl, but OwlMum is for any
parent.

## Why there is no camera and no microphone

Most monitors for parents put a camera in the child's bedroom. OwlMum
does not, for four reasons:

1. **Children know when they are watched.** From about four years old
   children understand that others can see them (Wellman, Cross and
   Watson, 2001), and five year olds already behave differently when
   someone is watching (Engelmann, Herrmann and Tomasello, 2012).
2. **Trust.** Constant monitoring is linked with lower trust between
   parents and children (OPC, 2012).
3. **Security.** Video baby monitors have been hacked, including a
   camera in an eight year old girl's bedroom in 2019.
4. **The right to privacy.** Article 16 of the UN Convention on the
   Rights of the Child.

OwlMum gives the parent only what they need. There is no video or
audio, so there is nothing to leak. The full research is in
[docs/01-concept/research.md](docs/01-concept/research.md).

## Features

| Feature | Part | What the parent sees |
|---|---|---|
| **Owl Eyes** | PIR motion sensor | The child got out of bed (Motion mode) |
| **Moon Watch** | Phototransistor | The child turned on their night light (Night light mode) |
| **Nest Climate** | DHT22 | Temperature and humidity, with a warning outside 16 to 20 °C or 30 to 60 % |
| **Moonlight** | White LED | A switch on the website turns the night light in the room on and off |
| **Wake ups** | Server | How many times the child woke up tonight, and the History of the last seven nights |

### Two modes, because of pets

My Universal Design persona, Katie, has a cat. A motion sensor would
think the cat is the child, every night. So the parent chooses:

- **Motion mode** for homes without pets.
- **Night light mode** for homes with a cat or a dog. The parent
  measures the child's night light once. Later, if the dark room becomes
  as bright as that night light, OwlMum counts a wake up. Brighter light
  means a grown-up turned on the main light, so it is not counted.

The persona, the sketches and the seven principles of Universal Design
are in [docs/03-universal-design](docs/03-universal-design/universal-design.md).

## How it works

```mermaid
flowchart LR
    Pi["Raspberry Pi<br/>sensors + LED"] -- "readings (MQTT over TLS)" --> MQ["Mosquitto<br/>on AWS"]
    MQ -- "moonlight, calibrate" --> Pi
    MQ <--> App["FastAPI app<br/>Docker"]
    App <--> DB[("SQLite")]
    Parent["Parent's phone"] -- HTTPS --> CF["Cloudflare"] --> NG["Nginx"] --> App
```

1. The Raspberry Pi reads the sensors and publishes them to my own
   Mosquitto broker over MQTT.
2. The FastAPI app on AWS receives the readings, counts wake ups and
   saves a reading every minute to the database.
3. The parent logs in on the website and sees the room live. Commands
   such as Moonlight go back to the Pi over MQTT.

Topics, API routes, database tables and timings are in
[docs/04-software/architecture.md](docs/04-software/architecture.md).

## Technology

| Part | Technology |
|---|---|
| Device | Raspberry Pi, Python, gpiozero, paho-mqtt |
| Messages | MQTT over TLS with Eclipse Mosquitto (passwords and an access control list) |
| Backend | FastAPI, async SQLAlchemy, SQLite, fastapi-mqtt |
| Frontend | Jinja templates, Bootstrap 5.3, JavaScript modules |
| Login | JWT tokens, passwords hashed with Argon2id (pwdlib) |
| Hosting | AWS EC2 (Ubuntu 24.04), Docker Compose, Nginx, Cloudflare, domain owlmum.online |

## Security in short

- No camera, no microphone, sign up with email only.
- Passwords hashed with Argon2id with a random salt.
- Every API route needs a JWT token, and a user can only see their own
  data. The automatic API docs are turned off.
- Mosquitto refuses anonymous clients and each client can only use its
  own topics.
- The app port is bound to `127.0.0.1`, so only Nginx can reach it.
- HTTPS all the way to the server (Let's Encrypt, Cloudflare Full
  strict), and MQTT over TLS on port 8883 from the Pi.
- All secrets live in `.env` files that git ignores.

What is done, why, and what is still missing is in
[docs/05-security/security.md](docs/05-security/security.md).

## Repository structure

```
owlmum/
├── README.md                  This file
├── AI_Chat_Log.md             How I used AI in this project
├── docker-compose.yml         Runs the website and Mosquitto on the server
├── .env.example               The settings the server needs (no real values)
├── device/                    Runs on the Raspberry Pi
│   ├── owlmum_device.py       Reads the sensors, sends readings, listens for commands
│   ├── .env.example
│   └── tests/                 Small scripts to test each part on its own
├── server/                    The FastAPI website and API
│   ├── main.py                Starts the app, pages and error handlers
│   ├── auth.py                Argon2id passwords and JWT tokens
│   ├── live.py                MQTT: live state, wake ups, saving readings
│   ├── models.py, schemas.py, database.py, config.py
│   ├── routers/               user, device and reading routes
│   ├── templates/             Jinja pages, all extend layout.html
│   ├── static/                CSS, JavaScript, images and the promo video
│   └── Dockerfile
├── mosquitto/
│   ├── config/                Mosquitto settings and access control list
│   └── copy-certs.sh          Copies the TLS certificate for Mosquitto after renewal
└── docs/
    ├── 01-concept/            Concept, research, plan
    ├── 02-hardware/           Parts, wiring, sensor tests, Fritzing
    ├── 03-universal-design/   Persona, scenario, night light calibration
    ├── 04-software/           Architecture, MQTT topics, API, database
    ├── 05-security/           Security decisions and limits
    ├── 06-deployment/         AWS, Docker, Nginx and Cloudflare, step by step
    └── 07-development-log/    Progress log and every decision with its reason
```

A guide to all the documents is in [docs/README.md](docs/README.md).

## Running it

### On the Raspberry Pi

1. Wire the parts as in [docs/02-hardware/wiring.md](docs/02-hardware/wiring.md).
2. Copy `device/.env.example` to `device/.env` and fill in the MQTT host
   (`mqtt.owlmum.online`), port (`8883`), user and password.
3. Run:

```
python device/owlmum_device.py
```

Stop it with `Ctrl+C`, not `Ctrl+Z`, so the GPIO pins are freed.

### The website on a laptop

From the `server` folder, with a virtual environment:

```
pip install aiosqlite fastapi-mqtt "fastapi[standard]" greenlet jinja2 "pwdlib[argon2]" pydantic-settings pyjwt sqlalchemy uvicorn
uvicorn main:app --reload
```

Create `server/.env` first with `SECRET_KEY`, `MQTT_HOST`, `MQTT_USER`
and `MQTT_PASSWORD`. Without an MQTT broker the website still starts
and shows the device as offline.

### On the server

```
git pull
docker compose up -d --build
```

The full deployment, with screenshots, is in
[docs/06-deployment/cloud-deployment.md](docs/06-deployment/cloud-deployment.md),
and HTTPS and MQTT over TLS are in
[docs/06-deployment/tls.md](docs/06-deployment/tls.md).

## Limitations

- OwlMum cannot detect breathing. It is not a medical device and must
  never be relied on to protect a child against SIDS.
- The light is measured in four levels, so a night light as bright as a
  lamp cannot be told apart from it.

## References

Boston.com (2019) Ring security camera installed in a children's room
for 'peace of mind' is hacked; 8-year-old daughter harassed. Available
at: https://www.boston.com/news/national-news/2019/12/13/ring-security-camera-installed-in-a-childrens-room-for-peace-of-mind-is-hacked-8-year-old-daughter-harassed
(Accessed: 13 October 2026).

Christian Science Monitor (2015) Researcher gives baby monitors an F in
cybersecurity. Available at: https://www.csmonitor.com/World/Passcode/2015/0902/Researcher-gives-baby-monitors-an-F-in-cybersecurity
(Accessed: 13 October 2026).

CRIN (n.d.) Article 16: Protection of privacy. Child Rights
International Network. Available at: https://archive.crin.org/en/home/rights/convention/articles/article-16-protection-privacy
(Accessed: 13 October 2026).

Engelmann, J.M., Herrmann, E. and Tomasello, M. (2012) 'Five-year olds,
but not chimpanzees, attempt to manage their reputations', PLoS ONE,
7(10), e48433. Available at: https://doi.org/10.1371/journal.pone.0048433
(Accessed: 13 October 2026).

Office of the Privacy Commissioner of Canada (OPC) (2012) Surveillance
Technologies and Children. Available at: https://www.priv.gc.ca/en/opc-actions-and-decisions/research/explore-privacy-research/2012/opc_201210/
(Accessed: 13 October 2026).

Wellman, H.M., Cross, D. and Watson, J. (2001) 'Meta-analysis of
theory-of-mind development: the truth about false belief', Child
Development, 72(3), pp. 655-684. Available at: https://doi.org/10.1111/1467-8624.00304
(Accessed: 13 October 2026).
