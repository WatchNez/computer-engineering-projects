"""AI-assisted companion demo with new, synthetic MIPS instruction sequences.

Trace a single-cycle model with no delay slots. This covers six operations
and uses a small address map in place of the FPGA's instruction memory.
"""

MASK = 0xFFFF_FFFF


def step(pc: int, word: int, registers: list[int]) -> int:
    """Execute one word and return the next byte address."""
    opcode = word >> 26
    rs = (word >> 21) & 31
    rt = (word >> 16) & 31
    immediate = word & 0xFFFF
    if immediate & 0x8000:
        immediate -= 1 << 16

    sequential = (pc + 4) & MASK
    if opcode == 9:  # addiu still sign-extends a negative immediate
        if rt != 0:
            registers[rt] = (registers[rs] + immediate) & MASK
    elif opcode in (4, 5):  # beq / bne
        equal = registers[rs] == registers[rt]
        if (opcode == 4 and equal) or (opcode == 5 and not equal):
            return (sequential + 4 * immediate) & MASK
    elif opcode in (2, 3):  # j / jal
        if opcode == 3:
            registers[31] = sequential
        return (sequential & 0xF000_0000) | ((word & 0x03FF_FFFF) << 2)
    elif opcode == 0 and (word & 63) == 8:  # jr
        return registers[rs]
    else:
        raise ValueError(f"Unsupported word 0x{word:08X} at 0x{pc:08X}")
    return sequential


def check(name: str, program: dict[int, int], path: list[int],
          expected_registers: dict[int, int]) -> None:
    """Check every transition. The last address is the expected exit."""
    registers = [0] * 32
    for pc, expected in zip(path, path[1:]):
        actual = step(pc, program[pc], registers)
        if actual != expected:
            raise AssertionError(
                f"{name} at {pc:#x} went to {actual:#x}, expected {expected:#x}"
            )
    for reg, value in expected_registers.items():
        if registers[reg] != value:
            raise AssertionError(f"{name} left r{reg} at {registers[reg]}, expected {value}")
    print(f"{name}  " + " -> ".join(f"{address:#x}" for address in path))


def main() -> None:
    # A negative word offset of -2 branches from 0x28 back to 0x24.
    countdown = {
        0x20: 0x24060003,  # addiu r6, r0, 3
        0x24: 0x24C6FFFF,  # addiu r6, r6, -1
        0x28: 0x14C0FFFE,  # bne   r6, r0, -2
    }
    check("Countdown", countdown,
          [0x20, 0x24, 0x28, 0x24, 0x28, 0x24, 0x28, 0x2C], {6: 0})

    # Save the return address, copy it to r12 and return through that register.
    call = {
        0x50: 0x0C000018,  # jal   0x60
        0x54: 0x0800001A,  # j     0x68
        0x60: 0x27EC0000,  # addiu r12, r31, 0
        0x64: 0x01800008,  # jr    r12
    }
    check("Call and return", call, [0x50, 0x60, 0x64, 0x54, 0x68], {31: 0x54, 12: 0x54})

    # A write to r0 has no effect. The branch should skip the write to r4.
    skip = {
        0x80: 0x2400007B,  # addiu r0, r0, 123
        0x84: 0x10040001,  # beq   r0, r4, 1
        0x88: 0x24040001,  # addiu r4, r0, 1
    }
    check("Zero register", skip, [0x80, 0x84, 0x8C], {0: 0, 4: 0})
    print("All three traces passed.")


if __name__ == "__main__":
    main()
