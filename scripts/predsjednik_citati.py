"""Iz objava predsjednik.hr izdvaja citate (tekst u navodnicima) kao Milanovićeve
izravne izjave, u obliku koji prima izdvoji_tvrdnje.py.

Objave su izvještaji Ureda u trećem licu; Milanovićeve riječi u njima su u
navodnicima. Citat se ne pripisuje Milanoviću ako se u 200 znakova prije njega
spominje druga osoba kao govornik (npr. "rekla je premijerka"), što je gruba
zaštita – potvrda ostaje na ljudskom koderu.

Pokretanje:
    python scripts/predsjednik_citati.py --ulaz data/raw/predsjednik.jsonl \
        --out data/raw/predsjednik_citati.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

VRSTE = {"news", "statements"}
# Glagoli govorenja u ženskom rodu ili s imenom drugog govornika prije citata.
DRUGI_GOVORNIK = re.compile(r"\b(rekla|izjavila|kazala|poručila|naglasila|istaknula)\b", re.I)


def citati_s_kontekstom(tekst: str) -> list[tuple[str, str]]:
    out = []
    for m in re.finditer(r"„([^“”\"]{20,})[“”\"]", tekst):
        out.append((m.group(1).strip(), tekst[max(0, m.start() - 200):m.start()]))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ulaz", default="data/raw/predsjednik.jsonl", type=Path)
    ap.add_argument("--out", default="data/raw/predsjednik_citati.csv", type=Path)
    args = ap.parse_args()

    broj, preskoceno = 0, 0
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.ulaz.open(encoding="utf-8") as f, args.out.open("w", encoding="utf-8", newline="") as izlaz:
        w = csv.writer(izlaz)
        w.writerow(["citat_id", "datum", "objava_id", "poveznica", "naslov", "tekst"])
        for red in f:
            o = json.loads(red)
            if o.get("vrsta") not in VRSTE:
                continue
            for i, (citat, prije) in enumerate(citati_s_kontekstom(o.get("tekst", ""))):
                if DRUGI_GOVORNIK.search(prije[-80:]):
                    preskoceno += 1
                    continue
                w.writerow([f"PR{o['id']}#{i}", o["datum"], o["id"], o["poveznica"], o["naslov"], citat])
                broj += 1
    print(f"Spremljeno {broj} citata u {args.out} (preskočeno {preskoceno} s drugim govornikom)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
