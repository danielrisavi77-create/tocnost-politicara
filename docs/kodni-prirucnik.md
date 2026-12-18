# Priručnik za kodiranje i ocjenjivanje tvrdnji

Verzija 0.2 · 18. prosinca 2026.

Priručnik se primjenjuje jednako na obojicu aktera. Mijenja se samo prije punog
ocjenjivanja, nakon pilota; svaka promjena upisuje se u dnevnik promjena na kraju
dokumenta.

## 1. Jedinica analize

Jedinica je **jedna provjerljiva činjenična tvrdnja**: iskaz o stanju svijeta
koji se može usporediti s javno dostupnim podacima ili dokumentima.

Rečenica s dvije neovisne tvrdnje kodira se kao dvije tvrdnje.

## 2. Što jest, a što nije tvrdnja

| Uključuje se | Isključuje se |
| --- | --- |
| Brojke i statistike ("nezaposlenost je 5 %") | Mišljenja i vrijednosni sudovi ("to je loša politika") |
| Usporedbe ("najniža stopa u EU") | Obećanja i planovi ("povećat ćemo plaće") |
| Povijesne tvrdnje ("PDV je uveden 2013.") | Predviđanja ("inflacija će pasti") |
| Pravne tvrdnje ("Ustav propisuje …") | Pitanja i retorička pitanja |
| Tvrdnje o vlastitim postupcima ili postupcima drugih ("nikad nisam tražio …") | Pretpostavke i hipotetske izjave ("da smo mi bili na vlasti …") |

Granični slučajevi:

- **Tvrdnja o namjeri drugih** ("oporba to radi da sruši Vladu") isključuje se, jer se namjera ne može provjeriti.
- **Implicitna tvrdnja** uključuje se samo ako je smisao nedvosmislen i koder je može zapisati jednom rečenicom.
- **Citat tuđe tvrdnje** koji akter ponavlja kao istinit pripisuje se akteru.

## 3. Varijable

| Varijabla | Vrijednosti | Napomena |
| --- | --- | --- |
| `tvrdnja_id` | jedinstveni ID | |
| `akter` | `P` (Plenković), `M` (Milanović) | Tko je tvrdnju **izrekao**, ne o kome se govori |
| `datum` | GGGG-MM-DD | Datum izjave, ne članka |
| `kontekst` | `sabor`, `konferencija`, `intervju`, `mreze`, `kampanja`, `ostalo` | |
| `izborno_razdoblje` | `da`, `ne` | Da = 60 dana prije parlamentarnih, predsjedničkih ili EU izbora |
| `tema` | vidi 3.1 | Jedna glavna tema |
| `vrsta` | `statisticka`, `povijesna`, `pravna`, `o_protivniku`, `o_vlastitim_rezultatima`, `ostalo` | |
| `izvor_naveden` | `da`, `ne` | Je li akter u izjavi naveo izvor podatka |
| `tvrdnja` | tekst | Parafraza ili citat, najviše dvije rečenice |
| `ocjena` | vidi 4. | |
| `izvor_provjere` | URL | Glavni dokaz za ocjenu |
| `faktograf_id` | ID ili prazno | Ako je tvrdnju ocijenio i Faktograf |
| `koder` | inicijali | |
| `napomena` | tekst | Nesigurnost, granični slučaj |

### 3.1 Teme

`gospodarstvo`, `cijene_inflacija`, `javne_financije`, `rad_place`,
`demografija_iseljavanje`, `socijalna_politika`, `zdravstvo`, `obrazovanje`, `pravosudje_korupcija`,
`ustav_institucije`, `vanjska_politika`, `obrana`, `izbori_stranke`,
`povijest`, `okolis_energija`, `ostalo`.

## 4. Ljestvica točnosti

Ocjenjuje se prema podacima dostupnima **u trenutku izjave**.

| Ocjena | Kod | Pravilo | Faktograf |
| --- | --- | --- | --- |
| Točno | 5 | Tvrdnja odgovara podacima; razlike su unutar zaokruživanja | Fakt |
| Uglavnom točno | 4 | Manja nepreciznost (npr. krivo razdoblje, brojka ±10 %) bez promjene smisla | Tri kvarta fakta |
| Poluistina | 3 | Podatak je točan, ali odabran ili uokviren tako da stvara pogrešan dojam; ili je točan samo jedan od dva dijela tvrdnje | Polufakt |
| Uglavnom netočno | 2 | Bitno odstupanje; postoji zrno istine | Ni pola fakta |
| Netočno | 1 | Tvrdnja je u suprotnosti s podacima | Ni F od fakta |
| Ne može se provjeriti | 0 | Nema javnih podataka ili su izvori proturječni | — |

Pravila odlučivanja:

1. Prvo se utvrdi je li **središnji** dio tvrdnje točan. Ako nije, ocjena je 1 ili 2.
2. Ako je središnji dio točan, pita se stvara li tvrdnja pogrešan dojam. Ako da, ocjena je 3.
3. Između 4 i 5 odlučuje veličina nepreciznosti, ne namjera.
4. Ocjena se nikad ne opisuje riječima "laž" ili "lagao".

## 5. Kodiranje Faktografovih provjera (kontrolni skup)

Faktograf od 2020. uglavnom ne objavljuje ocjenu na ljestvici, nego zaključni
odlomak. Postupak:

1. Iz `data/raw/faktograf.jsonl` uzima se članak.
2. Utvrdi se **čiju** tvrdnju članak provjerava. Ako tvrdnju nije izrekao P ili M (npr. članak provjerava tvrdnju trećeg o njima), red se označi `akter = drugi` i isključuje iz analize točnosti.
3. Iz zaključka se izvede ocjena prema poglavlju 4. Ako zaključak nije jednoznačan, koder čita cijeli članak.
4. Članci koji ne provjeravaju konkretnu tvrdnju (analize, pregledi mandata) označavaju se `vrsta_clanka = analiza` i isključuju.
5. Članci koji provjeravaju više tvrdnji (npr. sučeljavanja) razlažu se na tvrdnje.

## 6. Pouzdanost

- Dva kodera neovisno kodiraju slučajni uzorak od 20 % tvrdnji.
- Slaganje za ocjenu: ponderirani Cohenov κ (kvadratni ponderi); cilj κ ≥ 0,70.
- Slaganje za akter, temu i kontekst: Cohenov κ; cilj ≥ 0,80.
- Neslaganja se rješavaju raspravom; ishod se upisuje u `napomena`.

## Dnevnik promjena

- 0.1 (2026-12-18): prva verzija.
- 0.2 (2026-12-18): dodana tema `socijalna_politika`; dodana vrijednost `vrsta_clanka` (`provjera`, `analiza`, `drugi_akter`, `nejasno`). Kod Faktografovih provjera `datum` je zasad datum članka, a ne izjave; ispravlja se pri čitanju cijelog članka.
