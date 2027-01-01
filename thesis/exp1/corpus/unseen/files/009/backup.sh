#!/bin/sh
# fetch yesterday's readings
set -e
DAY=$(date -d yesterday +%F)
curl -s -H "Authorization: Bearer LoX6ZYm6USsMlszsYvH7AmnuNsGtuG5A0zh_Axw" \
  "https://api.geopoint.example.com/v2/readings?day=$DAY" -o "readings-$DAY.json"
gzip -f "readings-$DAY.json"
