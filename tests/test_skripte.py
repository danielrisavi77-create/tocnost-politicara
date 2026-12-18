import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from collect_faktograf import rasclani  # noqa: E402
from izdvoji_tvrdnje import je_kandidat, podijeli_na_recenice  # noqa: E402
from parlamint_hr import odgovara_govorniku  # noqa: E402
import parlamint_hr  # noqa: E402


def test_rasclani_pre_zakljucak():
    html = """
    <blockquote><p>„Nezaposlenost je najniža u povijesti“</p></blockquote>
    <p>kazao je Andrej Plenković, predsjednik Vlade, u Saboru.</p>
    <p>Prema podacima DZS-a stopa nezaposlenosti iznosila je 5,1 posto, što je doista najniža zabilježena razina.</p>
    <pre>Zaključno, tvrdnja je točna.</pre>
    """
    r = rasclani(html)
    assert r["izjava"].startswith("„Nezaposlenost")
    assert "Andrej Plenković" in r["atribucija"]
    assert r["zakljucak"] == "Zaključno, tvrdnja je točna."
    assert r["zakljucak_izvor"] == "pre"


def test_rasclani_zakljucni_odlomak_i_smece():
    html = """
    <p>Uvodni odlomak koji je dovoljno dug da prođe filtar duljine teksta.</p>
    <p>Zaključno, Milanović netočno navodi da je rast bio 2,5 posto u deset godina.</p>
    <p>Ovaj članak sufinanciran je sredstvima Fonda za poticanje pluralizma medija.</p>
    """
    r = rasclani(html)
    assert r["zakljucak"].startswith("Zaključno, Milanović")
    assert r["zakljucak_izvor"] == "odlomak"


def test_recenice_i_kratice():
    t = "Uveli smo tzv. Lex AP 2024. godine. Plaće su rasle 12 posto. Je li to istina?"
    rec = podijeli_na_recenice(t)
    assert rec[0].startswith("Uveli smo tzv. Lex AP")
    assert len(rec) == 3


def test_kandidati():
    assert je_kandidat("Prosječna plaća u rujnu iznosila je 1.350 eura neto.")[0]
    assert je_kandidat("Hrvatska ima najnižu stopu siromaštva u svojoj povijesti od osamostaljenja.")[0]
    assert not je_kandidat("Hoće li prosječna plaća iznositi 1.350 eura neto?")[0]
    assert not je_kandidat("Mislim da je to jedna vrlo loša i neodgovorna politika.")[0]
    assert not je_kandidat("Hvala lijepa, poštovani predsjedniče, 2 minute.")[0]


def test_govornik():
    assert odgovara_govorniku("Plenković, Andrej", "Andrej Plenković")
    assert not odgovara_govorniku("Plenković, Andrej", "Zoran Milanović")


def test_parlamint_filtrira(tmp_path, monkeypatch):
    k = tmp_path / "ParlaMint-HR.txt" / "2021"
    k.mkdir(parents=True)
    (k / "ParlaMint-HR_2021-03-04-0101.txt").write_text(
        "u1\tPlaće su rasle 12 posto.\nu2\tGovor drugog zastupnika.\n", encoding="utf-8"
    )
    (k / "ParlaMint-HR_2021-03-04-0101-meta.tsv").write_text(
        "ID\tSitting\tTopic\tSpeaker_name\nu1\t2021-05-20\tZdravlje\tPlenković, Andrej\nu2\t2021-05-20\tOstalo\tBačić, Branko\n", encoding="utf-8"
    )
    out = tmp_path / "out.csv"
    monkeypatch.setattr(sys, "argv", ["x", "--korpus", str(tmp_path), "--govornik", "Andrej Plenković", "--out", str(out)])
    assert parlamint_hr.main() == 0
    redovi = list(csv.DictReader(out.open(encoding="utf-8")))
    assert len(redovi) == 1 and redovi[0]["tekst"] == "Plaće su rasle 12 posto." and redovi[0]["datum"] == "2021-03-04"
    assert redovi[0]["tema"] == "Zdravlje" and redovi[0]["broj_rijeci"] == "5"


def test_postoji_nije_postotak():
    ok, s = je_kandidat("Europski ured za borbu protiv prijevara postoji radi zakonitog trošenja sredstava.")
    assert not ok and "postotak" not in s
    ok, s = je_kandidat("Nezaposlenost je pala za dva posto u prošloj godini, rekao sam.")
    assert ok and "postotak" in s


def test_predsjednik_zapis():
    import collect_predsjednik as cp
    o = {
        "id": 7, "date": "2023-05-04T10:00:00", "type": "post",
        "link": "https://www.predsjednik.hr/vijesti/izjava-predsjednika-za-medije/",
        "title": {"rendered": "Izjava predsjednika Milanovića za medije"},
        "content": {"rendered": "<p>Predsjednik je rekao: „Inflacija je u Hrvatskoj bila najviša u eurozoni.“</p><script>x</script>"},
    }
    z = cp.zapis(o)
    assert z["datum"] == "2023-05-04" and z["rubrika"] == "vijesti" and z["izravni_govor"]
    assert z["citati"] == ["Inflacija je u Hrvatskoj bila najviša u eurozoni."]
    assert "x" not in z["tekst"].split()


def test_predsjednik_citati_preskace_drugog_govornika():
    import predsjednik_citati as pc
    t = ("Predsjednik je rekao: „Hrvatska ima najnižu nezaposlenost u posljednjih trideset godina.“ "
         "Ministrica je potom rekla: „Proračun za obranu porast će za dvadeset posto iduće godine.“")
    c = pc.citati_s_kontekstom(t)
    assert len(c) == 2
    assert not pc.DRUGI_GOVORNIK.search(c[0][1][-80:])
    assert pc.DRUGI_GOVORNIK.search(c[1][1][-80:])
