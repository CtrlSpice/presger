# presger

Open-hardware, formally verified personal wireless earbuds, custom in-ear monitors (`CIEMs`), and OpenTelemetry canal-reference acoustic calibration tools.

`presger` is a clean-room open engineering project built for every personal ear response profile (bass lift, mid contour, treble lift, flat pass-through, and on-demand room attenuation with tight per-band comfort ceilings). Rather than locking listeners behind proprietary tuning software, glued batteries, or single-vendor wireless dongles, `presger` combines:

- **Formally verified zero-allocation DSP in Blood (`pkg/acoustics`):** Pure fixed-point per-band dynamic range envelopes (`BandEnvelope`, `caps: []`, `@budget(max_heap_allocs: 0)`) verified with `pkg/verify` property and fuzz suites so output stays monotonic and never crosses a listener's personal comfort ceiling (`comfort_ceiling_mdb <= 115.0 dB SPL`).
- **Clean-room psychoacoustic loudness equalization and canal-reference calibration:** Grounded strictly in peer-reviewed psychoacoustic loudness-equalization publications (`CAM2` / Moore et al. 2010) and open-source academic DSP references (`OpenMHA`, `Tympan`), pairing outward faceplate microphones with an inward canal-reference microphone for closed-loop eardrum acoustic calibration (`canal_reference_cal`).
- **Right-to-repair unglued modular mechanics and open wireless audio:** Soft `Shore 40A` silicone shells around a serviceable fluorosilicone `O-ring` twist-lock electronics capsule with zero glued seams, user-replaceable batteries, waterproof breathable `PTFE` acoustic membranes over every microphone and sound bore, sealed gold pogo charging pads with no USB cutouts, standard multipoint Bluetooth LE Audio (`LC3` and `Auracast`) streaming, and a 3D-printable `Qi` pocket charging case.
- **Live OpenTelemetry acoustic telemetry:** Streams real-time sub-band gain, coherence, and personal comfort-ceiling telemetry to [`otel-desktop-viewer`](https://github.com/CtrlSpice/otel-desktop-viewer) so listeners and makerspaces can inspect and verify acoustic response transparently.

> **Status and disclaimer:** `presger` is experimental non-commercial open-source personal-audio engineering research and hardware documentation. It is not a medical device.

## Quick start

Requires [Blood `v0.0.23`](https://github.com/anomalyco/blood/releases/tag/v0.0.23) and GNU Make:

```bash
make verify
```

## Contributing policy

Bug reports and technical notes are welcome in GitHub issues, subject to our [Code of Conduct](CODE_OF_CONDUCT.md). This repository does not accept unsolicited external pull requests.

## License

Apache License 2.0. See [LICENSE](LICENSE).
