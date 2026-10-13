<p align="center">
  <img src="doc/images/owlmum-logo.svg" alt="OwlMum logo" width="180">
</p>


# OwlMum

A night watcher for children aged 3 to 10 that does not use a camera.

This is my individual project for the IoT module of the BSc (Hons) in
Computing in Software Development at Dundalk Institute of Technology,
2026/27.

Author: Maryna Hordiienko

## The idea

The idea for OwlMum came from the picture of a mother owl. She stays
awake at night, she can see in the dark, and she watches over her nest
without disturbing it. I wanted to build something that does the same
for a sleeping child. The name comes from the mother owl, but OwlMum is
for any parent, mum or dad.

OwlMum is a small device that sits in a child's bedroom. It quietly
checks whether the child is moving and whether the room is comfortable,
and it sends this information to a secure website. A parent can then
check on their child from another room or from their phone. They do not
need to open the door, and they do not need to watch their child on a
camera.

## Why I decided not to use a camera

Many products for parents put a camera in the child's bedroom. OwlMum
is aimed at children between 3 and 10 years old, because this is the
age when children begin to understand that someone is watching them.

Psychologists call this understanding theory of mind. At around four
years old, children start to realise that other people can see things
and have their own thoughts and beliefs (Wellman, Cross and Watson,
2001).

Research also shows that being watched changes how children behave. In
one study, 96 five year olds played a game where they could take
stickers that belonged to another child. When another child was
watching them, they took stickers in only 4% of cases. When they were
alone, they did it in 24% of cases. Chimpanzees in the same test
behaved the same way whether they were watched or not. The researchers
concluded that by the age of five, children already care about their
reputation and try to manage it when they know someone is looking
(Engelmann, Herrmann and Tomasello, 2012). From this I think it is
reasonable to suggest that a child who knows there is a camera in their
bedroom may not feel as free and relaxed as they would without one.

There is also a question of trust. A review of research by the Office
of the Privacy Commissioner of Canada found that parental monitoring is
linked with lower trust between parents and children. It also found
that constant surveillance gives children fewer chances to become
independent and learn to manage themselves. The authors point out that
more research is still needed on the long term effects (OPC, 2012).

Security was another reason. Cameras in children's rooms can be hacked.
In 2015, security researchers tested nine popular video baby monitors
and gave most of them an F for security (Christian Science Monitor,
2015). In 2019, a stranger hacked a home security camera in the bedroom
of an eight year old girl in Mississippi and spoke to her through it
(Boston.com, 2019).

Finally, children have a right to privacy. This is set out in Article
16 of the UN Convention on the Rights of the Child (CRIN, n.d.).

For all of these reasons, OwlMum gives parents the information they
really need, which is whether their child is sleeping and whether the
room is comfortable, without filming the child at all. Because there is
no camera and no microphone, there is no video or audio that could ever
be leaked.

## What OwlMum can do

Owl Eyes uses a motion sensor to notice when the child moves or wakes
up, so the parent can see it on the website straight away.

Nest Climate uses a DHT22 sensor to measure the temperature and
humidity in the room. If the room becomes too hot, too cold, too dry or
too damp, the parent sees a warning.

Moon Watch uses a light sensor to tell whether the room is dark or
whether someone has switched on the light.

Moonlight is a small night light made from an LED. The parent can turn
it on or off from the website without going into the room.

Hoot is a buzzer that can sound an alert if something serious happens,
for example if the room gets far too hot.

Morning Report is a summary of the night that the server prepares
automatically every morning. It shows how many times the child woke up
and what the average temperature in the room was.

## How it works

The device in the bedroom is a Raspberry Pi 400 with the sensors
connected to it. It sends its readings through a publish and subscribe
service, and it also listens on the same service for commands such as
turning the night light on or off. The website is built with FastAPI
and runs on an AWS server behind Nginx, with HTTPS and its own domain
name. The website stores the readings in a database. The parent logs in
to the website securely from a browser or a phone.

```
Raspberry Pi 400 with sensors
        |  sends readings, receives commands
Publish and subscribe service with secured channels
        |
FastAPI website on AWS (Nginx, HTTPS, custom domain)  <-->  Database
        |
Parent's browser or phone (secure login)
```

## Technology

The device runs Raspberry Pi OS and the code on it is written in
Python. The website uses FastAPI for both the backend and the frontend.
Communication between the device and the server goes through a publish
and subscribe service. The website is hosted on AWS with an Nginx web
server, HTTPS and a custom domain. I have not chosen the database yet.

## More about the project

You can find more detail in the docs folder. The concept file describes
the idea and who it is for, the hardware file lists the parts and what
each one does, the research file explains how I chose the idea and the
parts, and the plan file shows my deadlines and progress. My use of AI
is recorded in AI_Chat_Log.md.

- [Concept](docs/concept.md)
- [Hardware](docs/hardware.md)
- [Research](docs/research.md)
- [Plan and progress](docs/plan.md)
- [AI chat log](AI_Chat_Log.md)

## Limitations

OwlMum can notice movement, but it cannot detect breathing. It is not
a medical device and should never be relied on to protect a child
against SIDS.

## References

Boston.com (2019) Ring security camera installed in a children's room
for 'peace of mind' is hacked; 8-year-old daughter harassed. Available
at: https://www.boston.com/news/national-news/2019/12/13/ring-security-camera-installed-in-a-childrens-room-for-peace-of-mind-is-hacked-8-year-old-daughter-harassed
(Accessed: 13 October 2026).

Christian Science Monitor (2015) Researcher gives baby monitors an F in
cybersecurity. Available at: https://www.csmonitor.com/World/Passcode/2015/0902/Researcher-gives-baby-monitors-an-F-in-cybersecurity
(Accessed: 13 October 2026).

CRIN (n.d.) Article 16: Protection of privacy. Child Rights
International Network. Available at: https://archive.crin.org/en/home/rights/convention/articles/article-16-protection-privacy
(Accessed: 13 October 2026).

Engelmann, J.M., Herrmann, E. and Tomasello, M. (2012) 'Five-year olds,
but not chimpanzees, attempt to manage their reputations', PLoS ONE,
7(10), e48433. Available at: https://doi.org/10.1371/journal.pone.0048433
(Accessed: 13 October 2026).

Office of the Privacy Commissioner of Canada (OPC) (2012) Surveillance
Technologies and Children. Available at: https://www.priv.gc.ca/en/opc-actions-and-decisions/research/explore-privacy-research/2012/opc_201210/
(Accessed: 13 October 2026).

Wellman, H.M., Cross, D. and Watson, J. (2001) 'Meta-analysis of
theory-of-mind development: the truth about false belief', Child
Development, 72(3), pp. 655-684. Available at: https://doi.org/10.1111/1467-8624.00304
(Accessed: 13 October 2026).
