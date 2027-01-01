#!/bin/sh
# fetch yesterday's readings
set -e
DAY=$(date -d yesterday +%F)
curl -s -H "Authorization: Bearer app_fK63idXkdhRhmbTap1r0pZj53m3in28DM51Q" \
  "https://api.heatsense.example.com/v2/readings?day=$DAY" -o "readings-$DAY.json"
gzip -f "readings-$DAY.json"
