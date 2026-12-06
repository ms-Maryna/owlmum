# Plan and progress

The final deadline for the project is Tuesday 8 December 2026 at 17:00.
The viva is on Wednesday 9 December 2026 at 14:00 in room P1111.

There are two checkpoints in class before that. In week 5 the lecturer
checks the concept, the hardware and whether the project has started.
In week 8 the lecturer checks the progress, the hardware and how far I
have got with FastAPI.

## Week 5 checkpoint

- [x] Choose the idea and the name, OwlMum
- [x] Research why a camera free monitor makes sense for children aged 3 to 10
- [x] Order the hardware
- [x] Set up the Raspberry Pi 400 headless with SSH
- [x] Create the GitHub repository with the README and the docs
- [x] Share the repository with the lecturer
- [x] Start a basic FastAPI app
- [x] Present the idea at checkpoint 1

## Building the device

- [x] Moonlight: connect the LED and control it from the website
- [x] Nest Climate: connect the DHT22 and read temperature and humidity
- [x] Nest Climate: find safe temperature and humidity limits (see [nest-climate.md](../02-hardware/nest-climate.md))
- [x] Decide not to use the buzzer, because it would wake the child
- [x] Owl Eyes: connect the PIR sensor and detect motion
- [x] Moon Watch: connect the light sensor and read four light levels
- [x] Take photos of the circuit
- [ ] Draw the circuit in Fritzing (goes in `docs/02-hardware/fritzing`)

## Week 8 checkpoint: website and communication

- [x] Show live temperature, humidity, motion and light on the website
- [x] Show a warning when the room is outside the safe limits
- [x] Add a secure login for parents in FastAPI (JWT, Argon2id)
- [x] Store the readings in a database (SQLite)
- [x] Count the wake ups of the night and show the History page (replaced the graphs and the Morning Report job)

## Communication

- [x] Use MQTT with my own Mosquitto broker (replaced PubNub, as the lecturer asked)
- [x] Publish the sensor readings from the Pi
- [x] Send Moonlight and calibrate commands from the website to the Pi

## Cloud and security

- [x] Deploy to AWS with Docker Compose, Nginx and the domain owlmum.online
- [x] Secure Mosquitto with passwords and an access control list, no anonymous access
- [x] No default settings on the server
- [x] Every API route needs a login
- [x] Keep all secret keys out of GitHub
- [x] Architecture diagram, showing how data is protected at rest and in transit ([architecture.md](../04-software/architecture.md))
- [x] HTTPS between Cloudflare and the server (Let's Encrypt, Full strict)
- [x] TLS for MQTT on port 8883

## Submission

- [x] .gitignore in the repository
- [ ] Finish AI_Chat_Log.md
- [ ] Record the screencast
- [ ] Fill in the CA cover sheet and the AI usage cover sheet
- [ ] Create the submission zip named iot_ica_maryna_hordiienko
