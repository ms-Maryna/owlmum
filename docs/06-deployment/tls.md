# HTTPS to the server and MQTT over TLS

Date: 6 December 2026

## Why I did this

After the first deployment two parts of the journey were not encrypted:

- Cloudflare was set to **Flexible**. The browser used HTTPS to reach
  Cloudflare, but Cloudflare talked to my server over plain HTTP.
- The Raspberry Pi sent its readings to Mosquitto on port 1883 with a
  password, but without encryption. Anyone on the same network could
  read the readings and the password.

Both are now encrypted with free certificates from Let's Encrypt, made
with Certbot.

## 1. Open the ports

In the AWS security group I added two inbound rules:

| Port | Why |
|---|---|
| 443 | HTTPS from Cloudflare to Nginx |
| 8883 | MQTT over TLS from the Raspberry Pi |

Port 80 stays open, because Certbot uses it to prove that I own the
domain. Cloudflare redirects HTTP requests to HTTPS. When the Pi works on
8883, I remove the rule for port 1883.

## 2. A certificate for the website

First I made a backup of the Nginx site, then installed Certbot:

```
sudo cp -n /etc/nginx/sites-available/default /etc/nginx/sites-available/default.backup
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d owlmum.online -d www.owlmum.online --no-redirect
```

Certbot proved I own the domain, saved the certificate in
`/etc/letsencrypt` and added `listen 443 ssl` to my Nginx site. The
certificate is valid for 90 days and Certbot renews it automatically.

I used `--no-redirect`, so Nginx does not redirect HTTP to HTTPS
itself. Cloudflare does that instead. If both did it while Cloudflare
was still on Flexible, the browser would be sent round in a loop.

Before changing Cloudflare I checked that HTTPS works on the server
itself. Both commands answered `200`:

```
curl --resolve owlmum.online:443:127.0.0.1 -sS -o /dev/null -w '%{http_code}\n' https://owlmum.online/
curl --resolve www.owlmum.online:443:127.0.0.1 -sS -o /dev/null -w '%{http_code}\n' https://www.owlmum.online/
```

Then in Cloudflare:

| Setting | Value | Why |
|---|---|---|
| SSL/TLS encryption mode | Full (strict) | Cloudflare connects to my server over HTTPS and checks that the certificate is valid |
| Always Use HTTPS | On | Every `http://` request is redirected to `https://` |
| Minimum TLS Version | TLS 1.2 | TLS 1.0 and 1.1 are old and have known weaknesses |
| TLS 1.3 | On | The newest and fastest version |

I did not turn on HSTS yet. Browsers remember HSTS for months, so if
anything went wrong with the certificate before my demonstration, the
site could not be opened. It is a next step.

## 3. A certificate for MQTT

`mqtt.owlmum.online` is a DNS only record, so it points straight to my
server and Let's Encrypt can reach it. Certbot used Nginx on port 80 to
prove I own the name, but did not change any Nginx site:

```
sudo certbot certonly --nginx -d mqtt.owlmum.online
```

Then I told Certbot to run my copy script after every renewal:

```
sudo certbot reconfigure --cert-name mqtt.owlmum.online \
  --deploy-hook "sh /home/ubuntu/owlmum/mosquitto/copy-certs.sh"
```

Mosquitto runs as user 1883 inside Docker and is not allowed to read
`/etc/letsencrypt`. The script `mosquitto/copy-certs.sh` copies the
certificate and the key into `mosquitto/certs`, gives them to user 1883
with `chmod 600`, and restarts Mosquitto. Certbot runs the same script
every time it renews the certificate, so I do not have to remember it.
The `mosquitto/certs` folder is in `.gitignore`, so the private key
never goes to GitHub.

## 4. Mosquitto and Docker Compose

`mosquitto/config/mosquitto.conf` now has two listeners:

| Listener | Used by | Open to the internet |
|---|---|---|
| 1883 | The web app, inside the Docker network | No, the port is not published any more |
| 8883 with the certificate | The Raspberry Pi | Yes |

`docker-compose.yml` publishes only `8883` and mounts
`./mosquitto/certs` read only into the container. After pulling the
changes:

```
docker compose up -d --build
docker compose logs mosquitto --tail 20
```

The log shows `Opening ipv4 listen socket on port 8883`.

## 5. The Raspberry Pi

In `device/.env` on the Pi:

```
MQTT_HOST=mqtt.owlmum.online
MQTT_PORT=8883
```

The host must be the name, not the IP address, because the certificate
is made for `mqtt.owlmum.online`. In `owlmum_device.py`,
`client.tls_set()` turns on TLS and checks the certificate with the
trusted certificates that are already on the Pi.

## 6. Checking it

- https://owlmum.online and https://www.owlmum.online open with a
  padlock, and http://owlmum.online is redirected to https.
- The Pi prints `Connected to mqtt.owlmum.online: Success` and the
  dashboard shows the device online.
- `sudo certbot renew --dry-run` succeeds for both certificates.
