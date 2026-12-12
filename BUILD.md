# FIELDKIT DEV · build for the original T-Deck

**Prefer a binary?** See [the precompiled option](INSTALL.md). To build without applying patches, download [the patched sources](https://github.com/zerodayjames/TDeck-FieldKit/releases/download/v0.1.0-dev.1/FieldKit-DEV-patched-source.tar.gz) and [the release checksums](https://github.com/zerodayjames/TDeck-FieldKit/releases/download/v0.1.0-dev.1/SHA256SUMS.txt). Verify and extract both source trees using the commands below from the root of this repository (Linux prerequisites below). The archive already contains the patch; do not apply it again.

```sh
set -eu
sha256sum -c SHA256SUMS.txt --ignore-missing
mkdir work
tar xzf FieldKit-DEV-patched-source.tar.gz -C work
cd work
unset WIFI_SSID WIFI_PWD
pio run -d wadamesh -e LilyGo_TDeck_companion_radio_touch -j 4
for suite in ../tests/test-*.py; do python3 "$suite"; done
```

## Alternative: apply the patch to upstream

This is a patch kit, not a factory image. It intentionally omits the lab's radio overrides, maps, build directories, identities, Wi-Fi configuration, settings and device backups. It uses upstream radio defaults, **not** a universal regional preset. Select appropriate settings for your region and matching hardware before operating the radio. No owner data or private channel setup is needed to compile. Do not upload your own settings or generated artifacts with an issue.

## Prepare a clean tree

Linux, Python 3, Git, curl, tar, g++ with C++17 and PlatformIO Core (tested with 6.2.0). Use a fresh workspace with no private project files. Inspect `fieldkit.patch` first. From the unpacked directory, with `pio` available:

```sh
set -eu
sha256sum -c SHA256SUMS
mkdir work
cd work
mkdir wadamesh meshcomod
curl -fLsS https://codeload.github.com/ALLFATHER-BV/wadamesh/tar.gz/26578cdc87896c78d533c00568846ecdd7dcfb2b -o wada.tar.gz
curl -fLsS https://codeload.github.com/ALLFATHER-BV/meshcomod/tar.gz/6a8906212e9071efa4d3699a623b1a5ec8e2de6e -o core.tar.gz
printf '%s\n' 'e9bc7d9ac2e562dce320bde20bda986e2de345b045c15fc6012f8a96c32dbc0b  wada.tar.gz' '9e5bd690c308b7ed80df50641f5ffea3a4ac1d257f9e71b8277442734445689d  core.tar.gz' | sha256sum -c -
tar xzf wada.tar.gz -C wadamesh --strip-components=1
tar xzf core.tar.gz -C meshcomod --strip-components=1
cd ..
git apply --check --directory=work fieldkit.patch
git apply --directory=work fieldkit.patch
cd work
unset WIFI_SSID WIFI_PWD
pio run -d wadamesh -e LilyGo_TDeck_companion_radio_touch -j 4
for suite in ../tests/test-*.py; do python3 "$suite"; done
```

If archive checksums change, stop and compare against the pinned Git objects before proceeding. These hashes identify the archives we used, not a developer signature. PlatformIO retrieves dependencies separately. Not all transitive versions are locked, so byte-identical builds aren't promised. If you've modified the local core, rebuild in a clean tree: PlatformIO can retain a copied dependency. Confirm the installed `MeshCore/src/Mesh.cpp` matches the patched `meshcomod/src/Mesh.cpp`.

The application output is `wadamesh/.pio/build/LilyGo_TDeck_companion_radio_touch/firmware.bin`. **Not a merged image.** No automatic installation, wipe or migration of identities. Do not assume another model, board revision or partition layout is compatible. Don't flash this on a device you rely on. Existing grants or settings can survive an upgrade. Check them with GPS off before any test. This build includes the location-reply capability.

## What changed from RC2?

The DEV build label, portable local dependency reference and upstream radio defaults replace deployment-specific configuration. The privacy logic is carried forward. The public profile is not the deployed app, and the RC2 checksum does not identify DEV. Host checks use synthetic constants, not recorded GPS data. Keep `work/` private.

## Attribution and scope

Changes for this development preview: Field Kit contributors, December 2026. The WadaMesh changes and accompanying test scripts are provided under GPL-3.0-or-later; the MeshComod modifications retain the upstream MIT license. See `wadamesh-LICENSE`, `wadamesh-NOTICE` and `meshcomod-license.txt`. Upstream author credits are intentionally preserved. No upstream endorsement. When distributing compiled firmware, provide its complete corresponding source, build inputs and required notices; this patch kit alone is not a standalone binary distribution.
