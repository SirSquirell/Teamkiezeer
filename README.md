# Even Match

*Two teams. Dead even.*

2v2 team picker voor EA FC Kick-Off (repo-naam: Teamkiezeer; de app en site heten **Even Match**). Eén knop: **Draw**. De app kiest twee teams
met identieke sterren en dezelfde soort (club vs. landenteam), met een korte
slot-machine ceremony. De squad rating staat op de kaart maar filtert niet.

Puur voor eigen gebruik, nooit voor de App Store.

**Direct gebruiken (niets installeren):** https://evenmatch.prulwerk.nl

## Layout

```
/pipeline      Python scraper, draait dagelijks in GitHub Actions
index.html     de webapp — GitHub Pages serveert de repo-root van main
engine.js      pure stand-logica: normalisatie en merge, getest met node --test
/test          node-tests voor engine.js
/app           Xcode project (SwiftUI, iOS 17+)
/data          gegenereerde teams.json / teams-fc27.json + handmatige landenteam-seeds
```

## Data

- Sterren FC 26: fifagamenews.com team star ratings. FC 27: clubs en competities van EA's eigen ratingsite, sterren per club met bron in `pipeline/stars-fc27.json` (zie docs/data-audit-fc27.md)
- Squad rating + league: fifauteam.com best teams
- Landenteams: handmatig, per titel een seed (`nationalTeams` in pipeline/games.json); FC 27: mannenteams op gemeten team-OVR uit de gamedatabase, vrouwen nog niet
- Crests: runtime gefetcht via URL, nooit gecommit (EA/club-IP)
- In-game vorm FC 27: wekelijks (za) alle selecties van EA's ratingsite, team-OVR per club berekend (`pipeline/team_rating.py`) en vergeleken met de vorige meting in `data/form-fc27.json` (workflow `form.yml`)

De GitHub Action draait de scraper dagelijks (08:00 Europe/Amsterdam) en commit `data/teams.json` alleen
bij een non-empty diff. De app haalt dat bestand bij launch op via
raw.githubusercontent, met cache- en bundled-fallback zodat alles offline werkt.
De webapp doet hetzelfde: een service worker (`sw.js`) bewaart de pagina, het
script en de fonts, en de pagina heeft een ingebakken dataset als terugval,
dus na één bezoek werkt de site ook zonder netwerk.

## Bouwen (app)

1. Open `app/Teamkiezeer.xcodeproj` in Xcode 16+.
2. Zet je eigen team onder Signing & Capabilities (personal team is genoeg).
3. Run op een iPhone met iOS 17+.

De engine-tests draaien ook zonder Mac: `swift test` in `app/TeamkiezeerKit`
(gebeurt automatisch in CI op elke push).

Op je iPhone zetten (gratis Apple ID, TestFlight of sideload via de
CI-gebouwde IPA): zie [docs/op-je-telefoon.md](docs/op-je-telefoon.md).

### Mac-app (dmg)

Elke app-wijziging bouwt CI ook een Mac-versie (Mac Catalyst):
Actions → **Build IPA** → laatste run → artifact **EvenMatch-dmg**.
De app is niet gesigneerd, dus de eerste keer openen gaat via
rechtermuisklik op "Even Match.app" → **Open** → nogmaals *Open*
(of System Settings → Privacy & Security → *Open Anyway*).

Vernieuw af en toe de ingebouwde offline-snapshot:

```
cp data/teams-fc27.json app/Teamkiezeer/Resources/bundled-teams-fc27.json
cp data/teams.json app/Teamkiezeer/Resources/bundled-teams.json
```

De iOS-app heeft dezelfde titelkeuze als de webapp (Regels → Spel), standaard FC 27.

## Onderhoud

- **Webtests**: `node --test` in de repo-root draait de engine-tests, zonder dependencies.
  De versiegelijkheidstest (app.js, Xcode, CHANGELOG) zit in `pipeline/tests` en draait met pytest.
- **Versiebeheer**: versienummers en historie staan in [CHANGELOG.md](CHANGELOG.md).
  De webapp toont zijn versie onderin de Filters-sheet; de iOS-app volgt via
  `MARKETING_VERSION`. Releasen = beide bumpen + changelog-regel + push naar main.
- **Klopt een ster (of squad rating) niet?** Meld het; de correctie komt in
  `pipeline/overrides.json` en overleeft daarmee elke dagelijkse scrape — dat
  bestand is de database voor foutmeldingen. Twijfel over de juiste waarde?
  De Action **Build teams.json** handmatig draaien scrapet de live bronnen en
  de audit logt elke bron-inconsistentie (ster vs. rating-bucket). Sterren
  zijn leidend; de squad rating staat gewoon op de kaarten. De build meldt
  het zodra de bron is bijgetrokken en een override weg kan.
- **Vallen er steeds dezelfde teams?** `python pipeline/draw_audit.py` rekent de
  exacte trekkingskans per team, league en land uit voor een filterstand
  (`--stars any`, `--leagues top`, `--kind clubs`, …) en meldt teams die
  structureel nooit kunnen vallen.
- Eigen hosting via FTP (incl. gedeelde scores): zie docs/eigen-hosting.md.
- Nieuwe league op de bronpagina? De build faalt bewust; voeg de league toe
  aan `pipeline/leagues.json`.
- Naam-mismatch tussen de twee bronpagina's? Vul `pipeline/aliases.json`
  (de build logt elke unmatched naam).
- Landenteams: handmatig bijwerken in de seed van de titel (`nationalTeams` in `pipeline/games.json`).
- Nieuwe EA-titel: zie `pipeline/games.json` en TK-08 in docs/BACKLOG.md; hardcode
  geen bron-URL buiten dat bestand.
