# AI chat log

This file records how I used AI tools in OwlMum, as the module asks.
I used AI as a helper and a teacher. I tested every piece of code on my
own Raspberry Pi and server, and I can explain how each part works.

## Tools

| Tool | Used for |
|---|---|
| Claude (Anthropic) | Explaining concepts, helping me write and debug code, reviewing documents, step by step commands for the Pi and the server |
| ChatGPT (OpenAI) | A second opinion on plans and documents |
| AI image and video tools | Editing a picture of my prototype and making the promo video |

## Summary of how I used AI

| Date | What I asked for | What I did with the answer |
|---|---|---|
| October 2026 | Help to set up the Raspberry Pi headless and connect with VS Code Remote SSH | Followed the steps on my Pi and fixed the network problem myself |
| October 2026 | How the PIR sensor, the DHT22 and the phototransistor work | Wired and tested each sensor, wrote the test notes in docs/02-hardware |
| November 2026 | Help with the steps to deploy on AWS with Docker Compose, Mosquitto, Nginx and Cloudflare | Did every step on my server and recorded it with screenshots in docs/06-deployment |
| November 2026 | How to measure four light levels with one sensor and resistors | Built the circuit, tested it and wrote down the results |
| 6 December 2026 | Rebuilding the website in the fastapi_intro structure (routers, schemas, Jinja, Bootstrap, JWT, Argon2id), with email only sign up. The lecturer's fastapi_intro code was the starting point | Tested it on my laptop and on the live server, chose the design, merged it with pull request #1 |
| 6 December 2026 | Explanations of Jinja, Bootstrap and Argon2id with salt | Used them to understand and comment my code |
| 6 December 2026 | Help to test the sensors again, to fix "GPIO busy" and to reorganise the repository and the documents | Ran the tests on my Pi, reviewed and committed the new structure |
| 6 December 2026 | Help with HTTPS, MQTT over TLS and encrypting the server disk | Did every step on my server and in AWS, and checked the result myself |
| 6 December 2026 | The architecture diagram and the wiring diagram | Checked every label against my real setup and corrected the mistakes |
| 7 December 2026 | An old newspaper style for the website, and changes to Settings and the Dashboard after I tested them | Chose the style from sketches, tested every change on my laptop and on the live site, and asked for changes when something did not work as I wanted (no Save button, the wrong card in Motion mode, small chart numbers) |
| December 2026 | Editing a picture of my prototype | Used the edited picture on the website |
| December 2026 | Making the promo video | Gave feedback until it showed OwlMum correctly, and put it on the home page |

## Prompts and answers

Short versions of some of my questions and the main point of each
answer.

**Argon2id and salt (6 December 2026)**

> What is the salt in Argon2id and how is it used? Do I need to make
> the salt myself like with bcrypt?

Answer: the library makes a new random salt for every password and
stores it inside the hash string, so the same password gives a
different hash each time. I do not need `gensalt()`. I checked this by
looking at the hash format and wrote it in the comments in `auth.py`.

**GPIO busy (6 December 2026)**

> The test says GPIO busy. What is wrong?

Answer: I had pressed `Ctrl+Z`, which only pauses the program, so it
still held the pins. `kill %1` stopped it. Now I always stop programs
with `Ctrl+C`.

**Cloudflare Flexible or Full (strict) (6 December 2026)**

> Is Cloudflare Flexible enough, or do I need TLS on my server too?

Answer: with Flexible, the part between Cloudflare and my server is
not encrypted. Full (strict) needs a real certificate on the server and
Cloudflare checks it. I added a Let's Encrypt certificate and switched
to Full (strict).

**Encryption in transit and at rest (6 December 2026)**

> What is the difference between encrypted in transit and encrypted at
> rest? What does the encrypted disk protect on my server?

Answer: in transit means data moving between parts (HTTPS, MQTT over
TLS). At rest means data stored on a disk. The encrypted EBS disk
protects the database, the `.env` files and the certificates if
someone gets the disk or a snapshot. It does not protect the
connections inside the server, so I wrote that down as a known issue.

**Which Raspberry Pi (6 December 2026)**

> The diagram says Raspberry Pi 5. Is that right?

One AI wrote Pi 5 on the diagram. I checked my hardware and my notes:
it is a Raspberry Pi 400, so I corrected it.

## What I learned about using AI

- Never trust one answer. I checked plans from one AI with another one,
  and both of them made mistakes that the other found, for example the
  Raspberry Pi model and "every API route needs a login".
- Always test on the real device. A command only counts when I have
  run it and seen the result on my Pi or my server.
- AI is good at explaining why something works. Asking "why" helped me
  understand the whole path of the data, from the sensor on the Pi to
  MQTT, FastAPI, the database and the website.
- I made the decisions. For example, I chose not to add new features
  two days before the deadline, so the working system stayed stable.
