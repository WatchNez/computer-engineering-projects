# Computer engineering projects

I like working on the part of a system where hardware readings turn into decisions. Two questions I wanted to test were whether a rhythm still matches at twice the speed and what happens when a sensor reading runs out of bits.

| Project | What to look for |
| --- | --- |
| [KnockLock simulator](#knocklock-simulator) · Python | A state machine that compares knock timing, handles missed inputs and recovers after a timeout. |
| [Sensor offset circuit](offset-clamp/README.md) · VHDL | An 8-bit adder that flags out-of-range readings. The testbench checks every input pair. |
| [ESP32 monitor](hardware.md#esp32-sensor-monitor) · C++ | A project note on reading sensors over I²C and SPI and displaying live data on an OLED. |
| [Regulated DC supply](hardware.md#regulated-dc-supply) · Circuit simulation | A team design where one load exceeded the current target. |

The two code demos were prepared with AI assistance. They use synthetic inputs. The hardware notes describe earlier projects separately.

## KnockLock simulator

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
