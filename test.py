import os
import zipfile

project_dir = "ColorInversionTile"

# Complete project structure with fixed resource references
files = {
    # 1. Root Build Configuration
    f"{project_dir}/build.gradle": """plugins {
    id 'com.android.application' version '8.2.2' apply false
}
""",
    f"{project_dir}/settings.gradle": """pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "ColorInversionTile"
include ':app'
""",
    f"{project_dir}/gradle.properties": """org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
android.nonTransitiveRClass=true
""",

    # 2. App Module Build File
    f"{project_dir}/app/build.gradle": """plugins {
    id 'com.android.application'
}

android {
    namespace 'com.example.inversiontile'
    compileSdk 34

    defaultConfig {
        applicationId "com.example.inversiontile"
        minSdk 24
        targetSdk 34
        versionCode 1
        versionName "1.0"
    }

    buildTypes {
        release {
            minifyEnabled false
            proguardFiles getDefaultProguardFile('proguard-android-optimize.txt'), 'proguard-rules.pro'
        }
    }
    compileOptions {
        sourceCompatibility JavaVersion.VERSION_17
        targetCompatibility JavaVersion.VERSION_17
    }
}

dependencies {
    implementation 'androidx.appcompat:appcompat:1.6.1'
}
""",

    # 3. Android Manifest (Fixed icon path to point to existing drawable)
    f"{project_dir}/app/src/main/AndroidManifest.xml": """<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <application
        android:allowBackup="true"
        android:icon="@drawable/ic_invert_colors"
        android:label="@string/app_name"
        android:supportsRtl="true"
        android:theme="@style/Theme.AppCompat">

        <service
            android:name=".InvertTileService"
            android:exported="true"
            android:icon="@drawable/ic_invert_colors"
            android:label="@string/tile_label"
            android:permission="android.permission.BIND_QUICK_SETTINGS_TILE">
            <intent-filter>
                <action android:name="android.service.quicksettings.action.QS_TILE" />
            </intent-filter>
        </service>

    </application>

</manifest>
""",

    # 4. Java Service Code
    f"{project_dir}/app/src/main/java/com/example/inversiontile/InvertTileService.java": r"""package com.example.inversiontile;

import android.os.Build;
import android.service.quicksettings.Tile;
import android.service.quicksettings.TileService;
import androidx.annotation.RequiresApi;

import java.io.BufferedReader;
import java.io.DataOutputStream;
import java.io.InputStreamReader;

@RequiresApi(api = Build.VERSION_CODES.N)
public class InvertTileService extends TileService {

    @Override
    public void onStartListening() {
        super.onStartListening();
        updateTileState();
    }

    @Override
    public void onClick() {
        super.onClick();

        new Thread(() -> {
            boolean isCurrentlyEnabled = isDisplayInversionEnabled();
            String newValue = isCurrentlyEnabled ? "0" : "1";

            runRootCommand("settings put secure accessibility_display_inversion_enabled " + newValue);

            updateTileState();
        }).start();
    }

    private void updateTileState() {
        Tile tile = getQsTile();
        if (tile != null) {
            boolean isEnabled = isDisplayInversionEnabled();
            tile.setState(isEnabled ? Tile.STATE_ACTIVE : Tile.STATE_INACTIVE);
            tile.updateTile();
        }
    }

    private boolean isDisplayInversionEnabled() {
        String result = runRootCommand("settings get secure accessibility_display_inversion_enabled");
        return result != null && result.trim().equals("1");
    }

    private String runRootCommand(String command) {
        try {
            Process process = Runtime.getRuntime().exec("su");
            DataOutputStream os = new DataOutputStream(process.getOutputStream());
            BufferedReader is = new BufferedReader(new InputStreamReader(process.getInputStream()));

            os.writeBytes(command + "\n");
            os.writeBytes("exit\n");
            os.flush();

            StringBuilder output = new StringBuilder();
            String line;
            while ((line = is.readLine()) != null) {
                output.append(line);
            }

            process.waitFor();
            return output.toString();
        } catch (Exception e) {
            e.printStackTrace();
            return null;
        }
    }
}
""",

    # 5. Resources
    f"{project_dir}/app/src/main/res/values/strings.xml": """<resources>
    <string name="app_name">Invert Colors Tile</string>
    <string name="tile_label">Invert Colors</string>
</resources>
""",
    f"{project_dir}/app/src/main/res/drawable/ic_invert_colors.xml": """<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="24"
    android:viewportHeight="24">
  <path
      android:fillColor="#FF000000"
      android:pathData="M12,2C6.48,2 2,6.48 2,12s4.48,10 10,10 10,-4.48 10,-10S17.52,2 12,2zM12,20v-16c4.41,0 8,3.59 8,8s-3.59,8 -8,8z"/>
</vector>
""",

    # 6. GitHub Actions Workflow
    f"{project_dir}/.github/workflows/gradle.yml": """name: Build Android APK

on:
  push:
    branches: [ "main", "master" ]
  pull_request:
    branches: [ "main", "master" ]
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up JDK 17
        uses: actions/setup-java@v4
        with:
          java-version: '17'
          distribution: 'temurin'

      - name: Setup Gradle
        uses: gradle/actions/setup-gradle@v3

      - name: Build Debug APK
        run: gradle assembleDebug

      - name: Upload APK Artifact
        uses: actions/upload-artifact@v4
        with:
          name: InvertColorsTile-APK
          path: app/build/outputs/apk/debug/app-debug.apk
"""
}

# Generate directories and write files
for path, content in files.items():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

# Zip project
zip_filename = "ColorInversionTile.zip"
with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for root, dirs, files_in_dir in os.walk(project_dir):
        for file in files_in_dir:
            full_path = os.path.join(root, file)
            rel_path = os.path.relpath(full_path, project_dir)
            zipf.write(full_path, rel_path)

print(f"Project regenerated and zipped as '{zip_filename}' successfully!")
