// SPDX-License-Identifier: Apache-2.0
// Pure combinational Q1.30 sample clamp matching acoustics.BandEnvelope.clamp_sample_q30.

/* Precondition: 1 <= peak_amplitude_q30 <= FULL_SCALE_Q30 (validated by BandEnvelope.build). */
module clamp_q30 (
    input  wire signed [63:0] sample_q30,
    input  wire signed [63:0] peak_amplitude_q30,
    output reg  signed [63:0] clamped_q30
);
    wire signed [63:0] neg_peak_q30 = -peak_amplitude_q30;

    always @* begin
        if (sample_q30 > peak_amplitude_q30) begin
            clamped_q30 = peak_amplitude_q30;
        end else if (sample_q30 < neg_peak_q30) begin
            clamped_q30 = neg_peak_q30;
        end else begin
            clamped_q30 = sample_q30;
        end
    end
endmodule
