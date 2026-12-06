# Moon Watch light sensor test

Date: 25 October 2026

## What I tested

Moon Watch uses a phototransistor to tell whether the child's room is
dark or whether someone has switched on the light. It looks like a
clear LED, but instead of giving out light it lets current through when
light falls on it. I wanted to check that the Raspberry Pi can read it
before I use it in the website.

The phototransistor and a 10k resistor are on the breadboard next to
the T-Cobbler Plus:

| Part | Connected to |
|---|---|
| Short leg of the phototransistor | 3.3V |
| Long leg of the phototransistor | #17 (GPIO17) |
| 10k resistor | between #17 and GND |

When light falls on the sensor, current flows from 3.3V through it and
through the resistor to ground. This raises the voltage on GPIO17, and
the Pi reads it as high. In the dark almost no current flows, the
resistor pulls GPIO17 down to ground and the Pi reads it as low.

![The phototransistor and resistor on the breadboard](../images/light-circuit.jpg)

I ran `device/tests/light_test.py`. It reads GPIO17 with gpiozero's
`DigitalInputDevice` once a second for ten seconds and prints "Light"
or "Dark".

## First run

On the first run every line said "Dark", even with the room light on.

## How I found the problem

First I thought the sensor might be the wrong way round, because a
phototransistor only works in one direction. I turned off the Pi and
swapped the legs, so that the long leg went to GPIO17 and the short leg
went to 3.3V.

It still said "Dark", so I wanted to know whether the problem was in my
code or in the circuit. I held my phone torch right against the sensor
and read the pin directly with the command `pinctrl get 17`, which does
not use my code at all. It showed `hi`, which meant the voltage was
reaching GPIO17 and the circuit was working.

I then ran `light_test.py` again while holding the torch against the
sensor. This time it printed "Light", and when I covered the sensor
with my hand it printed "Dark".

## Result

The wiring, GPIO17 and the code all work. The legs needed to be swapped
so that the long leg goes to GPIO17.

The reason the room light was not enough is the 10k resistor. With a
small resistor the sensor needs a lot of light before the voltage on
GPIO17 is high enough for the Pi to read it as high. A torch is bright
enough, but a ceiling lamp at night is not.

![Terminal output with the torch on and with the sensor covered](../images/light-test-output.png)

## What this means for OwlMum

For the demonstration the sensor works with a phone torch. For real use
in a bedroom, Moon Watch should notice when someone switches on an
ordinary lamp. To make the sensor more sensitive I can replace the 10k
resistor with a 100k resistor, which raises the voltage on GPIO17 with
much less light.
