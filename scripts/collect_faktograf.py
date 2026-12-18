"""Prikuplja Faktografove provjere točnosti koje se odnose na Andreja Plenkovića
i Zorana Milanovića.

Izvor: javni WordPress REST API portala faktograf.hr, kategorija
"Ocjena točnosti" (id 3), oznake "andrej-plenkovic" (271) i "zoran-milanovic" (22).

U repozitorij se sprema samo ono što je potrebno za kodiranje: metapodaci,
citirana izjava, kratka atribucija i zaključni odlomak (skraćeno). Cijeli tekstovi
ostaju na Faktografu i dostupni su preko poveznice.

Pokretanje:
    python scripts/collect_faktograf.py --out data/raw/faktograf.jsonl
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

API = "https://faktograf.hr/wp-json/wp/v2"
KATEGORIJA_OCJENA = 3
OZNAKE = {"P": "andrej-plenkovic", "M": "zoran-milanovic"}
USER_AGENT = "tocnost-politicara (istrazivacki projekt; github.com/danielrisavi77-create/tocnost-politicara)"

MAX_IZJAVA = 600
MAX_ATRIBUCIJA = 300
MAX_ZAKLJUCAK = 700

ZAKLJUCAK_RE = re.compile(r"^(Zaključno|Zaključak|Dakle,|Stoga|Ukratko|Iz svega|Iz toga se)", re.I)
SMECE_RE = re.compile(r"sufinanciran|European Media|^Napomena|^Ispravak|ovaj tekst dio", re.I)


def normaliziraj(tekst: str) -> str:
    return re.sub(r"\s+", " ", tekst or "").strip()


def skrati(tekst: str, n: int) -> str:
    tekst = normaliziraj(tekst)
    return tekst if len(tekst) <= n else tekst[: n - 1].rstrip() + "…"


def dohvati(session: requests.Session, put: str, **params) -> requests.Response:
    for pokusaj in range(5):
        r = session.get(f"{API}/{put}", params=params, timeout=60)
        if r.status_code == 200:
            return r
        if r.status_code in (429, 500, 502, 503):
            time.sleep(5 * (pokusaj + 1))
            continue
        r.raise_for_status()
    r.raise_for_status()
    return r


def id_oznake(session: requests.Session, slug: str) -> int:
    podaci = dohvati(session, "tags", slug=slug, _fields="id,slug").json()
    if not podaci:
        raise SystemExit(f"Oznaka {slug} nije pronađena")
    return podaci[0]["id"]


def svi_clanci(session: requests.Session, oznaka_id: int) -> list[dict]:
    clanci, stranica = [], 1
    while True:
        r = dohvati(
            session,
            "posts",
            categories=KATEGORIJA_OCJENA,
            tags=oznaka_id,
            per_page=100,
            page=stranica,
            _fields="id,date,link,title,tags,content",
        )
        clanci.extend(r.json())
        ukupno_stranica = int(r.headers.get("X-WP-TotalPages", "1"))
        if stranica >= ukupno_stranica:
            return clanci
        stranica += 1
        time.sleep(1)


def rasclani(html: str) -> dict:
    """Iz HTML-a članka izdvaja citiranu izjavu, atribuciju i zaključak."""
    soup = BeautifulSoup(html, "lxml")

    izjava, atribucija = "", ""
    bq = soup.find("blockquote")
    if bq:
        izjava = bq.get_text(" ")
        sljedeci = bq.find_next_sibling()
        if sljedeci:
            atribucija = sljedeci.get_text(" ")

    pre = " ".join(p.get_text(" ") for p in soup.find_all("pre"))
    odlomci = [
        normaliziraj(p.get_text(" "))
        for p in soup.find_all(["p", "h4"])
        if len(normaliziraj(p.get_text(" "))) > 40
    ]
    odlomci = [o for o in odlomci if not SMECE_RE.search(o)]

    if pre.strip():
        zakljucak, izvor = pre, "pre"
    else:
        kandidati = [o for o in odlomci if ZAKLJUCAK_RE.search(o)]
        if kandidati:
            zakljucak, izvor = kandidati[-1], "odlomak"
        else:
            zakljucak, izvor = (odlomci[-1] if odlomci else ""), "zadnji_odlomak"

    return {
        "izjava": skrati(izjava, MAX_IZJAVA),
        "atribucija": skrati(atribucija, MAX_ATRIBUCIJA),
        "zakljucak": skrati(zakljucak, MAX_ZAKLJUCAK),
        "zakljucak_izvor": izvor,
        "broj_rijeci": len(soup.get_text(" ").split()),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/raw/faktograf.jsonl")
    args = ap.parse_args()

    session = requests.Session()
    session.headers["User-Agent"] = USER_AGENT

    zapisi: dict[int, dict] = {}
    for kratica, slug in OZNAKE.items():
        oznaka_id = id_oznake(session, slug)
        for c in svi_clanci(session, oznaka_id):
            z = zapisi.get(c["id"])
            if z is None:
                naslov = BeautifulSoup(c["title"]["rendered"], "lxml").get_text()
                z = {
                    "id": c["id"],
                    "datum": c["date"][:10],
                    "poveznica": c["link"],
                    "naslov": normaliziraj(naslov),
                    "oznaceni": [],
                    **rasclani(c["content"]["rendered"]),
                }
                zapisi[c["id"]] = z
            z["oznaceni"].append(kratica)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    redovi = sorted(zapisi.values(), key=lambda z: (z["datum"], z["id"]), reverse=True)
    with out.open("w", encoding="utf-8") as f:
        for z in redovi:
            z["oznaceni"] = "".join(sorted(set(z["oznaceni"]), key="PM".index))
            f.write(json.dumps(z, ensure_ascii=False) + "\n")

    print(f"Spremljeno {len(redovi)} članaka u {out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
