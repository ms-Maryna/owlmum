# OwlMum — local preview

This package is based on the previous redesign. The approved retouched prototype image and final video replace the older media. The video retains the original audio in the two supplied clips and music in the inserted interface demonstration. The video is a product explainer, not the required assessment screencast.

## Windows PowerShell

Extract the ZIP into a new folder. Open the `owlmum` folder in VS Code or PowerShell. Do not overwrite your working repository or server yet.

1. Copy `.env.example` to `.env` in the project root and edit it locally. Use a private test secret and the credentials for your local broker; set `MQTT_HOST=localhost`. Do not commit `.env`.
2. If you already have a local Mosquitto broker on port 1883, use that broker and do not start a second one. Otherwise, with Docker Desktop running, execute `docker compose -f compose.local.yml up -d`. This optional broker is bound to the laptop's loopback interface and requires the credentials in `.env`. It is not a production or Raspberry Pi network configuration.
3. Run `Copy-Item .env server/.env` and `cd server`.
4. Run `uv sync` and then `uv run uvicorn main:app --reload --host 127.0.0.1 --port 8000`. The existing pyproject requires Python 3.14 and its original dependency versions. uv must be installed, and dependency installation requires internet access. If dependency resolution fails, preserve the original environment or lock file from your working project and investigate the exact error before changing versions.
5. Open http://127.0.0.1:8000. Register a local test account, log in, open Dashboard, History and Settings. A fresh SQLite database is created in `server/data`. With no real connected device, live sensor values and calibration are unavailable; do not treat an offline device as a failed frontend test.
6. Stop the web app with Ctrl+C. If you started the optional local broker, return to the root and run `docker compose -f compose.local.yml down`.

## Before deployment

The supplied original docker-compose.yml references a Mosquitto configuration directory that was not included in the original ZIP. Restore your actual production broker configuration privately. Do not deploy compose.local.yml or local credentials. The existing MQTT code uses port 1883 without TLS; HTTPS, MQTT TLS/ACLs, device ownership/pairing, DB file permissions, secrets and endpoint access must be verified before exposing this project publicly. The local broker is for isolated laptop testing only. Real sensor, AWS, MQTT and security tests have not been performed for this package.

Assessment submission still requires the cover sheets, repository link/access, architecture diagram and Fritzing sketch, real screencast, AI declaration/log and evidence of the live deployment. This ZIP is a local preview, not a finished submission.
