import Foundation
import Observation
import TeamkiezeerKit

/// Datalaag per titel: remote → cache → bundled snapshot, in die volgorde.
/// De app moet volledig bruikbaar zijn op een bank met slechte wifi.
@Observable
@MainActor
final class TeamStore {
    enum Source: String {
        case remote = "GitHub"
        case cache = "cache"
        case bundled = "ingebouwde snapshot"
    }

    private(set) var document: TeamsDocument?
    private(set) var source: Source = .bundled
    private(set) var isRefreshing = false
    private(set) var lastError: String?
    @ObservationIgnored private var refreshingId: String?

    /// De gekozen titel; standaard de nieuwste. Bewaard tussen launches.
    private(set) var game: GameTitle = GameTitle.byId(UserDefaults.standard.string(forKey: "gameId"))

    var lastFetched: Date? {
        get {
            access(keyPath: \.lastFetched)
            return UserDefaults.standard.object(forKey: lastFetchedKey) as? Date
        }
        set {
            withMutation(keyPath: \.lastFetched) {
                UserDefaults.standard.set(newValue, forKey: lastFetchedKey)
            }
        }
    }

    var teams: [Team] { document?.teams ?? [] }
    var leagues: [League] { document?.leagues ?? [] }
    var defaultWhitelist: [String] { leagues.filter(\.defaultWhitelist).map(\.id) }

    /// FC 26 houdt de sleutel van voor de titelkeuze, zodat zijn cache-datum blijft kloppen.
    private var lastFetchedKey: String { game.id == "fc26" ? "lastFetched" : "lastFetched.\(game.id)" }

    /// Cache per titel in Application Support, onder dezelfde naam als in data/.
    private var cacheURL: URL {
        let dir = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0]
        try? FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
        return dir.appendingPathComponent(game.file)
    }

    /// Wissel van titel: laadt meteen de lokale set (cache of bundled), zodat
    /// de app nooit leeg staat. Verversen vanaf GitHub doet de aanroeper.
    func select(_ title: GameTitle) {
        guard title != game else { return }
        game = title
        UserDefaults.standard.set(title.id, forKey: "gameId")
        lastError = nil
        loadLocal()
    }

    /// Leagues uit de huidige set die dit toestel nog nooit zag; markeert ze
    /// meteen als gezien. Een toestel van voor de titelkeuze kende alleen
    /// FC 26, dus die lijst geldt dan als al gezien.
    func takeUnseenLeagues() -> [String] {
        let key = "seenLeagues"
        let stored = UserDefaults.standard.stringArray(forKey: key)
        let seen = Set(stored ?? Self.bundledLeagueIds("bundled-teams"))
        let unseen = GameTitle.leaguesToEnable(previous: seen, next: leagues)
        if stored == nil || !unseen.isEmpty {
            UserDefaults.standard.set(seen.union(unseen).sorted(), forKey: key)
        }
        return unseen
    }

    private static func bundledLeagueIds(_ resource: String) -> [String] {
        guard let url = Bundle.main.url(forResource: resource, withExtension: "json"),
              let data = try? Data(contentsOf: url),
              let doc = try? TeamsDocument.decode(from: data) else { return [] }
        return doc.leagues.map(\.id)
    }

    /// Synchronoon bij launch: cache als die er is, anders bundled. Nooit leeg.
    func loadLocal() {
        if let data = try? Data(contentsOf: cacheURL),
           let doc = try? TeamsDocument.decode(from: data),
           doc.game == game.label {
            document = doc
            source = .cache
            return
        }
        loadBundled()
    }

    private func loadBundled() {
        guard let url = Bundle.main.url(forResource: game.bundledResource, withExtension: "json"),
              let data = try? Data(contentsOf: url),
              let doc = try? TeamsDocument.decode(from: data) else {
            assertionFailure("\(game.bundledResource).json ontbreekt of is kapot")
            return
        }
        document = doc
        source = .bundled
    }

    /// Remote refresh met 5s timeout; bij succes naar Application Support.
    /// Bij falen blijft de huidige (cache/bundled) data gewoon staan.
    func refresh() async {
        // Eén verversing per titel tegelijk; een wissel halverwege start er een voor de nieuwe.
        let title = game
        guard refreshingId != title.id else { return }
        refreshingId = title.id
        isRefreshing = true
        lastError = nil
        defer {
            if refreshingId == title.id { refreshingId = nil }
            isRefreshing = refreshingId != nil
        }

        var request = URLRequest(url: title.remoteURL)
        request.timeoutInterval = 5
        request.cachePolicy = .reloadIgnoringLocalCacheData
        do {
            let (data, response) = try await URLSession.shared.data(for: request)
            guard let http = response as? HTTPURLResponse, http.statusCode == 200 else {
                throw URLError(.badServerResponse)
            }
            let doc = try TeamsDocument.decode(from: data)
            // Tijdens het ophalen van titel gewisseld: dit antwoord hoort bij de oude.
            guard title == game else { return }
            document = doc
            source = .remote
            lastFetched = Date()
            try? data.write(to: cacheURL, options: .atomic)
        } catch let DataError.unsupportedSchema(version) where title == game {
            lastError = "Dataset heeft schema v\(version); deze app-build begrijpt t/m v\(TeamsDocument.supportedSchemaVersion). Update de app."
        } catch where title == game {
            lastError = "Verversen mislukt; huidige data blijft staan."
        } catch {
            // Fout van een titel waar inmiddels van weggewisseld is: niet tonen.
        }
    }
}
