# Architecture

This page explains how the parts of OwlMum talk to each other, and how
the data is protected on the way and when it is stored.

## Overview

![OwlMum system architecture](images/architecture.png)

The diagram is also in `images/architecture.svg`, which stays sharp at
any size.

1. The Raspberry Pi reads the sensors every couple of seconds and
   publishes one JSON message to Mosquitto.
2. The FastAPI app is subscribed to that topic. It keeps the newest
   reading in memory, decides if the child woke up, and saves a reading
   to the database once a minute.
3. The parent's browser asks the app for the live state every few
   seconds, using a JWT token.
4. When the parent presses Moonlight or Measure, the app publishes a
   command, and the Pi reacts to it.

## Folders

| Folder | What is in it |
|---|---|
| `device/` | Code that runs on the Raspberry Pi, and small test scripts in `device/tests/` |
| `server/` | The FastAPI website and API, built into a Docker image |
| `mosquitto/config/` | Mosquitto settings and the access control list. The password file is not in git |
| `docs/` | All documentation and images |

## MQTT topics

| Topic | Who publishes | Who subscribes | Content |
|---|---|---|---|
| `sensors/owlmum/status` | Pi | Server | temperature, humidity, motion, light_level, moonlight, and calibrated_level after a measurement |
| `commands/owlmum/moonlight` | Server | Pi | `on` or `off` |
| `commands/owlmum/calibrate` | Server | Pi | `start` |

The access control list in `mosquitto/config/acl` makes sure the Pi can
only write readings and the server can only write commands.

## API

Every route under `/api` needs a valid JWT token, except sign up and
log in. A user can only see and change their own data.

| Method and path | What it does |
|---|---|
| `POST /api/user` | Sign up with email and password |
| `POST /api/user/token` | Log in, returns a JWT token |
| `GET /api/user/me` | The logged in user's profile |
| `PATCH /api/user/{id}` | Change email, child's name, age, pets |
| `POST /api/user/{id}/picture` | Upload a profile photo (JPG or PNG, up to 2 MB) |
| `DELETE /api/user/{id}` | Delete the account and its data |
| `GET /api/device` | The user's device |
| `PUT /api/device` | Connect a device by its name |
| `PATCH /api/device/settings` | Choose Motion or Night light mode |
| `DELETE /api/device` | Disconnect the device so it can be connected to another account |
| `GET /api/device/live` | Newest readings, online or offline, warnings |
| `POST /api/device/calibrate` | Ask the Pi to measure the night light |
| `POST /api/device/moonlight` | Turn the Moonlight on or off |
| `GET /api/device/wake-events?hours=12` | Wake ups in the last hours |
| `GET /api/reading` | Saved readings, newest first |

## Database

SQLite through async SQLAlchemy. The file lives in a Docker volume, so
it survives a rebuild of the container.

| Table | Main columns |
|---|---|
| `user` | email, password_hash (Argon2id), image_file, child_name, child_age, has_pets |
| `device` | name, user_id, mode, night_light_level, calibrated_at |
| `reading` | sensor, content, user_id, date_timestamp |
| `wake_event` | source (motion or night_light), user_id, date_timestamp |

## How a wake up is counted

The logic is in `is_wake_up` in `server/live.py`.

- **Motion mode:** the motion sensor changes from no motion to motion.
- **Night light mode:** the room was dark (level 0) and now the light is
  above 0 but not brighter than the night light the parent measured.
  Brighter light means a grown-up turned on a lamp or the main light,
  so it is not counted.
- After a wake up, the next one is counted only after 10 minutes, so one
  wake up is not counted many times.

## Timings

| Setting | Value | Where |
|---|---|---|
| Save a reading to the database | every 60 seconds | `SAVE_EVERY` in `live.py` |
| Device shown as offline | after 10 seconds without a message | `OFFLINE_AFTER` |
| Night light measurement gives up | after 20 seconds | `CALIBRATION_TIMEOUT` |
| Pause between two wake ups | 10 minutes | `WAKE_COOLDOWN` |
| Comfortable room | 16 to 20 °C, 30 to 60 % humidity | `MIN_TEMP` and the others |

## Data in transit and at rest

| Path | Protection |
|---|---|
| Browser to Cloudflare | HTTPS |
| Cloudflare to Nginx | HTTPS with a Let's Encrypt certificate, Cloudflare set to Full (strict) |
| Nginx to FastAPI | Inside the server only, port bound to 127.0.0.1 |
| Pi to Mosquitto | MQTT over TLS on port 8883, username and password, ACL |
| FastAPI to Mosquitto | Inside the Docker network only, port 1883 is not published |
| Database | SQLite file in a Docker volume, no network port, only the app can open it |
| Everything stored on the server | The EBS root volume is encrypted at rest with AES-256 and an AWS KMS key |
| Passwords in the database | Argon2id hash with a random salt, never the password itself |
| Secrets | In `.env` files that git ignores |

More detail is in [security.md](../05-security/security.md).
