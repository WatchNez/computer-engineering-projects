# Embedded projects on the MSP430

I used C and Code Composer Studio with the MSP430FR6989 LaunchPad. A lot of my debugging came down to figuring out whether the problem was in my code, the wiring or the signal going into the board.

[Distance meter](#ultrasonic-distance-meter) · [Solar monitor](#solar-voltage-monitor) · [Tilt maze](#tilt-controlled-maze) · [Keypad](#keypad-and-led-dimmer) · [Memory game](#light-and-sound-memory-game)

## Ultrasonic distance meter

I used an HC-SR04 sensor to measure distance and display it in centimeters or inches. Four LEDs show distance ranges. A buzzer beeps faster as the target gets closer.

My first voltage divider gave me **3.84 V** on the Echo line going to the 3.3 V board. After I adjusted the divider I measured **3.13 V**. I then checked the display against a tape measure.

| Tape | LCD | LCD minus tape |
| ---: | ---: | ---: |
| 10 cm | 10 cm | 0 cm |
| 35 cm | 34 cm | −1 cm |
| 60 cm | 57 cm | −3 cm |

I used a 1 MHz timer to send a 10 μs trigger pulse and capture both edges of Echo. Each timer tick represents about one microsecond. The time includes the trip to the object and back, so a pulse lasting 580 μs corresponds to about 10 cm.

If a pulse never finishes, the firmware times out after about 30 ms and the display shows dashes. A missing echo and an object right in front of the sensor should look different.

The farthest reliable reading I saw was about 127 cm. I’d repeat each tape measurement several times to see how much the readings vary. Averaging could smooth out the display, but a consistent low reading would still need an explanation.

## Solar voltage monitor

I ran the LaunchPad from a solar cell and a 220 mF supercapacitor. The LCD could switch between the panel voltage and the board supply. The battery icon always followed the board supply.

I recorded **3.28 V with USB connected** and **2.58 V after disconnecting it**. The last value I could read before the screen went blank was about **1.86 V**. That was a display reading during one run, so I wouldn’t use it as a shutdown specification.

The ADC took four samples of each voltage every quarter second. I used two thresholds to switch its reference. At 2.30 V the reference goes up to 2.0 V. At 2.10 V it goes back to 1.2 V. Between those thresholds the previous setting stays in place.

### Try the switching rule in C

At 2.20 V, either reference can be correct. It depends on where the voltage was a moment earlier. This is called hysteresis.

The [standalone C example](reference_test.c) checks 12 synthetic readings, including both boundaries. Run it from the repository root with a C11 compiler.

```sh
cc -std=c11 -Wall -Wextra -Wpedantic microcontrollers/reference_test.c -o reference_test
./reference_test
```

With those inputs a single threshold changes the reference seven times. The two-threshold version changes it twice. This AI-assisted example runs on a computer and tests only the decision logic.

## Tilt-controlled maze

I read an MSA311 accelerometer over I²C and drew a moving ball on an ST7735R display over SPI. The ball bounced off walls, changed color and triggered a short tone. A separate screen showed the raw X and Y readings.

At first the ball could stop moving during a sensor read. I corrected the I²C read sequence and put time limits on the waits. Once the values were updating, I could see that the horizontal direction was reversed. I flipped that input and checked the movement on the board.

I’d use a fixed timer for the next version. Right now the time spent drawing and making a sound affects how often the ball moves.

## Keypad and LED dimmer

I used a 4 × 4 keypad to enter a brightness from 0 to 100 and assign it to one of four LEDs using PWM. Pressing 2 gave me 4, and 3 gave me 7. The diagonal keys still worked. That pattern pointed to the rows and columns being swapped. Switching the two groups of wires fixed all 16 keys.

## Light and sound memory game

The board flashed a sequence on four LEDs and waited for the player to repeat it with buttons. I added a piezo buzzer and moved the delays onto hardware timers. The tricky part was choosing a sleep mode. While a note played, the timer still needed its clock. While waiting for a button, the board could shut more clocks off.

I used supplied display routines and AI help with parts of the firmware and troubleshooting. These notes describe my board tests. The course projects and drivers are kept separate from the standalone example.

[Back to projects](../README.md)
