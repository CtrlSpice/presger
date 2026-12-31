// SPDX-License-Identifier: Apache-2.0
// Verilator testbench verifying bit-exact equivalence between clamp_q30.v and
// the reference acoustics.BandEnvelope.clamp_sample_q30 specification.

#include <cstdint>
#include <cstdio>
#include <limits>
#include <memory>

#include "Vclamp_q30.h"
#include "verilated.h"

namespace {

constexpr int64_t kFullScaleQ30 = 1073741824LL;

int64_t clamp_sample_q30_ref(int64_t sample_q30, int64_t peak_amplitude_q30) {
    if (sample_q30 > peak_amplitude_q30) {
        return peak_amplitude_q30;
    }
    if (sample_q30 < -peak_amplitude_q30) {
        return -peak_amplitude_q30;
    }
    return sample_q30;
}

uint64_t splitmix64(uint64_t& state) {
    uint64_t z = (state += 0x9e3779b97f4a7c15ULL);
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}

bool check_vector(Vclamp_q30& dut, int64_t sample_q30, int64_t peak_q30, const char* label) {
    dut.sample_q30 = static_cast<uint64_t>(sample_q30);
    dut.peak_amplitude_q30 = static_cast<uint64_t>(peak_q30);
    dut.eval();

    const int64_t expected = clamp_sample_q30_ref(sample_q30, peak_q30);
    const int64_t actual = static_cast<int64_t>(dut.clamped_q30);
    if (actual != expected) {
        std::fprintf(
            stderr,
            "FAIL [%s]: sample=%lld peak=%lld expected=%lld actual=%lld\n",
            label,
            static_cast<long long>(sample_q30),
            static_cast<long long>(peak_q30),
            static_cast<long long>(expected),
            static_cast<long long>(actual)
        );
        return false;
    }
    return true;
}

}  // namespace

int main(int argc, char** argv) {
    auto context = std::make_unique<VerilatedContext>();
    context->commandArgs(argc, argv);
    auto dut = std::make_unique<Vclamp_q30>(context.get());

    const int64_t peaks[] = {1LL, 120000000LL, kFullScaleQ30};
    const int64_t int64_min = std::numeric_limits<int64_t>::min();
    const int64_t int64_max = std::numeric_limits<int64_t>::max();

    int edge_checks = 0;
    for (int64_t peak : peaks) {
        const int64_t samples[] = {
            0LL,
            peak,
            -peak,
            peak + 1LL,
            -(peak + 1LL),
            peak - 1LL,
            -(peak - 1LL),
            kFullScaleQ30,
            -kFullScaleQ30,
            kFullScaleQ30 + 1LL,
            -(kFullScaleQ30 + 1LL),
            int64_min,
            int64_min + 1LL,
            int64_max,
            int64_max - 1LL,
        };
        for (int64_t sample : samples) {
            if (!check_vector(*dut, sample, peak, "edge")) {
                return 1;
            }
            ++edge_checks;
        }
    }

    constexpr int kPrngTrials = 1000;
    uint64_t rng_state = 0x5052455347455201ULL;
    for (int i = 0; i < kPrngTrials; ++i) {
        const int64_t peak =
            static_cast<int64_t>((splitmix64(rng_state) % static_cast<uint64_t>(kFullScaleQ30)) + 1ULL);
        const int64_t sample = static_cast<int64_t>(splitmix64(rng_state));
        if (!check_vector(*dut, sample, peak, "prng")) {
            return 1;
        }
    }

    std::printf(
        "PASS: clamp_q30 matched bit-for-bit across %d edge vectors and %d PRNG trials.\n",
        edge_checks,
        kPrngTrials
    );
    return 0;
}
