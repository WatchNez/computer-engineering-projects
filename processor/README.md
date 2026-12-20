# A single-cycle MIPS processor on the Basys 3

I built a 32-bit processor that runs a subset of MIPS instructions for my computer organization class at George Mason. I used VHDL for the logic and Vivado’s block design editor to connect it. My favorite test was stepping through a program I wrote and seeing the next number in the sequence appear on the board.

[Jump decoder](JumpLogic.vhd) · [VHDL testbench](tb_jump_logic.vhd) · [Python instruction trace](pc_trace.py) · [Earlier FPGA designs](digital-design.md)

## How I put it together

I started with a 32-bit arithmetic logic unit (ALU). I added instruction fetch, connected the register file, then added the paths for loads, stores, branches and jumps. The final Vivado design has **33 blocks and 48 signal nets**. I used course-supplied memory and register components, board support files and Xilinx IP along with my own logic.

![The next PC selector, instruction memory, register file, ALU, data memory and write-back path.](datapath.svg)

| Part of the design | What happens in one cycle |
| --- | --- |
| Fetch | The program counter (PC) addresses instruction memory. An adder calculates the next sequential address, `PC + 4`. |
| Decode | Two read ports give the ALU access to two registers. The second operand can also come from the instruction’s immediate field. |
| Execute | The ALU does arithmetic, calculates a memory address or compares registers for a branch. |
| Memory | A store writes the second register’s value. A load reads the word at the calculated address. |
| Write back | A multiplexer selects the ALU result, the loaded word or the return address. Register zero ignores writes. |

### Getting back from a function call

A jump needs a destination. A function call also needs a way back. I changed the register selection and write-back paths so `jal` could save `PC + 4` in register 31. This version has no delay slot.

The [VHDL jump decoder](JumpLogic.vhd) is from my final design. It recognizes `j` and `jal` from the opcode. For `jr` it checks the function field too, then tells the circuit to take the next address from a register. Separate control logic handles the write to register 31.

For example, in the [companion trace](pc_trace.py), a call at `0x50` jumps to `0x60` and saves `0x54`. The routine copies that address into register 12. Returning through register 12 takes execution back to `0x54`.

## What I checked

| Program | Result |
| --- | --- |
| Repeated addition | The test routine multiplied 2 × 3 and 5 × 5. It stored **6 at byte address 20** and **25 at byte address 24**. |
| Number sequence | I wrote the assembly, encoded it for instruction memory and stepped through it on the Basys 3. The first eleven stores in simulation were `1, 2, 3, 6, 9, 18, 27, 54, 81, 162, 243`. |

On the board I used the center button to step through instructions. The seven-segment display showed the results in hexadecimal. The LEDs showed PC bits 6 through 2 and the zero, overflow and carry flags.

Both programs were also replayed in GHDL for this portfolio. The replay used the project’s 18 VHDL modules and testbench with VHDL equivalents for Vivado’s generated bit slices and constants. The results above were checked against memory writes. The replay used a 20 ns clock.

## Why the timing target was harder

![A branch travels from the program counter through instruction memory, registers, the ALU and branch and jump selectors back to the program counter.](branch-path.svg)

The routed design missed its **10 ns clock target by 3.498 ns**. I traced the slowest path back to a branch. The processor has to read both operands, decide whether they match and select the next address before the next clock edge. Even when the instruction is a branch, its result still goes through the final jump selector.

Vivado reported 13.559 ns of data path delay, including 11.201 ns of routing. The board build used 885 LUTs and 87 slice registers, including the wrapper. Stepping the board verified the sequence. It didn’t establish reliable operation at 100 MHz.

I’d try splitting that loop across two clock cycles and then check how many cycles a taken branch costs.

## Run the examples

From the repository root, run the Python model with Python 3.10 or newer.

```sh
python3 processor/pc_trace.py
```

It checks 13 PC changes across a countdown, a function call and a branch that depends on register zero. The model only implements the six operations used by those examples.

To test the original decoder with GHDL, run these commands from the repository root.

```sh
cd processor
ghdl -a --std=08 JumpLogic.vhd tb_jump_logic.vhd
ghdl -e --std=08 tb_jump_logic
ghdl -r --std=08 tb_jump_logic --assert-level=error
```

The testbench checks every pair of six-bit opcode and function fields. It reports `PASS 4096 combinations, 128 direct, 1 register`. Each direct jump opcode accounts for 64 combinations because the low six bits can vary.

The testbench and Python model are new, AI-assisted examples. The full course archive and vendor files stay private.

[Back to projects](../README.md)
