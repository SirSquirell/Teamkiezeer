import XCTest
@testable import TeamkiezeerKit

final class GameTitleTests: XCTestCase {
    /// Repo-root vanaf dit bestand: app/TeamkiezeerKit/Tests/TeamkiezeerKitTests/.
    private let root = URL(fileURLWithPath: #filePath)
        .deletingLastPathComponent().deletingLastPathComponent()
        .deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent()

    func testNewestTitleIsDefault() {
        XCTAssertEqual(GameTitle.all.first?.id, "fc27")
        XCTAssertEqual(GameTitle.byId(nil).id, "fc27")
        XCTAssertEqual(GameTitle.byId("bestaat-niet").id, "fc27")
        XCTAssertEqual(GameTitle.byId("fc26").label, "FC 26")
    }

    func testEveryTitleHasDecodableDataAndBundledSnapshot() throws {
        for title in GameTitle.all {
            let remote = root.appendingPathComponent("data").appendingPathComponent(title.file)
            let bundled = root.appendingPathComponent("app/Teamkiezeer/Resources")
                .appendingPathComponent(title.bundledResource + ".json")
            for url in [remote, bundled] {
                let doc = try TeamsDocument.decode(from: Data(contentsOf: url))
                XCTAssertEqual(doc.game, title.label, url.lastPathComponent)
                XCTAssertFalse(doc.teams.isEmpty, url.lastPathComponent)
            }
        }
    }

    func testSwitchingEnablesOnlyLeaguesTheDeviceNeverSaw() {
        let next = [
            League(id: "eng.1", name: "Premier League", countryCode: "ENG", womens: false, defaultWhitelist: true),
            League(id: "mex.1", name: "Liga MX", countryCode: "MEX", womens: false, defaultWhitelist: false),
        ]
        XCTAssertEqual(GameTitle.leaguesToEnable(previous: ["eng.1", "ned.1"], next: next), ["mex.1"])
    }
}
