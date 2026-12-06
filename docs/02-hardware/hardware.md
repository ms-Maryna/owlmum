# Hardware

## What I already had

I already own a Raspberry Pi 400. It runs Raspberry Pi OS and I use it
headless over SSH. The Pi 400 is built into a keyboard, and its GPIO
header is on the back. It is the same header as on a Raspberry Pi 4.

## What I ordered

I ordered the rest of the parts from The Pi Hut.

| Part | Used for |
|---|---|
| PIR Motion Sensor Module (HC-SR501) | Owl Eyes |
| DHT22 Temperature and Humidity Sensor | Nest Climate |
| Photo Transistor Light Sensor | Moon Watch |
| Ultra Bright white LEDs | Moonlight |
| Mini Piezo Buzzer | Hoot (removed, see the concept) |
| Full Size Breadboard | Building the circuit without soldering |
| Resistor Kit | Resistors for the LED and the light sensor |
| Female/Male jumper wires | Connecting the Pi to the breadboard |
| Male/Male jumper wires | Connections on the breadboard |
| Female/Female jumper wires | Connecting the Pi straight to a sensor |
| Assembled Pi T-Cobbler Plus with ribbon cable | Bringing the GPIO pins onto the breadboard |

## How each part works

The PIR motion sensor is a passive infrared sensor. When something warm,
like a person, moves in front of it, its output goes high. It has two
small dials, one for sensitivity and one for how long the signal stays
on after movement. Its output is safe to connect directly to a GPIO pin.

The DHT22 measures both temperature and humidity and sends the result
digitally over a single data pin. It is a slow sensor, but that is more
than enough for a bedroom.

The phototransistor lets more current through when more light falls on
it, and it is connected together with a resistor. The Raspberry Pi does
not have analogue inputs, so I will read it as a simple dark or light
signal. That is all Moon Watch needs. If I want real light levels
later, I can add an analogue to digital converter chip.

The LED needs a resistor in series so that it does not draw too much
current.

The buzzer is an active buzzer, which means it has its own oscillator
inside. It makes a sound as soon as the GPIO pin is switched on. The
longer leg is positive and goes to the GPIO pin, and the shorter leg
goes to ground.

The T-Cobbler Plus and its ribbon cable carry all the GPIO pins from the
back of the Pi 400 to the breadboard. Every pin is labelled on the
board, which makes it much harder to plug a wire into the wrong place.
The stripe on the ribbon cable marks the first pin and must line up
with the first pin on the Pi.

## Wiring diagram

The pin for every part is listed in [wiring.md](wiring.md). The
Fritzing diagram of the full circuit goes in the `fritzing` folder next
to this file. Adafruit publishes a Fritzing part for the T-Cobbler Plus,
so I can use it in the diagram.
