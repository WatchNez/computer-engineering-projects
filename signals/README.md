# Circuits and signals

## Analog synthesizer

Two classmates and I built a small synthesizer on a breadboard. One knob changed the pitch and another controlled the volume.

I drew the first schematic and used LTspice to check the waveforms. A Schmitt trigger produced a square wave, and an integrator turned it into a triangle wave. Our first circuit was unstable, so I revised the schematic and helped rewire the breadboard. We checked the new waveform on an oscilloscope.

The triangle wave looked steady on the scope, but the sound was still quiet and distorted. The op-amps couldn’t supply enough current to drive our 8 Ω speaker. We added an LM386 audio amplifier and a capacitor to keep DC out of the speaker. We could finally hear the change in pitch clearly as we turned the knob.

## Sending text with two tones

I worked on a frequency-shift keying (FSK) simulation in Python. I converted text to bits and represented each bit with one of two tones. At the receiver I used a matched filter for each tone and compared their outputs to recover the bits.

I added random noise to the signal and checked the decoded text. In one short test, the waveform was hard to recognize by eye, but the receiver still got all four bits right. I also tried a message with a mix of ordinary letters and multibyte characters. That gave me a way to check the text conversion separately from the tone detection.

## Recovering an AM signal in Python

In a signals lab, I mixed two simulated AM signals and tried to recover one of the original messages. I used NumPy to inspect the spectrum, demodulate one channel and filter out the other. Then I compared the recovered signal with the original, sample by sample.

The original peaked at 1.0000 and the recovered signal peaked at 0.9972. The largest difference across 100,000 samples was about 0.0028.

## Modeling a suspension in Python

I used SciPy to see how a suspension would respond to a sudden bump and to steady road vibration. I kept the mass and spring stiffness fixed and tried four damping settings.

In one comparison, doubling the damping cut the settling time from 1.31 seconds to 0.61 seconds. Overshoot dropped from 40% to 21%. The tradeoff showed up in the frequency response. More vibration got through at 4 Hz and 8 Hz.

## Checking an RC filter

I wanted to see where the voltages across a resistor and capacitor would be about equal. For a 1 kΩ resistor and a 100 nF capacitor, I calculated a cutoff near 1.59 kHz.

With a 5 V peak input at 1.6 kHz, I recorded **3.49 V across the resistor** and **3.45 V across the capacitor**. The peaks were just 0.04 V apart. At 10 kHz, the voltage across the capacitor had dropped to 0.80 V.

## Adjustable band-pass filter

My team combined two RC stages to adjust the range of frequencies that passed through a filter. In one simulation we moved the lower cutoff from about 28 Hz to 56 Hz. The upper cutoff moved much less, from 3.56 kHz to 3.62 kHz. I liked seeing how a change at one end of the passband still affected the other end.

## Pushbutton filtering

My team compared oscilloscope traces of a button signal before and after adding an RC filter. A scope trace let us see the short transitions that are easy to miss when the only feedback is an LED. I also used software debouncing in my [MSP430 projects](../microcontrollers/README.md).

[More hardware projects](../hardware.md) · [Back to projects](../README.md)
