#!/bin/sh
# Certbot runs this script every time it gets or renews the certificate
# for mqtt.owlmum.online. Mosquitto runs as user 1883 inside Docker and
# cannot read /etc/letsencrypt, so the files are copied next to it.
set -e

DOMAIN=mqtt.owlmum.online
PROJECT=/home/ubuntu/owlmum
TARGET=$PROJECT/mosquitto/certs

mkdir -p "$TARGET"
cp "/etc/letsencrypt/live/$DOMAIN/fullchain.pem" "$TARGET/fullchain.pem"
cp "/etc/letsencrypt/live/$DOMAIN/privkey.pem" "$TARGET/privkey.pem"
chown 1883:1883 "$TARGET/fullchain.pem" "$TARGET/privkey.pem"
chmod 600 "$TARGET/fullchain.pem" "$TARGET/privkey.pem"

cd "$PROJECT"
docker compose restart mosquitto
