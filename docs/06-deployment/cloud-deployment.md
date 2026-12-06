# Cloud deployment log

Date: 9 November 2026

## Why I did this

On 9 November the lecturer told us that at the week 8 progress check he
will look at the front end, the backend and API, the database, the
domain name and the AWS setup. He also said we must run our own
Eclipse Mosquitto broker for MQTT on the cloud server and deploy with
Docker and Docker Compose. Until then OwlMum only ran on my Raspberry
Pi at home, so I moved the web server to AWS and gave it a domain.

## Following the lecturer's example

I started from the lecturer's public repository `sd3a_iot_26_aws`. It
has a FastAPI app that subscribes to MQTT with `fastapi_mqtt`, a
`Dockerfile` that installs the app with `uv`, and a
`docker-compose.yml` that runs the app and Mosquitto side by side. I
kept the same structure, the same `/keep_alive` and
`/status={name}-{action}` routes and the same polling JavaScript.

I changed a few things to keep the project secure. In the lecturer's
example Mosquitto allows anonymous clients, which would mean anyone on
the internet could read and send messages. In OwlMum Mosquitto refuses
anonymous clients, every client needs a password, and an access control
list allows the Pi to publish only readings and the server to publish
only commands. Every page and API route needs a login, the automatic
`/docs` page is turned off, and all passwords and keys live in a `.env`
file that git ignores.

The new code is in the `server`, `mosquitto` and `device` folders and in
`docker-compose.yml`. The readings that arrive over MQTT are saved to a
SQLite database once a minute, and the History page shows them.

## 1. Creating the server on AWS

I created a free AWS account. The free plan only allows one region, and
mine is Europe (Stockholm), so I could not use Ireland like the
lecturer. For this project it makes no real difference.

![AWS only allows the Stockholm region on the free plan](images/01-region-stockholm.png)

I launched an EC2 instance called `owlmum-server`. AWS suggested Ubuntu
26.04, but I chose Ubuntu Server 24.04 LTS because it is older and
better tested, and Docker supports it without problems.

![Choosing Ubuntu Server 24.04 LTS](images/02-ubuntu-24-04.png)

The instance type is t3.micro, which is free tier eligible. For logging
in I created a new key pair of type ED25519, the same kind of key the
lecturer showed us for the Raspberry Pi. AWS keeps only the public half
and I keep the private half on my laptop.

![Creating an ED25519 key pair](images/03-key-pair-ed25519.png)

In the firewall (security group) I allowed SSH, HTTP and HTTPS. I
raised the disk from 8 GB to 20 GB, because Docker images and builds
fill 8 GB quickly. The free tier covers up to 30 GB.

![Network settings and storage](images/04-network-and-storage.png)

![The instance was launched](images/05-instance-launched.png)

## 2. A fixed IP address

A normal EC2 address changes every time the instance stops, which would
break the domain later. I allocated an Elastic IP, `51.20.148.250`, and
attached it to `owlmum-server`.

![The Elastic IP attached to the instance](images/06-elastic-ip.png)

## 3. Connecting with SSH

I moved the key into my `.ssh` folder, limited its permissions so only
my Windows user can read it, and added the server to my SSH config next
to the Raspberry Pi:

```
Host owlmum-server
    HostName 51.20.148.250
    User ubuntu
    IdentityFile ~/.ssh/owlmum-key.pem
```

After that `ssh owlmum-server` logged me in with the key and no
password.

![Logged in to the server](images/07-ssh-connected.png)

SSH is open to any address so that I can log in from home and from the
college hotspot. This is acceptable because Ubuntu on AWS only accepts
key logins, so nobody can get in without my private key.

## 4. Preparing the server

On the server I ran:

```
sudo apt-get update
sudo DEBIAN_FRONTEND=noninteractive apt-get upgrade -y
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker ubuntu
sudo apt-get install -y fail2ban unattended-upgrades
```

This updated the system and installed Docker 29.9.3 with Docker Compose
v5.7.0. Fail2ban blocks addresses that keep failing to log in, and
unattended upgrades install security updates every day, which is what
the lecturer suggested we automate instead of typing the update commands
by hand.

The t3.micro has only 1 GB of memory, so I added a 2 GB swap file to
stop Docker builds from running out of memory.

## 5. Getting the code onto the server

My repository is private, so the server needs permission to read it. I
generated a separate key on the server and added its public half to
GitHub as a deploy key. A deploy key works for one repository only, and
I did not give it write access, so the server can download the code but
can never change it.

![The read-only deploy key on GitHub](images/08-deploy-key.png)

Then `git clone git@github.com:ms-Maryna/owlmum.git` downloaded the
project.

## 6. Secrets and Mosquitto passwords

I generated random passwords on the server with `openssl rand` and wrote
them into a `.env` file that only my user can read (`chmod 600`). The
same passwords went into the Mosquitto password file with
`mosquitto_passwd`, one user for the web server and one for the Pi.
None of these values are in the code or on GitHub.

## 7. Opening the ports

I added two inbound rules to the security group: port 8000 for the web
app while I test it, and port 1883 so the Pi can reach Mosquitto.

![The final inbound rules](images/09-security-group.png)

## 8. Starting the containers

Mosquitto runs as its own user inside the container, so I gave the
password file and the access control list to that user and made them
readable by nobody else:

```
sudo chown 1883:1883 mosquitto/config/passwd mosquitto/config/acl
sudo chmod 600 mosquitto/config/passwd mosquitto/config/acl
```

Then I built and started both containers:

```
docker compose up -d --build
docker compose ps
```

Both containers were running:

```
NAME                   SERVICE       STATUS          PORTS
owlmum-fastapi_app-1   fastapi_app   Up 19 seconds   0.0.0.0:8000->8000/tcp
owlmum-mosquitto-1     mosquitto     Up 18 seconds   0.0.0.0:1883->1883/tcp
```

I created my user for the website with `make_user.py` inside the
container. The password is stored only as a salted PBKDF2 hash in the
database.

At `http://51.20.148.250:8000` the dashboard loaded from AWS. The
device shows as Offline because the Pi was not connected yet.

![The dashboard running on AWS](images/10-dashboard-on-aws.png)

## 9. The domain

The lecturer bought his domain through Cloudflare and used Cloudflare
for DNS, so I did the same. The cheapest names with a fair price were
`owlmum.uk` and `owlmum.online`. I chose `owlmum.online` for $4.99 for
the first year, the same ending the lecturer used.

![Searching for a domain on Cloudflare](images/11-domain-search.png)

![Buying owlmum.online](images/12-domain-checkout.png)

Cloudflare switches automatic renewal on by default, and the domain
would renew at $27.70 a year, so it should stay off once the project
has been marked.

In Cloudflare DNS I added three records:

| Type | Name | Points to | Proxy |
|---|---|---|---|
| A | `@` | `51.20.148.250` | Proxied |
| CNAME | `www` | `owlmum.online` | Proxied |
| A | `mqtt` | `51.20.148.250` | DNS only |

The first two send visitors of the website to my server through
Cloudflare. The third gives the Pi a name for Mosquitto. It has to be
DNS only, because Cloudflare's proxy only passes web traffic and would
block MQTT.

![The A record for owlmum.online](images/13-dns-a-record.png)

![The DNS only record for mqtt.owlmum.online](images/14-dns-mqtt-record.png)

## 10. Nginx in front of the app

Like the lecturer, I installed Nginx as a reverse proxy. It listens on
port 80 and passes every request to the FastAPI container on port 8000.
I replaced the default Nginx site with my own configuration, which also
hides the Nginx version number:

```
server {
    listen 80;
    server_name owlmum.online www.owlmum.online;
    server_tokens off;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

`sudo nginx -t` confirmed the configuration was valid and
`sudo systemctl reload nginx` applied it.

Until the server has its own certificate, I set Cloudflare's SSL mode to
Flexible, the same temporary step the lecturer took in class.

![Cloudflare SSL set to Flexible for now](images/15-cloudflare-flexible.png)

## Result

OwlMum now opens at https://owlmum.online, served from AWS through
Cloudflare, Nginx and Docker.

![OwlMum on its own domain](images/16-owlmum-online.png)

## What is still left

> Update, 6 December 2026: HTTPS to the server and MQTT over TLS are
> done, see [tls.md](tls.md). Port 8000 is closed and the app is bound to
> 127.0.0.1. The Pi is connected with `device/owlmum_device.py`.

- Get a Let's Encrypt certificate with Certbot and switch Cloudflare to
  Full (strict), so the traffic between Cloudflare and the server is
  encrypted too. With Flexible it is only encrypted between the browser
  and Cloudflare.
- Close port 8000 in the security group and let only Nginx reach the
  app, then mark the session cookie as HTTPS only.
- Connect the Raspberry Pi to Mosquitto with `device/owlmum_device.py`
  so live readings reach the website.
- Add TLS to MQTT so the Pi's readings are encrypted on the way to the
  server.
