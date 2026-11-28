plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "de.kiaffairs.voiceaffairs"
    compileSdk = 34
    buildToolsVersion = "34.0.0"

    defaultConfig {
        applicationId = "de.kiaffairs.voiceaffairs"
        minSdk = 30
        targetSdk = 34
        versionCode = 1
        versionName = "0.1.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            // Signiert mit dem Debug-Schlüssel, nur zum Seitenladen auf Claus' Gerät.
            signingConfig = signingConfigs.getByName("debug")
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
    lint { abortOnError = true }
}

dependencies {
    // Nur für JVM-Tests: echtes org.json statt des Android-Platzhalters.
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.json:json:20240303")
}
