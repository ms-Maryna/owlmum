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
- [ ] Share the repository with the lecturer
- [ ] Start a basic FastAPI app

## Building the device

- [ ] Nest Climate: connect the DHT22 and read temperature and humidity
- [ ] Owl Eyes: connect the PIR sensor and detect motion
- [ ] Moonlight: connect the LED
- [ ] Moon Watch: connect the light sensor
- [ ] Hoot: connect the buzzer
- [ ] Draw the circuit in Fritzing

## Week 8 checkpoint: website and communication

- [ ] Add a secure login for parents in FastAPI
- [ ] Choose and set up the publish and subscribe service
- [ ] Publish the sensor readings from the Pi
- [ ] Store the readings in a database
- [ ] Build the dashboard with live readings, graphs and warnings
- [ ] Send Moonlight commands from the website to the Pi
- [ ] Create the Morning Report as a scheduled job

## Cloud and security

- [ ] Deploy to AWS with Nginx, HTTPS and a custom domain
- [ ] Secure the publish and subscribe channels
- [ ] Secure the database and the server, with no default settings
- [ ] Make sure every page and endpoint needs a login
- [ ] Draw the architecture diagram, showing how data is protected at rest and in transit

## Submission

- [ ] Record the screencast
- [ ] Fill in the CA cover sheet and the AI usage cover sheet
- [ ] Create the submission zip named iot_ica_maryna_hordiienko
