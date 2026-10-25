# Plan and progress

The final deadline for the project is Tuesday 8 December 2026 at 23:55.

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
- [x] Nest Climate: find safe temperature and humidity limits (see nest-climate.md)
- [x] Decide not to use the buzzer, because it would wake the child
- [ ] Owl Eyes: connect the PIR sensor and detect motion
- [ ] Moon Watch: connect the light sensor
- [ ] Take a photo of the full circuit
- [ ] Draw the circuit in Fritzing

## Week 8 checkpoint: website and communication

- [ ] Show live temperature, humidity, motion and light on the website
- [ ] Show a warning when the room is outside the safe limits
- [ ] Add a secure login for parents in FastAPI
- [ ] Store the readings in a database
- [ ] Build graphs of the night
- [ ] Create the Morning Report as a scheduled job

## Communication with PubNub

- [ ] Set up PubNub for the Pi and the website
- [ ] Publish the sensor readings from the Pi
- [ ] Send Moonlight commands from the website to the Pi

## Cloud and security

- [ ] Deploy to AWS with Nginx, HTTPS and a custom domain
- [ ] Secure the PubNub channels with Access Manager
- [ ] Secure the database and the server, with no default settings
- [ ] Make sure every page and endpoint needs a login
- [ ] Keep all secret keys out of GitHub
- [ ] Draw the architecture diagram, showing how data is protected at rest and in transit

## Submission

- [ ] Add AI_Chat_Log.md and .gitignore to the repository
- [ ] Record the screencast
- [ ] Fill in the CA cover sheet and the AI usage cover sheet
- [ ] Create the submission zip named iot_ica_maryna_hordiienko