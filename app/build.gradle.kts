plugins {
    id("com.android.application")
}

val playStoreBuild = providers.gradleProperty("playStoreBuild").map(String::toBoolean).orElse(false).get()
val directDataDownload = !playStoreBuild && providers.gradleProperty("directDataDownload").map(String::toBoolean).orElse(false).get()
val testAds = providers.gradleProperty("warzoneMonetisationTest").map(String::toBoolean).orElse(false).get()
val telemetryQa = providers.gradleProperty("warzoneTelemetryQa").map(String::toBoolean).orElse(false).get()
val telemetryProductionFfa = providers.gradleProperty("warzoneTelemetryProductionFfa").map(String::toBoolean).orElse(false).get()
require(!telemetryQa || (testAds && !playStoreBuild)) { "Telemetry QA requires a direct test-ads build" }
require(!telemetryProductionFfa || (!telemetryQa && !playStoreBuild)) { "Production FFA telemetry requires a direct build without QA routing" }
val liveAdApp = providers.gradleProperty("warzoneAdMobAppId").orNull.orEmpty()
val liveAdUnit = providers.gradleProperty("warzoneAdMobRewardedUnit").orNull.orEmpty()
val liveAds = providers.gradleProperty("warzoneMonetisationLive").map(String::toBoolean).orElse(playStoreBuild).get()
require(testAds || !liveAds || (liveAdApp.isNotEmpty() && liveAdUnit.isNotEmpty())) {
    "Live ads require warzoneAdMobAppId and warzoneAdMobRewardedUnit. Use warzoneMonetisationTest=true for demo ads."
}
val monetisation = testAds || liveAds
val publisherKeystore = providers.environmentVariable("WZ_RELEASE_KEYSTORE").orNull
val playGamesConfig = groovy.json.JsonSlurper().parse(file("src/main/assets/warzone/play-games.json")) as Map<*, *>
val playGamesApplicationId = playGamesConfig["gamesApplicationId"]?.toString().orEmpty()

android {
    namespace = "com.rbabbit.blocknight.warzone"
    // Current TLS client needs API37 at compile time; device/behavior levels stay26/36.
    compileSdk { version = release(37) { minorApiLevel = 2 } }

    defaultConfig {
        applicationId = "com.rbabbit.warzonetowers.lab"
        minSdk = 26
        targetSdk = 36
        versionCode = 95_000_314
        versionName = "0.99.205"
        buildConfigField("boolean", "TELEMETRY_QA", telemetryQa.toString())
        buildConfigField("boolean", "TELEMETRY_PRODUCTION_FFA", telemetryProductionFfa.toString())
        buildConfigField("String", "TELEMETRY_QA_ENDPOINT", if (telemetryQa) "\"http://127.0.0.1:8970/api/game-mode-count\"" else "\"\"")
        buildConfigField("boolean", "DIRECT_DATA_DOWNLOAD", directDataDownload.toString())
        buildConfigField("boolean", "PLAY_STORE_BUILD", playStoreBuild.toString())
        buildConfigField("boolean", "MONETISATION_ENABLED", monetisation.toString())
        buildConfigField("boolean", "MONETISATION_TEST", testAds.toString())
        buildConfigField("String", "REWARDED_AD_UNIT", "\""+(if (testAds) "ca-app-pub-3940256099942544/5224354917" else liveAdUnit)+"\"")
        resValue("string", "warzone_admob_app_id", if (testAds || !monetisation) "ca-app-pub-3940256099942544~3347511713" else liveAdApp)
        resValue("string", "play_games_application_id", playGamesApplicationId)
    }

    buildFeatures { buildConfig = true; resValues = true }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    androidResources {
        noCompress += if (directDataDownload) listOf("data", "ogg") else listOf("wasm", "data", "ogg")
        if (directDataDownload) ignoreAssetsPatterns += "*.data"
        if (playStoreBuild) ignoreAssetsPatterns += "direct-game-data.json"
    }

    // Keep private signing inputs outside the project, archives and command line.
    signingConfigs {
        create("publisher") {
            publisherKeystore?.let { storeFile = file(it) }
            storePassword = providers.environmentVariable("WZ_RELEASE_STORE_PASSWORD").orNull
            keyAlias = providers.environmentVariable("WZ_RELEASE_KEY_ALIAS").orNull
            keyPassword = providers.environmentVariable("WZ_RELEASE_KEY_PASSWORD").orNull
        }
    }
    buildTypes {
        getByName("release") {
            isDebuggable = false
            isMinifyEnabled = false
            isShrinkResources = false
            if (publisherKeystore != null) signingConfig = signingConfigs.getByName("publisher")
        }
    }
    if (playStoreBuild) {
        assetPacks += listOf(":warzone-data")
        sourceSets {
            getByName("release") {
                manifest.srcFile("src/playRelease/AndroidManifest.xml")
                java.directories.add("src/playRelease/java")
            }
        }
    } else if (directDataDownload) {
        // Native executable/loader files stay in the APK; only immutable data is downloaded.
        sourceSets.getByName("main").assets.directories.add("../warzone-data/src/main/assets")
    } else {
        // Direct APKs retain the full game data inside the APK. Google Play receives
        // the same files through the install-time warzone-data asset pack instead.
        sourceSets.getByName("main").assets.directories.add("../warzone-data/src/main/assets")
    }
    if (telemetryQa) {
        sourceSets.getByName("release").manifest.srcFile("src/telemetryQa/AndroidManifest.xml")
        sourceSets.getByName("release").res.directories.add("src/telemetryQa/res")
    }
}

dependencies {
    implementation("androidx.work:work-runtime:2.7.0")
    implementation("com.squareup.okhttp3:okhttp:5.5.1")
    implementation("org.chromium.net:cronet-bundled:500.1.0")
    implementation("androidx.webkit:webkit:1.18.0")
    implementation("com.google.android.gms:play-services-games-v2:22.1.0")
    implementation("com.google.android.gms:play-services-ads:25.5.0")
    implementation("com.google.android.ump:user-messaging-platform:4.0.0")
    implementation("com.android.billingclient:billing:9.1.0")
    if (playStoreBuild) {
        implementation("com.google.android.play:app-update:2.1.0")
    }
}

tasks.withType<org.gradle.api.tasks.compile.JavaCompile>().configureEach {
    options.encoding = "UTF-8"
    if (playStoreBuild) {
        val directUpdaterRoot = file("src/main/java").canonicalFile.toPath()
        exclude { entry ->
            entry.file.name.startsWith("AppUpdate") &&
                entry.file.canonicalFile.toPath().startsWith(directUpdaterRoot)
        }
    }
}
