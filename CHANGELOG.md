# Changelog

Versienummers volgen `0.MM.P`: `MM` gaat omhoog bij nieuwe features, `P` bij
fixes. De webapp toont zijn versie onderin de Filters-sheet; de iOS-app
volgt hetzelfde nummer via `MARKETING_VERSION` in het Xcode-project.
Releasen = versie bumpen op beide plekken + regel hieronder + push naar main.

## 0.06.0 — 2026-12-30

- **FC 27 in de iOS-app.** De app las alleen de FC 26-set. Nu staat er onder Regels een
  titelkeuze, standaard FC 27, met per titel een eigen offline snapshot en cache. Wie de
  app al had krijgt de competities die alleen FC 27 heeft (Liga MX, Libertadores, WSL …)
  er meteen bij; wat je zelf uitzette blijft uit.
- **Twee keer "Nacional" in FC 27.** De club uit Madeira heet nu CD Nacional, zodat hij
  niet meer te verwarren is met Club Nacional uit Uruguay.

## 0.05.1 — 2026-12-29

- **Van titel wisselen tijdens een loting** liet de Draw-knop vastlopen op "Overslaan" tot
  je herlaadde. Een lopende loting breekt nu af, en het oordeel van de oude set verdwijnt mee.
- **Op een breed scherm sprong de pagina naar boven** zodra het venster van grootte veranderde.
- **Een duonaam met < of >** wiste na herladen beide namen en liet de sync falen. Die
  tekens gaan er nu bij het invoeren uit. Alleen de webapp.

## 0.05.0 — 2026-12-28

- **Nieuwe stijl, die van prulwerk.nl.** Lichtgroen, Plus Jakarta Sans en Grogg die
  het oordeel vertelt. De spelerskaarten blijven donker, met metaal naar de sterrating.
  De score van de eindmatch heeft een eigen scherm en de marges in de Stand wijzen omhoog
  of omlaag. Alleen de webapp; de iOS-app volgt het versienummer.
- **Competities die stil uit stonden.** De standaardkeuze kwam uit de ingebakken
  FC 26-set, dus de acht competities die alleen FC 27 heeft (Liga MX, Libertadores,
  Sudamericana, Oostenrijk, Rest of World, WSL, Arkema) stonden uit: 129 clubs. Een
  competitie die een toestel nog nooit zag gaat nu aan; wat je zelf uitzet blijft uit.
- **Logo's FC 26.** Strasbourg had het logo van Cambridge United en Motor Lublin dat van
  Zagłębie Lubin; Eyüpspor en Al Khaleej hadden een leeg schild en 28 teams geen logo.
- **Namen.** Zeven FC 27-clubs misten een letter met accent (Club León, Querétaro, FC
  Juárez, Atlético de SL, Alianza Atlético, Macará, BK Häcken); in FC 26 zijn Villarreal
  en Qingdao Hainiu goed gespeld.

## 0.04.3 — 2026-11-11

- **De footer linkt terug naar prulwerk.nl.** Even Match stond op de indexpagina,
  maar wie hier binnenkwam kon er niet naartoe. Alleen de webapp; de iOS-app
  volgt het versienummer en verandert verder niet.

## 0.04.2 — 2026-11-06

- **FC 27 heeft weer landenteams.** De 51 mannenteams van de officiële FC 27-lijst
  staan in `data/national-teams-fc27.json`, met team-OVR uit de gamedatabase
  (sofifa, db 3 november; Nederland 82 klopt ook bij cmtracker) en sterren via
  dezelfde grenzen als de clubs. Landen die alleen in FC 26 zaten (China,
  Canada mannen) staan er bewust niet in. Vrouwenteams volgen zodra er gemeten
  OVR's zijn. Of EA voor landen dezelfde sterrengrenzen hanteert als voor clubs
  is nog niet in-game gecheckt; zie docs/data-audit-fc27.md.
- **"Landen" staat uit bij een set zonder landenteams.** Voorheen leverde die
  knop een lege pool op zonder te zeggen waarom; in Mix-stand kwamen er stil
  alleen clubs.

## 0.04.1 — 2026-10-09

- **De sync voegt samen in plaats van de langste lijst te laten winnen.**
  Twee toestellen die elk een score opsloegen verloren er één, en een
  verwijderde match kwam terug zodra het andere toestel zijn langere lijst
  terugstuurde. Nu is het een unie op match, verwijderen werkt door op alle
  toestellen (via een lijst `deleted`, tot 2000 sleutels), en Importeren voegt
  samen in plaats van te vervangen.
- **Importeren na Alles wissen brengt de stand weer terug, op alle toestellen.**
  Een teruggezette match die een verwijdermarkering raakt krijgt een nieuwe
  identiteit (tijdstip 1 ms later); de markering blijft staan en reist mee,
  dus ook een toestel dat hem al had laat de match staan. Een test met twee
  toestellen bewaakt dit.
- **Een score met decimalen gaat niet meer stil verloren.** De score wordt bij opslaan
  afgerond op een geheel getal; sync.php controleert ook het type van de overige velden.
  Een al opgeslagen wedstrijd met een decimale score wordt bij het opstarten afgerond in
  plaats van weggegooid.
- **Een kapotte stand breekt de pagina niet meer.** De stand uit sync, import
  en localStorage wordt genormaliseerd: een match met score als tekst of een
  leeg element liet `renderStand` gooien, en omdat dat bij het opstarten
  draait bleef de pagina stuk tot localStorage gewist was. Weggelaten matches
  worden gemeld (console bij opstarten, melding bij importeren).
- **`sync.php` gaf 204 terwijl opslaan kon mislukken en bewaarde de ruwe body.**
  Nu geeft het 500 als schrijven mislukt (map niet schrijfbaar of schijf vol),
  bewaart het per match en per duo alleen bekende velden, eist gehele scores
  0-99 en bewaart de `deleted`-lijst. Elke PUT schrijft naar een eigen
  tijdelijk bestand, zodat twee gelijktijdige pushes elkaar niet laten falen.
  Wie zelf host moet het nieuwe `sync.php` uploaden. De app toont een melding
  bij een HTTP-fout van de sync.
- **De knop zegt na snel wisselen weer Draw** in plaats van blijvend "Data laden".
- **Snel wisselen van titel laat de verkeerde set niet meer staan**, en een
  mislukte laadbeurt zegt welke set actief blijft.
- **Sterrating-favoriet toont niet meer "null ster"** bij matches zonder sterren.
- iOS-versie op hetzelfde nummer gezet (stond op 0.03.3). De iOS-app zelf is
  onveranderd en kent alleen FC 26, zie TK-20. Een test bewaakt voortaan dat
  app.js, Xcode en deze changelog hetzelfde nummer hebben.
- `engine.js` met node-tests en een CI-job voor de webapp.

## 0.04.0 — 2026-09-18

- **Keuze tussen FC 26 en FC 27 in de app, standaard FC 27.** De Filters-sheet
  heeft een titelkeuze; wisselen laadt de andere dataset en zet de
  league-whitelist terug naar wat in die titel bestaat. De service worker
  bewaart beide sets, dus de keuze werkt ook offline.
- **De FC 27-set is eerlijk over wat erin zit.** De bronpagina van FC 27 toont
  nog de FC 26-tabel: 661 rijen, nul sterrenverschillen, `dateModified`
  2026-05-18. EA heeft wél een eerste golf clubratings vrijgegeven, en daarvan
  klopten veertien van de zestien al met FC 26. De drie afwijkingen staan met
  bronvermelding in `pipeline/overrides-fc27.json`: Atlético Madrid en
  Manchester City (v) naar 5 sterren, Inter eruit. Onze 5-sterrenlijst komt
  daarmee exact uit op EA's acht mannen- en zes vrouwenclubs. De app toont
  onder de titelkeuze dat de rest uit FC 26 komt; die regel zit in de dataset
  en verdwijnt vanzelf zodra de bron compleet is.
- **Titel-config op één plek.** `pipeline/games.json` houdt per titel het
  label, de drie bron-URL's, het uitvoerpad, het overridebestand en die
  waarschuwing. De build, de snapshot-workflow en de detector lezen daaruit.
  De dagelijkse build maakt nu elke titel in die config.
- **`pipeline/check_next_game.py` meldt wanneer de volgende titel echt is.**
  Vergelijkt de sterren op de opvolgerpagina met de huidige dataset en slaat
  pas aan boven tien afwijkende clubs, zodat een gekopieerde pagina niet voor
  een nieuw seizoen doorgaat. De dagelijkse build draait hem en opent één issue.
- **De snapshot-workflow vuurt niet meer op feature branches.** De push-trigger
  had geen branch-filter, dus het bewerken van dat bestand in een PR liet de
  job daar draaien en verse snapshots committen boven op de PR.

## 0.03.3 — 2026-09-02

- **De databuild en de tests waren stuk door een lege snapshot.** De
  snapshot-workflow schreef bij een 522 van fifagamenews een leeg `stars.html`
  weg en committe dat; twee tests en de offline build faalden sindsdien.
  `stars.html` is teruggezet uit de laatste geslaagde fetch (de offline build
  geeft exact dezelfde 654 clubs en 51 landenteams als `data/teams.json`), en
  de workflow overschrijft een snapshot nu alleen bij een 200 met inhoud.
  Mislukt een fetch of de dagelijkse build, dan opent de workflow een issue
  ("Snapshot mislukt" / "Databuild mislukt") in plaats van stil groen te zijn.
- **Webapp: alles wat uit teams.json, localStorage of de sync komt wordt
  geëscaped** voor het in de pagina belandt (teamnamen, duo-namen, scores,
  landcodes, datumtekst). Het clublogo is een element met echte handlers in
  plaats van een HTML-string met inline `onload`/`onerror`. `parse.py` laat de
  build falen op een teamnaam met `<` of `>` erin; een los teken aan de rand
  gaat eraf, waardoor "> St Mirren" bij de volgende build "St Mirren" heet.
- **`hosting/sync.php` vraagt een sleutel.** Zonder ingevulde `SLEUTEL` geeft
  het 503, met een verkeerde `?key=` 403. De body van een PUT wordt
  gevalideerd (matches-lijst tot 200, numerieke scores, namen tot 80 tekens
  zonder `<`/`>`), en CORS staat alleen open voor `https://evenmatch.prulwerk.nl`.
  Wie al synct: sleutel invullen en de Sync-URL in de app aanvullen met
  `?key=...` (zie docs/eigen-hosting.md).
- **Geen Google Fonts meer, wel een Content-Security-Policy.** Archivo 400 en
  900 staan in `fonts/`; het script staat in `app.js`; de CSP laat alleen
  eigen scripts en fonts toe. Let op: de zelfgehoste instances hebben geen
  breedte-as, dus `font-stretch:125%` op de scoreboard-cijfers doet nu niets
  en die zijn smaller dan hiervoor (TK-18 in docs/BACKLOG.md).
- **De webapp werkt offline.** `sw.js` bewaart pagina, script, manifest,
  iconen en fonts (netwerk eerst, cache als terugval); de cache draagt de
  app-versie en oude caches gaan weg bij een nieuwe release. `manifest.json`
  heeft nu `id`, `scope`, `lang` en maskable-iconen.
- **Workflows.** `data.yml` draait alleen nog op `main` (niet meer op elke
  branch die `pipeline/` raakt) en bouwt bij de dagelijkse run expliciet
  `main`; pytest zit nu in `ci.yml` naast de Swift-tests zodat tests merges
  bewaken en niet de scrape. `requirements.txt` staat op exacte versies en
  elke workflow heeft expliciete `permissions`.
- **Dode code weg.** De migratie uit de v1-webapp (die bestond één dag,
  0.01.0) en de v1-tak in de sync zijn verwijderd; wie een stand in de oude
  `{results}`-vorm op een sync-endpoint heeft staan krijgt die niet meer
  binnen. Ook weg: de verwijzing naar een spec die niet in de repo staat.
- **Docs en tests.** README zonder de ratingmarge (weg sinds 0.03.0),
  data-audit.md beschrijft de snapshots als fixtures, `bundled-teams.json`
  is een verse kopie van `data/teams.json`. Nieuw: `docs/BACKLOG.md` met de
  open stories (TK-08 en verder), een test dat dedup nooit een hogere ster
  wegdropt, en een test op de parse-guard.

- **De iOS/Mac-engine filterde nog wél op ratingverschil.** In 0.03.0 verdween
  `maxRatingDelta` uit de webapp, maar `TeamkiezeerKit/DrawEngine` trok nog
  altijd uniform over de *paren* binnen delta 2. Gevolg: teams die met hun
  squad rating aan de rand van hun sterbucket zaten kregen minder
  tegenstanders en dus minder kans (spreiding 1,77x), en twee teams konden
  helemaal nooit vallen — Paris FC (4★, rating 72 tussen clubs van 75+) en
  Al Hazem. De versoepelingsladder redde die niet, want zolang de pool ergens
  één geldig paar heeft komt de engine nooit aan trap 1 toe. De engine trekt
  nu, net als de webapp, twee teams uniform binnen de sterbucket: elk trekbaar
  team zit exact op 2/N. Daarmee vervalt de instelling "Max. rating-verschil"
  in het Rules-scherm; de rating blijft op de kaart en in de balansmeter staan.
- **Het herhaalfilter keek in de webapp alleen naar gespeelde matches**, niet
  naar de rolls. Doorrollen filterde dus niets weg, ook niet als je 'm hoger
  zette. Hij telt nu élke recente trekking — rolls, de gekozen eindmatch en
  gespeelde matches — nieuwste eerst, en een paar dat zowel gerold als
  gespeeld is telt één keer.
- **Herhaalfilter versoepelt niet meer alles-of-niets.** Past er met de
  ingestelde diepte geen paar meer (kleine pool, bijvoorbeeld 8 clubs op
  5 sterren), dan krimpt het venster stap voor stap tot er wél een paar past
  in plaats van het filter helemaal te laten vallen. De kaart meldt hoe ver
  hij nog terugkeek: "herhaalfilter beperkt tot 3 draws".
- **"Niet herhalen binnen" standaard op 6** (was 0), gelijk aan de iOS-app.
  De opslagsleutel is `rules6`: bestaande toestellen starten dus eenmalig op
  de nieuwe defaults, wat meteen een league-filter opruimt dat ooit per
  ongeluk dichtstond.
- **Nieuw: `pipeline/draw_audit.py`.** Rekent de exacte trekkingskans per team,
  league en land uit voor een filterstand, meldt structureel onbereikbare
  teams en de spreiding tussen de wel-trekbare teams.

## 0.03.2 — 2026-08-22

- **Databuild draait nu dagelijks (08:00 Europe/Amsterdam) i.p.v. wekelijks.**
  `.github/workflows/data.yml` cron gewijzigd naar `0 6 * * *`; teksten in
  app-footer, README en docs die "wekelijks" noemden zijn meegewerkt naar
  "dagelijks". Cron is UTC en volgt de zomertijd niet automatisch — 06:00 UTC
  komt tijdens CET (winter) op 07:00 lokaal binnen; zie het commentaar bij de
  cron-regel om 'm dan terug te zetten naar `0 7 * * *`.

## 0.03.1 — 2026-08-22

- **Landenteams hadden nooit een crest.** De scrape-bronnen tonen
  landenteams als platte tekst zonder logo per team, dus `crestURL` bleef
  altijd `null` en de kaart viel stil terug op de lege plaatshouder (zichtbaar
  op alle landenteam-matchups). `pipeline/build_teams.py` vult `crestURL`
  nu met een vlag (`pipeline/flags.json` -> flagcdn.com) per landenteam; de
  audit faalt hard als een landenteam alsnog zonder crest blijft.

## 0.03.0 — 2026-08-22

- **Max ratingverschil is weg.** Gelijk aantal sterren is dé
  eerlijkheidsregel; de squad rating staat nog op de kaarten maar filtert
  niet meer. De relaxatieladder is daarmee ook simpeler (alleen het
  herhaalfilter kan nog loslaten).
- **"Niet herhalen binnen" standaard op 0** (was 6).
- Geen flikkerende teller meer bij het laden: de kopregel verschijnt pas
  als de verse dataset binnen is, in plaats van eerst de ingebakken
  offline-set te tonen en daarna om te klappen.
- Kopregel toont nu "EA FC 26", de datadatum als dd-mm en het
  app-versienummer — versie is zo altijd zichtbaar op het hoofdscherm.

## 0.02.0 — 2026-08-22

- Nieuwe standaardinstellingen: Teams op **Mix**, **vaste ster 4**,
  vrouwenteams uit, max ratingverschil 2, cooldown 6, alle leagues aan.
  Bestaande toestellen krijgen deze defaults ook (instellingen-reset).
- League-teller in de Filters-sheet gefixt (telde onzichtbare
  vrouwencompetities mee: "35 van 32 aan").
- Versiebeheer: zichtbaar versienummer in de app + dit changelog.
- Sterren-correcties: `pipeline/overrides.json` — een gemelde foute ster
  (of squad rating) wordt daar vastgelegd en overleeft elke weekly scrape;
  de build meldt het zodra de bron is bijgetrokken. Sterren zijn leidend,
  de squad rating blijft gewoon zichtbaar op de kaarten.

## 0.01.1 — 2026-08-21

- Herontwerp van de webapp (v3): kaart-materiaal per sterrating, rustiger
  draw-ceremony, Filters/Stand als sheets, desktop-rail.
- Eindmatch-flow: GENERATE → KIES → optioneel score invullen (met
  verplicht "'t stoeltje"); ongescoorde matches blijven "niet gespeeld".
- Stand & rapportage als aparte popup; history verwijderbaar (gekoppeld);
  gedeelde stand via optionele Sync-URL (`hosting/sync.php`).
- Live op https://evenmatch.prulwerk.nl (GitHub Pages, main-root).

## 0.01.0 — 2026-08-20

- Eerste werkende versie: Python-scrapepipeline met weekly GitHub Action
  en zelf-audit, seedbare matching-engine (identieke sterren, clubs nooit
  tegen landen, ratingdelta, cooldown), iOS-app (SwiftUI) + ongesigneerde
  IPA en Mac-dmg uit CI, webapp op GitHub Pages.
