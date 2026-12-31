/* SPDX-License-Identifier: Apache-2.0 */
/* Linker script for MPS2 AN505 (SSE-200 / Cortex-M33) bare-metal smoke harness.
 * FLASH is linked at 0x10000000 (Secure SSRAM1 alias) to match the AN505 reset
 * INITSVTOR value (0x10000000) used by QEMU mps2-an505; RAM starts at 0x20000000
 * with the smoke-result mailbox placed at 0x20000000 and _estack at 0x20008000.
 */

ENTRY(Reset_Handler)

MEMORY
{
    FLASH (rx)  : ORIGIN = 0x10000000, LENGTH = 256K
    RAM   (rwx) : ORIGIN = 0x20000000, LENGTH = 32K
}

_estack = ORIGIN(RAM) + LENGTH(RAM);

SECTIONS
{
    .isr_vector : ALIGN(4)
    {
        KEEP(*(.isr_vector))
    } > FLASH

    .text : ALIGN(4)
    {
        *(.text*)
        *(.rodata*)
        . = ALIGN(4);
    } > FLASH

    .mailbox 0x20000000 (NOLOAD) : ALIGN(4)
    {
        KEEP(*(.mailbox))
    } > RAM

    .data : ALIGN(4)
    {
        _sdata = .;
        *(.data*)
        . = ALIGN(4);
        _edata = .;
    } > RAM AT> FLASH

    _sidata = LOADADDR(.data);

    .bss (NOLOAD) : ALIGN(4)
    {
        _sbss = .;
        *(.bss*)
        *(COMMON)
        . = ALIGN(4);
        _ebss = .;
    } > RAM
}
