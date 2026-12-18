"""Prvo kodiranje Faktografovih provjera 2020.–2026. (koder: Claude, AI).

Kodirano iz naslova, citiranih izjava i rečenica s ocjenom u svakom članku
(vidi docs/kodni-prirucnik.md, poglavlje 5). Zapisi s vrsta_clanka = "nejasno"
traže čitanje cijelog članka. Ovo je PRVI koder; drugi, ljudski koder kodira
neovisno, a slaganje se mjeri prema poglavlju 6 priručnika.

Pokretanje:
    python scripts/kodiranje_faktograf_v1.py
"""
import csv
import json
from datetime import date, timedelta
from pathlib import Path

# Dani izbora (parlamentarni, predsjednički, EU), za izborno razdoblje od 60 dana
IZBORI = ["2019-12-22", "2020-01-05", "2020-07-05", "2024-04-17", "2024-06-09", "2024-12-29", "2025-01-12"]

# (faktograf_id, akter, ocjena, tema, vrsta, kontekst, tvrdnja, vrsta_clanka, napomena)
# akter: P, M ili "drugi"; ocjena: 1–5, 0 = ne može se provjeriti, "" = nije ocijenjeno
K = [
    (107006, "drugi", "", "povijest", "", "intervju", "Tvrdnju o spomen-ploči iznio je M. Barać", "drugi_akter", ""),
    (105882, "P", 3, "socijalna_politika", "o_vlastitim_rezultatima", "sabor", "Teška deprivacija pala s 8,4 % na 2 %; siromaštvo smanjeno u svim regijama", "provjera", "Polazna brojka 7,3 % (ne 8,4 %); opća stopa siromaštva ista kao 2016."),
    (105286, "P", 4, "ustav_institucije", "pravna", "sabor", "Voda je već zaštićena Ustavom", "provjera", "Zaštita se spominje, ali ne pravo na vodu"),
    (105227, "M", 2, "gospodarstvo", "statisticka", "intervju", "Hrvatska i Srbija u 10 godina imale isti rast od oko 2,5 %", "provjera", "Rast je bio 3,4 %; 2,5 % odgovara razdoblju od 14 godina"),
    (103069, "P", 1, "okolis_energija", "o_protivniku", "sabor", "Projekta plavih vrećica u Zagrebu više nema", "provjera", ""),
    (101621, "P", 3, "okolis_energija", "o_vlastitim_rezultatima", "ostalo", "Vlada je riješila problem varaždinskih bala", "provjera", "Faktograf: izjava i točna i netočna"),
    (100078, "M", 1, "obrana", "pravna", "konferencija", "Vojska ne može na mimohod u Parizu bez suglasnosti predsjednika", "provjera", ""),
    (100078, "P", 5, "obrana", "pravna", "konferencija", "Odluku o protokolarnim putovanjima vojske donosi ministar obrane", "provjera", "Ista provjera, druga tvrdnja"),
    (96161, "P", 5, "vanjska_politika", "pravna", "konferencija", "Hrvatska ima sporazum o vojnoj suradnji sa Srbijom", "provjera", ""),
    (96161, "M", 5, "vanjska_politika", "pravna", "konferencija", "Hrvatska ima ratificiran sporazum o vojnoj suradnji sa Srbijom iz 2010.", "provjera", ""),
    (94544, "drugi", "", "povijest", "", "", "Tvrdnje Orešković i Benčić", "drugi_akter", ""),
    (93468, "P", 2, "ustav_institucije", "pravna", "konferencija", "U uvjetovanju izbora sudaca nema ničeg protuustavnog ni trgovine", "provjera", "Djelomično vrijednosni sud; stručnjaci: nije u skladu s Ustavom"),
    (92607, "P", 1, "ustav_institucije", "pravna", "konferencija", "Referendum o donesenom zakonu nije moguć", "provjera", ""),
    (89081, "P", "", "zdravstvo", "", "", "Reforme zdravstva bile su prave", "analiza", "Vrijednosni sud"),
    (79366, "P", 1, "rad_place", "povijesna", "konferencija", "Samo tri sindikata nisu potpisala; 2011.–2015. nije bilo štrajkova", "provjera", "Nisu potpisala četiri; štrajkovi 2012. i 2015."),
    (75648, "P", 3, "izbori_stranke", "o_protivniku", "konferencija", "Milanović HDZ-u nije čestitao 2016., 2020. ni 2024.", "provjera", "Za 2020. netočno: čestitao je"),
    (75352, "drugi", "", "izbori_stranke", "", "", "Tvrdnja N. Mažara", "drugi_akter", ""),
    (75223, "M", 3, "vanjska_politika", "pravna", "kampanja", "Afganistan legitiman zbog VS UN-a, Ukrajina nije", "provjera", "Sučeljavanje; Faktograf: manipulativno. Ostale tvrdnje iz sučeljavanja treba razložiti"),
    (75223, "M", 2, "obrazovanje", "o_protivniku", "kampanja", "Primorac napredovao kao ministar (s netočnim podacima)", "provjera", "Teza točna, ilustracija netočna"),
    (75085, "P", 5, "izbori_stranke", "statisticka", "konferencija", "Glasovi desnice disperzirani, više od 20 bodova otišlo drugim kandidatima", "provjera", "Usporedba s medijima nije ocijenjena (vrijednosni sud)"),
    (74464, "drugi", "", "izbori_stranke", "", "", "Tvrdnja o stanu Milanovića (HDZ)", "drugi_akter", ""),
    (73667, "P", 1, "demografija_iseljavanje", "statisticka", "sabor", "Vratilo se 17.000 iz Irske; iz Njemačke više povratnika nego odlazaka", "provjera", "Faktograf: manipulacija podacima"),
    (73671, "drugi", "", "ustav_institucije", "", "", "Tvrdnja N. Grmoje", "drugi_akter", ""),
    (70841, "drugi", "", "ostalo", "", "", "Tvrdnja S. Sladoljeva", "drugi_akter", ""),
    (69408, "M", "", "obrana", "", "", "Uloga predsjednika u vojnom roku", "analiza", "Različita tumačenja"),
    (69052, "P", 3, "demografija_iseljavanje", "statisticka", "intervju", "Hrvatska nije iznimka; iseljavanje kao i druge nove članice", "provjera", "Hrvatska najgora po iseljavanju nakon ulaska u EU; provjeriti cijeli članak"),
    (66975, "drugi", "", "ustav_institucije", "", "", "Tvrdnja Kukavice; analiza", "drugi_akter", ""),
    (66795, "drugi", "", "ostalo", "", "", "Tvrdnja G. Jandrokovića", "drugi_akter", ""),
    (64543, "P", "", "izbori_stranke", "", "", "Logično je da vodi listu za EP", "analiza", "Vrijednosni sud"),
    (64541, "P", 1, "obrana", "o_protivniku", "konferencija", "Milanović nije dao suglasnost za Rafale i kršio Ustav", "provjera", "Suglasnost nije bila potrebna"),
    (64246, "drugi", "", "izbori_stranke", "", "", "Tvrdnja S. Mlinarića", "drugi_akter", ""),
    (64154, "drugi", "", "izbori_stranke", "", "", "Tvrdnja D. Orešković (točna)", "drugi_akter", ""),
    (62717, "M", 1, "ustav_institucije", "pravna", "konferencija", "Ovo je ustavna kriza, čisti puč", "provjera", "Pravna kvalifikacija"),
    (62717, "P", 1, "ustav_institucije", "pravna", "konferencija", "Ovo je mini državni udar", "provjera", "Pravna kvalifikacija"),
    (62556, "M", 1, "javne_financije", "statisticka", "kampanja", "Hrvatska je predzadnja po iskorištenosti EU fondova", "provjera", "Iskorištenost 99 %"),
    (62513, "drugi", "", "ustav_institucije", "", "", "Tvrdnja M. Kasapović", "drugi_akter", ""),
    (62147, "P", 3, "izbori_stranke", "statisticka", "konferencija", "HDZ ima 19 zastupnica, koliko i oporbeni klubovi zajedno", "provjera", "Selektivan odabir klubova"),
    (61263, "P", 1, "izbori_stranke", "o_protivniku", "konferencija", "Na prosvjedu je bila samo jedna hrvatska zastava", "provjera", "Ocjena 'radikalna ljevica' nije kodirana (vrijednosni sud)"),
    (60966, "M", 2, "ustav_institucije", "povijesna", "intervju", "Implicitno: nikad nije tražio izvanrednu sjednicu Sabora", "provjera", "Tražio je, na pritisak oporbe"),
    (60947, "M", "", "pravosudje_korupcija", "", "", "Sigurnosna provjera Turudića", "analiza", ""),
    (60311, "P", "", "pravosudje_korupcija", "", "", "Europsko zakonodavstvo i curenje informacija", "analiza", ""),
    (58613, "P", 5, "vanjska_politika", "statisticka", "konferencija", "Macron je promijenio 67 ministara", "provjera", "Potvrdilo francusko veleposlanstvo"),
    (58443, "P", "", "pravosudje_korupcija", "", "", "Afera Mreža nema veze s HDZ-om", "analiza", "Tumačenje"),
    (56303, "P", 3, "zdravstvo", "o_vlastitim_rezultatima", "sabor", "Broj liječnika +20 %, medicinskih sestara +12,7 %", "provjera", "Rast točan, ali zamijenio brojke i zamagljuje stanje"),
    (56482, "P", 4, "rad_place", "o_vlastitim_rezultatima", "sabor", "Plaće rasle iznad Programa Vlade; kupovna moć porasla", "provjera", "Faktograf: uglavnom točno"),
    (56170, "P", 4, "gospodarstvo", "statisticka", "konferencija", "Turistička sezona rekordna, prihodi puno veći nego 2019.", "provjera", "Provjeriti dio o Mediteranu"),
    (55353, "M", 1, "okolis_energija", "o_vlastitim_rezultatima", "konferencija", "LNG terminal je projekt moje vlade", "provjera", ""),
    (53657, "drugi", "", "pravosudje_korupcija", "", "", "Tvrdnja V. Škare Ožbolt (točna)", "drugi_akter", ""),
    (52379, "P", 1, "rad_place", "povijesna", "konferencija", "Nikad se nije dogodilo povećanje plaće za 400 eura odjednom", "provjera", "Sucima dogovoreno"),
    (51436, "P", 0, "izbori_stranke", "ostalo", "intervju", "Izborne jedinice izradili stručnjaci ministarstva, ne stranka", "provjera", "Ministarstvo nije odgovorilo tko"),
    (50653, "P", "", "javne_financije", "", "", "Porezna izmjena nema predizbornu dimenziju", "analiza", "Vrijednosni sud; netočne teze nisu pojedinačno navedene"),
    (49380, "P", 4, "pravosudje_korupcija", "statisticka", "konferencija", "Fitch: dobra ocjena, uključujući korupciju", "provjera", "Provjeriti detalje"),
    (49250, "drugi", "", "ustav_institucije", "", "", "Tvrdnja G. Jandrokovića", "drugi_akter", ""),
    (48524, "P", 1, "socijalna_politika", "o_protivniku", "konferencija", "Oporba je prije tri mjeseca bila protiv zakona o potporama", "provjera", ""),
    (48321, "drugi", "", "javne_financije", "", "", "Tvrdnja B. Jurićev Martinčev", "drugi_akter", ""),
    (47860, "P", "", "pravosudje_korupcija", "", "", "DORH ima dovoljno sredstava", "analiza", "Bez jasne ocjene"),
    (47060, "P", "", "pravosudje_korupcija", "", "", "Afera SMS kao zavjera", "analiza", ""),
    (46487, "M", 5, "vanjska_politika", "ostalo", "konferencija", "Zemlje EU međusobno se razlikuju", "provjera", ""),
    (45043, "drugi", "", "obrana", "", "", "Tvrdnja N. Mažara o Eurobarometru", "drugi_akter", ""),
    (44224, "P", 4, "socijalna_politika", "statisticka", "sabor", "Rizik od siromaštva kontinuirano pada šest godina", "provjera", "Točno po DZS-u, ne potpuno po Eurostatu"),
    (44150, "M", 4, "obrana", "pravna", "konferencija", "Vlada ne može preuzimati vojne obveze bez predsjednika", "provjera", ""),
    (43302, "drugi", "", "vanjska_politika", "", "", "Tvrdnje Raspudića i Grlić Radmana", "drugi_akter", ""),
    (42957, "P", "", "rad_place", "", "", "Nominalni i realni rast plaća", "analiza", ""),
    (42817, "P", "", "okolis_energija", "", "", "Gašenje rafinerije Sisak", "analiza", ""),
    (42316, "M", 3, "povijest", "povijesna", "konferencija", "Hrvatska vojska oslobodila BiH", "provjera", "Važna uloga, ali nakon Splitskog sporazuma"),
    (41688, "P", 3, "pravosudje_korupcija", "ostalo", "konferencija", "Institucije Vlade otkrile su slučaj u INA-i", "provjera", "Uglavnom točno, ali prešućuje kontekst"),
    (41688, "P", 1, "okolis_energija", "pravna", "konferencija", "HERA gleda samo administrativne uvjete", "provjera", ""),
    (40705, "M", 4, "vanjska_politika", "pravna", "konferencija", "Visokog predstavnika nije izabralo Vijeće sigurnosti UN-a", "provjera", "Činjenično točno; zaključak o legitimitetu sporan"),
    (40607, "P", "", "gospodarstvo", "", "", "Zasluge za Pelješki most", "analiza", ""),
    (40364, "P", "", "okolis_energija", "", "", "Ne možemo utjecati na klimatske promjene", "analiza", ""),
    (40130, "P", 2, "pravosudje_korupcija", "statisticka", "konferencija", "Broj neriješenih zemljišnoknjižnih predmeta", "provjera", "Podatak se odnosi samo na Zagreb"),
    (38757, "M", 1, "gospodarstvo", "o_protivniku", "konferencija", "Plenković je doveo Ruse u Agrokor", "provjera", ""),
    (38757, "M", 5, "gospodarstvo", "ostalo", "konferencija", "Grupa ljudi se obogatila na poslu oko Agrokora", "provjera", ""),
    (38211, "M", 1, "zdravstvo", "povijesna", "ostalo", "U mom mandatu nije bilo bolnica bez pobačaja", "provjera", ""),
    (37888, "M", 1, "obrana", "o_protivniku", "konferencija", "Plenković je vrijeđao generale", "provjera", ""),
    (37888, "P", 4, "obrana", "o_protivniku", "konferencija", "Pismo generala orkestrirao je Milanović", "provjera", "Faktograf: točno prema HDZ-u; provjeriti"),
    (37516, "P", 4, "ustav_institucije", "pravna", "konferencija", "Veličanje ustaštva već je protivno Ustavu i zakonima", "provjera", "Točno, uz neujednačenu praksu"),
    (36688, "M", 4, "obrana", "o_protivniku", "konferencija", "Prelet Zagreba dogovoren je na razini Vlade", "provjera", "Faktograf: po svoj prilici točno"),
    (35884, "drugi", "", "izbori_stranke", "", "", "Tvrdnja S. Benčić", "drugi_akter", ""),
    (35416, "M", 2, "obrana", "ostalo", "konferencija", "S NATO-ovim raspoređivanjem nemamo ništa", "provjera", "Sabor je odobrio sudjelovanje"),
    (34471, "P", 2, "zdravstvo", "o_vlastitim_rezultatima", "konferencija", "Vlada i Stožer komunicirali dosljedno", "provjera", "Djelomično vrijednosni sud"),
    (33327, "P", 1, "javne_financije", "statisticka", "sabor", "Zagreb povukao 150 mil. kn beskamatnog zajma za likvidnost", "provjera", ""),
    (32694, "M", 2, "vanjska_politika", "ostalo", "konferencija", "Teza o predstavnicima naroda u BiH", "provjera", "Pročitati cijeli članak"),
    (31369, "P", 2, "gospodarstvo", "o_protivniku", "intervju", "Milanovićeva vlada bila je protiv Pelješkog mosta", "provjera", "Govornik i tvrdnja provjeriti"),
    (31130, "P", 4, "gospodarstvo", "statisticka", "konferencija", "Plaće u novim članicama eurozone rasle", "provjera", "Faktograf: uglavnom točno"),
    (30636, "M", 5, "zdravstvo", "statisticka", "konferencija", "Hrvatska je u svjetskom vrhu po umrlima od korone", "provjera", ""),
    (30502, "drugi", "", "pravosudje_korupcija", "", "", "Tvrdnje o Glavašu", "drugi_akter", ""),
    (30532, "drugi", "", "gospodarstvo", "", "", "Vlada i HDZ netočno citirali Plenkovića", "drugi_akter", ""),
    (30503, "M", 1, "pravosudje_korupcija", "o_protivniku", "konferencija", "Puhovski je išao u Haag svjedočiti protiv Hrvatske", "provjera", ""),
    (30161, "P", 3, "pravosudje_korupcija", "o_protivniku", "konferencija", "Đurđević u programu zagovara da Sabor bira suce", "provjera", "Navodi to kao mišljenje, ne kao cilj programa"),
    (29230, "P", 3, "ustav_institucije", "statisticka", "konferencija", "Oporba 10 inicijativa za smjenu, rezultat 10:0", "provjera", "Provjeriti cijeli članak"),
    (29185, "P", 5, "povijest", "o_protivniku", "konferencija", "Milanović nije bio u zajedničkoj vukovarskoj koloni", "provjera", ""),
    (29008, "drugi", "", "izbori_stranke", "", "", "Tvrdnje Škore i Mosta", "drugi_akter", ""),
    (29084, "P", 1, "javne_financije", "o_protivniku", "konferencija", "Lažna je teza da smo dobili više sredstava jer smo najlošiji", "provjera", ""),
    (28663, "M", 1, "izbori_stranke", "o_protivniku", "konferencija", "Pupovac je cenzurirao i falsificirao komunikaciju", "provjera", ""),
    (27423, "drugi", "", "pravosudje_korupcija", "", "", "Tvrdnje I. Malenice", "drugi_akter", ""),
    (27227, "P", 5, "ustav_institucije", "pravna", "konferencija", "Poslovnik daje predsjedniku Sabora takve ovlasti", "provjera", ""),
    (27227, "P", 3, "izbori_stranke", "povijesna", "konferencija", "Ponašanje oporbe bez presedana (kontekst)", "provjera", "Netočno predstavljen kontekst"),
    (27014, "P", 3, "okolis_energija", "statisticka", "konferencija", "Hrvatska 29 % energije dobiva iz obnovljivih izvora", "provjera", "Na papiru točno, manipulacija"),
    (26919, "P", 1, "povijest", "ostalo", "konferencija", "Dokument Vijeća precizno navodi kako tretirati nasljeđe", "provjera", ""),
    (26647, "M", "", "rad_place", "", "", "Javni radovi i velika depresija", "analiza", "Vrijednosni sud"),
    (26043, "P", 2, "zdravstvo", "o_vlastitim_rezultatima", "konferencija", "Mjere su bile proporcionalne epidemiji", "provjera", ""),
    (25099, "P", 3, "zdravstvo", "o_vlastitim_rezultatima", "konferencija", "Usporavanje hospitalizacija potvrđuje da epidemija ne izmiče kontroli", "provjera", "Rast sporiji, ali bolnice blizu kapaciteta"),
    (24814, "P", 3, "gospodarstvo", "o_vlastitim_rezultatima", "sabor", "Ovrhe se smanjuju zbog naših zakona", "provjera", "Pad počeo prije mjera"),
    (24711, "P", 1, "zdravstvo", "o_vlastitim_rezultatima", "konferencija", "Mjere djeluju; razlika nije u testiranju", "provjera", ""),
    (23562, "P", 3, "okolis_energija", "statisticka", "ostalo", "28 % energije iz obnovljivih izvora, iznad cilja EU", "provjera", "Govor u UN-u; manipulacija"),
    (24187, "P", 4, "socijalna_politika", "statisticka", "ostalo", "Manje od 10 % ljudi živi u ekstremnom siromaštvu", "provjera", "Nominalno točno (Svjetska banka)"),
    (24164, "M", 2, "ustav_institucije", "o_protivniku", "konferencija", "Njegov slučaj potpuno je suprotan slučaju prethodnice", "provjera", ""),
    (22207, "drugi", "", "ostalo", "", "kampanja", "Tvrdnje R. Ostojića (debata)", "drugi_akter", "Plenkovićeva neprecizna tvrdnja nije izdvojena u izvatku"),
    (21388, "P", 4, "okolis_energija", "statisticka", "kampanja", "U Sisku i dalje radi oko 700 ljudi", "provjera", "Rafinerija i dalje zapošljava dio ljudi; broj provjeriti"),
    (21399, "P", 1, "zdravstvo", "o_protivniku", "kampanja", "Oporba je minirala napore Vlade protiv pandemije", "provjera", ""),
    (21399, "P", 5, "rad_place", "statisticka", "kampanja", "Rast minimalne plaće za SDP-ove vlade", "provjera", ""),
    (21246, "M", 5, "izbori_stranke", "pravna", "konferencija", "Ne može sam pomaknuti datum raspisanih izbora", "provjera", ""),
    (21174, "drugi", "", "rad_place", "", "", "Tvrdnja HDZ-a", "drugi_akter", ""),
    (21104, "P", 4, "zdravstvo", "statisticka", "konferencija", "Hrvatska u prve tri po najmanje aktivnih slučajeva", "provjera", "Pogrešan poredak"),
    (20250, "P", "", "pravosudje_korupcija", "", "", "Radnje J. Rimac nisu vezane uz položaj", "nejasno", "Pročitati cijeli članak"),
    (19308, "drugi", "", "javne_financije", "", "", "Tvrdnja Vlade", "drugi_akter", ""),
    (16577, "drugi", "", "izbori_stranke", "", "", "Tvrdnje o Brkiću", "drugi_akter", ""),
    (16302, "P", 1, "socijalna_politika", "o_vlastitim_rezultatima", "ostalo", "Njegova Vlada lansirala je projekt Zaželi", "provjera", ""),
    (16102, "P", 5, "izbori_stranke", "povijesna", "ostalo", "Brkić je prvi zagovarao koaliciju s HNS-om", "provjera", ""),
    (15844, "M", 4, "vanjska_politika", "statisticka", "kampanja", "Hrvatska ništa nije uplatila u fond Inicijative triju mora", "provjera", ""),
    (15780, "P", 2, "obrazovanje", "o_vlastitim_rezultatima", "sabor", "Ocjene obrazovne reforme u izvješću EK su pozitivne", "provjera", "Uglavnom konstatacije, bez pohvala"),
    (15677, "P", 5, "demografija_iseljavanje", "statisticka", "konferencija", "HDZ pobjeđuje u demografski lošijim dijelovima", "provjera", ""),
    (15677, "P", 2, "izbori_stranke", "ostalo", "konferencija", "Poraz zbog velike mobilizacije u SDP-ovim sredinama", "provjera", "Provjeriti cijeli članak"),
    (15565, "P", 4, "gospodarstvo", "o_vlastitim_rezultatima", "kampanja", "Uspjesi mandata (izborna noć)", "provjera", "Zbirna ocjena; razložiti tvrdnje"),
    (15491, "M", 1, "pravosudje_korupcija", "o_protivniku", "kampanja", "Petrović je u vrijeme prodaje INA-e bio asistent", "provjera", ""),
    (15491, "M", 1, "gospodarstvo", "o_protivniku", "kampanja", "Najava kupnje INA-e bila je ničim izazvana", "provjera", ""),
    (15497, "M", 5, "demografija_iseljavanje", "statisticka", "kampanja", "Tvrdnja iz drugog sučeljavanja (točna)", "provjera", "Razložiti tvrdnje"),
    (15525, "M", 1, "pravosudje_korupcija", "povijesna", "kampanja", "Iz Vlade je morao najuriti samo jednog ministra", "provjera", ""),
    (15525, "M", 5, "vanjska_politika", "povijesna", "kampanja", "Njemački predsjednik Wulff 2012. podnio je ostavku", "provjera", ""),
]


def izborno(datum: str) -> str:
    d = date.fromisoformat(datum)
    return "da" if any(timedelta(0) <= date.fromisoformat(i) - d <= timedelta(days=60) for i in IZBORI) else "ne"


def main() -> None:
    clanci = {}
    for redak in Path("data/raw/faktograf.jsonl").read_text(encoding="utf-8").splitlines():
        z = json.loads(redak)
        clanci[z["id"]] = z

    izlaz = Path("data/kodirano/faktograf_kodirano_v1.csv")
    brojac: dict[int, int] = {}
    with izlaz.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tvrdnja_id", "akter", "datum", "kontekst", "izborno_razdoblje", "tema", "vrsta",
                    "izvor_naveden", "tvrdnja", "ocjena", "izvor_provjere", "faktograf_id",
                    "vrsta_clanka", "koder", "napomena"])
        for fid, akter, ocjena, tema, vrsta, kontekst, tvrdnja, vrsta_clanka, napomena in K:
            c = clanci[fid]
            brojac[fid] = brojac.get(fid, 0) + 1
            w.writerow([f"FK{fid}-{brojac[fid]}", akter, c["datum"], kontekst, izborno(c["datum"]), tema, vrsta,
                        "", tvrdnja, ocjena, c["poveznica"], fid, vrsta_clanka, "Claude (AI)", napomena])
    print(f"{len(K)} zapisa -> {izlaz}")


if __name__ == "__main__":
    main()
