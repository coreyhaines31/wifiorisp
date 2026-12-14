import SwiftUI
import WiFiOrISPCore

/// Runs one test at a time and keeps the latest results.
@MainActor
final class TestsModel: ObservableObject {
    enum Running: Equatable {
        case speed(phase: String, mbps: Double)
        case lag(phase: String, fraction: Double)
    }

    @Published private(set) var running: Running?
    @Published private(set) var speed: SpeedTestResult?
    @Published private(set) var lag: ResponsivenessResult?
    @Published private(set) var error: String?

    private let monitor: MonitorController

    init(monitor: MonitorController) {
        self.monitor = monitor
        let store = monitor.store
        Task {
            let events = await Task.detached {
                store.load(from: Date().addingTimeInterval(-30 * 86400), to: Date()).events
            }.value
            // Newest first, and never over a result from a test run while this loaded.
            for event in events.reversed() {
                switch event.kind {
                case .speedTest(let result): speed = speed ?? result
                case .responsiveness(let result): lag = lag ?? result
                default: break
                }
            }
        }
    }

    /// Starts a speed test, unless a test is already running. `progress` and `completion` are
    /// for the `wifiorisp` command; the window follows `running` instead.
    @discardableResult
    func runSpeedTest(
        progress: (@MainActor @Sendable (String) -> Void)? = nil,
        completion: ((Result<SpeedTestResult, Error>) -> Void)? = nil
    ) -> Bool {
        guard running == nil else { return false }
        Preferences.acceptedMLabTerms = true
        start(.speed(phase: "Finding the nearest M-Lab server", mbps: 0))
        progress?("Finding the nearest M-Lab server")
        let client = NDT7Client(clientVersion: Bundle.main.version)
        Task {
            do {
                let result = try await client.run { phase, mbps in
                    Task { @MainActor in
                        guard case .speed = self.running else { return }
                        self.running = .speed(phase: Self.label(phase), mbps: mbps)
                        progress?(mbps > 0 ? "\(Self.label(phase)): \(Int(mbps.rounded())) Mbps" : Self.label(phase))
                    }
                }
                speed = result
                monitor.record(NetworkEvent(time: result.time, kind: .speedTest(result)))
                completion?(.success(result))
            } catch {
                self.error = error.localizedDescription
                completion?(.failure(error))
            }
            finish()
        }
        return true
    }

    /// Starts a lag test, unless a test is already running.
    @discardableResult
    func runLagTest(
        progress: (@MainActor @Sendable (String) -> Void)? = nil,
        completion: ((Result<ResponsivenessResult, Error>) -> Void)? = nil
    ) -> Bool {
        guard running == nil else { return false }
        start(.lag(phase: ResponsivenessPhase.idle.rawValue, fraction: 0))
        progress?(ResponsivenessPhase.idle.rawValue)
        // Probe the router on the port the monitor found it answering on, so idle and loaded match.
        let router = monitor.routerTarget
        let test = ResponsivenessTest(configURL: Preferences.responsivenessServer) {
            guard let router else { return nil }
            let timeout = ResponsivenessTest.loadedProbeTimeout
            return await TCPProbe.roundTrip(to: router.address, port: router.port, timeout: timeout)
        }
        Task {
            do {
                let result = try await test.run { phase, fraction in
                    Task { @MainActor in
                        guard case .lag = self.running else { return }
                        self.running = .lag(phase: phase.rawValue, fraction: fraction)
                        progress?("\(phase.rawValue): \(Int((fraction * 100).rounded()))%")
                    }
                }
                lag = result
                monitor.record(NetworkEvent(time: result.time, kind: .responsiveness(result)))
                completion?(.success(result))
            } catch {
                self.error = error.localizedDescription
                completion?(.failure(error))
            }
            finish()
        }
        return true
    }

    private func start(_ state: Running) {
        error = nil
        running = state
        monitor.pause()
    }

    private func finish() {
        running = nil
        monitor.resume()
    }

    static func label(_ phase: SpeedTestPhase) -> String {
        switch phase {
        case .locating: "Finding the nearest M-Lab server"
        case .download: "Download"
        case .upload: "Upload"
        }
    }
}

struct TestsView: View {
    @ObservedObject var model: TestsModel

    var body: some View {
        VStack(alignment: .leading, spacing: 18) {
            speedSection
            Divider()
            lagSection
            if model.running != nil {
                Label("Monitoring pauses during the test and resumes automatically.", systemImage: "pause.circle")
                    .font(.callout).foregroundStyle(.secondary)
            } else if let error = model.error {
                VStack(alignment: .leading, spacing: 4) {
                    Label("Test failed", systemImage: "exclamationmark.triangle").font(.headline)
                    Text(error).textSelection(.enabled)
                    Text("Check your connection in the menu bar, then try again.").foregroundStyle(.secondary)
                }
                .font(.callout)
                .fixedSize(horizontal: false, vertical: true)
            }
        }
        .padding(20)
        .frame(width: 520)
    }

    private var speedSection: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("Speed").font(.title3.bold()).accessibilityAddTraits(.isHeader)
            Text("Measures download and upload speed using the nearest Measurement Lab (M-Lab) server. "
                + "M-Lab publishes every result, including your IP address, as open data.")
                .font(.callout)
                .foregroundStyle(.secondary)
                .fixedSize(horizontal: false, vertical: true)
            Link("About M-Lab's data policy", destination: URL(string: "https://www.measurementlab.net/privacy/")!)
                .font(.callout)

            if case .speed(let phase, let mbps) = model.running {
                HStack {
                    ProgressView().controlSize(.small).accessibilityHidden(true)
                    Text("\(phase)\(mbps > 0 ? ": \(Int(mbps.rounded())) Mbps" : "")").monospacedDigit()
                }
            } else {
                Button(Preferences.acceptedMLabTerms ? "Run Speed Test" : "Agree and Run Speed Test") {
                    model.runSpeedTest()
                }
                .disabled(model.running != nil)
                if let speed = model.speed {
                    VStack(alignment: .leading, spacing: 4) {
                        Text("\(ISPReport.mbps(speed.downloadMbps)) down · \(ISPReport.mbps(speed.uploadMbps)) up")
                            .font(.headline.monospacedDigit())
                        Text("Last test: \(speed.time.formatted(date: .abbreviated, time: .shortened))")
                            .font(.caption).foregroundStyle(.secondary)
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(12)
                    .background(.quaternary.opacity(0.5), in: RoundedRectangle(cornerRadius: 8))
                    .accessibilityElement(children: .combine)
                }
            }
        }
    }

    private var lagSection: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("Lag under load").font(.title3.bold()).accessibilityAddTraits(.isHeader)
            Text("Fills your connection in both directions for about 15 seconds and measures how slow round trips get, "
                + "using the IETF responsiveness test. High lag under load (bufferbloat) is why video calls stutter "
                + "while something uploads. Uses a few hundred MB on a fast connection.")
                .font(.callout)
                .foregroundStyle(.secondary)
                .fixedSize(horizontal: false, vertical: true)

            if case .lag(let phase, let fraction) = model.running {
                ProgressView(value: fraction) { Text(phase) }
            } else {
                Button("Test Lag Under Load") { model.runLagTest() }
                    .disabled(model.running != nil)
            }
            if let lag = model.lag {
                VStack(alignment: .leading, spacing: 4) {
                    Text(lag.headline).font(.headline)
                    Text("\(lag.grade.rawValue) responsiveness · \(lag.rpm) round trips per minute")
                        .monospacedDigit()
                        .foregroundStyle(.secondary)
                        .help("More round trips per minute means less lag when the connection is busy.")
                    Text(lag.detail)
                        .font(.callout)
                        .fixedSize(horizontal: false, vertical: true)
                    Text("Last test: \(lag.time.formatted(date: .abbreviated, time: .shortened)) · \(lag.server)")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(12)
                .background(.quaternary.opacity(0.5), in: RoundedRectangle(cornerRadius: 8))
            }
        }
    }
}

extension Bundle {
    var version: String {
        infoDictionary?["CFBundleShortVersionString"] as? String ?? "dev"
    }
}
