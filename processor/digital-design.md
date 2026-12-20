# Earlier FPGA designs

Before building the [32-bit processor](README.md), I used VHDL and a Basys 3 to try out smaller circuits. I simulated each design in Vivado and checked its outputs on the board.

## Four-bit ALU

I used two sets of four switches for the operands and three more switches to choose one of eight operations. A seven-segment display showed the result in hex. Two LEDs showed the zero and negative flags.

The flags helped me check what the four bits meant. For example, a display reading of `F` represents 15 as an unsigned value or −1 in four-bit two’s complement. The negative flag shows the high bit.

## Traffic light controller

I used two switches to represent cars waiting on the two roads. Six LEDs represented the traffic lights. I stepped the finite state machine with a push button so I could change a sensor input, advance one clock and compare the lights with the expected state.

## Priority encoder and display

I built a 16-to-4 priority encoder and connected it to a hex decoder. A separate valid LED solves an ambiguity on the display. If the selected input is number zero, the digit alone can look the same as when no switches are active.

## Decimal counter

I connected a modulo-10 counter to the display and put its terminal count signal on an LED. With a button for the clock and switches for enable and reset, I could check a single transition at a time, especially the rollover from 9 to 0.

[Back to the processor](README.md) · [All projects](../README.md)
