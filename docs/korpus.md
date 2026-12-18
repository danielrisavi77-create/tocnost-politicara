# Tekstualni korpus (faza 3)

## Stanje (18. 12. 2026.)

| Izvor | Akter | Razdoblje | Opseg | Datoteka |
| --- | --- | --- | --- | --- |
| ParlaMint-HR 5.0 (Sabor) | Plenković | 15. 1. 2020. – 14. 7. 2022. | 785 iskaza, 30 saborskih dana, ~213 000 riječi | `data/raw/parlamint_plenkovic.csv` |
| ParlaMint-HR 5.0 (Sabor) | Milanović | — | 0 | — |
| predsjednik.hr | Milanović | od 19. 2. 2020. | prikuplja se u GitHub Actionsu | `data/raw/predsjednik.jsonl` |

Kandidati za provjerljive tvrdnje (pravila iz `izdvoji_tvrdnje.py`):
`data/kandidati/plenkovic_sabor.csv`, 1 872 kandidata od 8 336 rečenica.
Kandidate još treba ručno potvrditi prema priručniku; dio s jedinim signalom
"brojka" (oko 850) sadrži mnogo godina i rednih brojeva, pa je tu preciznost niska.

## Što se iz ovoga vidi za dizajn

1. **Izvori nisu simetrični.** Milanović je od 19. 2. 2020. predsjednik i ne govori
   u Saboru, pa saborski korpus postoji samo za Plenkovića. Usporedba "Sabor prema
   Saboru" nije moguća. Za usporedbu treba isti *tip* nastupa kod obojice:
   izjave za medije (oba ih daju gotovo svakodnevno) i intervjui. Saborski govori
   ostaju Plenkovićev dodatni kontekst i kontrolna varijabla, ne osnova usporedbe.
2. **ParlaMint-HR završava 15. 7. 2022.** Za Sabor od jeseni 2022. do 2026. treba
   vlastito prikupljanje fonograma s edoc.sabor.hr (isti izvor iz kojeg je nastao
   ParlaMint-HR).
3. **Datumi.** U ParlaMintu je dan izlaganja datum iz naziva datoteke. TSV stupac
   `Sitting` nosi datum kraja zasjedanja i nije upotrebljiv za traženje snimke.

## Sljedeći koraci

- Pokrenuti radnju "Prikupi objave predsjednika" i pregledati zapisnik
  (`data/raw/predsjednik_zapisnik.log`): koje vrste objava postoje i koliko je
  izravnih izjava, a koliko izvještaja u trećem licu.
- Za Plenkovića isti tip izvora: izjave i konferencije s vlada.gov.hr (stranica je
  dostupna iz oblaka).
- Fonogrami Sabora 2022.–2026. (edoc.sabor.hr).
- Na uzorku od 200 kandidata izmjeriti preciznost pravila i suziti signal "brojka".
