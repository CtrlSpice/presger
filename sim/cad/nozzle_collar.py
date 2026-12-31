# SPDX-License-Identifier: Apache-2.0
"""Parametric reference universal ear-tip collar, snap-clip mating ring, and 24-bit WAV fixture."""

from __future__ import annotations

import math
from pathlib import Path

import build123d as bd
import numpy as np
import soundfile as sf

# Canonical personal-audio nozzle collar parameters (millimetres).
BORE_INNER_RADIUS_MM = 1.60
COLLAR_OUTER_RADIUS_MM = 2.60
COLLAR_LENGTH_MM = 6.00
RETENTION_LIP_OUTER_RADIUS_MM = 3.05
RETENTION_LIP_START_Z_MM = 4.40
RETENTION_LIP_END_Z_MM = 5.60

# Removable CC0-1.0-ready snap-clip mating ring seated coaxially at the collar base.
RING_CLEARANCE_MM = 0.05
RING_INNER_RADIUS_MM = COLLAR_OUTER_RADIUS_MM + RING_CLEARANCE_MM
RING_OUTER_RADIUS_MM = 3.50
RING_HEIGHT_MM = 1.80
RING_SLOT_HALF_WIDTH_MM = 0.55

MIN_WALL_THICKNESS_MM = 0.40
DIM_TOLERANCE_MM = 1e-2
BORE_CLEARANCE_PROBE_MARGIN_MM = 0.05
MAX_BORE_INTERSECTION_VOLUME_MM3 = 1e-6

# 24-bit stereo reference WAV parameters.
WAV_SAMPLE_RATE_HZ = 48_000
WAV_DURATION_S = 0.5
WAV_LEFT_FREQ_HZ = 1_000.0
WAV_RIGHT_FREQ_HZ = 1_500.0
WAV_TARGET_DBFS = -12.0
WAV_FADE_DURATION_S = 0.005

OUTPUT_DIR = Path("build/sim/cad")
STEP_PATH = OUTPUT_DIR / "nozzle_collar.step"
THREEMF_PATH = OUTPUT_DIR / "nozzle_collar.3mf"
WAV_PATH = OUTPUT_DIR / "reference_tone_24bit_stereo.wav"


def build_nozzle_collar() -> bd.Solid:
    """Build the parametric universal ear-tip collar with retention lip and unobstructed bore."""
    with bd.BuildPart() as part:
        bd.Cylinder(
            radius=COLLAR_OUTER_RADIUS_MM,
            height=COLLAR_LENGTH_MM,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        lip_height = RETENTION_LIP_END_Z_MM - RETENTION_LIP_START_Z_MM
        with bd.Locations((0.0, 0.0, RETENTION_LIP_START_Z_MM)):
            bd.Cylinder(
                radius=RETENTION_LIP_OUTER_RADIUS_MM,
                height=lip_height,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        with bd.Locations((0.0, 0.0, -1.0)):
            bd.Cylinder(
                radius=BORE_INNER_RADIUS_MM,
                height=COLLAR_LENGTH_MM + 2.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                mode=bd.Mode.SUBTRACT,
            )
    collar = part.part
    collar.label = "nozzle_collar"
    return collar


def build_snap_clip_ring() -> bd.Solid:
    """Build the removable C-section snap-clip mating ring around the collar base."""
    with bd.BuildPart() as part:
        bd.Cylinder(
            radius=RING_OUTER_RADIUS_MM,
            height=RING_HEIGHT_MM,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        with bd.Locations((0.0, 0.0, -1.0)):
            bd.Cylinder(
                radius=RING_INNER_RADIUS_MM,
                height=RING_HEIGHT_MM + 2.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                mode=bd.Mode.SUBTRACT,
            )
        with bd.Locations((RING_OUTER_RADIUS_MM / 2.0 + 0.5, 0.0, RING_HEIGHT_MM / 2.0)):
            bd.Box(
                RING_OUTER_RADIUS_MM + 2.0,
                RING_SLOT_HALF_WIDTH_MM * 2.0,
                RING_HEIGHT_MM + 2.0,
                mode=bd.Mode.SUBTRACT,
            )
    ring = part.part
    ring.label = "snap_clip_mating_ring"
    return ring


def verify_assembly(collar: bd.Solid, ring: bd.Solid, assembly: bd.Compound) -> None:
    """Assert validity, positive volume, bounding-box dimensions, wall thickness, and bore clearance."""
    collar_wall = COLLAR_OUTER_RADIUS_MM - BORE_INNER_RADIUS_MM
    ring_wall = RING_OUTER_RADIUS_MM - RING_INNER_RADIUS_MM
    assert collar_wall >= MIN_WALL_THICKNESS_MM, f"Collar wall {collar_wall:.3f} mm < {MIN_WALL_THICKNESS_MM} mm"
    assert ring_wall >= MIN_WALL_THICKNESS_MM, f"Ring wall {ring_wall:.3f} mm < {MIN_WALL_THICKNESS_MM} mm"

    for shape in (collar, ring, assembly):
        assert shape.is_valid, f"Invalid B-rep shape: {shape.label}"
        assert shape.volume > 0.0, f"Non-positive volume for {shape.label}: {shape.volume}"

    bbox = assembly.bounding_box()
    expected_x = RING_OUTER_RADIUS_MM + math.sqrt(RING_OUTER_RADIUS_MM**2 - RING_SLOT_HALF_WIDTH_MM**2)
    expected_y = RING_OUTER_RADIUS_MM * 2.0
    assert math.isclose(bbox.size.X, expected_x, abs_tol=DIM_TOLERANCE_MM), (
        f"Unexpected X span: {bbox.size.X:.4f} vs {expected_x:.4f}"
    )
    assert math.isclose(bbox.size.Y, expected_y, abs_tol=DIM_TOLERANCE_MM), (
        f"Unexpected Y span: {bbox.size.Y:.4f} vs {expected_y:.4f}"
    )
    assert math.isclose(bbox.size.Z, COLLAR_LENGTH_MM, abs_tol=DIM_TOLERANCE_MM), (
        f"Unexpected Z span: {bbox.size.Z:.4f} vs {COLLAR_LENGTH_MM:.4f}"
    )

    expected_collar_vol = math.pi * (
        (COLLAR_OUTER_RADIUS_MM**2 - BORE_INNER_RADIUS_MM**2) * COLLAR_LENGTH_MM
        + (RETENTION_LIP_OUTER_RADIUS_MM**2 - COLLAR_OUTER_RADIUS_MM**2)
        * (RETENTION_LIP_END_Z_MM - RETENTION_LIP_START_Z_MM)
    )
    assert math.isclose(collar.volume, expected_collar_vol, rel_tol=1e-4, abs_tol=1e-2), (
        f"Unexpected collar volume: {collar.volume:.4f} vs {expected_collar_vol:.4f} mm^3"
    )

    ring_interference = collar & ring
    ring_interference_vol = 0.0 if ring_interference is None else float(ring_interference.volume)
    assert ring_interference_vol < MAX_BORE_INTERSECTION_VOLUME_MM3, (
        f"Collar and snap-clip ring interfere: {ring_interference_vol:.6e} mm^3"
    )

    probe_radius = BORE_INNER_RADIUS_MM - BORE_CLEARANCE_PROBE_MARGIN_MM
    with bd.BuildPart() as bore_probe_part:
        with bd.Locations((0.0, 0.0, -1.0)):
            bd.Cylinder(
                radius=probe_radius,
                height=COLLAR_LENGTH_MM + 2.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
    bore_probe = bore_probe_part.part
    probe_bbox = bore_probe.bounding_box()
    assert probe_bbox.min.Z <= -0.5 and probe_bbox.max.Z >= COLLAR_LENGTH_MM + 0.5, (
        f"Unexpected bore probe Z span: {probe_bbox.min.Z:.4f}..{probe_bbox.max.Z:.4f} mm"
    )
    intersection = assembly & bore_probe
    intersection_volume = 0.0 if intersection is None else float(intersection.volume)
    assert intersection_volume < MAX_BORE_INTERSECTION_VOLUME_MM3, (
        f"Acoustic bore obstructed: intersection volume {intersection_volume:.6e} mm^3"
    )

    with bd.BuildPart() as upper_bore_probe_part:
        with bd.Locations((0.0, 0.0, 4.0)):
            bd.Cylinder(
                radius=probe_radius,
                height=COLLAR_LENGTH_MM - 4.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
    upper_bore_probe = upper_bore_probe_part.part
    upper_intersection = assembly & upper_bore_probe
    upper_intersection_volume = 0.0 if upper_intersection is None else float(upper_intersection.volume)
    assert upper_intersection_volume < MAX_BORE_INTERSECTION_VOLUME_MM3, (
        f"Upper acoustic bore (Z=4..6 mm) obstructed: {upper_intersection_volume:.6e} mm^3"
    )


def generate_reference_wav(path: Path) -> None:
    """Write and read-back verify a 24-bit stereo 48 kHz reference tone fixture."""
    num_frames = int(round(WAV_SAMPLE_RATE_HZ * WAV_DURATION_S))
    t = np.arange(num_frames, dtype=np.float64) / float(WAV_SAMPLE_RATE_HZ)
    peak_linear = 10.0 ** (WAV_TARGET_DBFS / 20.0)

    fade_frames = int(round(WAV_SAMPLE_RATE_HZ * WAV_FADE_DURATION_S))
    envelope = np.ones(num_frames, dtype=np.float64)
    ramp = 0.5 * (1.0 - np.cos(np.linspace(0.0, np.pi, fade_frames)))
    envelope[:fade_frames] = ramp
    envelope[-fade_frames:] = ramp[::-1]

    left = peak_linear * envelope * np.sin(2.0 * np.pi * WAV_LEFT_FREQ_HZ * t)
    right = peak_linear * envelope * np.sin(2.0 * np.pi * WAV_RIGHT_FREQ_HZ * t)
    stereo = np.column_stack((left, right))

    sf.write(path, stereo, WAV_SAMPLE_RATE_HZ, subtype="PCM_24")

    info = sf.info(path)
    assert info.samplerate == WAV_SAMPLE_RATE_HZ, f"Unexpected sample rate: {info.samplerate}"
    assert info.channels == 2, f"Unexpected channels: {info.channels}"
    assert info.subtype == "PCM_24", f"Unexpected WAV subtype: {info.subtype}"
    assert info.frames == num_frames, f"Unexpected frame count: {info.frames}"

    readback, sr = sf.read(path, dtype="float64")
    assert sr == WAV_SAMPLE_RATE_HZ
    assert readback.shape == (num_frames, 2)
    for ch in range(2):
        ch_peak = float(np.max(np.abs(readback[:, ch])))
        ch_rms = float(np.sqrt(np.mean(readback[:, ch] ** 2)))
        assert ch_rms > 0.1, f"Channel {ch} RMS too low: {ch_rms:.6f}"
        assert 0.1 < ch_peak < 0.99, f"Channel {ch} peak outside safe headroom: {ch_peak:.6f}"
        assert math.isclose(ch_peak, peak_linear, abs_tol=1e-3), (
            f"Channel {ch} peak mismatch: {ch_peak:.6f} vs {peak_linear:.6f}"
        )


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    collar = build_nozzle_collar()
    ring = build_snap_clip_ring()
    assembly = bd.Compound(label="presger_nozzle_collar_assembly", children=[collar, ring])
    verify_assembly(collar, ring, assembly)

    bd.export_step(assembly, STEP_PATH)
    mesher = bd.Mesher()
    mesher.add_shape(assembly)
    mesher.write(THREEMF_PATH)

    assert STEP_PATH.exists() and STEP_PATH.stat().st_size > 0, "STEP export missing or empty"
    assert THREEMF_PATH.exists() and THREEMF_PATH.stat().st_size > 0, "3MF export missing or empty"

    generate_reference_wav(WAV_PATH)
    assert WAV_PATH.exists() and WAV_PATH.stat().st_size > 0, "WAV fixture missing or empty"

    bbox = assembly.bounding_box()
    print(
        "PASS: nozzle_collar + snap_clip_mating_ring "
        f"vol={assembly.volume:.3f} mm^3 "
        f"bbox=({bbox.size.X:.3f}, {bbox.size.Y:.3f}, {bbox.size.Z:.3f}) mm "
        f"step={STEP_PATH.stat().st_size}B 3mf={THREEMF_PATH.stat().st_size}B "
        f"wav={WAV_PATH.stat().st_size}B"
    )


if __name__ == "__main__":
    main()
