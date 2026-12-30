"""Pipeline-tests tegen de gecommitte snapshots als fixtures."""

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))

from normalize import is_womens_name, match_name, normalize, strip_womens_marker  # noqa: E402
from parse import parse_best_teams, parse_stars  # noqa: E402

SNAP = ROOT / "pipeline" / "snapshots"


@pytest.fixture(scope="module")
def stars():
    return parse_stars((SNAP / "stars.html").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def leagues():
    return parse_best_teams((SNAP / "best-teams.html").read_text(encoding="utf-8"))


def test_normalize_strips_accents_punct_and_womens_marker():
    assert normalize("AS Saint-Étienne") == "as saint etienne"
    assert normalize("FC Barcelona (W)") == "fc barcelona"
    assert is_womens_name("Kansas City Current (W)")
    assert not is_womens_name("Arsenal")
    assert strip_womens_marker("FC Barcelona  (W)") == "FC Barcelona"


def test_match_prefers_exact_then_alias_then_unique_fuzzy():
    keys = ["arsenal", "arsenal tula", "real madrid"]
    assert match_name("arsenal", keys, {})[0] == "arsenal"
    assert match_name("gunners", keys, {"gunners": "arsenal"})[0] == "arsenal"
    assert match_name("real madryd", keys, {})[0] == "real madrid"
    assert match_name("totally unknown", keys, {})[0] is None


def test_stars_snapshot_shape(stars):
    assert len(stars) > 600
    psg = next(r for r in stars if r.rank == 1)
    assert psg.name == "Paris Saint-Germain" and psg.stars == 5.0
    assert all(0.5 <= r.stars <= 5.0 for r in stars)
    assert any(is_womens_name(r.name) for r in stars)


def test_best_teams_snapshot_shape(leagues):
    titles = {r.league_title for r in leagues}
    assert "PREMIER LEAGUE" in titles and len(titles) == 37
    pl = [r for r in leagues if r.league_title == "PREMIER LEAGUE"]
    assert len(pl) == 20
    assert any(r.name == "Arsenal" and r.squad_rating >= 80 for r in pl)
    assert all(1 <= r.squad_rating <= 99 for r in leagues)


def test_known_duplicate_leagues_are_copies(leagues):
    """De reden dat de drop-lijst bestaat; als de bron dit fixt, faalt deze
    test en kan de drop weg."""
    def roster(title):
        return sorted(normalize(r.name) for r in leagues if r.league_title == title)

    assert roster("A-LEAGUE") == roster("ÖSTERREICHISCHE BUNDESLIGA")
    assert roster("NWSL") == roster("WOMEN'S SUPER LEAGUE")


def test_overrides_applied_warned_and_flagged_obsolete(tmp_path, capsys):
    from build_teams import apply_overrides

    teams = [
        {"id": "eng.arsenal", "starRating": 5.0, "squadRating": 84},
        {"id": "ned.ajax", "starRating": 4.0, "squadRating": 77},
    ]
    ov = tmp_path / "overrides.json"
    ov.write_text(json.dumps({"overrides": [
        {"id": "ned.ajax", "starRating": 4.5, "reason": "in-game check"},
        {"id": "eng.arsenal", "starRating": 5.0},
        {"id": "weg.team", "starRating": 3.0},
    ]}), encoding="utf-8")
    apply_overrides(teams, ov)
    out = capsys.readouterr().out
    assert teams[1]["starRating"] == 4.5
    assert teams[1]["squadRating"] == 77, "squadRating zonder override blijft staan"
    assert teams[0]["starRating"] == 5.0
    assert "OVERRIDE OVERBODIG: eng.arsenal" in out
    assert "OVERRIDE WARN: 'weg.team'" in out


def test_national_teams_get_flag_crest():
    from build_teams import load_national_teams

    teams = load_national_teams()
    assert len(teams) >= 20
    for t in teams:
        assert t["crestURL"], f"{t['id']} zonder crestURL"
        assert t["crestURL"].startswith("https://flagcdn.com/")
    spain = next(t for t in teams if t["id"] == "nat.spain")
    assert spain["crestURL"] == "https://flagcdn.com/es.svg"
    england = next(t for t in teams if t["id"] == "nat.england")
    assert england["crestURL"] == "https://flagcdn.com/gb-eng.svg"


def test_full_build_offline(tmp_path):
    from build_teams import build

    out = tmp_path / "teams.json"
    build(offline=True, skip_colors=True, skip_crest_check=True, out_path=out)
    doc = json.loads(out.read_text(encoding="utf-8"))
    assert doc["schemaVersion"] == 1
    teams = doc["teams"]
    ids = [t["id"] for t in teams]
    assert len(ids) == len(set(ids))
    clubs = [t for t in teams if t["kind"] == "club"]
    nationals = [t for t in teams if t["kind"] == "national"]
    assert len(clubs) > 600 and len(nationals) >= 20
    matched = [t for t in clubs if t["leagueId"]]
    assert len(matched) / len(clubs) > 0.85
    arsenal = next(t for t in clubs if t["id"] == "eng.arsenal")
    assert arsenal["starRating"] == 5.0 or arsenal["starRating"] >= 4.5
    assert arsenal["leagueId"] == "eng.1" and arsenal["squadRating"] >= 80
    assert arsenal["crestURL"].startswith("https://")
    whitelisted = {l["id"] for l in doc["leagues"] if l["defaultWhitelist"]}
    assert whitelisted == {"eng.1", "ger.1", "esp.1", "fra.1", "ita.1",
                           "ned.1", "por.1", "tur.1", "usa.1", "sau.1"}
    aut = [l for l in doc["leagues"] if l["id"] in ("aut.1", "eng.w1")]
    assert aut == [], "gedropte kopie-leagues horen niet in de output"


def test_parser_rejects_html_in_team_name(stars):
    """Een teamnaam met < of > erin mag nooit via teams.json in de webapp
    belanden; een los teken aan de rand (de bron toont "> St Mirren") gaat eraf."""
    html = """<table><tr><td>1</td><td>Evil &lt;img src=x&gt; FC</td><td>5</td></tr></table>"""
    with pytest.raises(ValueError, match="HTML-tekens"):
        parse_stars(html)
    assert all("<" not in r.name and ">" not in r.name for r in stars)
    assert any(r.name == "St Mirren" for r in stars)


def test_dedup_keeps_the_row_with_the_most_stars(stars):
    """De sterrenlijst staat op rang, dus de eerste rij per naam heeft de
    meeste sterren; een gedropt duplicaat mag nooit hoger staan dan de
    behouden rij, anders was de aanname over de bronvolgorde fout."""
    from build_teams import dedup_stars

    kept = {(normalize(r.name), is_womens_name(r.name)): r for r in dedup_stars(stars)}
    dropped = [r for r in stars if kept[(normalize(r.name), is_womens_name(r.name))] is not r]
    assert dropped, "de snapshot hoort duplicaten te bevatten (PSG, Marseille, ...)"
    for r in dropped:
        keeper = kept[(normalize(r.name), is_womens_name(r.name))]
        assert r.stars <= keeper.stars, f"{r.name}: {r.stars} gedropt maar {keeper.stars} gehouden"


# ── titel-config en de opvolger-detector ──────────────────────────────────

def test_games_json_is_consistent():
    """games.json is de enige plek waar een EA-titel gehardcodeerd staat;
    een typo hier stuurt de hele build naar de verkeerde bron."""
    doc = json.loads((ROOT / "pipeline" / "games.json").read_text(encoding="utf-8"))
    games = doc["games"]
    assert doc["current"] in games
    assert doc.get("next") in games, "'next' moet bestaan; de detector hangt eraan"
    assert doc["current"] != doc["next"]
    for gid, g in games.items():
        for veld in ("label", "starsURL", "bestTeamsURL", "leaguesClubsURL", "out"):
            assert g.get(veld), f"{gid} mist '{veld}'"
        assert g["starsURL"].startswith("https://")
    paden = [g["out"] for g in games.values()]
    assert len(paden) == len(set(paden)), "twee titels naar hetzelfde bestand"
    assert "data/teams.json" in paden, \
        "één titel moet op data/teams.json uitkomen; dat pad leest de iOS-app"
    for gid, g in games.items():
        assert (ROOT / g["overrides"]).exists(), f"{gid} wijst naar een overridebestand dat niet bestaat"


def test_no_game_hardcoded_outside_games_json():
    """De reden dat games.json bestaat: een titelwissel mag geen speurtocht
    door de pipeline zijn."""
    import re

    for naam in ("build_teams.py", "check_next_game.py"):
        bron = (ROOT / "pipeline" / naam).read_text(encoding="utf-8")
        code = "\n".join(
            r for r in bron.splitlines() if not r.strip().startswith("#")
        ).split('"""')
        # even indexen staan buiten docstrings
        echte_code = "".join(code[i] for i in range(0, len(code), 2))
        assert not re.search(r"fc-2\d-team-star-ratings|best-teams-fc-2\d", echte_code), \
            f"{naam} hardcodet een bron-URL; die hoort in games.json"


def test_detector_noemt_een_kopie_geen_nieuwe_titel():
    """Het geval van 2026-09-18: de FC 27-pagina gaf een 200 met exact de
    FC 26-tabel. Een 200 is geen bewijs; het verschil is dat wel."""
    from check_next_game import sterren_uit_dataset, sterren_uit_pagina, vergelijk, DRIFT_DREMPEL

    huidig = sterren_uit_dataset(ROOT / "data" / "teams.json")
    kopie = sterren_uit_pagina((SNAP / "stars.html").read_text(encoding="utf-8"))
    r = vergelijk(kopie, huidig)
    assert r["gedeeld"] > 600, "de snapshot hoort tegen dezelfde dataset te matchen"
    assert r["afwijkend"] < DRIFT_DREMPEL, "eigen snapshot mag nooit als nieuwe titel gelden"


def test_detector_ziet_echte_nieuwe_sterren():
    from check_next_game import sterren_uit_dataset, vergelijk, DRIFT_DREMPEL

    huidig = sterren_uit_dataset(ROOT / "data" / "teams.json")
    nieuw = dict(huidig)
    for i, sleutel in enumerate(sorted(nieuw)):
        if i >= DRIFT_DREMPEL + 5:
            break
        nieuw[sleutel] = 0.5 if huidig[sleutel] > 2.5 else 5.0
    assert vergelijk(nieuw, huidig)["afwijkend"] >= DRIFT_DREMPEL


def test_app_kent_dezelfde_titels_als_de_pipeline():
    """app.js heeft zijn eigen GAMES-tabel omdat de browser games.json niet
    leest. Twee lijsten die uit elkaar lopen betekent een 404 op de dataset,
    dus die divergentie moet een test vangen en geen gebruiker."""
    import re

    doc = json.loads((ROOT / "pipeline" / "games.json").read_text(encoding="utf-8"))
    app = (ROOT / "app.js").read_text(encoding="utf-8")
    blok = re.search(r"const GAMES = \[(.*?)\];", app, re.S)
    assert blok, "GAMES-tabel niet gevonden in app.js"
    uit_app = dict(re.findall(r'id:"([^"]+)".*?file:"([^"]+)"', blok.group(1)))
    assert uit_app, "GAMES-tabel is leeg"
    assert set(uit_app) == set(doc["games"]), \
        f"app.js kent {sorted(uit_app)}, games.json kent {sorted(doc['games'])}"
    for gid, bestand in uit_app.items():
        verwacht = doc["games"][gid]["out"].removeprefix("data/")
        assert bestand == verwacht, f"{gid}: app.js zegt {bestand}, games.json zegt {verwacht}"
        assert (ROOT / "data" / bestand).exists(), f"{bestand} staat niet in data/"


def test_ios_kent_dezelfde_titels_als_de_pipeline():
    """De iOS-app heeft een eigen titellijst (GameTitle.swift) met per titel een
    meegeleverde snapshot. Uit de pas lopen = een 404 of een lege app offline."""
    import re

    doc = json.loads((ROOT / "pipeline" / "games.json").read_text(encoding="utf-8"))
    swift = (ROOT / "app" / "TeamkiezeerKit" / "Sources" / "TeamkiezeerKit" / "GameTitle.swift").read_text(encoding="utf-8")
    titels = re.findall(r'id: "([^"]+)", label: "[^"]+", file: "([^"]+)", bundledResource: "([^"]+)"', swift)
    assert {gid for gid, _, _ in titels} == set(doc["games"])
    for gid, bestand, bundled in titels:
        assert bestand == doc["games"][gid]["out"].removeprefix("data/")
        assert (ROOT / "app" / "Teamkiezeer" / "Resources" / f"{bundled}.json").exists(), bundled


def test_fc27_overrides_wijzen_naar_bestaande_teams():
    """Een override op een id dat niet bestaat doet stil niets. De build
    waarschuwt, maar een test die faalt is beter dan een regel logtekst."""
    doc = json.loads((ROOT / "pipeline" / "overrides-fc27.json").read_text(encoding="utf-8"))
    ids = {t["id"] for t in json.loads(
        (ROOT / "data" / "teams-fc27.json").read_text(encoding="utf-8"))["teams"]}
    for regel in doc["overrides"]:
        assert regel["id"] in ids, f"override voor onbekend team: {regel['id']}"
        assert regel.get("source", "").startswith("http"), f"{regel['id']} mist een bron"
        assert regel.get("checked"), f"{regel['id']} mist een datum"


def test_fc27_set_bevat_de_gepubliceerde_vijfsterrenclubs():
    """EA gaf voor de release acht mannen- en zes vrouwenclubs op 5 sterren vrij.
    Precies die clubs staan in de set op 5.0 (namen zoals EA ze schrijft)."""
    doc = json.loads((ROOT / "data" / "teams-fc27.json").read_text(encoding="utf-8"))
    vijf = {(t["name"], t["womens"]) for t in doc["teams"]
            if t["kind"] == "club" and t["starRating"] == 5.0}
    mannen = {(n, False) for n in
              ("Paris SG", "Real Madrid", "Manchester City", "FC Bayern München",
               "FC Barcelona", "Arsenal", "Liverpool", "Atlético de Madrid")}
    vrouwen = {(n, True) for n in
               ("Arsenal", "Chelsea", "Manchester City", "FC Barcelona", "OL Lyonnes",
                "FC Bayern München")}
    assert mannen <= vijf, f"ontbreekt bij de mannen: {sorted(mannen - vijf)}"
    assert vrouwen <= vijf, f"ontbreekt bij de vrouwen: {sorted(vrouwen - vijf)}"
    assert vijf == mannen | vrouwen, f"onverwacht op 5.0: {sorted(vijf - mannen - vrouwen)}"


def test_fc27_landenteams_op_gemeten_ovr():
    """FC 27-landenteams komen uit data/national-teams-fc27.json: alleen de 51
    mannenteams van de officiële FC 27-lijst, met team-OVR uit de gamedatabase
    (basis ovr-gemeten). Vrouwenteams pas als er gemeten OVR's zijn; schatten
    doen we niet."""
    seed = json.loads((ROOT / "data" / "national-teams-fc27.json").read_text(encoding="utf-8"))
    assert len(seed["teams"]) == 51
    assert all(t["basis"] == "ovr-gemeten" and not t["womens"] for t in seed["teams"])
    doc = json.loads((ROOT / "data" / "teams-fc27.json").read_text(encoding="utf-8"))
    nats = [t for t in doc["teams"] if t["kind"] == "national"]
    assert len(nats) == 51
    assert all("basis" not in t and t["crestURL"].startswith("https://flagcdn.com/") for t in nats)
    ned = next(t for t in nats if t["id"] == "nat.netherlands")
    assert ned["squadRating"] == 82 and ned["starRating"] == 4.5


def test_crest_key_negeert_het_placeholderplaatje():
    from parse import crest_key

    assert crest_key("https://fifauteam.com/images/teams/small/Sporting.webp") == "sporting"
    assert crest_key("/images/teams/Sporting.webp") == "sporting"
    assert crest_key("/images/teams/small/Default.webp") is None
    assert crest_key(None) is None


def test_teamlijst_snapshot_parst():
    from parse import parse_roster

    rows = parse_roster((SNAP / "leagues-clubs.html").read_text(encoding="utf-8"))
    assert len(rows) > 600
    assert any(r.league_title == "PREMIER LEAGUE" and r.name == "Arsenal" for r in rows)
    assert not any(r.name.endswith(":") for r in rows)


def test_kopie_league_blijft_als_de_bug_weg_is():
    """leagues.json geldt voor elke titel; een drop-vlag mag alleen een league
    weghalen die nu echt een kopie is."""
    from build_teams import group_leagues
    from parse import LeagueRow

    meta = {"A": {"id": "a.1"}, "B": {"id": "b.1", "drop": "kopie van A"}}
    rij = lambda lg, n: LeagueRow(league_title=lg, name=n, squad_rating=70, crest_url=None)
    kopie = [rij("A", "x"), rij("A", "y"), rij("B", "x"), rij("B", "y")]
    assert set(group_leagues(kopie, meta)) == {"A"}
    eigen = [rij("A", "x"), rij("A", "y"), rij("B", "p"), rij("B", "q")]
    assert set(group_leagues(eigen, meta)) == {"A", "B"}


def test_teamlijst_haalt_niet_alles_weg_bij_een_kapotte_koppeling():
    from build_teams import ROSTER_MAX_DROP, drop_not_in_game

    teams = [{"id": f"t{i}", "name": f"T{i}", "starRating": 3.0} for i in range(40)]
    assert len(drop_not_in_game(teams, {"t1", "t2"})) == 38
    assert len(drop_not_in_game(teams, {f"t{i}" for i in range(ROSTER_MAX_DROP + 1)})) == 40


def test_webapp_ios_en_changelog_hebben_dezelfde_versie():
    """README belooft dat beide versies samen gebumpt worden; dat was in 0.04.0
    vergeten (iOS bleef op 0.03.3). Een test vangt dat, een afspraak niet."""
    import re
    app = (ROOT / "app.js").read_text(encoding="utf-8")
    web = re.search(r'const APP_VERSION = "([^"]+)"', app).group(1)
    pbx = (ROOT / "app" / "Teamkiezeer.xcodeproj" / "project.pbxproj").read_text(encoding="utf-8")
    ios = set(re.findall(r"MARKETING_VERSION = ([0-9.]+);", pbx))
    assert ios == {web}, f"app.js zegt {web}, Xcode zegt {sorted(ios)}"
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    bovenste = re.search(r"^## ([0-9.]+)", changelog, re.M).group(1)
    assert bovenste == web, f"CHANGELOG begint met {bovenste}, app.js zegt {web}"


def test_ea_bron_offline_bouwt_fc27(tmp_path):
    """FC 27 komt uit EA's competitie-indeling plus het sterrenbestand; de
    offline snapshot moet elke club een competitie en een ster geven."""
    from build_teams import build

    out = tmp_path / "fc27.json"
    build(offline=True, skip_colors=True, skip_crest_check=True, out_path=out, game_id="fc27")
    doc = json.loads(out.read_text(encoding="utf-8"))
    clubs = [t for t in doc["teams"] if t["kind"] == "club"]
    assert len(clubs) > 700 and all(t["leagueId"] for t in clubs)
    sporting = next(t for t in clubs if t["name"] == "Sporting CP")
    assert sporting["leagueId"] == "por.1"
    ligamx = [t for t in clubs if t["leagueId"] == "mex.1"]
    assert len(ligamx) == 18


def test_sterrenbestand_noemt_voor_elke_club_zijn_basis():
    doc = json.loads((ROOT / "pipeline" / "stars-fc27.json").read_text(encoding="utf-8"))
    for ea_id, c in doc["clubs"].items():
        assert c["basis"] in ("ea-officieel", "in-game", "in-game-conflict", "ovr-gemeten", "model"), ea_id
        assert c["source"], ea_id
        assert 0.5 <= c["stars"] <= 5.0 and c["stars"] * 2 == int(c["stars"] * 2), ea_id


def test_override_zet_naam_en_logo_maar_niet_het_id(tmp_path):
    from build_teams import apply_overrides

    ov = tmp_path / "o.json"
    ov.write_text(json.dumps({"overrides": [
        {"id": "x.fout", "name": "Goed", "crestURL": "https://voorbeeld.nl/goed.png"}]}))
    teams = [{"id": "x.fout", "name": "Fout", "crestURL": "https://voorbeeld.nl/fout.png",
              "starRating": 3.0, "squadRating": 70}]
    apply_overrides(teams, ov)
    assert teams[0] == {"id": "x.fout", "name": "Goed", "crestURL": "https://voorbeeld.nl/goed.png",
                        "starRating": 3.0, "squadRating": 70}


def test_verschillende_clubs_delen_geen_logo():
    """Bij de bron stond Strasbourg met het logo van Cambridge United. Alleen
    vrouwen- en beloftenteams mogen het logo van hun eigen club delen."""
    from collections import defaultdict

    mag = {frozenset({"FC Nantes", "Nantes"}), frozenset({"Levante", "Levante UD"}),
           frozenset({"Deportivo Abanca", "Deportivo La Coruña"}),
           frozenset({"Eibar", "SD Eibar"})}
    for bestand in ("teams.json", "teams-fc27.json"):
        teams = json.loads((ROOT / "data" / bestand).read_text(encoding="utf-8"))["teams"]
        per_logo = defaultdict(set)
        for t in teams:
            naam = t["name"].removeprefix("1899 ").removeprefix("TSG ")
            per_logo[t["crestURL"]].add(naam.removesuffix(" II").removesuffix(" B"))
        dubbel = [n for n in per_logo.values() if len(n) > 1 and frozenset(n) not in mag]
        assert not dubbel, f"{bestand}: {dubbel}"
