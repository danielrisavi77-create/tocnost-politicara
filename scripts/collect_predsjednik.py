"""Prikuplja objave Ureda predsjednika RH (predsjednik.hr) od 19. 2. 2020.,
kad je Zoran Milanović stupio na dužnost.

Svrha: Milanović kao predsjednik ne govori u Saboru, pa ParlaMint za njega ne daje
ništa. Njegove provjerljive tvrdnje treba tražiti u izjavama za medije, govorima i
priopćenjima, a predsjednik.hr je službeni izvor za njih.

Izvor: WordPress REST API (stranica je WordPress s WPML-om). Prikupljaju se sve
vrste objava koje API izlaže (vijesti, govori, najave), samo hrvatska inačica.
Službeni tekstovi državnih tijela nisu predmet autorskog prava (ZAPSP, čl. 8),
pa se sprema cijeli tekst, potreban za izdvajanje tvrdnji.

Ako API nije dostupan, skripta u zapisnik upisuje što je probala i završava s
greškom, da se vidi koji put treba dalje (npr. sitemap).

Pokretanje (iz GitHub Actionsa; iz oblaka Claudea stranica je blokirana):
    python scripts/collect_predsjednik.py --out data/raw/predsjednik.jsonl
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

BAZA = "https://www.predsjednik.hr"
API = f"{BAZA}/wp-json/wp/v2"
OD = "2020-02-19T00:00:00"
USER_AGENT = "tocnost-politicara (istrazivacki projekt; github.com/danielrisavi77-create/tocnost-politicara)"
# Vrste objava koje nisu sadržaj (izbornici, predlošci, mediji).
PRESKOCI_VRSTE = {"attachment", "nav_menu_item", "wp_block", "wp_template", "wp_template_part",
                  "wp_navigation", "wp_global_styles", "wp_font_family", "wp_font_face", "page"}
# Riječi po kojima se razlikuje izravni govor od izvještaja o aktivnosti.
IZJAVA_RE = re.compile(r"\b(izjav\w*|govor\w*|obraćanj\w*|intervju\w*|konferencij\w*|poruk\w*)\b", re.I)


def normaliziraj(tekst: str) -> str:
    return re.sub(r"\s+", " ", tekst or "").strip()


def html_u_tekst(html: str) -> str:
    soup = BeautifulSoup(html or "", "lxml")
    for t in soup(["script", "style", "figure", "iframe"]):
        t.decompose()
    odlomci = [normaliziraj(p.get_text(" ")) for p in soup.find_all(["p", "h2", "h3", "h4", "li", "blockquote"])]
    odlomci = [o for o in odlomci if o]
    return "\n".join(odlomci) if odlomci else normaliziraj(soup.get_text(" "))


def citati(tekst: str) -> list[str]:
    """Dijelovi teksta u hrvatskim navodnicima „…“ ili "…" – kandidati za izravne izjave."""
    nadjeni = re.findall(r"„([^“”\"]{20,})[“”\"]", tekst) + re.findall(r"\"([^\"]{20,})\"", tekst)
    return [normaliziraj(c) for c in nadjeni]


def dohvati(session: requests.Session, url: str, zapisnik: list[str], **params) -> requests.Response | None:
    for pokusaj in range(5):
        try:
            r = session.get(url, params=params, timeout=60)
        except requests.RequestException as e:
            zapisnik.append(f"{url} {params} -> {type(e).__name__}: {e}")
            time.sleep(5 * (pokusaj + 1))
            continue
        if r.status_code == 200:
            return r
        zapisnik.append(f"{url} {params} -> HTTP {r.status_code}")
        if r.status_code in (429, 500, 502, 503, 504):
            time.sleep(5 * (pokusaj + 1))
            continue
        return None
    return None


def vrste_objava(session: requests.Session, zapisnik: list[str]) -> list[tuple[str, str]]:
    """(rest_base, naziv) za svaku javnu vrstu objave."""
    r = dohvati(session, f"{API}/types", zapisnik)
    if r is None:
        return []
    vrste = []
    for kljuc, v in r.json().items():
        if kljuc in PRESKOCI_VRSTE or not v.get("rest_base"):
            continue
        vrste.append((v["rest_base"], v.get("name", kljuc)))
    zapisnik.append("Vrste: " + ", ".join(f"{b} ({n})" for b, n in vrste))
    return vrste


def sve_objave(session: requests.Session, rest_base: str, zapisnik: list[str]) -> list[dict]:
    objave, stranica = [], 1
    while True:
        r = dohvati(session, f"{API}/{rest_base}", zapisnik, after=OD, per_page=100, page=stranica,
                    orderby="date", order="asc", _fields="id,date,link,title,content,type")
        if r is None:
            break
        objave.extend(r.json())
        ukupno = int(r.headers.get("X-WP-TotalPages", "1"))
        if stranica >= ukupno:
            break
        stranica += 1
        time.sleep(1)
    zapisnik.append(f"{rest_base}: {len(objave)} objava")
    return objave


def zapis(o: dict) -> dict:
    naslov = normaliziraj(BeautifulSoup(o["title"]["rendered"], "lxml").get_text())
    tekst = html_u_tekst(o["content"]["rendered"])
    put = o["link"].replace(BAZA, "")
    return {
        "id": o["id"],
        "datum": o["date"][:10],
        "vrsta": o.get("type", ""),
        "rubrika": put.strip("/").split("/")[0] if put.strip("/") else "",
        "poveznica": o["link"],
        "naslov": naslov,
        "izravni_govor": bool(IZJAVA_RE.search(naslov)),
        "citati": citati(tekst),
        "broj_rijeci": len(tekst.split()),
        "tekst": tekst,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/raw/predsjednik.jsonl")
    ap.add_argument("--zapisnik", default="data/raw/predsjednik_zapisnik.log")
    args = ap.parse_args()

    session = requests.Session()
    session.headers["User-Agent"] = USER_AGENT
    zapisnik: list[str] = []

    vrste = vrste_objava(session, zapisnik) or [("posts", "posts")]
    zapisi: dict[int, dict] = {}
    for rest_base, _ in vrste:
        for o in sve_objave(session, rest_base, zapisnik):
            if "/en/" in o.get("link", ""):
                continue
            zapisi[o["id"]] = zapis(o)

    Path(args.zapisnik).parent.mkdir(parents=True, exist_ok=True)
    Path(args.zapisnik).write_text("\n".join(zapisnik) + "\n", encoding="utf-8")
    print("\n".join(zapisnik), file=sys.stderr)

    if not zapisi:
        print("Nijedna objava nije prikupljena; vidi zapisnik.", file=sys.stderr)
        return 1

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        for z in sorted(zapisi.values(), key=lambda z: (z["datum"], z["id"])):
            f.write(json.dumps(z, ensure_ascii=False) + "\n")
    print(f"Spremljeno {len(zapisi)} objava u {out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
