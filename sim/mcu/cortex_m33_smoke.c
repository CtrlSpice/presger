/* SPDX-License-Identifier: Apache-2.0 */
/* Freestanding ARM Cortex-M33 fixed-point smoke binary matching pkg/acoustics and pkg/wav. */

#include <stdint.h>

#define FULL_SCALE_Q30  (1073741824LL)
#define PCM24_MIN       (-8388608)
#define PCM24_MAX       (8388607)

#define MAILBOX_PASS    (0x50524553u) /* "PRES" */
#define MAILBOX_FAIL    (0x4641494Cu) /* "FAIL" */

#define SYS_EXIT        (0x18u)
#define ADP_APP_EXIT    (0x20026u)
#define ADP_RUNTIME_ERR (0x20023u)

#define INT64_MIN_VAL   (-9223372036854775807LL - 1LL)
#define INT64_MAX_VAL   (9223372036854775807LL)

extern uint32_t _estack;
extern uint32_t _sidata;
extern uint32_t _sdata;
extern uint32_t _edata;
extern uint32_t _sbss;
extern uint32_t _ebss;

__attribute__((section(".mailbox"), used))
volatile uint32_t g_smoke_mailbox;

static __attribute__((noreturn)) void semihost_exit(uint32_t reason) {
    register uint32_t r0 __asm__("r0") = SYS_EXIT;
    register uint32_t r1 __asm__("r1") = reason;
    __asm__ volatile("bkpt #0xAB" : : "r"(r0), "r"(r1) : "memory");
    for (;;) {
        __asm__ volatile("wfi");
    }
}

static __attribute__((noreturn)) void fail_and_exit(void) {
    g_smoke_mailbox = MAILBOX_FAIL;
    semihost_exit(ADP_RUNTIME_ERR);
}

/* Precondition: 1 <= peak_amplitude_q30 <= FULL_SCALE_Q30 (validated by BandEnvelope.build). */
static __attribute__((noinline)) int64_t clamp_sample_q30(
    int64_t sample_q30,
    int64_t peak_amplitude_q30
) {
    if (sample_q30 > peak_amplitude_q30) {
        return peak_amplitude_q30;
    }
    if (sample_q30 < -peak_amplitude_q30) {
        return -peak_amplitude_q30;
    }
    return sample_q30;
}

static __attribute__((noinline)) int64_t pcm24_to_q30(int32_t sample) {
    if (sample < PCM24_MIN) {
        sample = PCM24_MIN;
    } else if (sample > PCM24_MAX) {
        sample = PCM24_MAX;
    }
    return (int64_t)sample * 128LL;
}

static __attribute__((noinline)) int32_t q30_to_pcm24(int64_t sample_q30) {
    if (sample_q30 <= -FULL_SCALE_Q30) {
        return PCM24_MIN;
    }
    if (sample_q30 >= FULL_SCALE_Q30 - 128LL) {
        return PCM24_MAX;
    }
    /* shifted + 64 is strictly positive, so dividing by 128 equals >> 7 with no libgcc call. */
    uint64_t shifted_rounded = (uint64_t)(sample_q30 + FULL_SCALE_Q30 + 64LL);
    int64_t quantized = (int64_t)(shifted_rounded >> 7) - 8388608LL;
    return (int32_t)quantized;
}

static int run_smoke_tests(void) {
    static const int32_t roundtrip_vectors[] = {
        PCM24_MIN,
        PCM24_MIN + 1,
        -123456,
        -1,
        0,
        1,
        123456,
        PCM24_MAX - 1,
        PCM24_MAX,
    };

    for (uint32_t i = 0; i < (uint32_t)(sizeof(roundtrip_vectors) / sizeof(roundtrip_vectors[0])); ++i) {
        int32_t in_sample = roundtrip_vectors[i];
        int64_t q30 = pcm24_to_q30(in_sample);
        if (clamp_sample_q30(q30, FULL_SCALE_Q30) != q30) {
            return 0;
        }
        if (q30_to_pcm24(q30) != in_sample) {
            return 0;
        }
    }

    /* Out-of-range pcm24_to_q30 saturation checks. */
    if (pcm24_to_q30(PCM24_MIN - 5) != -FULL_SCALE_Q30) {
        return 0;
    }
    if (pcm24_to_q30(PCM24_MAX + 5) != (FULL_SCALE_Q30 - 128LL)) {
        return 0;
    }

    /* Clipping checks against peak_amplitude_q30. */
    const int64_t peak = 120000000LL;
    if (clamp_sample_q30(peak + 1LL, peak) != peak) {
        return 0;
    }
    if (clamp_sample_q30(-(peak + 1LL), peak) != -peak) {
        return 0;
    }
    if (clamp_sample_q30(peak - 1LL, peak) != (peak - 1LL)) {
        return 0;
    }
    if (clamp_sample_q30(INT64_MIN_VAL, peak) != -peak) {
        return 0;
    }
    if (clamp_sample_q30(INT64_MAX_VAL, peak) != peak) {
        return 0;
    }
    if (clamp_sample_q30(INT64_MIN_VAL, FULL_SCALE_Q30) != -FULL_SCALE_Q30) {
        return 0;
    }
    if (clamp_sample_q30(INT64_MAX_VAL, FULL_SCALE_Q30) != FULL_SCALE_Q30) {
        return 0;
    }

    /* q30_to_pcm24 rounding and saturation boundary checks. */
    if (q30_to_pcm24(INT64_MIN_VAL) != PCM24_MIN) {
        return 0;
    }
    if (q30_to_pcm24(INT64_MAX_VAL) != PCM24_MAX) {
        return 0;
    }
    if (q30_to_pcm24(63LL) != 0) {
        return 0;
    }
    if (q30_to_pcm24(64LL) != 1) {
        return 0;
    }
    if (q30_to_pcm24(-64LL) != 0) {
        return 0;
    }
    if (q30_to_pcm24(-65LL) != -1) {
        return 0;
    }

    return 1;
}

__attribute__((noreturn)) void HardFault_Handler(void) {
    /* Preserve a finalized smoke-test verdict (for example if semihosting bkpt faults in Renode). */
    if (g_smoke_mailbox == MAILBOX_PASS || g_smoke_mailbox == MAILBOX_FAIL) {
        for (;;) {
            __asm__ volatile("wfi");
        }
    }
    fail_and_exit();
}

__attribute__((noreturn)) void Reset_Handler(void) {
    const uint32_t *src = &_sidata;
    volatile uint32_t *dst = &_sdata;
    while (dst < &_edata) {
        *dst++ = *src++;
    }
    dst = &_sbss;
    while (dst < &_ebss) {
        *dst++ = 0u;
    }
    g_smoke_mailbox = 0u;

    if (!run_smoke_tests()) {
        fail_and_exit();
    }
    g_smoke_mailbox = MAILBOX_PASS;
    semihost_exit(ADP_APP_EXIT);
}

__attribute__((section(".isr_vector"), used))
const uintptr_t g_isr_vector[4] = {
    (uintptr_t)&_estack,
    (uintptr_t)&Reset_Handler,
    (uintptr_t)&HardFault_Handler, /* NMI slot redirected safely */
    (uintptr_t)&HardFault_Handler,
};
