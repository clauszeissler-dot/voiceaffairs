import XCTest

final class DashboardPresentationTests: XCTestCase {
    func testDurationHandlesHoursAndInvalidInput() {
        XCTAssertEqual(DurationText.clock(65.9), "1:05")
        XCTAssertEqual(DurationText.clock(3661), "1:01:01")
        for value: Double in [-1, .nan, .infinity] { XCTAssertEqual(DurationText.clock(value), "0:00") }
    }
    func testSilentWaveMovesCalmlyAndLoudWaveIsLarger() {
        let quiet = RecordingWaveform.height(index: 2, level: 0, time: 0)
        XCTAssertNotEqual(quiet, RecordingWaveform.height(index: 2, level: 0, time: 1))
        XCTAssertGreaterThan(RecordingWaveform.height(index: 2, level: 1, time: 0), quiet)
        XCTAssertTrue((4...24).contains(quiet))
    }
    func testPausedAndReducedMotionAreStillAndInvalidLevelsAreSafe() {
        for reduced in [false, true] {
            XCTAssertEqual(RecordingWaveform.height(index: 1, level: 1, time: 0, paused: true, reduceMotion: reduced),
                           RecordingWaveform.height(index: 1, level: 0, time: 10, paused: true, reduceMotion: reduced))
        }
        XCTAssertEqual(RecordingWaveform.height(index: 1, level: 0.5, time: 0, reduceMotion: true),
                       RecordingWaveform.height(index: 1, level: 0.5, time: 10, reduceMotion: true))
        for level: Float in [-1, .nan, .infinity, 10] {
            XCTAssertTrue((4...24).contains(RecordingWaveform.height(index: 3, level: level, time: 5)))
        }
    }
    func testModelFilterKeepsSelectedDownloadedAndRecommendedInOrder() {
        XCTAssertEqual(ModelVisibility.filter(["other", "selected", "downloaded", "recommended"], showAll: false,
                                             selected: "selected", recommended: "recommended", downloaded: ["downloaded"], id: { $0 }),
                       ["selected", "downloaded", "recommended"])
        XCTAssertEqual(ModelVisibility.filter(["other", "selected"], showAll: true, selected: "selected",
                                             recommended: nil, downloaded: [], id: { $0 }), ["other", "selected"])
        XCTAssertEqual(ModelVisibility.filter(["other"], showAll: false, selected: "missing",
                                             recommended: nil, downloaded: [], id: { $0 }), [])
    }
    func testRecentGroupsSortNewestFirstAcrossMidnightAndLimitEntries() {
        var calendar = Calendar(identifier: .gregorian)
        calendar.timeZone = TimeZone(secondsFromGMT: 0)!
        let today = Date(timeIntervalSince1970: 1_700_006_400)
        let dates = [today.addingTimeInterval(-60), today.addingTimeInterval(120), today.addingTimeInterval(60)]
        let groups = RecentDictations.groups(dates, calendar: calendar, limit: 2, date: { $0 })
        XCTAssertEqual(groups.count, 1)
        XCTAssertEqual(groups.first?.entries, [dates[1], dates[2]])
        let allGroups = RecentDictations.groups(dates, calendar: calendar, limit: 20, date: { $0 })
        XCTAssertEqual(allGroups.count, 2)
        XCTAssertEqual(allGroups.last?.entries, [dates[0]])
        XCTAssertEqual(RecentDictations.groups(dates, calendar: calendar, limit: -1, date: { $0 }).count, 0)
        XCTAssertEqual(RecentDictations.groups([Date](), calendar: calendar, limit: 10, date: { $0 }).count, 0)
    }
}
