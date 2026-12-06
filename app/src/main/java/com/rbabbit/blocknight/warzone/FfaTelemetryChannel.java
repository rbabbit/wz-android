package com.rbabbit.blocknight.warzone;

/** Fixed build channel. QA history and jobs are never imported into production. */
final class FfaTelemetryChannel {
    private FfaTelemetryChannel() {}
    static boolean enabled() { return BuildConfig.TELEMETRY_QA || BuildConfig.TELEMETRY_PRODUCTION_FFA; }
    static String environment() { return BuildConfig.TELEMETRY_QA ? "qa" : "production"; }
    static String endpoint() {
        return BuildConfig.TELEMETRY_QA ? "http://127.0.0.1:8970/api/game-mode-count"
                : "https://wz2100.uk/api/game-mode-count";
    }
    static String databaseName() { return "ffa_telemetry_" + environment() + "_v3.db"; }
    static String workPrefix() { return "ffa-v3-" + environment() + "-"; }
    static boolean captures(String mode, boolean resumed) {
        return enabled() && "ffa".equals(mode) && (BuildConfig.TELEMETRY_QA || !resumed);
    }
    static boolean matches(String environment, String endpoint) {
        return enabled() && environment().equals(environment) && endpoint().equals(endpoint);
    }
}
