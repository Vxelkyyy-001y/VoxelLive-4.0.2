# VoxelLive Android 10-14 — Isolated Compatibility Build

This branch is a separate Android compatibility line. It does not change the current
VoxelLive release on `main`, and it does not produce or modify the Windows EXE.

## Isolation rules

- Branch: `android-10-14-compat`.
- Application ID: `com.voxellive.independent.android1014`.
- Current application's package ID remains `com.voxellive.independent`.
- Android installs this as a separate app with its own private files, settings,
  runtime cache, and local data directory. It cannot overwrite the current app's
  private app-data sandbox.
- The app label is `VoxelLive Android 10-14`.
- No Windows build workflow is added or changed.

## Android compatibility range

- Minimum SDK: 29 (Android 10).
- Target SDK: 34 (Android 14).
- Compile SDK: 34.
- Native ABI: `arm64-v8a` only, matching the existing bundled CPython 3.14 payload.

The supported installation range is Android 10 through Android 14 (API 29-34).
This configuration and APK compilation do not by themselves prove runtime behavior
on every Android release or device manufacturer.

## Runtime validation required

Before distributing this APK, test on physical devices or suitable arm64 devices
covering API 29, 30, 31, 32, 33, and 34. Validate:

1. First launch and dashboard loading.
2. Foreground service start, ongoing notification, and Stop action.
3. Notification permission behavior on Android 13 and 14.
4. TikTok LIVE connection and event processing.
5. Minecraft WebSocket connect, disconnect, and reconnect.
6. Gift rules, Gift Icon display, preset import/export, and local saved settings.
7. Public Gift Overlay setup and OBS display.

Do not uninstall the current VoxelLive app to install this compatibility build.
Both package IDs are intentionally distinct.

## Source policy

The Android payload and application features are inherited from the current 4.0.2
source line. This branch changes the Android package identity, minimum SDK,
visible app label, and dedicated Android build workflow. Any Android-specific
compatibility fix must be tested and committed only on this branch first.
