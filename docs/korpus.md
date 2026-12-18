# Tekstualni korpus (faza 3)

## Stanje (18. 12. 2026.)

| Izvor | Akter | Razdoblje | Opseg | Datoteka |
| --- | --- | --- | --- | --- |
| ParlaMint-HR 5.0 (Sabor) | Plenković | 15. 1. 2020. – 14. 7. 2022. | 785 iskaza, 30 saborskih dana, ~213 000 riječi | `data/raw/parlamint_plenkovic.csv` |
| ParlaMint-HR 5.0 (Sabor) | Milanović | — | 0 | — |
| predsjednik.hr | Milanović | 19. 2. 2020. – 18. 12. 2026. | 3 401 objava (2 451 vijesti i govora, ~913 000 riječi); 5 561 citat | `data/raw/predsjednik.jsonl`, `data/raw/predsjednik_citati.csv` |

Kandidati za provjerljive tvrdnje (pravila iz `izdvoji_tvrdnje.py`):
`data/kandidati/plenkovic_sabor.csv`, 1 872 kandidata od 8 336 rečenica.
Kandidate još treba ručno potvrditi prema priručniku; dio s jedinim signalom
"brojka" (oko 850) sadrži mnogo godina i rednih brojeva, pa je tu preciznost niska.

Za Milanovića: `data/kandidati/milanovic_predsjednik.csv`, 1 446 kandidata od
16 261 rečenice iz citata (2020: 127, 2021: 306, 2022: 258, 2023: 196, 2024: 248,
2025: 157, 2026: 154). Jedinica su citati u navodnicima iz izvještaja Ureda;
citat se odbacuje ako mu neposredno prethodi glagol govorenja u ženskom rodu
(17 takvih). Oznaka `izravni_govor` po naslovu je nepouzdana i ne koristi se.

## Što se iz ovoga vidi za dizajn

1. **Izvori nisu simetrični.** Milanović je od 19. 2. 2020. predsjednik i ne govori
   u Saboru, pa saborski korpus postoji samo za Plenkovića. Usporedba "Sabor prema
   Saboru" nije moguća. Za usporedbu treba isti *tip* nastupa kod obojice:
   izjave za medije (oba ih daju gotovo svakodnevno) i intervjui. Saborski govori
   ostaju Plenkovićev dodatni kontekst i kontrolna varijabla, ne osnova usporedbe.
2. **ParlaMint-HR završava 15. 7. 2022.** Za Sabor od jeseni 2022. do 2026. treba
   vlastito prikupljanje fonograma s edoc.sabor.hr (isti izvor iz kojeg je nastao
   ParlaMint-HR).
3. **Odabir citata nije neutralan.** Citate na predsjednik.hr bira Milanovićev
   ured, pa su vjerojatno pristrani prema izjavama koje ured želi istaknuti, a
   saborski transkripti su potpuni. Pravedan par Milanovićevim citatima su
   Plenkovićeve izjave koje objavljuje Vlada (vlada.gov.hr), gdje je pristranost
   istog tipa. To treba navesti u članku kao ograničenje i kontrolirati izvorom.
4. **Datumi.** U ParlaMintu je dan izlaganja datum iz naziva datoteke. TSV stupac
   `Sitting` nosi datum kraja zasjedanja i nije upotrebljiv za traženje snimke.

## Sljedeći koraci

- **Prvo:** za Plenkovića isti tip izvora kao kod Milanovića: izjave i konferencije s vlada.gov.hr (stranica je
  dostupna iz oblaka).
- Fonogrami Sabora 2022.–2026. (edoc.sabor.hr).
- Na uzorku od 200 kandidata izmjeriti preciznost pravila i suziti signal "brojka".
