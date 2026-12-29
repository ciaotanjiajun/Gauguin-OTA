import com.android.build.gradle.internal.api.BaseVariantOutputImpl

// :app — Android application module. Empty by design at this stage; the
// real share intent handling (#24), settings UI, and device list land in
// later issues. This module's job is to wire :service-android,
// :discovery-android, and :core-protocol together.

plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.android)
}

data class ReleaseSigningInputs(
    val keystoreFile: String,
    val keystorePassword: String,
    val keyAlias: String,
    val keyPassword: String,
)

fun isReleaseTaskRequested(): Boolean =
    gradle.startParameter.taskNames.any { taskName ->
        taskName.substringAfterLast(':').contains("release", ignoreCase = true)
    }

fun releaseSigningInputs(releaseTaskRequested: Boolean): ReleaseSigningInputs? {
    fun propertyOrEnvironment(name: String): String? =
        providers
            .gradleProperty(name)
            .orElse(providers.environmentVariable(name))
            .orNull
            ?.takeIf { it.isNotBlank() }

    val values =
        mapOf(
            "KEYSTORE_FILE" to propertyOrEnvironment("KEYSTORE_FILE"),
            "KEYSTORE_PASSWORD" to propertyOrEnvironment("KEYSTORE_PASSWORD"),
            "KEY_ALIAS" to propertyOrEnvironment("KEY_ALIAS"),
            "KEY_PASSWORD" to propertyOrEnvironment("KEY_PASSWORD"),
        )
    val present = values.filterValues { it != null }
    if (present.isEmpty()) {
        return null
    }

    val missing = values.filterValues { it == null }.keys
    if (missing.isNotEmpty()) {
        if (releaseTaskRequested) {
            error("Release signing config is incomplete. Missing: ${missing.joinToString()}")
        }
        return null
    }

    return ReleaseSigningInputs(
        keystoreFile = values.getValue("KEYSTORE_FILE")!!,
        keystorePassword = values.getValue("KEYSTORE_PASSWORD")!!,
        keyAlias = values.getValue("KEY_ALIAS")!!,
        keyPassword = values.getValue("KEY_PASSWORD")!!,
    )
}

val releaseSigningInputs = releaseSigningInputs(isReleaseTaskRequested())

android {
    namespace = "org.lineageos.huchuan"
    compileSdk =
        libs.versions.compileSdk
            .get()
            .toInt()

    defaultConfig {
        applicationId = "org.lineageos.huchuan"
        minSdk =
            libs.versions.minSdk
                .get()
                .toInt()
        targetSdk =
            libs.versions.targetSdk
                .get()
                .toInt()
        versionCode = 2026123001
        versionName = "20261230.1"

        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    // Distribution channel split (#331 / #332). `github` is the build published
    // to GitHub Releases (today's behavior, and the flavor CI and release.yml
    // build); `fdroid` is the build F-Droid compiles from source. Neither
    // flavor adds an applicationIdSuffix: both are `org.lineageos.huchuan`, with
    // the debug build type's `.debug` suffix on top. Flavor-specific code and
    // resources go in `src/github/` and `src/fdroid/` (kotlin/, res/,
    // AndroidManifest.xml); flavor-specific JVM tests go in `src/testGithub/`
    // and `src/testFdroid/`.
    //
    // The BuildConfig flags below are the seams the per-flavor behavior hangs
    // off. Read the flag; never compare DISTRIBUTION strings at call sites.
    //  - DISTRIBUTION: "github" / "fdroid", for diagnostics (bug reports, About).
    //  - AUTO_UPDATE_CHECK_DEFAULT: default of the background GitHub update
    //    check toggle when the user has not chosen explicitly (#335).
    //  - IN_APP_UPDATE_INSTALL_ENABLED: whether the app may download and
    //    install an update APK itself (#335).
    // fdroid turns both off (#335): the GitHub check is opt-in, and F-Droid
    // delivers updates, so the in-app download/install code, permission, and
    // components live only in src/github/.
    flavorDimensions += "distribution"
    productFlavors {
        create("github") {
            dimension = "distribution"
            isDefault = true
            buildConfigField("String", "DISTRIBUTION", "\"github\"")
            buildConfigField("boolean", "AUTO_UPDATE_CHECK_DEFAULT", "true")
            buildConfigField("boolean", "IN_APP_UPDATE_INSTALL_ENABLED", "true")
        }
        create("fdroid") {
            dimension = "distribution"
            buildConfigField("String", "DISTRIBUTION", "\"fdroid\"")
            buildConfigField("boolean", "AUTO_UPDATE_CHECK_DEFAULT", "false")
            buildConfigField("boolean", "IN_APP_UPDATE_INSTALL_ENABLED", "false")
        }
    }

    signingConfigs {
        if (releaseSigningInputs != null) {
            create("release") {
                storeFile = file(releaseSigningInputs.keystoreFile)
                storePassword = releaseSigningInputs.keystorePassword
                keyAlias = releaseSigningInputs.keyAlias
                keyPassword = releaseSigningInputs.keyPassword
            }
        }
    }

    buildTypes {
        debug {
            applicationIdSuffix = ".debug"
            isDebuggable = true
        }
        release {
            isMinifyEnabled = false
            if (releaseSigningInputs != null) {
                signingConfig = signingConfigs.getByName("release")
            }
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    testOptions {
        unitTests {
            // AppThemeInflationTest inflates every layout under every app
            // theme with Robolectric, which needs the merged resources.
            isIncludeAndroidResources = true
            // Those passes (also with wallpaper colors) plus a second
            // Robolectric SDK (28, for the pre-Android 12 theme test) do not
            // fit Gradle's default 512 MB test heap.
            all { it.maxHeapSize = "1g" }
        }
    }

    buildFeatures {
        viewBinding = true
        // BuildConfig is opt-in on AGP 8+; UpdateRepository reads
        // BuildConfig.VERSION_NAME to compare the installed app against
        // the latest GitHub release tag, and the distribution flavors'
        // flags (see productFlavors) live there, so it needs to be generated.
        buildConfig = true
    }

    // Do not embed the encrypted dependency-metadata block in the APK signing
    // block or AAB: only Google Play can read it, and F-Droid flags it as an
    // opaque blob that breaks reproducible-build verification.
    // https://f-droid.org/docs/Reproducible_Builds/
    dependenciesInfo {
        includeInApk = false
        includeInBundle = false
    }
}

android {
    packaging {
        resources {
            excludes += setOf(
                "META-INF/INDEX.LIST",
                "META-INF/io.netty.versions.properties",
                "META-INF/DEPENDENCIES",
                "META-INF/LICENSE",
                "META-INF/LICENSE.txt",
                "META-INF/NOTICE",
                "META-INF/NOTICE.txt",
                "META-INF/AL2.0",
                "META-INF/LGPL2.1",
            )
        }
    }
}

android.applicationVariants.configureEach {
    if (buildType.name != "release") {
        return@configureEach
    }

    val applicationId = applicationId
    val versionName =
        mergedFlavor.versionName
            ?: error("Release APK filename requires a versionName.")

    // The github flavor keeps the exact `<applicationId>-<versionName>.apk`
    // name release.yml uploads and UpdateApkAssets matches. The fdroid flavor
    // gets a `-fdroid` suffix so a local `assembleRelease` (which now builds
    // both flavors) never yields two identically named APKs; F-Droid's build
    // server ignores the filename.
    val flavorSuffix = if (flavorName == "github") "" else "-$flavorName"

    outputs.configureEach {
        (this as BaseVariantOutputImpl).outputFileName = "Huchuan-$versionName$flavorSuffix.apk"
    }
}

kotlin {
    jvmToolchain(17)
}

dependencies {
    implementation(project(":core-protocol"))
    implementation(project(":service-android"))
    implementation(project(":discovery-android"))
    implementation(project(":catshare"))

    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.appcompat)
    implementation(libs.androidx.activity.ktx)
    implementation(libs.androidx.fragment.ktx)
    implementation(libs.androidx.recyclerview)
    // Spring physics (SpringAnimation) used by ExpressiveMotion.
    implementation(libs.androidx.dynamicanimation)
    implementation(libs.androidx.lifecycle.runtime.ktx)
    implementation(libs.kotlinx.coroutines.android)

    // Material Components for Android — provides BottomNavigationView for
    // the in-app bottom-nav between the Send/Receive tab and the Settings
    // tab in MainActivity. The activity theme uses the
    // MaterialComponents.*.Bridge variant so existing AppCompat-based
    // widgets keep working unchanged.
    implementation(libs.material)

    // ZXing core — pure-Java QR encoder used to render the Quick Share QR
    // URL as a scannable bitmap on ShowQrActivity (#84). Only the encoder
    // (`QRCodeWriter`) is pulled in; the Android camera/scanner side of
    // ZXing (`zxing-android-embedded`) is intentionally not used.
    implementation(libs.zxing.core)

    // Embedded Flutter workbench (主界面 + 设置). Built from work/huchuan-ui
    // and vendored into flutter-local-repo so OTA/APK builds are reproducible.
    implementation("dev.bluehouse.huchuan_ui:flutter_release:1.0")

    // NOTE: the self-ADB Wi-Fi stack (libadb-android + Conscrypt + BouncyCastle)
    // was MOVED OUT of :app into :radio-helper. The radios are toggled by the
    // standalone helper APK (which targets API 28 for the legacy capability and
    // self-starts on boot); :app reaches it through the helper's RadioService,
    // so the ADB client must NOT live here. See radio-helper/build.gradle.kts.

    testImplementation(libs.junit4)
    // Robolectric runs AppThemeInflationTest (every layout x every app theme
    // x day/night) on the JVM. JUnit4 runner, like the rest of :app's tests.
    testImplementation(libs.robolectric)
    androidTestImplementation(libs.androidx.test.junit)
    androidTestImplementation(libs.androidx.test.espresso.core)
}
