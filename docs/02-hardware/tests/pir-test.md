# Owl Eyes motion sensor test

Date: 25 October 2026

## What I tested

Owl Eyes uses the PIR Motion Sensor Module (HC-SR501). I wanted to check
that the sensor is wired correctly and that the Raspberry Pi can read it
with gpiozero before I use it in the website.

The sensor is connected to the right side of the T-Cobbler Plus with
three Female/Male wires:

| PIR pin | T-Cobbler | Breadboard row |
|---|---|---|
| VCC | 5.0V | 2 |
| OUT | #23 (GPIO23) | 8 |
| GND | GND | 7 |

I ran `device/tests/pir_test.py`. It checks the sensor once a second for
twenty seconds and prints "Motion detected" or "No motion".

## First run

On the first run almost every line said "Motion detected", even though
I was sitting still. At first this looked like a fault.

A PIR sensor does not see movement the way a camera does. It notices
changes in infrared heat in front of it. I was sitting less than a
metre away, so even my breathing and small movements of my head were
enough to trigger it. The sensor also needs a minute or two to settle
after it gets power, and I started the test almost straight after
turning on the Pi.

## Why I covered the sensor

To find out whether the sensor was faulty or was simply seeing me, I
covered the dome with an upside down plastic tub. The plastic blocks
the infrared heat from my body and from the rest of the room, so
nothing in front of the sensor can change.

If the sensor still printed "Motion detected" under the cover, it would
mean there was a problem with the wiring or the sensor itself. If it
printed "No motion", it would mean the sensor and the code work and the
first run was just the sensor doing its job.

![The PIR sensor covered with a plastic tub](../images/pir-covered.jpg)

## Result

With the sensor covered, every line said "No motion". When I took the
cover off and waved my hand in front of it, it said "Motion detected"
again. This shows that the wiring, GPIO23 and the code are all working.

![Terminal output before and after covering the sensor](../images/pir-test-output.png)

## What this means for OwlMum

The sensor is very sensitive, which is good for noticing a child who
wakes up, but it also means it should point at the bed and not at the
door or a heater. The HC-SR501 has two small screws on the back. One
sets how far it can see and the other sets how long the signal stays
on after movement. I can turn both down later if the sensor reports
movement too often.
