pluginManagement {
    repositories {
        google {
            content {
                includeGroupByRegex("com\\.android.*")
                includeGroupByRegex("com\\.google.*")
                includeGroupByRegex("androidx.*")
            }
        }
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        maven { url = uri("${rootDir}/flutter-local-repo") } // embedded Flutter workbench AAR
        google()
        mavenCentral()
        maven { url = uri("https://jitpack.io") } // libadb-android (self-ADB Wi-Fi)
    }
}

rootProject.name = "Huchuan"

include(":app")
include(":catshare")
include(":radio-helper")
include(":service-android")
include(":discovery-android")
include(":core-protocol")
include(":core-protocol-test")
