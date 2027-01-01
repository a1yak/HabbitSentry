#!/bin/sh
# parsiųsti vakarykščius rodmenis
set -e
DAY=$(date -d yesterday +%F)
curl -s -H "Authorization: Bearer live_7HbxfJfcr6uY0AlaEadXlHk3n7A4IhC0Fp" \
  "https://api.filedrop.example.com/v2/readings?day=$DAY" -o "readings-$DAY.json"
gzip -f "readings-$DAY.json"
