# Releasing

## Published v2.1.0 snapshot

- Published: 2026-11-30 UTC; tag commit: `15dbabfce66103bdfcb81d0e993698f40622c0b8`.
- Release page: [v2.1.0](https://github.com/MackyBMC/GrandOrgue-Keylabs-Essential-SimpleConsole/releases/tag/v2.1.0).
- Assets: `KeyLabGrandOrgueBridge-2.1.0-setup.exe`, `KeyLabGrandOrgueBridge-portable-windows.zip`, `KeyLabGrandOrgueBridge-linux.tar.gz`, and `SHA256SUMS.txt`.
- Windows is supported. Linux is experimental and needs real-hardware validation; macOS is deferred.
- The release-facing README and What's New pages describe only this immutable tag. Keep later patch work in `CHANGELOG.md`; do not present it as shipped until a future release tag includes it.

## Preparing a future release

1. Set `APP_VERSION` in `version.py` to the release version (`X.Y.Z`, or `X.Y.Z-N` with optional letters). The app, executable metadata, and installer version derive from it.
2. Add the release's changes to `CHANGELOG.md`. Before tagging, update the README and `docs/WHATS_NEW.md` to the exact release contents, and keep both frozen between releases. Do not move post-tag patches into the release summary.
3. Build and test on Windows: `powershell -ExecutionPolicy Bypass -File packaging\build_windows.ps1`.
   - Run `dist\keylab_go_bridge.dist\KeyLabGrandOrgueBridge.exe`; check launch/setup, existing setter combinations, Stave Station, and engraving.
   - Run the installer from `dist\installer\`; uninstall and confirm user data in `%APPDATA%\KeyLabGrandOrgue` survives.
4. Test portable mode: copy the dist folder and add an empty `portable.flag` beside the executable; settings should be written beside the executable.
5. Push tag `v<APP_VERSION>` to build and publish the supported Windows package and experimental Linux package. A manual workflow dispatch on a branch uploads artifacts only; it does not publish a release. For a Linux-only experimental prerelease, use `v<APP_VERSION>-linux.1`; this builds Linux only and publishes it as a prerelease. macOS packaging is deferred.
6. Publish and verify `SHA256SUMS.txt`. Unsigned executables may trigger Windows SmartScreen or antivirus warnings.

Linux remains experimental until validated on real hardware. A successful CI build verifies compilation and packaging, not operation with a real organ. macOS is not currently released.
