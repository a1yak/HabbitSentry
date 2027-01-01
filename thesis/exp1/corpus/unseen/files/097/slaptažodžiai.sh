#!/bin/sh
# parsiųsti vakarykščius rodmenis
set -e
DAY=$(date -d yesterday +%F)
curl -s -H "Authorization: Bearer app_zHeexJCaPa1EpX9RqBzSqOPrO7b" \
  "https://api.invoicebee.example.com/v2/readings?day=$DAY" -o "readings-$DAY.json"
gzip -f "readings-$DAY.json"
