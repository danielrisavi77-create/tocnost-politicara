"""Izdvaja govore jednog govornika iz korpusa ParlaMint-HR (tekstualna inačica).

ParlaMint u tekstualnoj inačici za svaku sjednicu ima par datoteka:
    <ID>.txt        – svaki redak: ID_iskaza <TAB> tekst
    <ID>-meta.tsv   – metapodaci po iskazu (stupci uključuju ID i Speaker_name)

Korpus: ParlaMint 5.0, http://hdl.handle.net/11356/2004, datoteka ParlaMint-HR.tgz
(~400 MB, CC BY 4.0). Preuzima ga scripts/preuzmi_parlamint.sh. Hrvatski dio
pokriva 2003. – 15. srpnja 2022.; govori nakon toga nisu u korpusu.

Datum: jedna datoteka = jedan dan zasjedanja; dan izlaganja je datum iz naziva
datoteke (u TEI-u <date ana="#parla.sitting">). Stupac Sitting u TSV-u NIJE dan
izlaganja: za sve iskaze jednog zasjedanja nosi isti kasniji datum, pa se ne koristi.

Pokretanje:
    python scripts/parlamint_hr.py --korpus putanja/do/ParlaMint-HR.txt \
        --govornik "Plenković, Andrej" --od 2020-01-01 --out data/raw/parlamint_plenkovic.csv
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

DATUM_RE = re.compile(r"(\d{4}-\d{2}-\d{2})")


def ucitaj_tekst(putanja: Path) -> dict[str, str]:
    iskazi = {}
    with putanja.open(encoding="utf-8") as f:
        for redak in f:
            if "\t" in redak:
                uid, tekst = redak.rstrip("\n").split("\t", 1)
                iskazi[uid] = tekst
    return iskazi


def odgovara_govorniku(ime: str, trazeno: str) -> bool:
    """Usporedba bez obzira na redoslijed imena i prezimena i interpunkciju."""
    def kljuc(s: str) -> set[str]:
        return {d for d in re.split(r"[\s,]+", s.lower()) if d}
    return kljuc(trazeno) <= kljuc(ime)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--korpus", required=True, type=Path)
    ap.add_argument("--govornik", required=True)
    ap.add_argument("--od", default="2020-01-01")
    ap.add_argument("--do", dest="do_", default="2099-12-31")
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    meta_datoteke = sorted(args.korpus.rglob("*-meta.tsv"))
    if not meta_datoteke:
        print(f"U {args.korpus} nema *-meta.tsv datoteka", file=sys.stderr)
        return 1

    args.out.parent.mkdir(parents=True, exist_ok=True)
    broj = 0
    with args.out.open("w", encoding="utf-8", newline="") as izlaz:
        w = csv.writer(izlaz)
        w.writerow(["iskaz_id", "datum", "sjednica", "zasjedanje", "govornik",
                    "uloga", "ministar", "tema", "broj_rijeci", "tekst"])
        for meta in meta_datoteke:
            m = DATUM_RE.search(meta.name)
            datum = m.group(1) if m else ""
            if datum and not (args.od <= datum <= args.do_):
                continue
            txt = meta.with_name(meta.name.replace("-meta.tsv", ".txt"))
            if not txt.exists():
                continue
            iskazi = None
            with meta.open(encoding="utf-8") as f:
                for red in csv.DictReader(f, delimiter="\t"):
                    ime = red.get("Speaker_name", "")
                    if not odgovara_govorniku(ime, args.govornik):
                        continue
                    if iskazi is None:
                        iskazi = ucitaj_tekst(txt)
                    uid = red.get("ID") or red.get("Utterance_ID", "")
                    tekst = iskazi.get(uid, "")
                    w.writerow([uid, datum, meta.name.replace("-meta.tsv", ""), red.get("Meeting", ""), ime,
                                red.get("Speaker_role", ""), red.get("Speaker_minister", ""),
                                red.get("Topic", ""), len(tekst.split()), tekst])
                    broj += 1

    print(f"Spremljeno {broj} iskaza u {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
