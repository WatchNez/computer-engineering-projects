# Sensor offset circuit

An 8-bit signed sample can hold values from −128 to 127. Add a calibration offset of 10 to a reading of 120 and an ordinary 8-bit sum wraps to −126. That makes a high reading look low.

This AI-assisted VHDL demo keeps the nearest valid value and raises a flag when it clips. It is a standalone simulation exercise.

| Sample | Offset | Full sum | Output | Clipped |
| ---: | ---: | ---: | ---: | ---: |
| 120 | 7 | 127 | 127 | 0 |
| 120 | 10 | 130 | 127 | 1 |
| −100 | −28 | −128 | −128 | 0 |
| −100 | −29 | −129 | −128 | 1 |

## Why one extra bit helps

The [circuit](offset_clamp.vhd) extends both signed inputs to nine bits before adding. The sum can range from −256 to 254, so nine bits cover every pair. The two highest bits tell the circuit which result to return.

```text
sample ─┐                   ┌─ 00 or 11 ─ keep the low eight bits
        ├─ 9-bit addition ──┼─ 01 ─────── clamp to 127
offset ─┘                   └─ 10 ─────── clamp to −128
```

## Run the testbench

The [testbench](tb_offset_clamp.vhd) adds integers and compares the sum against the limits. It checks both the output and the flag for 256 × 256 input pairs. A failure reports the inputs, expected output and actual result.

From the repository root, use GHDL with VHDL-2008 support.

```sh
cd offset-clamp
ghdl -a --std=08 offset_clamp.vhd tb_offset_clamp.vhd
ghdl -e --std=08 tb_offset_clamp
ghdl -r --std=08 tb_offset_clamp --assert-level=error
```

The expected final message is `PASS 65536 input pairs`. The 1 ns wait lets the signals settle between test cases. It does not measure timing on an FPGA.

[Back to projects](../README.md)
