# Progress log

## 14 October 2026

### What I learned

I watched the video "How to Use a Breadboard with Raspberry Pi 400, LED
Control with Python gpiozero" on YouTube
(https://www.youtube.com/watch?v=LIKYseyZJ9Y). It showed me how the
holes on a breadboard are connected, how the T-Cobbler sits across the
gap in the middle of the board, and how to build a simple LED circuit
with a resistor. It also uses a Raspberry Pi 400 and the gpiozero
library, the same as we use in class.

### The LED circuit (Moonlight)

I connected my Raspberry Pi 400 to the breadboard with the ribbon cable
and the T-Cobbler. I put a resistor in the row of GPIO26, then the long
leg of the LED after the resistor, and the short leg of the LED into the
blue ground line. One jumper wire connects a GND pin of the T-Cobbler to
the same ground line.

### Testing the LED

I used the lecturer's led.py example as device/tests/led_test.py and changed
the pin to 26. When I ran it on the Pi, the LED blinked ten times, so
the circuit works.

### Working on the Pi from my laptop

I connected VS Code on my laptop to the Raspberry Pi with the Remote SSH
extension, so I can write and run code on the Pi directly. At first the
laptop could not find the Pi, because they were not on the same Wi-Fi
network. Once both were on my home network, the connection worked.

### My first FastAPI app

I built a small FastAPI website in the web folder, following the
structure the lecturer showed in class. It has a lifespan function, a
data dictionary that stores the state of the device, a keep_alive route
and a POST route /status={name}-{action}. The home page has two buttons
that turn the Moonlight LED on and off, and the status on the page
changes at the same time.

![OwlMum home page with the Moonlight buttons](images/moonlight-page.png)

At first the server stopped with the error "GPIO busy". The pin was
being claimed twice, because fastapi dev loads the file more than once.
I fixed it by creating the LED inside the lifespan function, so the pin
is only taken when the server really starts and is freed when it stops.

### GitHub

I linked my project folder on the Pi to my GitHub repository, committed
each file separately and pushed the code. I also moved the website code
into its own web folder, so the documents, the device tests and the
website are kept apart.

### Next steps

- Connect the DHT22 sensor and read temperature and humidity
- Add the .gitignore file and the AI chat log to the repository
- Add a login to the website, so nobody can control the device without
  signing in

## 25 October 2026

### Moonlight works on the full circuit

The Moonlight LED still turns on and off from the website, now with the
T-Cobbler and the ribbon cable connected to the Raspberry Pi 400.

![Moonlight LED turned on from the website](../02-hardware/images/moonlight-led.jpg)

### Nest Climate: the DHT22 sensor

I connected the DHT22 temperature and humidity sensor to the T-Cobbler.
Leg 1 goes to 3V3, leg 2 (data) goes to GPIO4, leg 4 goes to GND, and
a 10k resistor connects leg 1 and leg 2.

![DHT22 sensor connected to the breadboard](../02-hardware/images/dht22-circuit.jpg)


After that the readings worked. My test script device/tests/dht22_test.py
reads the values from the files the driver creates:

    Reading failed, trying again
    Temperature: 19.3 C  Humidity: 66.8 %
    Reading failed, trying again
    Temperature: 19.3 C  Humidity: 66.8 %
    Temperature: 19.3 C  Humidity: 66.8 %
    Temperature: 19.3 C  Humidity: 66.8 %

The DHT22 sometimes misses a reading, which is normal, so the script
simply tries again.

### Safe limits for the room

I looked up official advice for the bedroom. The HSE recommends 16 to
20 degrees, and the EPA recommends keeping humidity below 60 percent.
My room showed 19.3 degrees and almost 67 percent humidity, so OwlMum
would warn about damp air. The details are in nest-climate.md.

### Removing the buzzer

I decided not to use the buzzer. OwlMum sits in the child's bedroom,
and any sound would wake the child. Parents get their warnings on the
website instead.

### Next steps

- Owl Eyes: connect and test the PIR motion sensor
- Moon Watch: connect and test the light sensor
- Show all the live readings and warnings on the website
## 25 October 2026: motion and light sensors

I connected and tested the PIR motion sensor and the light sensor. The
tests and what I learned from them are in
[pir-test.md](../02-hardware/tests/pir-test.md) and
[light-test.md](../02-hardware/tests/light-test.md).

## 9 November 2026: moving to the cloud

The lecturer asked us to run our own Mosquitto broker on a cloud server
and deploy with Docker Compose. I created an AWS server, bought the
domain owlmum.online, set up Nginx and Cloudflare, and moved from my
first web folder to the new `server` folder. Every step with
screenshots is in
[cloud-deployment.md](../06-deployment/cloud-deployment.md).

## 21 November 2026: Universal Design and the night light

I created the persona Katie Dunne, a mother with two children and a
cat. Her cat would set off the motion sensor every night, so I designed
a night light mode where the parent measures the child's night light
once. The persona, the sketches and the seven principles are in
[universal-design.md](../03-universal-design/universal-design.md), and
the hardware trick with three resistors is in
[night-light-calibration.md](../03-universal-design/night-light-calibration.md).

## 30 November 2026: the DHT22 stopped working

The Raspberry Pi fell and the ribbon cable came out. After that the
DHT22 only gave errors. I wrote `device/tests/dht22_loop_test.py` to
show the exact error and ordered a replacement sensor from The Pi Hut.

## 5 December 2026: the new website

I rebuilt the website in the structure the lecturer uses in
`fastapi_intro`:

- `routers` for the user, the device and the readings
- `schemas.py` and `models.py` with async SQLAlchemy and SQLite
- Jinja templates that all extend `layout.html`, styled with Bootstrap
- JWT login, and passwords hashed with Argon2id through `pwdlib`
- a profile page with a photo, the child's name and whether the family
  has pets
- a Settings page to connect the device, choose Motion or Night light
  mode and measure the night light
- a Dashboard with the wake ups tonight, temperature, humidity, the
  sensor and the Moonlight switch
- a History page with the wake ups of the last seven nights and the
  saved readings

The device code now also listens for a `calibrate` command and sends
back the measured light level.

## 6 December 2026: testing everything together

I tested the full system with the real hardware:

- `device/tests/light_level_test.py` showed level 0 when I covered the
  sensor, level 1 with normal light and level 3 with a torch.
- The Moonlight LED blinked from a short test and then turned on and off
  from the website.
- The Dashboard showed "Device online", 17.1 °C and 59 % humidity, and
  counted a wake up when I moved in front of the motion sensor.
- Measuring the night light from Settings saved a light level.

I also learned that `Ctrl+Z` only pauses a program on the Pi and keeps
the GPIO pins busy. `Ctrl+C` stops it properly.

Following the lecturer's advice, sign up now uses only an email and a
password. I added a short promo video and a photo of the OwlMum
prototype to the home page.

I worked on a branch called `website-redesign` and merged it into
`main` with pull request #1. After that I reorganised the repository:
the documents moved into numbered folders in `docs`, the device tests
moved into `device/tests`, and the old `web` folder and unused files
were removed. The old code is still in the git history.

## 6 December 2026: encryption in transit and at rest

I secured the external communication channels using HTTPS and MQTT over
TLS:

- Cloudflare now uses Full (strict) mode, and the origin server has a
  Let's Encrypt certificate.
- Mosquitto has a listener on port 8883 with a Let's Encrypt certificate
  for `mqtt.owlmum.online`. Port 1883 is used only inside Docker.
- A Certbot deploy hook copies the renewed certificate to Mosquitto.
  `sudo certbot renew --dry-run` succeeded for both certificates.
- The Raspberry Pi printed `Connected to mqtt.owlmum.online: Success`,
  and the Dashboard, Moonlight, motion and light readings all worked.

Then I encrypted the server disk. I took a snapshot, used Replace root
volume with EBS encryption by default turned on, and checked that the
new volume shows `Encrypted`. The website, the login and the saved data
all worked after the change. I deleted the old unencrypted disk and
snapshot and kept one encrypted snapshot as a backup.

Finally I checked the security: the API answers `401` without a token,
and SSH accepts only my key (`passwordauthentication no`). I also drew
the architecture diagram and the wiring diagram, and added a photo of
the real circuit.

## 7 December 2026: style and settings

I gave the website the look of an old newspaper, because I wanted it to
feel calm and personal rather than like a technical tool. The new
`gazette.css` sits on top of `main.css` and only changes colours,
fonts and frames, so the HTML, JavaScript and server code stayed the
same. Photos and the video are shown in sepia and get their colour back
on hover, and hand-drawn flowers run down both sides on wide screens.

Then I tested the Settings page myself and did not like it:

- The mode was saved the moment you clicked it, with no message, so it
  felt like nothing had happened. I added a Save settings button and a
  pop-up that confirms the choice and offers Go to dashboard. In Night
  light mode it also offers Measure now.
- Settings and the Dashboard now show only what fits the chosen mode:
  the Measure step and the light card for Night light mode, the sensor
  placement tips and the motion card for Motion mode.
- A device could only ever belong to one account. I added a Disconnect
  device button (`DELETE /api/device`) so the device can be moved to
  another account. The parent's saved readings stay in their account.
- When the light matches the measured level, the dashboard now says
  "Bedside lamp on" and "Your child may be awake", and the activity list
  updates straight away.
- The numbers on the History charts were too small to read, so I made
  them larger.

I found two problems while testing. Browsers kept the old JavaScript in
their cache, so I added a version number to the file links. And the
flower layer covered the pop-ups, so I moved it behind the page.

