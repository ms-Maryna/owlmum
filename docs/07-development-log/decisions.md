# Decisions

Every important choice I made in OwlMum, when I made it and why. The
day by day story is in [progress.md](progress.md).

## Idea and privacy

| When | Decision | Why |
|---|---|---|
| October 2026 | No camera | Children from about four understand that they are watched, and research shows it changes how they behave. Cameras in children's rooms have also been hacked. Details in [research.md](../01-concept/research.md). |
| October 2026 | No microphone, even though it was suggested at checkpoint 1 | The same privacy reason as the camera. A microphone would record a child's room. |
| October 2026 | Children aged 3 to 10 | This is the age when children understand being watched, but parents still want to check on them at night. |
| 25 October 2026 | Removed the buzzer (Hoot) | Any sound in the bedroom would wake the child. Parents get their warnings on the website instead. |

## Hardware

| When | Decision | Why |
|---|---|---|
| 14 October 2026 | Create the LED inside the FastAPI lifespan function | `fastapi dev` loaded the file twice and the pin was claimed twice ("GPIO busy"). |
| 25 October 2026 | Read the DHT22 through the kernel driver files | The driver creates files with the temperature and humidity, so the code only reads two files and no extra library is needed. A missed reading is simply tried again. |
| 25 October 2026 | Warning limits 16 to 20 °C and 30 to 60 % humidity | HSE advice for a child's bedroom and EPA advice on damp. See [nest-climate.md](../02-hardware/nest-climate.md). |
| 21 November 2026 | Measure four light levels with one phototransistor and resistors | The Pi has no analogue input and there was no time to order a converter. Switching between a 100k resistor, the internal pull down and a 10k resistor gives levels 0 to 3. See [night-light-calibration.md](../03-universal-design/night-light-calibration.md). |

## Universal Design

| When | Decision | Why |
|---|---|---|
| 21 November 2026 | Night light detection instead of the motion sensor | My persona Katie has a cat. A motion sensor would give false alarms every night, and false alarms make parents stop trusting a monitor. A cat cannot turn on a night light. |
| 21 November 2026 | The parent measures their own night light once | Every room and every night light is different, so one fixed value would not work. |
| 21 November 2026 | Light brighter than the night light is not counted as a wake up | That is usually the parent turning on the main light to check. |
| December 2026 | Two modes: Motion for homes without pets, Night light for homes with pets | Motion is simpler and works without set up, so families without pets do not need to measure anything. Families with pets get the mode that the cat cannot trigger. |
| December 2026 | Count a new wake up only 10 minutes after the last one | A child who gets up moves for a while. Without the pause, one wake up would be counted many times. |
| December 2026 | History page and a wake up count instead of a scheduled Morning Report | The parent can open the night whenever they want, and there is no extra scheduled job to keep running on the server. |

## Communication and cloud

| When | Decision | Why |
|---|---|---|
| 9 November 2026 | MQTT with my own Eclipse Mosquitto broker instead of PubNub | The lecturer asked us to run Mosquitto on our cloud server and deploy with Docker Compose. |
| 9 November 2026 | Mosquitto without anonymous access, with passwords and an access control list | The lecturer's example allows anonymous clients. For a child's room nobody should be able to read or send messages without a password. |
| 9 November 2026 | AWS EC2 with Ubuntu 24.04, Docker Compose, Nginx and Cloudflare | Following the lecturer's example. The domain is owlmum.online. `mqtt.owlmum.online` is DNS only, because Cloudflare does not pass MQTT traffic. |
| December 2026 | Bind the app to `127.0.0.1:8000` | Only Nginx on the same server can reach the app. Port 8000 is closed to the internet. |
| 6 December 2026 | Let's Encrypt certificate on Nginx and Cloudflare Full (strict) | With Flexible, the traffic between Cloudflare and my server was not encrypted. |
| 6 December 2026 | MQTT over TLS on port 8883, port 1883 only inside Docker | The Pi's readings and password travel over the internet, so they must be encrypted. See [tls.md](../06-deployment/tls.md). |
| December 2026 | SQLite in a Docker volume | One small server is enough for a prototype, and the database survives a rebuild of the container. |

## Website

| When | Decision | Why |
|---|---|---|
| 5 December 2026 | Rebuild the website in the structure of the lecturer's `fastapi_intro` | Routers, schemas, models, Jinja templates and Bootstrap, the same way we learned it in class, so I can explain every part. |
| 5 December 2026 | JWT tokens for login | Same as the lecturer's example. Every API route checks the token. |
| 5 December 2026 | Argon2id with pwdlib for passwords | The current recommendation (RFC 9106, 2021). The salt is added automatically. See [security.md](../05-security/security.md). |
| 6 December 2026 | Sign up with email only | The lecturer's advice. Fewer fields for the parent and less personal data. |
| 6 December 2026 | Calm, simple design with plain words | Parents check it at night, half asleep, often on a phone. |
| 6 December 2026 | New work on a branch, merged with a pull request | `website-redesign` was merged into `main` through pull request #1, so the change is reviewed and easy to follow. |
