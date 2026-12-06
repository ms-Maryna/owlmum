# Research notes

## How I chose the idea

When I was going through the sensors in the parts list, I noticed that
motion, temperature, humidity and light are exactly the things a parent
would want to know about a sleeping child. That is how I came up with
the idea of a monitor for a child's bedroom.

I looked at the devices that are already on the market and saw that
most of them work with a camera. I started to wonder how a child feels
when there is a camera in their room. So I went looking for research on
the age when children understand that someone is watching them.

## What I found about children and being watched

Wellman, Cross and Watson (2001) brought together the results of many
studies on theory of mind. This is the name for a child's understanding
that other people have their own thoughts and beliefs. Their analysis
shows that this understanding appears at around four years old.

Engelmann, Herrmann and Tomasello (2012) played a game with 96 five
year olds. In the game the children could take stickers away from
another child. When another child was watching them, they took stickers
in 4% of cases. When they were alone, they took them in 24% of cases.
Chimpanzees behaved the same way whether anyone was watching or not.
The authors concluded that by the age of five, children already care
about their reputation. In this study the children were watched by
another child, not by a camera. So the idea that a camera can change
how a child behaves is my own conclusion, not something the study
tested directly.

The Office of the Privacy Commissioner of Canada (2012) put together a
review of research on children and surveillance. It says that parental
monitoring is linked with lower trust. Teenagers who were not watched
all the time told their parents more about their lives. Constant
surveillance also gives children fewer chances to become independent.
The review also says that there is still very little research on the
long term effects and on how they depend on age.

Article 16 of the UN Convention on the Rights of the Child gives every
child the right to privacy (CRIN, n.d.).

## What I found about camera security

In 2015 the company Rapid7 tested nine popular video baby monitors and
gave most of them an F for security (Christian Science Monitor, 2015).
In 2019 a stranger hacked into a camera in the bedroom of an eight year
old girl in Mississippi and spoke to her through it (Boston.com, 2019).
After reading these stories I was sure that the safest video is the one
that is never recorded at all.

## Why there is no microphone either

At checkpoint 1 the lecturer asked whether it would be worth adding a
microphone to detect sound. I decided not to, because a microphone in a
child's bedroom raises the same privacy problem as a camera. OwlMum only
uses ambient sensors, which tell the parent what they need to know
without recording the child.

## Why I chose children aged 3 to 10

Babies do not understand what a camera is, so the privacy argument is
weaker for them. From about four years old children understand that
they are being watched, and a lot of families still keep cameras in
their children's rooms at this age. By around ten, most children do not
need night monitoring any more. That is why OwlMum is meant for
children between 3 and 10.

## Why the name OwlMum

A mother owl stays awake at night, sees in the dark and watches over
her nest without disturbing anyone. That picture gave the project its
name. At first I called it OwlNest, but later I changed it to OwlMum
because it makes it clearer who is looking after the child. The name
comes from the mother owl, but any parent can use the app, mum or dad.
I named the features in the same spirit: Owl Eyes, Nest Climate, Moon
Watch, Moonlight and Morning Report.

## How I chose the parts

I used the parts list from the lecturer as my starting point and
checked what was in stock on The Pi Hut on 6 October 2026.

I did not need the Raspberry Pi 5 starter kit because I already have a
Raspberry Pi 400. It has the same GPIO header as a Pi 4, so all the
sensors connect in the same way.

The PS1240 piezo buzzer from the list was sold out, so I got the Mini
5V Buzzer instead. Later I decided not to use the buzzer in OwlMum,
because any sound in the child's bedroom would wake the child. Parents
get their warnings on the website instead.

There were two motion sensors on the list. The Mini PIR had sold out,
so I chose the PIR Motion Sensor Module HC-SR501. It also lets me
adjust the sensitivity and the delay.

For light I took the phototransistor from the list. Nearly all the
other light sensors in the shop connect through Qwiic, STEMMA or Grove
connectors and cost more.

I added the T-Cobbler Plus because the GPIO pins on the Pi 400 are at
the back of the keyboard. With the ribbon cable, all the pins come
neatly onto the breadboard and every one of them is labelled. The
assembled version already comes with the cable, so there is nothing to
solder.

## How I ordered

When I placed my order, The Pi Hut had stopped sending parcels to the
EU for a while because of new customs rules, so I could not order to
an Irish address. On the lecturer's advice I signed up with OOHPod and
used the OOHPod parcel locker in Jonesborough, Northern Ireland, as my
delivery address. This counted as a UK delivery, so there were no
customs charges. The parcel arrived at the locker on 9 October 2026,
and I sent the access code to the lecturer so he could collect it.

## Safe temperature and humidity

I found the recommended limits for the bedroom. They are explained in
[nest-climate.md](../02-hardware/nest-climate.md).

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