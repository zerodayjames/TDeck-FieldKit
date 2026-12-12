# Test record and repeat plan

## DEV: what we repeated before sharing this patch

We checked patch application against the two pinned archives, compared both firmware source trees against RC2, built `LilyGo_TDeck_companion_radio_touch` and reran the four host suites. The test totals below count individual checks, not independent field trials. Our local DEV app SHA-256 was `6ee6cfc074767e5eeee802f60b9679d05e67d5d3c88390bd58bf18f40a7ab3bc`. This identifies the app-only binary available for experimental testing in `v0.1.0-dev.1`. We verified its image checksum and validation hash offline. No DEV hardware test is claimed.

## Historical LAB exchange: what changed when we changed permission?

| Requester state | Decoded telemetry including padding | Position |
| --- | ---: | --- |
| B approved | 28 bytes | Exact synthetic fixture |
| C unapproved | 12 bytes | Absent |
| B revoked, after reboot | 12 bytes | Absent |
| B restored | 28 bytes | Exact synthetic fixture |

In a separate correlated capture, B and C saw the same 38-byte radio response. B recovered the expected position; C reported no telemetry callback. The packet fingerprint checked reception, not secrecy. We did not independently decrypt the pairwise packet on a workstation. The group-chat checks below used a different key and message type. No live position was sent over the air in these trials.

## What can be repeated from this kit?

`BUILD.md` runs four host suites using a real parser, extracted firmware functions, synthetic data and simulated clocks, serial input, telemetry or preference storage. The profile suite tests the five migration behaviors only. No host test opens a radio. Coordinates and NMEA times in the scripts are invented test constants, not a redacted track. Compare test names with `TEST-EVIDENCE.json`. The two GPS suites run with position release disabled and enabled (28 and 29 checks respectively, per provider). Policy and migration add nine and five. A failing assertion or compiler error is a failed run.

The remaining results below are historical observations, not new DEV hardware tests. Device-specific provisioning scripts, saved identities, keys, signed packets, logs, exact times, addresses and packet fingerprints are deliberately excluded. Role A = responder, B = authorized requester, C = independent receiver and unapproved requester in separate tests. Roles do not identify particular radios across sessions.

## Baseline and controls

- Extracted stock request and sensor code: 11 cases, including deny, request masks, revocation and displacement. Reproduced the differences between broad and chosen access, and between GPS-active and GPS-fresh. No RF or encryption claims from those tests.
- A separate LAB fixture exercised 12 cases, deliberately returning a known position without real GPS. That bypass was a test control, not a production feature. Its permissive baseline behavior is not DEV policy.
- Earlier group-channel tests: legitimate members received text. A keyless observer did not display it. A same-name channel with a different, nonempty key also failed to display it, including after reboot (operator observation; key mismatch checked separately). An initial capture saw zero matching packets, so it was inconclusive. A retry matched two synthetic messages in opposite directions using the disposable key and exact decrypted content. No retained plaintext or keys are needed to read the summary. A group key proves group possession, not which member sent a message.
- A host test of the pinned AES implementation checked a known-answer vector, round-trip and repeated blocks. Separate mocked group-send checks exercised 38 baseline cases, 38 guarded cases and three companion checks. A rejected send is an API observation, not an independent measurement of radio silence. These checks are separate from the 128-case suite.

## Radio test matrix

Use only your own isolated test equipment, disposable identities and synthetic positions. Never import an existing contact database. Check all three devices for GPS off, no public coordinates, and no grants initially. When testing the production parser, use an isolated synthetic source, **not a live antenna fix**. Do not run a positive location test if the validity of that isolation is uncertain.

| Stage | Observation or acceptance criterion | Historical scope |
|---|---|---|
| A grants B; B requests | Verify exact decoded fixture, not just acknowledgment | LAB passed after correcting host padding expectations |
| C requests without permission | Response must omit location; valid base telemetry establishes delivery | LAB and RC2 passed; controlled-input build also passed with fresh fix |
| Revoke B and restart A | Check grant remains absent; B receives base only | LAB passed |
| Restore B | B recovers the exact fixture | LAB passed |
| B and C listen simultaneously | Compare packet fingerprints in memory; verify B gets the fixture and C reports no telemetry callback | LAB passed for one correlated response; independent pairwise desktop decryption not performed |
| Public self-advertisement | Verify signature and absence of coordinate field before and after reboot | LAB and RC2 passed; controlled-input build also checked with a fresh fix |
| Import permissive settings | Confirm broad mode becomes deny and public coordinates stay off; verify deny after reboot | RC2 passed |
| Empty channel | Check text and binary requests are rejected and the slot stays empty | RC2 passed |
| Physical GPS | Local acquisition and explicit stop; no RF location requests | RC2 passed; indoor signal-loss attempts inconclusive |

Timeouts and malformed or padded host responses are not successful denials. During LAB testing, a USB preflight timed out and an initial parser rejected padding; those were not counted as successful controls. The validated 28-byte approved telemetry contained 15 meaningful bytes and 13 zero bytes. Base-only replies were 12 bytes. These values describe this fixture and receiver, not every packet format.

## GPS lifecycle and provisioning

A software stream adapter was tested separately for cadence, checksums, silence, no-fix input and stop. The input LAB build then passed the 11 named on-device cases in the JSON, including stale-cache rejection after reboot. The controlled input went through the parser; it did not exercise physical UART disconnection, interference or baud-rate discovery. Production software was restored and checked. Separate rollout checks covered per-device identity preservation, app verification, reboot, GPS off, no grants, public coordinate suppression, and Wi-Fi off. The operator verified map display and keyboard on the pilot; there was no fleet-wide screen certification. No real-position radio test is claimed.

## DEV hardware checklist · not yet verified

The prerelease is available for testing, not field use. The following checks remain open before recommending it for use with real locations.

Repeat the approved, denied, revoked, restored, simultaneous-observer and advertisement cases on the exact DEV app. Confirm no-fix behavior, expiry after 30 seconds, recovery, reboot, upgrade from permissive settings and physical GPS disconnect. Test the original T-Deck partition layout and recovery on a spare. Record app hash, build inputs, pass/fail and any deviations. Keep device data local. Publish only generic outcomes. A failed test, unmatched observation or unverified build must stay marked open.
