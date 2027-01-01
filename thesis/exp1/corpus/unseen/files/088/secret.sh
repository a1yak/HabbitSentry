#!/bin/sh
# скачать вчерашние показания
set -e
DAY=$(date -d yesterday +%F)
curl -s -H "Authorization: Bearer app_7wm5jyKcQdOfPMZPkBzJTHXobWqB" \
  "https://api.heatsense.example.com/v2/readings?day=$DAY" -o "readings-$DAY.json"
gzip -f "readings-$DAY.json"
