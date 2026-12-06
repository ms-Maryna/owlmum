# OwlMum documentation

The documents are numbered in the order I worked on the project.

| Folder | Document | What it covers |
|---|---|---|
| 01-concept | [concept.md](01-concept/concept.md) | The idea, who it is for and the first list of features (October 2026) |
| | [research.md](01-concept/research.md) | Why no camera and no microphone, why ages 3 to 10, how I chose the parts |
| | [plan.md](01-concept/plan.md) | Deadlines and the checklist, with what is done and what is left |
| 02-hardware | [hardware.md](02-hardware/hardware.md) | Every part and how it works |
| | [wiring.md](02-hardware/wiring.md) | Which pin each part uses, and how to test it |
| | [nest-climate.md](02-hardware/nest-climate.md) | Safe temperature and humidity for a child's bedroom |
| | [tests/pir-test.md](02-hardware/tests/pir-test.md) | Testing the motion sensor |
| | [tests/light-test.md](02-hardware/tests/light-test.md) | Testing the light sensor |
| | `fritzing/` | The Fritzing diagram of the circuit |
| 03-universal-design | [universal-design.md](03-universal-design/universal-design.md) | Persona Katie Dunne, the scenario, sketches and the seven principles |
| | [night-light-calibration.md](03-universal-design/night-light-calibration.md) | How OwlMum measures four light levels and learns the night light |
| 04-software | [architecture.md](04-software/architecture.md) | Diagram, MQTT topics, API routes, database tables, how a wake up is counted |
| 05-security | [security.md](05-security/security.md) | Argon2id, JWT, secrets, Mosquitto, and what is still missing |
| 06-deployment | [cloud-deployment.md](06-deployment/cloud-deployment.md) | AWS, Docker Compose, Nginx and Cloudflare, step by step with screenshots |
| | [tls.md](06-deployment/tls.md) | HTTPS to the server and MQTT over TLS with Let's Encrypt |
| 07-development-log | [progress.md](07-development-log/progress.md) | What I did, date by date |
| | [decisions.md](07-development-log/decisions.md) | Every important decision and the reason for it |

Images are kept in an `images` folder next to the document that uses
them.
