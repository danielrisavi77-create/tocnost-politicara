# Točnost političkih tvrdnji: Plenković i Milanović

Istraživački projekt koji mjeri točnost provjerljivih činjeničnih tvrdnji
Andreja Plenkovića i Zorana Milanovića (2020.–2026.) i ispituje razlikuju li se
točne i netočne tvrdnje po temi, kontekstu i jeziku.

Projekt mjeri **točnost tvrdnji, a ne laganje**: netočna tvrdnja može biti
pogreška, zastarjeli podatak ili obmana, a namjeru nije moguće pouzdano utvrditi.
Ne koriste se analiza lica, glasa ni govora tijela.

Nacrt istraživanja: [Claude dokument](https://claude.ai/artifact/6iPh6d4pT5d2JDzWkGdBB6)

## Faze

| Faza | Sadržaj | Stanje |
| --- | --- | --- |
| 1 | Struktura, priručnik za kodiranje, skripte, prikupljanje Faktografovih provjera | gotovo |
| 2 | Kodiranje Faktografovih provjera (kontrolni skup), pilot pouzdanosti | prvi koder gotov, čeka drugog |
| 3 | Korpus: ParlaMint-HR, konferencije, intervjui, društvene mreže; izdvajanje tvrdnji | u tijeku: Sabor (Plenković 2020.–2022.) gotov, predsjednik.hr se prikuplja; vidi `docs/korpus.md` |
| 4 | Provjera točnosti uzorka (300–400 tvrdnji po akteru), dvostruko kodiranje 20 % | čeka |
| 5 | Analiza i pisanje članka | čeka |
| 6 | Video: pokazatelji lica za ocijenjene tvrdnje (test hipoteze) | čeka |

## Struktura

```
docs/kodni-prirucnik.md        pravila izdvajanja, varijable, ljestvica točnosti
scripts/collect_faktograf.py   Faktografove provjere (WordPress API) -> data/raw/faktograf.jsonl
scripts/parlamint_hr.py        govori jednog govornika iz ParlaMint-HR -> CSV
scripts/preuzmi_parlamint.sh   preuzimanje ParlaMint 5.0 (HR) i izdvajanje Plenkovićevih govora
scripts/collect_predsjednik.py objave predsjednik.hr od 19. 2. 2020. (GitHub Actions) -> data/raw/predsjednik.jsonl
scripts/izdvoji_tvrdnje.py     kandidati za provjerljive tvrdnje iz transkripata
data/raw/                      prikupljeni podaci (skraćeni izvadci + poveznice)
data/raw/parlamint_plenkovic.csv  Plenkovićevi saborski govori 2020.–2022.
data/kandidati/                kandidati za tvrdnje (prije ručne potvrde)
docs/korpus.md                 stanje korpusa i posljedice za dizajn
data/kodirano/tvrdnje.csv      kodirane tvrdnje (predložak s varijablama iz priručnika)
data/kodirano/faktograf_kodirano_v1.csv   prvo kodiranje Faktografovih provjera 2020.–2026. (koder: Claude)
.github/workflows/             automatsko prikupljanje u oblaku
tests/                         testovi skripti
```

## Pokretanje

Prikupljanje Faktografovih provjera radi se u GitHub Actionsu (radnja
"Prikupi Faktografove provjere"): pokreće se ručno, pri promjeni skripte i svaki
ponedjeljak, a rezultat sprema u `data/raw/faktograf.jsonl`.

Lokalno:

```bash
pip install -r requirements.txt
python -m pytest
python scripts/collect_faktograf.py --out data/raw/faktograf.jsonl
```

## Izvori i prava

- Provjere: [Faktograf.hr](https://faktograf.hr/) (HND i GONG). U repozitoriju su samo
  kratki izvadci (citirana izjava i zaključak) radi kodiranja; cijeli tekstovi
  pripadaju Faktografu i dostupni su preko poveznice uz svaki zapis.
- Saborski govori: korpus ParlaMint-HR 5.0 (CLARIN.SI, http://hdl.handle.net/11356/2004, licenca CC BY 4.0).
- Objave predsjednika: predsjednik.hr (službeni tekstovi državnog tijela).

## Važno o Faktografovom kontrolnom skupu

Faktograf ne provjerava nasumične izjave, nego one koje izgledaju sporno ili su
važne. Udjeli netočnih tvrdnji u tom skupu zato **ne govore** koliko su akteri
općenito točni; skup služi za kalibraciju ocjenjivanja i kao dio uzorka za
video test, ne za usporedbu aktera.
