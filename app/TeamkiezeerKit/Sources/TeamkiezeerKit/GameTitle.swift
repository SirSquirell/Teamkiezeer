import Foundation

/// De titels die de app kent, nieuwste eerst. Moet kloppen met
/// pipeline/games.json en de GAMES-tabel in app.js; een pipeline-test
/// bewaakt dat.
public struct GameTitle: Hashable, Identifiable, Sendable {
    public let id: String
    public let label: String
    /// Bestandsnaam in data/ op GitHub.
    public let file: String
    /// Naam van de meegeleverde snapshot in de app-bundle (zonder .json).
    public let bundledResource: String

    public static let all: [GameTitle] = [
        GameTitle(id: "fc27", label: "FC 27", file: "teams-fc27.json", bundledResource: "bundled-teams-fc27"),
        GameTitle(id: "fc26", label: "FC 26", file: "teams.json", bundledResource: "bundled-teams"),
    ]

    /// Onbekend of leeg id: de nieuwste titel.
    public static func byId(_ id: String?) -> GameTitle {
        all.first { $0.id == id } ?? all[0]
    }

    public var remoteURL: URL {
        URL(string: "https://raw.githubusercontent.com/SirSquirell/Teamkiezeer/main/data/\(file)")!
    }

    /// Leagues die na een titelwissel aan moeten: alles wat het toestel in de
    /// vorige set niet kende. Wat je zelf uitzette blijft uit.
    public static func leaguesToEnable(previous: Set<String>, next: [League]) -> [String] {
        next.map(\.id).filter { !previous.contains($0) }
    }
}
