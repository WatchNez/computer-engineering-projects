# Hardware project notes

## ESP32 sensor monitor

I wrote C++ firmware for an ESP32 to read environmental and system sensors over I²C and SPI. I wanted a way to check the connections and see the readings on the device itself.

```text
I²C sensors ─┐
             ├─ ESP32 ─ read and process values ─ OLED
SPI sensors ─┘
```

There are two separate checks here. Can the controller communicate with a sensor? Once it can, do the values make sense? The live display gave me a way to look at the data while checking the connections. This note covers the design. The original firmware and hardware captures are outside this repository.

## Regulated DC supply

My team designed a supply with a 15 V output target and a maximum load current of 25 mA. We modeled a step-down transformer, a full-wave rectifier, a filter capacitor and a Zener regulator.

At 1 kΩ, the simulation showed 3.6 mV of ripple, below our 15 mV target.

The most useful check was the lowest load resistance. We simulated four loads. The table shows the current each would draw **if the output stayed at 15 V**, calculated from `I = V / R`.

| Load | Current at 15 V | Within 25 mA? |
| ---: | ---: | --- |
| 2,000 Ω | 7.5 mA | Yes |
| 1,000 Ω | 15 mA | Yes |
| 600 Ω | 25 mA | At the limit |
| 500 Ω | 30 mA | No |

The 500 Ω case made the tradeoff clear. Holding the current to 25 mA across that load would limit the output to 12.5 V. The lowest resistance that fits both targets is 600 Ω. These are design calculations from a team project, separate from bench measurements.

## Raspberry Pi GPIO timing

I used an oscilloscope to look at two LEDs controlled by consecutive Python commands. One pin went high just before the other went low. When I swapped the order of the commands, the order of the edges on the scope reversed too. The LEDs looked like they switched together until I checked the signals.

## Lock indicator with logic gates

One of my first circuits used switches, logic gates and an LED to show a locked or unlocked state. I tied the inputs of a NAND gate together to make an inverter. Later, my team used the timing of knocks as the input to a [Raspberry Pi latch project](README.md#knocklock-simulator).

[Analog synthesizer and filters](signals/README.md) · [Back to projects](README.md)
