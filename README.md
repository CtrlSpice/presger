# presger

Open-hardware, formally verified clinical-grade in-ear hearing monitors and OpenTelemetry real-ear fitting tools.

`presger` is a clean-room open engineering project built for **every** hearing profile (age-related high-frequency loss, flat loss, cookie-bite, ski-slope, and reverse-slope low-frequency loss paired with loudness recruitment or high-frequency hyperacusis). Rather than locking wearers behind proprietary clinic software, glued batteries, or crippled Bluetooth dongles, `presger` combines:

- **Formally verified zero-allocation DSP in Blood (`pkg/acoustics`):** Pure fixed-point per-band dynamic range envelopes (`caps: []`, `@budget(max_heap_allocs: 0)`) verified with `pkg/verify` property and fuzz tests so no sub-band or sample can ever cross a wearer's personal discomfort ceiling (`UCL`) or `115.0 dB SPL`.
- **Clean-room open audiology and real-ear measurement:** Grounded strictly in published acoustic science (`DSL v5`, `NAL-NL2`, `CAM2`) and open academic references (`OpenMHA`, `Tympan`), pairing outward ear-bowl faceplate microphones (clear of sliding hair) with an inward canal probe microphone for continuous closed-loop Real-Ear Measurement (`REM`).
- **Right-to-repair, `IP67` BC-rainproof custom `Shore 40A` shells and open connectivity:** Soft medical-silicone ear-bowl (`concha`) shells cast around a fluorosilicone `O-ring` twist-lock electronics capsule (using **adhesive `Gore` / `Saati` `ePTFE` breathable hydrophobic acoustic membranes** over every microphone and sound bore, conformal-coated internal boards, and sealed gold pogo charging pads—zero USB holes and zero glued seams, shrugging off sideways coastal downpours, sweat, and puddle drops while keeping the coin cell user-replaceable!), standard multipoint Bluetooth LE Audio (`LC3` + `Auracast`) plus optional `T-coil`, and a 3D-printable `Qi` pocket charging case.
- **Live OpenTelemetry self-fitting:** Streams real-time sub-band gain, coherence, and safety-ceiling telemetry to [`otel-desktop-viewer`](https://github.com/CtrlSpice/otel-desktop-viewer) so wearers and community makerspaces can fit and verify real acoustic environments transparently.

> **Status & disclaimer:** `presger` is experimental open-source engineering research and non-commercial community hardware documentation, not a certified commercial medical device.

## Quick start

Requires [Blood `v0.0.23`](https://github.com/anomalyco/blood/releases/tag/v0.0.23) and GNU Make:

```bash
make verify
```

## Contributing policy

Bug reports and technical notes are welcome in GitHub issues, subject to our [Code of Conduct](CODE_OF_CONDUCT.md). This repository does not accept unsolicited external pull requests.

## License

Apache License 2.0. See [LICENSE](LICENSE).
