# Austin Humphreys · Computer engineering projects

I study computer engineering at George Mason University. I like building something I can test on a board, then comparing what I expected with what I see on the display or oscilloscope.

## [32-bit MIPS processor on a Basys 3](processor/README.md)

I connected 33 blocks in Vivado to build a single-cycle processor. I added jump and return logic in VHDL, wrote a short assembly program and stepped through it on the FPGA. In simulation, I checked that the multiplication routine stored 6 and 25 at the right memory addresses. I also [traced a timing problem](processor/README.md#why-the-timing-target-was-harder) back to the branch logic.

[![A simplified block diagram of my single-cycle MIPS processor.](processor/datapath.svg)](processor/README.md)

[Original VHDL decoder](processor/JumpLogic.vhd) · [4,096-case testbench](processor/tb_jump_logic.vhd) · [Trace a function call](processor/pc_trace.py)

## More projects

| Project | What I worked on |
| --- | --- |
| [MSP430 instruments](microcontrollers/README.md) | Measured an ultrasonic echo with timer capture and ran a voltage monitor on solar power. |
| [Tilt-controlled maze](microcontrollers/README.md#tilt-controlled-maze) | Read an accelerometer over I²C, drew the maze over SPI and fixed stalled sensor reads. |
| [Analog synthesizer](signals/README.md#analog-synthesizer) | Drew and simulated the circuit, then helped my team fix a quiet, distorted speaker output. |
| [FPGA logic](processor/digital-design.md) | Tested a four-bit ALU, a traffic light controller, a priority encoder and a decimal counter. |
| [KnockLock](#knocklock-simulator) | Compared knock patterns at different speeds for a Raspberry Pi latch project. |
| [C and Java projects](systems/README.md) | Built a Linux shell and a priority queue in C, and worked on move simulation in Java. |
| [Digital communications and signals](signals/README.md#sending-text-with-two-tones) | Sent text through a noisy simulated channel and measured how closely I could recover an AM signal. |
| [Power and sensors](hardware.md) | Worked on an ESP32 sensor monitor, a team power supply design and Raspberry Pi timing measurements. |
| [Sensor offset circuit](offset-clamp/README.md) | Tested how an 8-bit VHDL circuit handles readings that would overflow. |

## Run the examples

The [processor tests](processor/README.md#run-the-examples), [solar monitor experiment](microcontrollers/README.md#try-the-switching-rule-in-c) and [offset circuit](offset-clamp/README.md#run-the-testbench) have their own run instructions. None require a board.

The notes cover individual and team projects. The new portfolio demos and tests were prepared with AI assistance. The jump decoder comes from my original Vivado design. I’ve kept course materials, supplied drivers and team source files private.

## KnockLock simulator

My team worked on a Raspberry Pi latch that used a vibration sensor to pick up knocks and a servo to move the latch. I wanted to see whether the same pattern would still match if someone knocked twice as fast. This standalone Python simulation uses synthetic timestamps.

Four knocks leave three gaps. Dividing each gap by the total time gives a way to compare rhythms at different speeds.

| Gaps in seconds | Share of total time | Decision |
| --- | --- | --- |
| 0.20, 0.40, 0.20 | 25%, 50%, 25% | Reference |
| 0.10, 0.20, 0.10 | 25%, 50%, 25% | Match |
| 0.40, 0.20, 0.20 | 50%, 25%, 25% | Miss |

The [matcher](knocklock/rhythm.py) checks every gap. The default tolerance is 25% of each reference share. For a gap that takes up 25% of the rhythm, the accepted range is 18.75% to 31.25%.

### Try it in a minute

Run these commands from the repository root with Python 3.10 or newer. The demo uses only the standard library.

```sh
python3 -m knocklock
python3 -m unittest discover -s tests
```

```text
Virtual time, synthetic knocks
  2.90s  Double speed           released      misses=0
 11.20s  Long gap moved         armed         misses=1
 14.30s  One knock missing      armed         misses=2
 17.40s  Even spacing           locked_out    misses=3
200.70s  Retry after timeout    released      misses=0
```

The [controller](knocklock/engine.py) waits for 1.5 seconds of silence to finish a sequence. Three misses start a 180-second timeout. The demo skips ahead on a virtual clock, so the full run takes a fraction of that time.

One tricky case is a knock that arrives exactly when the silence timer expires. The controller finishes the previous attempt first. The [timing tests](tests/test_engine.py) check that boundary along with duplicate events, delayed timers and long input sequences. All inputs are timestamps, so the simulation assumes each knock has already been detected.
