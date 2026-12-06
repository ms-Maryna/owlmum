# Fritzing

This folder is for the Fritzing sketch of the circuit. The sketch is
not made yet. When it is done, two files go here:

- `owlmum.fzz`: the Fritzing file
- `owlmum-breadboard.png`: the breadboard view exported as a picture

Until then, the wiring diagram and the photo in
[../wiring.md](../wiring.md) show the circuit.

## Parts used in Fritzing

| Part in Fritzing | Where to find it |
|---|---|
| Raspberry Pi 4 Model B (same GPIO header as the Pi 400) | Core parts, search "Raspberry Pi" |
| Adafruit T-Cobbler Plus | Adafruit Fritzing Library on GitHub |
| Breadboard (full size) | Core parts |
| DHT22 | Search "DHT22" |
| HC-SR501 PIR | Search "PIR" |
| Phototransistor | Search "phototransistor" |
| White LED (5 mm) | Core parts |
| Resistors: 10k (DHT22), 10k and 100k (light sensor), one for the LED | Core parts, set the value in Inspector |

The Pi 400 has no separate Fritzing part. It has the same 40 pin GPIO
header as the Raspberry Pi 4, so the Pi 4 part is used in its place.

## Connections

The connections are the same as in [../wiring.md](../wiring.md):

| From | To |
|---|---|
| DHT22 leg 1 (VCC) | 3.3V (pin 1) |
| DHT22 leg 2 (data) | GPIO4 (pin 7) |
| DHT22 leg 4 (GND) | GND |
| 10k resistor | between DHT22 leg 1 and leg 2 |
| PIR VCC | 5V (pin 2) |
| PIR OUT | GPIO23 (pin 16) |
| PIR GND | GND |
| GPIO26 (pin 37) | resistor, then the LED long leg |
| LED short leg | GND |
| Phototransistor short leg | 3.3V |
| Phototransistor long leg | the sensing node |
| Sensing node | GPIO17 (pin 11) |
| 100k resistor | sensing node to GND |
| 10k resistor | sensing node to GPIO22 (pin 15) |
