# presger

Clean-room personal-audio digital signal processing (`DSP`) core written in Blood, with acoustic simulation and canal-reference calibration planned.

`presger` is designed around universal personal ear response profiles (bass lift, mid contour, treble lift, flat pass-through, and on-demand room attenuation with tight per-band comfort ceilings). All acoustic calculations stay pure (`caps: []`), keeping hardware I/O, clocks, and telemetry export at the edges.

> **Status:** `presger` is experimental, non-commercial personal-audio software and acoustic simulation research at an early software-first stage. Only `pkg/acoustics` is implemented today, with no shipping hardware or firmware.

## Implemented and verified today

- **Pure fixed-point band envelopes (`pkg/acoustics`):** `BandEnvelope` in Blood `v0.0.23` (`caps: []`, pure package) keeps private validated fields constructed via `BandEnvelope.build`, rejecting negative floors, `knee_mdb` below the floor, `comfort_ceiling_mdb` at or below `knee_mdb` or above `115.0 dB SPL`, negative max gain, and out-of-range Q1.30 peak amplitudes.
- **Zero-allocation hot paths:** `target_output_mdb` and `clamp_sample_q30` carry `@budget(max_heap_allocs: 0)` and operate in fixed-point milli-decibels and Q1.30.
- **Verification suite:** Unit tests check rejected floor, `knee_mdb`, and `comfort_ceiling_mdb` bounds plus example treble-lift, bass-lift, and treble-shield envelopes. Property tests (`pkg/verify`) and VM shrinking fuzz targets check monotonicity, personal comfort ceilings (`comfort_ceiling_mdb <= 115.0 dB SPL`), and Q1.30 peak bounds.

## Planned scope (not yet implemented)

The items below are planned software, simulation, and future hardware directions. None of them are built yet.

- **Acoustic simulation and loudness equalization:** Software-first acoustic simulation and clean-room psychoacoustic loudness equalization grounded in peer-reviewed publications (`CAM2` / Moore et al. 2010) and open academic `DSP` references (`OpenMHA`, `Tympan`), targeting universal personal ear response profiles (`EarProfile`) and closed-loop canal-reference acoustic calibration (`canal_reference_cal`).
- **OpenTelemetry acoustic tracing:** Planned export of sub-band gain, coherence, and comfort-ceiling telemetry at the I/O edge to [`otel-desktop-viewer`](https://github.com/CtrlSpice/otel-desktop-viewer).
- **Serviceable modular personal-audio architecture:** A future direction once software and acoustic simulation are validated, aiming for right-to-repair modularity with user-replaceable batteries, unglued serviceable assemblies, breathable `PTFE` acoustic membranes, and standard Bluetooth LE Audio (`LC3` and `Auracast`) connectivity.

## Quick start

Requires [Blood `v0.0.23`](https://github.com/anomalyco/blood/releases/tag/v0.0.23), Clang, and GNU Make:

```bash
blood pkg fetch
make verify
```

## Contributing policy

Bug reports and technical notes are welcome in GitHub issues, subject to our [Code of Conduct](CODE_OF_CONDUCT.md). This repository does not accept unsolicited external pull requests.

## License

Apache License 2.0. See [LICENSE](LICENSE).
