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