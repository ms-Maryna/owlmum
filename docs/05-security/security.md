# Security

OwlMum watches a child's bedroom, so security and privacy were part of
the design from the start, not something added at the end. This page
lists what I did, why, and what is still missing.

## Privacy by design

- **No camera and no microphone.** OwlMum only collects what a parent
  needs: wake ups, temperature, humidity and light level. There is no
  video or audio that could ever be leaked. The research behind this is
  in [research.md](../01-concept/research.md).
- **Email only sign up.** Following my lecturer's advice, a parent signs
  up with an email and a password only. There is no username to choose
  and no full name to fill in. The database keeps a random internal
  username, which the parent never sees. This keeps the personal data to the minimum, which
  is the GDPR idea of data minimisation.
- **Delete my account.** A parent can delete the account, and the
  device connection, readings, wake ups and profile photo are deleted
  with it.

## Passwords: Argon2id

Passwords are hashed with `PasswordHash.recommended()` from the `pwdlib`
library, in `server/auth.py`. This uses Argon2id, the winner of the
Password Hashing Competition (2015) and the algorithm recommended in
RFC 9106 (2021).

- A new random salt is created for every password automatically and is
  stored inside the hash, for example
  `$argon2id$v=19$m=65536,t=3,p=4$<salt>$<hash>`.
- `m=65536` means every guess needs 64 MB of memory, which makes it
  slow and expensive to crack with graphics cards.
- The same password gives a different hash every time, so two users
  with the same password cannot be spotted in the database.

In earlier modules I used bcrypt with `gensalt()` and passwords turned
into bytes with `b"..."`. Argon2id does the salt for me and is the
newer recommendation.

## Login and access to the API

- Logging in returns a JWT token signed with `SECRET_KEY` (HS256). It
  expires after 60 minutes.
- Every API route needs the token, except sign up and log in. Without a
  token the API answers `401 Not authenticated`.
- A user can only read or change their own data. Changing another
  user's profile answers `403`.
- A device that already belongs to someone else cannot be connected to
  a second account.
- The automatic API documentation (`/docs` and `/openapi.json`) is
  turned off, so it does not show the API to strangers.
- Forms use `POST`, so a password can never appear in the address bar.

## Uploads

Profile photos are limited to 2 MB. The server checks the first bytes
of the file to make sure it really is a JPG or a PNG, and saves it with
a random file name, so a user cannot choose the file name.

## Secrets

- All passwords and keys live in `.env` files on the server and on the
  Pi. `.gitignore` keeps `.env`, the database, the Mosquitto password
  file, profile photos, `pi_passwd.txt` and key files (`*.pem`) out of
  git.
- `SECRET_KEY` is a random value made with `openssl rand -hex 32` on
  the server. Only `.env.example` files with placeholder values are in
  git.
- `config.py` reads secrets as `SecretStr`, so they are not printed by
  accident in logs.

## No default settings

- Mosquitto has `allow_anonymous false`. Every client needs a username
  and a password.
- The access control list lets the Pi write only to
  `sensors/owlmum/status` and read only `commands/owlmum/#`. The server
  reads readings and writes only commands.
- The FastAPI container is bound to `127.0.0.1:8000`, so only Nginx on
  the same server can reach it. Port 8000 is not open to the internet.
- Mosquitto's plain port 1883 is not published to the internet. The Pi
  can only use the encrypted port 8883.
- SSH uses a key pair only. `sudo sshd -T` shows
  `passwordauthentication no`, so a password cannot be guessed.
- The GitHub deploy key on the server is read only.

## Encryption on the way

- **Browser to server:** HTTPS all the way. Nginx has a Let's Encrypt
  certificate and Cloudflare is set to Full (strict), so Cloudflare
  checks the certificate of my server. Cloudflare redirects HTTP to
  HTTPS and accepts only TLS 1.2 or newer.
- **Raspberry Pi to Mosquitto:** MQTT over TLS on port 8883 with a Let's
  Encrypt certificate for `mqtt.owlmum.online`. The Pi checks the
  certificate. Port 1883 is used only inside Docker and is not open to
  the internet.
- Both certificates renew automatically with Certbot. The private keys
  are not in git.

The steps are in [tls.md](../06-deployment/tls.md).

Two connections stay inside the server and are not encrypted:

- **Nginx to FastAPI:** plain HTTP on `127.0.0.1:8000`, the loopback
  address of the same machine.
- **FastAPI to Mosquitto:** MQTT on port 1883 in the private Docker
  network.

These connections are restricted to the local server and the Docker
network. They are not open to the internet, but a compromised host or
container could still see this internal traffic. Nginx ending TLS and
passing plain HTTP to the app on the same machine is the usual way to
run a reverse proxy.

## Encryption at rest

- **The server disk is encrypted.** The EBS root volume uses AES-256
  with the AWS managed KMS key `aws/ebs`. It holds Ubuntu, the Docker
  volumes with the SQLite database and profile photos, the certificates
  and the `.env` files. The disk was first created without encryption,
  so on 6 December 2026 I turned on EBS encryption by default, took a
  snapshot, and used **Replace root volume** to swap in an encrypted
  copy. The instance kept its ID and Elastic IP. I then deleted the old
  unencrypted disk and snapshot, and kept one encrypted snapshot as a
  backup.
- **Passwords** are stored only as Argon2id hashes.
- **Secrets** are in `.env` files on the server and the Pi, never in
  git.
- **The database has no network port.** SQLite is a file inside a
  Docker volume, so only the web app can open it.

## How I checked it

| Check | Result |
|---|---|
| API without a token: `/api/user/me`, `/api/reading`, `/api/device/live` | `401` for all three |
| `sudo sshd -T` on the server | `passwordauthentication no` |
| `openssl s_client -connect mqtt.owlmum.online:8883` | `Verify return code: 0 (ok)`, TLSv1.3 |
| `sudo certbot renew --dry-run` | Both certificates renewed |
| Raspberry Pi on port 8883 | `Connected to mqtt.owlmum.online: Success` |
| EC2 Volumes page | Root volume `Encrypted` |
| `git ls-files` searched for `.env`, `.pem`, `.db`, `passwd` | Nothing found |

The API without a token, opened in a private browser window:

<img src="images/api-reading-401.png" alt="/api/reading answers Not authenticated" width="340">
<img src="images/api-device-live-401.png" alt="/api/device/live answers Not authenticated" width="340">

## What is still missing

I am honest about these gaps, because they are the next steps:

- `mqtt.owlmum.online` is a DNS only record, so it shows the server's IP
  address. Cloudflare's free plan does not pass MQTT traffic. The server
  is protected by the security group, TLS, passwords and the ACL.
- SSH is open to any address, protected by a key pair. It could be
  limited to my own IP address, but my address changes between home and
  college.
- HSTS is not turned on yet (see [tls.md](../06-deployment/tls.md)).
- The two connections inside the server are not encrypted (see
  above). TLS could be added there too.
- EBS encryption protects the server disk only. The Raspberry Pi's SD
  card is not encrypted, so `device/.env` with the device's MQTT
  password is readable by anyone with the card. The ACL limits what
  that password can do to the Pi's own topics.
- The JWT token is kept in the browser's localStorage, which is how the
  lecturer's example works. An HttpOnly cookie would be safer against
  cross site scripting.
- There is no limit on how many times someone can try to log in.
