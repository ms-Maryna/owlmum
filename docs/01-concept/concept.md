# Concept

> This is the concept I wrote in October 2026. Some parts changed while I
> built the project: MQTT replaced PubNub, the History page and the
> wake up count replaced the Morning Report, and Night light mode was
> added for homes with pets. Every change and the reason for it is in
> [decisions.md](../07-development-log/decisions.md).

## Why an owl

Owls are awake at night, they can see in the dark and they move almost
silently. A mother owl keeps an eye on her nest without waking her
chicks. This is how I want OwlMum to behave in a child's room. It
should watch quietly through the night and only bring something to the
parent's attention when it really matters.

## The problem

Parents want to know that their child is sleeping well and that the
bedroom is warm enough, cool enough and not too dry. To check, they
usually open the door, and that can wake the child. Many monitors solve
this with a camera, but children from about four years old understand
that they are being watched, and a camera in the bedroom also creates a
privacy and security risk for the family. The research behind this is
explained in the README and in the research notes.

## Who it is for

OwlMum is for parents of children aged 3 to 10. These children usually
sleep in their own room, they are old enough to understand what a
camera is, and they deserve some privacy in their own bedroom. At the
same time their parents still want to know that they are safe and
comfortable at night.

## A night with OwlMum

Anna puts her six year old daughter to bed at eight o'clock and goes
downstairs. Later she opens OwlMum on her phone and sees that the room
is calm. It is 20 degrees, the humidity is 50%, the room is dark and
there has been no movement for forty minutes. Her daughter likes a
little light at night, so Anna turns on the Moonlight from her phone
without going upstairs.

At two in the morning the heating goes off and the room starts to cool
down. OwlMum shows Anna a warning, and she turns the heating back on.
In the morning she opens the Morning Report and sees that her daughter
woke up twice during the night and that the average temperature was 19
degrees.

## Features

Owl Eyes uses the motion sensor to record when the child moves or wakes
up. The readings travel from the device to the server.

Nest Climate uses the DHT22 sensor to show the temperature and humidity
in real time and as a graph over the night. The server compares each
reading with a safe range and warns the parent if the room is outside
it.

Moon Watch uses the light sensor to show whether the room is dark or
whether the light has been switched on.

Moonlight is the night light. This is the one feature where the data
goes the other way, from the website down to the device. The parent
presses a button and the LED in the bedroom turns on or off.

At first I planned a sixth feature called Hoot, a buzzer that would
sound an alert. I decided to remove it. OwlMum sits in the child's
bedroom, so any sound would wake the child, which goes against the
whole idea of a quiet night watcher. Parents get their warnings on the
website instead, and the Moonlight night light already shows how a
parent can control the device from the website.

Morning Report is created by a scheduled job on the server every
morning. It counts how many times the child woke up and works out the
average temperature and humidity for the night.

Only a parent who has logged in can see any of this information or send
a command to the device.

## How I will know it works

I will consider the prototype successful when readings from the bedroom
appear on the website within a few seconds, when the night light reacts
to a button on the website, when a warning appears as soon as a reading
goes out of range, when the Morning Report is created automatically,
and when nobody can see the data or control the device without logging
in.
