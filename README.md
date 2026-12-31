# presger

Clean-room personal-audio digital signal processing (`DSP`) core written in Blood, with acoustic simulation and canal-reference calibration planned.

`presger` is designed around universal personal ear response profiles (bass lift, mid contour, treble lift, flat pass-through, and on-demand room attenuation with tight per-band comfort ceilings). All acoustic calculations stay pure (`caps: []`), keeping hardware I/O, clocks, and telemetry export at the edges.

> **Status:** `presger` is experimental, non-commercial personal-audio software and acoustic simulation research at an early software-first stage. Only `pkg/acoustics`, `pkg/wav`, compile-fail privacy probes, and optional local simulation smoke harnesses (`sim/`) are implemented today, with no multi-band loudness equalization pipeline or shipping hardware/firmware yet.

## Implemented and verified today

- **Pure fixed-point band envelopes (`pkg/acoustics`):** Validated `BandEnvelope` in Blood `v0.0.23` (`caps: []`, pure package) keeps private fields constructed via `BandEnvelope.build`, with zero-allocation (`@budget(max_heap_allocs: 0)`) `target_output_mdb` and `clamp_sample_q30` plus unit, property (`pkg/verify`), and VM shrinking fuzz checks covering monotonicity, personal comfort ceilings (`comfort_ceiling_mdb <= 115.0 dB SPL`), and Q1.30 peak bounds.
- **Pure RIFF/WAVE PCM framing (`pkg/wav`):** `caps: []` package implementing PCM16 and PCM24 framing with zero-allocation Q1.30 conversion and header parsing (`@budget(max_heap_allocs: 0)`), RIFF word alignment, a frame-limit cap against unbounded allocation, and property/fuzz tests.
- **Compile-fail privacy probes (`scripts/test-compile-fail.sh`):** Included in `make verify` via `make compile-fail`, confirming that private struct literals for `BandEnvelope` and `WavSpec` are rejected outside their modules.
- **Optional local simulation smoke harnesses (`sim/`):** Run separately via `make sim-check` (writing artifacts under gitignored `build/sim/`), covering Verilator and Yosys RTL clamp equivalence, a bare-metal ARM Cortex-M33 QEMU and optional Renode fixed-point smoke binary, and a Build123d parametric universal ear-tip collar and snap-clip mating ring (`STEP`/`3MF`) paired with a `soundfile`/`sox`-verified 24-bit stereo WAV fixture.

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

Optionally run `make sim-check` to execute the local RTL, MCU, CAD, and WAV fixture smoke harnesses when Verilator, Yosys, `arm-none-eabi-gcc`, QEMU (and optionally Renode), SoX, and the local Build123d Python environment (`PRESGER_PYTHON`) are installed.

## Contributing policy

Bug reports and technical notes are welcome in GitHub issues, subject to our [Code of Conduct](CODE_OF_CONDUCT.md). This repository does not accept unsolicited external pull requests.

## License

Apache License 2.0. See [LICENSE](LICENSE).
