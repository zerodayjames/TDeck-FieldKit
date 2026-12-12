# Option 1 · Test the precompiled DEV app

[Experimental prerelease v0.1.0-dev.1](https://github.com/zerodayjames/TDeck-FieldKit/releases/tag/v0.1.0-dev.1) · [Option 2: build from source](BUILD.md)

**App update only.** This is not a merged USB image or a generic web-flasher download. It omits the bootloader, partition table, OTA selection, maps and personal configuration. Do not use on a blank board, T-Deck Pro, an unknown layout, or a device you depend on. DEV has passed host checks only.

## 1. Download and verify first — no device required

Sign in to GitHub. Under **Assets**, download `FieldKit-DEV-TDeck-app-only.bin` and `SHA256SUMS.txt`. GitHub's automatic source ZIP is not firmware. The app is 3,713,168 bytes. Compare the complete SHA-256 below with your local copy:

```text
6ee6cfc074767e5eeee802f60b9679d05e67d5d3c88390bd58bf18f40a7ab3bc
```

- Linux: `sha256sum FieldKit-DEV-TDeck-app-only.bin`
- macOS: `shasum -a 256 FieldKit-DEV-TDeck-app-only.bin`
- Windows PowerShell: `Get-FileHash .\FieldKit-DEV-TDeck-app-only.bin -Algorithm SHA256`

Stop if the result differs. The checksum verifies the download, not hardware compatibility.

## 2. Confirm the device before any write

Use one spare original LILYGO T-Deck (ESP32-S3, 16 MB flash). Keep your existing recovery image and a private, verified backup for this device. Do not upload backups or copy identities between radios. Disable GPS, public location and all location grants before updating. Keep the antenna connected and use a reliable USB data cable. Disconnect other boards and close serial monitors.

This procedure is only for an existing, working WadaMesh installation with the matching partition table and **app0 confirmed as the selected boot slot**. The reference table has app0 at `0x10000`, size `0x3E0000`, and app1 at `0x3F0000`. The first 3,072 bytes of the partition table at `0x8000` have SHA-256 `f00d1223722ba6c4c4ea37daa6b65adc7b1c8ac62d0960cb9ecd0457754b02c5`. A table match alone does **not** prove which slot boots. Check current OTA selection separately. If unsure, stop here and request a read-only layout check. Do not guess or change the OTA selector. Do not proceed with secure boot or flash encryption enabled.

## 3. App-only write — only after all checks pass

These commands use esptool 4.5.1 syntax. Substitute your confirmed serial port for `PORT`. The first command inspects the downloaded file offline. The second overwrites the existing app0. **Never erase the whole chip or use address 0x0 for this file.**

```sh
python -m esptool --chip esp32s3 image_info FieldKit-DEV-TDeck-app-only.bin
```

Check that the checksum and validation hash are valid. Only on the confirmed target:

```sh
python -m esptool --chip esp32s3 --port PORT write_flash 0x10000 FieldKit-DEV-TDeck-app-only.bin
```

Do not interrupt power. Require successful write verification. If it fails or the old firmware boots, stop and recheck the layout rather than trying other offsets.

## 4. First boot

Confirm `FIELDKIT DEV`, keyboard, touch and the SD map view with Wi-Fi and GPS off. Existing settings may survive. Confirm regional radio settings, no public coordinates and no grants before any transmissions. Reboot and check again. No live location sharing is needed for these checks. Record pass/fail separately from [earlier radio tests](TESTING.md). Do not attach identifying logs or real coordinates.
