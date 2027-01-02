plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("com.chaquo.python")
}

android {
    namespace = "com.voxellive.independent"
    compileSdk = 34

    defaultConfig {
        // Dedicated Android 10-14 build: separate package and private app-data sandbox.
        // This APK installs beside the current VoxelLive app and never updates it.
        applicationId = "com.voxellive.independent.android1014"
        minSdk = 29
        targetSdk = 34
        versionCode = 41014
        versionName = "4.0.2-Android10-14"

        ndk {
            // The bundled CPython 3.14 native payload is arm64-v8a only.
            abiFilters += listOf("arm64-v8a")
        }
    }

    buildFeatures {
        buildConfig = true
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
    }

    androidResources {
        // The .imy files are already ZIP archives. Avoid compressing them again in the APK.
        noCompress += listOf("imy")
    }
}

chaquopy {
    defaultConfig {
        // Keep the same bundled backend/Python ABI as the current VoxelLive release.
        version = "3.14"
        buildPython("python3.14")
    }
}
