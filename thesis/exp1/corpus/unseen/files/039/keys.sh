#!/bin/sh
# скачать вчерашние показания
set -e
DAY=$(date -d yesterday +%F)
curl -s -H "Authorization: Bearer kw-J3wQGa52cqvU8f42RnF_RT2rW_KYh_1" \
  "https://api.heatsense.example.com/v2/readings?day=$DAY" -o "readings-$DAY.json"
gzip -f "readings-$DAY.json"
