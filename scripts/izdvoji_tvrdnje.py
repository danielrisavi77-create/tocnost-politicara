"""Izdvaja kandidate za provjerljive činjenične tvrdnje iz transkripata.

Prvi, pravilima vođen korak: rečenica je kandidat ako sadrži brojku, postotak,
iznos, godinu ili izraz usporedbe ("najviše", "više nego", "rast" ...), a nije
pitanje. Kandidate zatim ljudski koder potvrđuje ili odbacuje prema
priručniku (docs/kodni-prirucnik.md, poglavlje 2). Preciznost i odziv ovog
koraka mjere se na ručno označenom uzorku.

Pokretanje:
    python scripts/izdvoji_tvrdnje.py --ulaz data/raw/parlamint_plenkovic.csv \
        --out data/kandidati/plenkovic_sabor.csv --akter Plenković --kontekst Sabor
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

KRATICE = r"\b(?:npr|tzv|tj|sl|god|mil|mlrd|br|čl|st|prof|dr|mr|sc|itd|odn)\."

BROJKA = re.compile(r"\d")
POSTOTAK = re.compile(r"(\bposto\b|\bpostot\w*|%)", re.I)
IZNOS = re.compile(r"\b(eura?|kuna|milijun\w*|milijard\w*|tisuć\w*|BDP\w*)\b", re.I)
USPOREDBA = re.compile(
    r"\b(najviš\w*|najniž\w*|najveć\w*|najmanj\w*|više nego|manje nego|prvi put|nikad(a)?|"
    r"rekordn\w*|rast\w*|pad\w*|porast\w*|smanj\w*|povećan\w*|udvostru\w*|prepolov\w*)\b",
    re.I,
)
ISKLJUCI = re.compile(r"^\s*(hvala|poštovan\w*|zahvaljujem)\b", re.I)


def podijeli_na_recenice(tekst: str) -> list[str]:
    tekst = re.sub(r"\s+", " ", tekst).strip()
    dijelovi = re.split(r"(?<=[.!?…])\s+(?=[A-ZČĆŽŠĐ„\"“])", tekst)
    # spoji dijelove koji su razdvojeni nakon kratice (npr. "tzv. Mreža")
    recenice: list[str] = []
    for d in dijelovi:
        if recenice and re.search(KRATICE + r"$", recenice[-1], re.I):
            recenice[-1] += " " + d
        else:
            recenice.append(d)
    return [r for r in recenice if r]


def signali(recenica: str) -> list[str]:
    s = []
    if BROJKA.search(recenica):
        s.append("brojka")
    if POSTOTAK.search(recenica):
        s.append("postotak")
    if IZNOS.search(recenica):
        s.append("iznos")
    if USPOREDBA.search(recenica):
        s.append("usporedba")
    return s


def je_kandidat(recenica: str) -> tuple[bool, list[str]]:
    r = recenica.strip()
    if len(r.split()) < 6 or r.endswith("?") or ISKLJUCI.search(r):
        return False, []
    s = signali(r)
    # sama usporedba bez brojke vrijedi samo uz jaku riječ (npr. "najviše", "rekordno")
    if s == ["usporedba"] and not re.search(r"\bnaj\w+|rekordn|prvi put|nikad", r, re.I):
        return False, s
    return bool(s), s


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ulaz", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--akter", required=True)
    ap.add_argument("--kontekst", required=True)
    ap.add_argument("--stupac-teksta", default="tekst")
    ap.add_argument("--stupac-id", default="iskaz_id")
    args = ap.parse_args()

    args.out.parent.mkdir(parents=True, exist_ok=True)
    n_ulaz = n_izlaz = 0
    with args.ulaz.open(encoding="utf-8") as f, args.out.open("w", encoding="utf-8", newline="") as g:
        r = csv.DictReader(f)
        w = csv.writer(g)
        w.writerow(["kandidat_id", "izvor_id", "datum", "akter", "kontekst", "recenica", "signali"])
        for red in r:
            for i, rec in enumerate(podijeli_na_recenice(red[args.stupac_teksta])):
                n_ulaz += 1
                ok, s = je_kandidat(rec)
                if ok:
                    izvor = red.get(args.stupac_id, "")
                    w.writerow([f"{izvor}#{i}", izvor, red.get("datum", ""), args.akter, args.kontekst, rec, ";".join(s)])
                    n_izlaz += 1

    print(f"{n_izlaz} kandidata od {n_ulaz} rečenica", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
