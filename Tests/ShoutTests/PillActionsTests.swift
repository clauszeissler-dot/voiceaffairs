import XCTest

final class PillActionsTests: XCTestCase {
    func testEachActionCallsOnlyItsExistingHandlerOnce() {
        for (index, action) in PillAction.allCases.enumerated() {
            var calls = [0, 0, 0]
            action.perform(dictation: { calls[0] += 1 }, notetaker: { calls[1] += 1 }, scratchpad: { calls[2] += 1 })
            XCTAssertEqual(calls, (0..<3).map { $0 == index ? 1 : 0 })
        }
    }

    func testMeetingLabelFollowsRecorderWithoutChangingOtherActions() {
        XCTAssertEqual(PillAction.notetaker.title(isMeetingRecording: false), "Notetaker starten")
        XCTAssertEqual(PillAction.notetaker.title(isMeetingRecording: true), "Notetaker stoppen")
        for running in [false, true] {
            XCTAssertEqual(PillAction.dictation.title(isMeetingRecording: running), "Diktieren")
            XCTAssertEqual(PillAction.scratchpad.title(isMeetingRecording: running), "Scratchpad")
        }
    }

    func testDefaultOnAndRightEdgePreserveExplicitPreferences() {
        let name = "PillActionsTests.\(UUID().uuidString)"
        let defaults = UserDefaults(suiteName: name)!
        defer { defaults.removePersistentDomain(forName: name) }
        XCTAssertTrue(PillPreferences.isEnabled(in: defaults))
        XCTAssertEqual(PillPreferences.anchor(in: defaults), "rightCenter")
        defaults.set(false, forKey: "persistentPill")
        defaults.set("topLeft", forKey: "pillAnchor")
        let reloaded = UserDefaults(suiteName: name)!
        XCTAssertFalse(PillPreferences.isEnabled(in: reloaded))
        XCTAssertEqual(PillPreferences.anchor(in: reloaded), "topLeft")
    }

    func testSavedPlacementRoundTripsOnAnotherScreen() throws {
        let screen = CGRect(x: 0, y: 0, width: 1000, height: 800)
        let saved = PanelPlacement.save(CGRect(x: 900, y: 400, width: 40, height: 30), in: screen, screen: "test")
        let restored = PanelPlacement.restore(try JSONDecoder().decode(PanelPlacement.Saved.self, from: JSONEncoder().encode(saved)), in: screen, minSize: CGSize(width: 40, height: 30))
        XCTAssertEqual(restored, CGRect(x: 900, y: 400, width: 40, height: 30))
        let fraction = PillPlacement.fraction(of: CGPoint(x: 920, y: 415), in: screen)
        let center = PillPlacement.center(for: fraction, in: CGRect(x: 0, y: 0, width: 2000, height: 1600))
        XCTAssertEqual(center.x, 1840, accuracy: 0.0001)
        XCTAssertEqual(center.y, 830, accuracy: 0.0001)
    }
}
