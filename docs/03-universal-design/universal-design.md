# Universal Design: the night light set up

Date: 21 November 2026

This file explains how I designed the night light feature of OwlMum
around a real family, using a persona, a scenario and the seven
principles of Universal Design. The sketches show how the website looks
on a phone at each step.

## Persona: Katie Dunne

Katie is 34 and lives in a semi-detached house in Drogheda with her two
children, Ella (6) and Jack (3), and their cat, Milo. She works shifts
in a pharmacy, so on some nights she goes to bed late and on others
very early. She uses her phone for almost everything, but she does not
want to learn a complicated app.

**What Katie wants**

- To know if Ella or Jack wakes up at night without going into the room
  and waking them.
- To know that the bedroom is not too warm, too cold, too dry or too
  damp.
- To see how many times a child woke up during the night, so she can
  spot a pattern, for example that Ella wakes more often when the room
  is warm, and talk about it with the public health nurse if it keeps
  happening.

**Pain points**

- She tried a video baby monitor, but Ella, who is six, did not like
  being watched and asked for the camera to be taken away.
- A motion sensor monitor gave her false alarms, because Milo walks into
  the children's rooms at night.
- Checking the room in person often wakes the child she is checking on.
- Settings screens with numbers and sliders put her off, especially at
  two in the morning.

> "I just want to know when she's awake. I don't want to film her, and
> I don't want the cat to wake me up."

## Why I removed the motion sensor

Katie's cat would set off a motion sensor every night, and false alarms
make parents stop trusting a monitor. So I removed the motion sensor
from OwlMum and used something a cat cannot do: turn on a light.

When Ella wakes up at night, she turns on her night light. If OwlMum
can recognise that light, Katie knows Ella is awake.

## The problem with "just detect light"

Every child's room and every night light is different. A simple "light
or dark" sensor would also go off when Katie herself turns on the main
light to check on the children, which is the last thing she needs. The
sensor needs to know what this family's night light looks like.

## My solution: Katie teaches OwlMum her night light

OwlMum reads the light in four levels, from dark to bright main light.
Katie measures her night light once, and OwlMum remembers it. After
that, an alert only appears when the room goes from dark to the night
light level.

![How OwlMum reads the light](images/06-light-levels.png)

Katie does not need to measure the dark or the main light. The sensor
already knows what dark is, and anything brighter than the night light
means a grown-up has turned on a lamp or the main light, so there is no
alert.

## Scenario

### In the evening: setting it up once

Katie opens owlmum.online on her phone and logs in. Next to Night light
it says "Not set up yet", and she taps **Set up**.

![The dashboard before set up](images/01-dashboard-before.png)

A short list of steps appears. Katie goes into Ella's room, turns off
the main light, turns on only the night light and taps **Measure**.

![The set up steps](images/02-setup-steps.png)

A few seconds later OwlMum tells her that the night light was saved. If
the sensor could not see the light, for example because it was too far
away, OwlMum says what to do instead of showing a technical error.

![The result of the set up](images/03-setup-result.png)

### At night: Ella wakes up

At 02:14 Ella wakes up and turns on her night light. The dashboard
shows "Your child turned on the night light at 02:14". It also shows
that the room is too warm, so Katie turns the heating down a little
without going into the room.

![The alert at night](images/04-night-alert.png)

Later Katie turns on the main light in Ella's room to check on her. The
room is now much brighter than the night light, so OwlMum knows it is
an adult and does not send an alert. When Milo walks in, nothing
happens at all.

### In the morning: looking back

The History page shows each time the night light was turned on, newest
first. Katie can see that Ella woke up three times last night.

![The History page](images/05-history.png)

## How it meets the principles of Universal Design

| Principle | How OwlMum follows it |
|---|---|
| Equitable use | It works for any family and any night light, and it gives the same information without a camera, so the child keeps their privacy. |
| Flexibility in use | Each family measures their own night light, so OwlMum adapts to their room instead of using one fixed value. It can be measured again at any time, and the device can be disconnected and moved to another account. |
| Simple and intuitive use | One button, four short steps and no numbers to type. Settings only shows the step that fits the chosen mode, and after Save settings a pop-up confirms the choice and offers the next step: Measure now or Go to dashboard. |
| Perceptible information | Alerts use plain words, colour and an icon together, so the meaning does not rely on colour alone. When the bedside lamp turns on, the dashboard says "Bedside lamp on" and "Your child may be awake" in words. |
| Tolerance for error | If the measurement fails, OwlMum explains how to fix it. Turning on the main light never sets off an alert by mistake. |
| Low physical effort | Katie can check the room from bed on her phone, without walking to the room or opening the door. |
| Size and space for approach and use | The buttons are large and the layout works on a small phone screen held in one hand. |

## The hardware

The light sensor is a phototransistor on the breadboard. To measure four
levels without buying new parts, the Pi changes how sensitive the
sensor is by switching between a 100k resistor, its own internal
resistor and a 10k resistor. The full wiring is in
[night-light-calibration.md](night-light-calibration.md).

![The light sensor on the breadboard](../02-hardware/images/light-circuit.jpg)

## What is not finished yet

- In the current prototype the alert appears on the dashboard and on the
  History page. A push notification to Katie's phone is the next step.
- A wake up is counted at most once every 10 minutes, so a child who
  turns the lamp on and off quickly counts as one wake up. A parent may
  want to change this pause, but it is fixed for now.
- The light is measured in four levels, so a night light that is as
  bright as a lamp cannot be told apart from it.
