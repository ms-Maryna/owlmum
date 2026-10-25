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

I used the lecturer's led.py example as device/led_test.py and changed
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

![Moonlight LED turned on from the website](images/moonlight-led.jpg)

### Nest Climate: the DHT22 sensor

I connected the DHT22 temperature and humidity sensor to the T-Cobbler.
Leg 1 goes to 3V3, leg 2 (data) goes to GPIO4, leg 4 goes to GND, and
a 10k resistor connects leg 1 and leg 2.

![DHT22 sensor connected to the breadboard](images/dht22-circuit.jpg)


After that the readings worked. My test script device/dht22_test.py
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