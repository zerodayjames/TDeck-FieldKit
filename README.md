# T-Deck Field Kit · Who gets the pin?

![Nightfall: illustrated T-Deck with a fictional map](images/nightfall.jpg)

*Concept art above. The photos below show real hardware with identifying details masked.*

Field Kit is a modified version of WadaMesh for the original LILYGO T-Deck with GPS. It changes **who can request your location and when the radio will share it**. It keeps WadaMesh’s existing encryption.

## Which version am I downloading?

**Both install options below give you DEV.** The other labels tell you which earlier firmware we used for each test.

- **DEV (Development build)** is the public version, `v0.1.0-dev.1`. We removed our deployment-specific settings and restored upstream radio defaults. It compiled and passed 128 software checks on a computer. **We haven’t tested this build on a physical T-Deck yet.**
- **RC2 (Release Candidate 2)** was the second candidate we prepared for our own radios. We tested GPS reception and location permissions on actual T-Decks running RC2. It’s an earlier build, not a second download or a certification that DEV works on hardware.
- **LAB (laboratory test builds)** used a fixed test position or simulated GPS input to make experiments repeatable. The three-radio experiment below used LAB, not RC2 or DEV.

> **Experimental:** Use a spare T-Deck. Don’t rely on DEV for sensitive location sharing.

## Get Field Kit · v0.1.0-dev.1

1. **Easy install — precompiled app, no compiler needed** — [Read the installation checks](INSTALL.md), then [download the app-only binary](https://github.com/zerodayjames/TDeck-FieldKit/releases/download/v0.1.0-dev.1/FieldKit-DEV-TDeck-app-only.bin). For a matching 16 MB layout with **app0 selected**. Not a factory image. **Do not erase flash or install at 0x0.**
2. **Build from source** — [Build instructions and host tests](BUILD.md) · [Already-patched source trees](https://github.com/zerodayjames/TDeck-FieldKit/releases/download/v0.1.0-dev.1/FieldKit-DEV-patched-source.tar.gz). No prebuilt binary required.

[Release notes and checksums](https://github.com/zerodayjames/TDeck-FieldKit/releases/tag/v0.1.0-dev.1) · The radio defaults differ from our previous deployment. Check your region and privacy settings before transmitting.

[Testing record](TESTING.md) · [Redacted results](TEST-EVIDENCE.json) · [Offline maps](OFFLINE-MAPS.md) · [Build and run the tests](BUILD.md)

Two radios heard the same 38-byte reply. One decoded the test location. The other received the packet but produced no location event. We know they heard the same reply because the SHA-256 fingerprints matched.

That was the test we wanted when we started customizing WadaMesh for the original LILYGO T-Deck with an added GPS. A blank screen on a third radio means very little if it never heard the transmission. We wanted to know what happened when it **did**.

That experiment used a synthetic position in a dedicated lab build. This post separates that result from what we verified on the production candidate, **FIELDKIT RC2**.

## Which build did we test?

| Build | What we observed | What that establishes |
| --- | --- | --- |
| LAB · synthetic position | An approved contact recovered the test position. Revocation removed it, and restoring permission brought it back. A third receiver heard the same reply. | Request and reply behavior with a fixed test position, not a live GPS fix. |
| Input LAB · controlled GPS | All 11 on-device cases passed. With a fresh fix, the public announcement and an unapproved reply both omitted coordinates. | Parser and cache behavior with simulated input, not a disconnected GPS cable. |
| RC2 · earlier hardware build | Verified signed announcements before and after reboot, denied location to an unapproved requester, and checked local GPS acquisition and stop. | Specific device checks. Natural signal loss was inconclusive. No full positive three-radio capture on RC2. |
| DEV · public development build | Compiled for the original T-Deck. All 128 host checks passed again. | Build and software checks only. Radio delivery, upgrades and GPS behavior on DEV remain unverified. |

**Why the earlier results matter:** We applied this patch to clean, pinned upstream sources and compared the `wadamesh/src` and `meshcomod/src` trees with RC2. Both matched byte for byte. The build label, dependency paths and radio defaults changed. That makes the older tests relevant, but does not make these binaries interchangeable.

![Three powered T-Decks showing the radio interface](images/radios.jpg)

*Hardware used in this project. This photo illustrates the setup; it is not a capture of the test exchange.*

## Stock WadaMesh vs. Field Kit: what is actually encrypted?

**Stock WadaMesh already encrypts direct location replies. We changed disclosure rules, not encryption strength.** This comparison is against the pinned `beta_101` source below. It is not a claim about every version, every installation or the defaults on every device.

| Data path | Stock WadaMesh | Field Kit |
| --- | --- | --- |
| Direct contact telemetry | Pairwise encrypted; base permission and the request mask apply. Location can be denied, restricted to chosen contacts or allowed more broadly. | Same encrypted packet format. Requires chosen-contact mode **and** an explicit location grant. A broad setting cannot override this. |
| Public self-advertisement | A signed announcement can include coordinates if configured. A signature authenticates the sender; it does not hide the contents. | Forces the location policy off. The underlying coordinate-taking self-advert function also falls back to the no-coordinate version. |
| Which coordinates qualify? | In the tested sensor path, GPS active plus permission could admit stored coordinates without an independent fix-age check. | Requires valid, recent provider and cached positions. Invalid or manually overridden samples cannot stand in for a live fix. |
| Group chat | Separate shared-key channel, not a contact grant. | Same separation. Additional checks reject empty slots and an all-zero AES key before group packet creation. |

For example, if Bob has no location grant, a stock device set to allow everyone could include coordinates in an **encrypted** reply to Bob. Bob is the intended recipient of that packet, so he can read it. Field Kit leaves the coordinates out. A stronger cipher alone would not have changed who got the answer.

## What changed, and why

We started with WadaMesh `beta_101` and MeshComod `core-v1.18.0`. The touchscreen interface, messaging and MeshCore packet format came from upstream. Our work focused on when the device is allowed to put a position into a packet. See the upstream projects below.

- **Public announcements omit coordinates.** Nearby devices can still discover a node. They don't need its GPS position to do that. We also constrained settings that could turn public coordinates back on.
- **Location replies require individual approval.** We kept automatic replies to requests, not periodic group broadcasts. Being a favorite, sharing a private chat or forwarding packets does not confer permission. The permissive “Anyone” setting is clamped to deny rather than silently broadening access.
- **A remembered position is not a current fix.** Both the GPS provider's fix and the cached sample must be no more than 30 seconds old. A new fix cannot make an old cached coordinate eligible. Explicit invalidation or stopping GPS blocks sharing; short input silence alone does not immediately invalidate a recent fix. A manually placed map pin is not a GPS fix.
- **Empty channel slots reject sends.** Both text and binary paths reject an empty slot rather than treating it as a usable private channel. This is separate from contact-based location sharing.
- **Offline maps stay offline in the native map view.** We blocked automatic tile downloads so opening a map doesn't quietly request the area being viewed. A one-time migration selects SD tiles and the older keyboard layout for our hardware. Later user choices persist. This isn't a network audit of third-party apps.

We provisioned test devices with distinct identities, GPS off and no location grants. Those were deployment choices, not a promise about every existing device someone might upgrade.

## A pin needs a map

The encrypted reply carries the position, not the map. We built and verified over a million offline tiles so the receiving T-Deck could show the terrain without asking a map server for the area being viewed. About 11.6 GB of images could occupy more than 34 GB on the wrong card layout. [Build your own offline maps](OFFLINE-MAPS.md) with a [browser download](OFFLINE-MAPS.md#option-1-browser-download) or the [USGS Topo Python helper](OFFLINE-MAPS.md#option-2-usgs-topo). Both routes include microSD setup, verification and troubleshooting.

## What happens when a friend asks for your position?

Suppose Alice wants Bob to be able to request her location. Alice enables telemetry replies for **Chosen contacts only**, selects Bob's verified contact and enables **Share my loc**. The grant is directional. It doesn't authorize Alice to read Bob's position.

Bob requests telemetry. Alice's device checks the request, settings, contact permission and GPS state. If permitted and fresh, the location travels in a direct encrypted telemetry reply. Otherwise the reply can contain basic telemetry without coordinates, or no reply if telemetry is disabled. There is no need to post a pin to a group channel. Revocation affects future replies; it cannot erase a position Bob already received.

![Contact menu showing Stop sharing loc](images/contact.jpg)

*“Stop sharing loc” revokes this contact’s grant. The menu indicates a permission, not proof that a location was transmitted.*

### What protects that reply?

We kept the MeshCore-compatible cryptography so compatible third-party relays can forward traffic without joining a private chat or becoming approved contacts. We did **not** design a new cipher.

The endpoints derive a shared secret using their identity keys: the local private key and the peer's public key. The implementation uses AES-128 in ECB mode to encrypt the payload and a truncated HMAC-SHA-256 over the ciphertext. The receiver checks the tag before decrypting. This uses the contact pair's secret, not a group password. The relevant code is in `Identity.cpp`, `Utils.cpp`, `MeshCore.h` and `Mesh.cpp` in the pinned core.

**Compatibility has a cost.** ECB can reveal repeated blocks, the authentication tag is only 16 bits, and long-lived identity keys don't provide forward secrecy for this exchange. Encryption doesn't conceal transmission timing, packet length or radio activity. An approved recipient can save what they receive. We wouldn't treat this as anonymity or as a substitute for a modern, independently audited secure messenger.

## What we actually tested

### Three radios, one synthetic position — LAB firmware

1. **Positive control:** An approved requester decoded the exact synthetic location. We checked the telemetry content, not just a send acknowledgment.
2. **Negative control:** An unapproved contact received basic telemetry without a location record. This matters because a successful reply distinguishes a policy decision from a dropped packet.
3. **Revoke and restore:** We removed the grant, checked it after reboot and requested again. The reply dropped from 28 bytes of decoded, padded telemetry to 12 bytes without a position. Restoring the grant brought the synthetic location back.
4. **Independent reception:** The approved receiver and a third radio recorded matching fingerprints for the same 38-byte over-the-air response. The approved device recovered the fixture. The observer reported zero telemetry callbacks. The test position wasn't visible in the raw packet bytes. We kept fingerprints rather than raw traffic and did not extract device private keys.

The 38 bytes describe the radio packet, not the decoded telemetry. The matching fingerprints establish reception, **not encryption**. The encryption claim rests on tracing the implementation together with successful decoding by the intended endpoint and the controls above. We did not independently decrypt that pairwise exchange on a workstation.

In a separate private **chat** experiment, we authenticated and recovered two known synthetic messages using a disposable group key. A nonmember heard the traffic but did not display the messages. That is evidence about group chat, not independent decryption of the location exchange.

### Production RC2 and controlled GPS input

- **128 host checks:** 57 for the generic GPS provider, 57 for the WadaNMEA provider used on this T-Deck, nine for access policy and five for preference migration. These include mocked inputs and two build variants; they are not 128 radio transmissions.
- **Production radio and settings:** A separate receiver verified signed public advertisements before and after reboot. Neither contained coordinates. An unapproved requester got base telemetry only. We verified that deny persisted across reboot and that both empty-channel send paths rejected the operation.
- **11 controlled on-device GPS tests:** A separate input-test build exercised startup, bad checksums, valid fixes, short silence, expiry, recovery, invalid fixes, stop/start and reboot. With a fresh synthetic fix present, the signed public announcement still omitted coordinates and an unapproved requester still received basic telemetry only. We restored the pinned RC2 app afterward.
- **Real GPS, local only:** We observed acquisition and verified that explicitly stopping GPS removed the location. Moving indoors did not reliably force sustained fix loss. We left that result **inconclusive**. Simulated input silence is not the same as disconnecting a physical GPS serial line.

**What remains open:** We did not transmit real coordinates over the air. We have not demonstrated the entire approved-request capture again on the exact production image with a controlled fresh fix. That is the next test we'd like to see, using synthetic input and no real tracks. Provisioning multiple devices did not mean repeating the full suite on each one.

## Yes, we vibe coded it

We used Codex in a terminal. We described the behavior we wanted in plain language, narrowed the original group-tracking idea to approved requests, and chose to preserve relay compatibility. Codex helped trace the upstream code, write patches, build firmware, write test harnesses and interpret results. The human side included choosing the privacy rules, connecting hardware, authorizing installs and checking the map and keyboard on the pilot device.

Two examples explain why we didn't take a successful build or an AI answer as proof:

- **Check the code that actually runs.** Testing only the generic MicroNMEA provider would have missed the provider selected by this T-Deck build. We checked the WadaNMEA path and exercised both implementations.
- **Check the checker.** Our first approved-request test rejected a working reply. The host script expected 15 unpadded bytes. We traced the receiver's block handling, changed the test to require the exact 15-byte record followed by 13 zero bytes, and repeated the request. We didn't just accept any 28-byte reply.

We compared source hashes and reviewed the changes (including the group-key guard in `Mesh.cpp`), recorded the application hash, and checked radio behavior against expected outcomes. AI helped write both the changes and the tests. A separate receiving radio gave us another observation, **not an independent code audit**.

## Historical RC2 reference — not a checksum for DEV

- WadaMesh base: `26578cdc87896c78d533c00568846ecdd7dcfb2b`
- MeshComod base: `6a8906212e9071efa4d3699a623b1a5ec8e2de6e`
- RC2 application SHA-256: `2fa8039bfd9281047b87795408b0ac00e3bdf66f85aa3054fe980e9819f18f34` (application only, not a full flash image)

For review, start with `MyMesh.cpp` for policy and advertisements, `WadaNmeaLocationProvider.h` and `EnvironmentSensorManager.cpp` for freshness, `BaseChatMesh.cpp` for self-advertisements, and `Mesh.cpp` for the group-key guard. See [the redacted test summary](TEST-EVIDENCE.json) for the recorded outcomes. It is a summary, not raw captures or a reproducible test suite.

We'd welcome independent tests of revocation across upgrades, GPS loss and recovery, and the same three-radio experiment on DEV. Please use synthetic positions. Don't post keys, real tracks, identity databases or device backups in an issue.

## Upstream projects

- [WadaMesh · pinned firmware](https://github.com/ALLFATHER-BV/wadamesh/tree/26578cdc87896c78d533c00568846ecdd7dcfb2b)
- [MeshComod · pinned core](https://github.com/ALLFATHER-BV/meshcomod/tree/6a8906212e9071efa4d3699a623b1a5ec8e2de6e)