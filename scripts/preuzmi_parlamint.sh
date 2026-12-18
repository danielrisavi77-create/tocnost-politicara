#!/usr/bin/env bash
# Preuzima ParlaMint 5.0 (HR, tekstualna inačica) i izdvaja Plenkovićeve govore 2020.–2022.
# Korpus: http://hdl.handle.net/11356/2004 (CC BY 4.0). Arhiva (~400 MB) se ne sprema u repozitorij.
set -euo pipefail
MAPA="${1:-/tmp/parlamint}"
URL="https://www.clarin.si/repository/xmlui/bitstream/handle/11356/2004/ParlaMint-HR.tgz"
MD5_OCEKIVANI="b852098ae5c2561aef1de43f44e09a77"

mkdir -p "$MAPA"
[ -f "$MAPA/ParlaMint-HR.tgz" ] || curl -fL -o "$MAPA/ParlaMint-HR.tgz" "$URL"
[ -z "$MD5_OCEKIVANI" ] || echo "$MD5_OCEKIVANI  $MAPA/ParlaMint-HR.tgz" | md5sum -c -
# 2019. jer sjednica započeta krajem godine može imati dane u 2020.
tar xzf "$MAPA/ParlaMint-HR.tgz" -C "$MAPA" --wildcards \
  'ParlaMint-HR.txt/2019/*' 'ParlaMint-HR.txt/2020/*' 'ParlaMint-HR.txt/2021/*' 'ParlaMint-HR.txt/2022/*'

python scripts/parlamint_hr.py --korpus "$MAPA/ParlaMint-HR.txt" \
  --govornik "Plenković, Andrej" --od 2020-01-01 --out data/raw/parlamint_plenkovic.csv
python scripts/izdvoji_tvrdnje.py --ulaz data/raw/parlamint_plenkovic.csv \
  --out data/kandidati/plenkovic_sabor.csv --akter Plenković --kontekst Sabor
