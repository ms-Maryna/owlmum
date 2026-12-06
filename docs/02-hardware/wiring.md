# Wiring

This page lists every part on the breadboard and the pin it uses. All
pins are BCM GPIO numbers, which is what gpiozero uses. The physical pin
number on the header is in brackets.

The Raspberry Pi is connected to the breadboard through the T-Cobbler
Plus and the ribbon cable. The stripe on the ribbon cable marks pin 1.

## Diagram, illustration and photo

**1. Wiring diagram.** Each part as a small circuit with the Pi pin it
goes to.

![OwlMum wiring diagram](images/wiring-diagram.png)

**2. Breadboard illustration.** The same connections drawn on a
breadboard, so it is easier to see where each wire goes. This picture
was made with an AI image tool from my pin map. The value of the LED
resistor in it (330 ohm) is an example; I did not measure mine.

![OwlMum breadboard illustration](images/breadboard-illustration.png)

**3. The real prototype.** The T-Cobbler Plus at the top brings the
Pi's GPIO header to the breadboard through the ribbon cable.

<img src="images/circuit-photo.jpg" alt="The OwlMum circuit on the breadboard" width="420">

The parts and connections for the Fritzing sketch are listed in
[fritzing/README.md](fritzing/README.md).

## Pin map

| Feature | Part | GPIO | What the code does |
|---|---|---|---|
| Moonlight | White LED with a resistor | GPIO26 (pin 37) | `LED(26)` turns it on and off |
| Owl Eyes | PIR motion sensor HC-SR501 | GPIO23 (pin 16) | `MotionSensor(23)` reads movement |
| Moon Watch | Phototransistor | GPIO17 (pin 11) | Read as a raw pin, light or dark |
| Moon Watch | 10k resistor switched by the Pi | GPIO22 (pin 15) | Makes the sensor less sensitive |
| Nest Climate | DHT22 | GPIO4 (pin 7) | Read by the kernel driver, see below |

## Moonlight: LED

| Part | From | To |
|---|---|---|
| Resistor | GPIO26 | long leg of the LED |
| LED, long leg (+) | resistor | |
| LED, short leg (-) | | GND |

Test: `python device/tests/led_test.py` makes the LED blink.

## Owl Eyes: PIR motion sensor

| PIR pin | Pi |
|---|---|
| VCC | 5V |
| OUT | GPIO23 |
| GND | GND |

Test: `python device/tests/pir_test.py`. The full test is in
[tests/pir-test.md](tests/pir-test.md).

## Moon Watch: light sensor

| Part | From | To |
|---|---|---|
| Phototransistor, short leg | 3.3V | row 40 |
| Phototransistor, long leg | row 41 | GPIO17 |
| 100k resistor | row 41 | GND |
| 10k resistor | row 41 | row 45 |
| Jumper wire | row 45 | GPIO22 |

The two legs must be in different rows. If the sensor always reads dark,
swap the legs. How the Pi gets four light levels from one sensor is
explained in
[night-light-calibration.md](../03-universal-design/night-light-calibration.md).

Test: `python device/tests/light_level_test.py` prints the level from 0
(dark) to 3 (bright light) every second.

## Nest Climate: DHT22

| DHT22 leg | Pi |
|---|---|
| 1 (VCC) | 3.3V |
| 2 (data) | GPIO4 |
| 4 (GND) | GND |

A 10k resistor connects leg 1 and leg 2. The DHT22 is read by a kernel
driver that is switched on with a `dtoverlay` line in
`/boot/firmware/config.txt`, so the readings appear as files in
`/sys/bus/iio/devices/iio:device0/`. The device code reads those files.

Test: `python device/tests/dht22_test.py`. The DHT22 sometimes misses a
reading, which is normal, so the code simply tries again.

## Before changing any wire

Run `sudo poweroff`, wait until the green light stops blinking and then
unplug the Pi.
