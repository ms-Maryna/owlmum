# Night light calibration

Date: 21 November 2026

> Update, December 2026: the motion sensor is back as an option. Families
> without pets choose Motion mode, families with a cat or a dog choose
> Night light mode. The reasons are in
> [decisions.md](../07-development-log/decisions.md).

## Why I changed the design

My main persona is a mother with two children and a cat. The cat can
walk into the child's room at night, so the motion sensor would keep
telling the mother that her child is awake when it is only the cat. I
removed the motion sensor (Owl Eyes) from the device.

Instead, OwlMum now watches the night light. When a child wakes up at
night, they usually turn on their night light. If the parent knows
when that happens, they know the child is awake, and the cat cannot set
it off.

## The idea

Every family has a different night light and a different room, so
OwlMum cannot know in advance how bright the night light is. The parent
teaches it once:

1. The parent goes into the child's room.
2. They turn off the main light and turn on only the night light.
3. On the website they press **Set up** next to Night light, then
   **Measure**.
4. The Raspberry Pi measures the light for a few seconds and sends the
   result to the server.
5. The server saves the night light level in the database.

From then on, when the room goes from dark to the night light level,
OwlMum shows an alert on the dashboard and saves it in the database.
When the room becomes brighter than the night light, for example
because a parent turns on the main light, there is no alert. This
follows a Universal Design approach, because the system adapts to each
family's own room and lamp instead of using one fixed value.

## Measuring light without new parts

The light sensor is a phototransistor connected to a GPIO pin, so the
Pi can only read light or dark, not an exact brightness. I did not have
time to order an analogue to digital converter, so I used the parts I
already had to measure the light in four levels.

The trick is to change how sensitive the sensor is and check in which
settings it still reads as light:

| Setting | Resistance to ground | Reads light when |
|---|---|---|
| High | 100k only | even a dim night light is on |
| Medium | 100k and the Pi's internal pull down resistor (about 50k) | a lamp is on |
| Low | the above and a 10k resistor switched on through GPIO22 | the main light is on |

The Pi tries the three settings one after another and turns the result
into a level from 0 to 3: 0 is dark, 1 is dim light such as a night
light, 2 is a lamp and 3 is bright light such as the main light.

## Wiring

| Part | From | To |
|---|---|---|
| Phototransistor, short leg | 3.3V | row 40 |
| Phototransistor, long leg | row 41 | GPIO17 |
| 100k resistor | row 41 | GND |
| 10k resistor | row 41 | row 45 |
| Jumper wire | row 45 | GPIO22 |

When GPIO22 is an input, the 10k resistor is not connected to anything,
so it has no effect. When the Pi makes GPIO22 an output set to low, the
10k resistor connects the sensor to ground as well and makes it less
sensitive.

## How it travels through the system

The website sends the command over MQTT on the topic
`commands/owlmum/calibrate`, the same way it sends the Moonlight
command. The Pi measures the light and adds `calibrated_level` to its
next message on `sensors/owlmum/status`. The server saves the level in
the `night_light_level` column of the `device` table, and every wake up
in the `wake_event` table.

## Known limitations

- The light is measured in four levels, not as an exact value.
- The levels depend on the distance between the sensor and the lamp, so
  the parent should set it up again if the sensor or the lamp is moved.
- Wake ups appear on the dashboard and on the History page. Push
  notifications to the parent's phone are not added yet.
