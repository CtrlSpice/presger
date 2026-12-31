#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/.." && pwd)"
blood_bin="${BLOOD:-$(command -v blood 2>/dev/null || echo "$HOME/.blood/bin/blood")}"
export BLOOD_JOBS="${BLOOD_JOBS:-2}"
export BLOOD_TOOLCHAIN="${BLOOD_TOOLCHAIN:-0.0.23}"

tmp_dir="$(mktemp -d)"
trap 'rm -rf "$tmp_dir"' EXIT

check_private_struct_rejected() {
    local case_name="$1"
    local package_blood="$2"
    local lib_blood="$3"
    local case_dir="$tmp_dir/$case_name"

    mkdir -p "$case_dir/pkg" "$case_dir/probe"
    cp -R "$repo_root/pkg/acoustics" "$case_dir/pkg/acoustics"
    cp -R "$repo_root/pkg/wav" "$case_dir/pkg/wav"
    cp "$repo_root/package.lock" "$case_dir/package.lock" 2>/dev/null || true

    cat >"$case_dir/workspace.blood" <<EOF
Workspace {
    toolchain: "0.0.23"
    members: [
        "pkg/acoustics"
        "pkg/wav"
        "probe"
    ]
    grants: []
}
EOF
    printf '%s\n' "$package_blood" >"$case_dir/probe/package.blood"
    printf '%s\n' "$lib_blood" >"$case_dir/probe/lib.blood"

    local output
    if output="$(cd "$case_dir" && "$blood_bin" check 2>&1)"; then
        echo "FAIL: $case_name unexpectedly succeeded" >&2
        echo "$output" >&2
        exit 1
    fi

    if [[ "$output" != *'[check] rejected privacy_violation: priv struct literal is sealed to its own package and namespace'* ]]; then
        echo "FAIL: $case_name failed, but not with the expected private-field diagnostic:" >&2
        echo "$output" >&2
        exit 1
    fi

    echo "PASS: $case_name rejected with privacy_violation"
}

check_private_struct_rejected \
    "acoustics_band_envelope_private_fields" \
    'Package {
    name: "probe"
    caps: []
    deps: [Dep { name: "acoustics", source: .Path { path: "../pkg/acoustics" } }]
}' \
    'namespace probe

pub fn bypass() -> acoustics.BandEnvelope {
    acoustics.BandEnvelope {
        expansion_floor_mdb: 0i32
        knee_mdb: 10_000i32
        comfort_ceiling_mdb: 200_000i32
        max_gain_mdb: 0i32
        peak_amplitude_q30: 1i64
    }
}'

check_private_struct_rejected \
    "wav_spec_private_fields" \
    'Package {
    name: "probe"
    caps: []
    deps: [Dep { name: "wav", source: .Path { path: "../pkg/wav" } }]
}' \
    'namespace probe

pub fn bypass() -> wav.WavSpec {
    wav.WavSpec {
        sample_rate_hz: 1_000u32
        channels: wav.ChannelLayout.Mono
        bit_depth: wav.PcmBitDepth.Pcm16
    }
}'
