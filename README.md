# ESP32 IR Blaster

MicroPython infrared transmitter for the ESP32, used to control CRT televisions without their original remotes.

Built for:

- **Emerson TV-14096**: responds to the IR protocol that IRMP names Grundig. `main.py` selects the AV input at power-up.
- **Sony Trinitron**: Sony SIRC 12-bit. (not needed, used for testing)

## Hardware

| Component                             | Function                                                                                         |
|---------------------------------------|--------------------------------------------------------------------------------------------------|
| ESP32 DevKitV1, 30-pin (ESP-WROOM-32) | Controller                                                                                       |
| IR LED, 5 mm                          | Transmitter                                                                                      |
| BC547 NPN transistor, TO-92           | LED driver. Pinout viewed from the printed face, legs down: collector, base, emitter             |
| Resistor, 100 ohm                     | LED current limit (about 35 mA at 5 V)                                                           |
| Resistor, 1 kohm                      | Transistor base resistor                                                                         |
| VS1838B IR receiver, 38 kHz           | Optional. Capture and output verification. Pinout viewed from the dome, legs down: OUT, GND, VCC |

## Wiring

![Schematic](docs/schematic.svg)

```
Transmitter
  VIN (5 V) -> 100 ohm -> LED anode
  LED cathode -> BC547 collector
  BC547 emitter -> GND
  D27 -> 1 kohm -> BC547 base

Receiver (optional)
  D33 -> VS1838B VCC      D33 is driven high by the scripts (3.3 V supply)
  GND -> VS1838B GND
  VS1838B OUT -> D25
```

The receiver is powered at 3.3 V because its output connects directly to a GPIO, and ESP32 GPIOs are not 5 V tolerant. The `3V3` pin is not used because only the `VIN` pin column sits in the small breadboard.

### Build

<p>
  <img src="docs/photos/build-top.webp" alt="Build, top view" width="360">
  <img src="docs/photos/build-side.webp" alt="Build, side view" width="360">
</p>

## Installation

1. Flash MicroPython for the generic ESP32 (for example with Thonny's firmware installer).
2. Copy the `ir_tx` folder of [peterhinch/micropython_ir](https://github.com/peterhinch/micropython_ir) to the board root. Every script that transmits depends on it.
3. Optional: copy `main.py` to the board root to send AV automatically at every power-up.

All other scripts run from Thonny: open the file and press Run. Thonny sends it to the board and runs it without saving it there.

## Usage

| Script              | Description                                                                                                                                     |
|---------------------|-------------------------------------------------------------------------------------------------------------------------------------------------|
| `main.py`           | Runs at boot. Sends Emerson command 432 (AV) once. The main usecase is to connected the ESP32 to a USB port with a switch on a powered USB hub. |
| `emerson_remote.py` | Interactive. Sends an Emerson command number (0 to 510) entered at the prompt.                                                                  |
| `sony_remote.py`    | Interactive. Sends a Sony key entered at the prompt (`v+`, `v-`, `c+`, `c-`, `m`, `i`, `p`).                                                    |

### Tests and probes

| Script                                       | Description                                                                                               |
|----------------------------------------------|-----------------------------------------------------------------------------------------------------------|
| `emerson_test.py`                            | Sends a range of Emerson commands (`START`, `END`, `DELAY_MS`).                                           |
| `sony_burst.py`                              | Sends Sony volume up in timed bursts.                                                                     |
| `capture_remote.py`                          | Records the burst/gap timings of a remote on the VS1838B.                                                 |
| `loopback_test.py`                           | Records the LED's own output on the VS1838B, via reflection.                                              |
| `rx_edge_count.py`                           | Receiver self-test.                                                                                       |
| `emerson_sweep.py`, `emerson_sweep_check.py` | Unused. Sweep of newer Emerson models' codes and its timing check; the TV-14096 does not respond to them. |

## Protocols

### Emerson TV-14096

The TV responds to the IR protocol listed as Grundig in the [IRMP protocol table](https://github.com/IRMP-org/IRMP/blob/master/src/irmpprotocols.h). 
Grundig is only the protocol's name there; the TV is an Emerson. 
That protocol was the starting point because Grundig is the only TV mode of a universal remote that the TV reacted to (its 0 key raises the volume). 
Timing verified against a capture of that mode's 0 key.

| Field     | Value                                                                     |
|-----------|---------------------------------------------------------------------------|
| Carrier   | 38 kHz                                                                    |
| Encoding  | Manchester, 528 us half-bit. 1 = mark then space, 0 = space then mark     |
| Frame     | 528 us pre-pulse, 2639 us pause, start bit (1), 9 command bits            |
| Address   | None                                                                      |
| Key press | Pre-frame (511), data, data, pre-frame, starting at 0, 35, 165 and 295 ms |

`ir_tx` has no encoder for this protocol. `build()` generates the mark/space list and `ir_tx.Player` transmits it.

The table lists the codes identified while searching for the AV input code, not the full command set.

Command numbers below are as transmitted, most significant bit first. The TV decodes least significant bit first, so its internal code is the 9-bit reverse (432 = 27).

| Command | TV code | Function      |
|---------|---------|---------------|
| 432     | 27      | AV            |
| 0       | 0       | Volume up     |
| 8       | 32      | Power off     |
| 16      | 16      | Digit 0       |
| 272     | 17      | Digit 1       |
| 400     | 19      | Digit 3       |
| 336     | 21      | Digit 5       |
| 280     | 49      | Timer         |
| 496     | 31      | Channel down  |
| 414     | 243     | Mute          |
| 320     | 5       | Contrast up   |
| 384     | 3       | Brightness up |

### Sony SIRC 12-bit (Sony Trinitron)

| Field     | Value                                                                                                                         |
|-----------|-------------------------------------------------------------------------------------------------------------------------------|
| Carrier   | 40 kHz                                                                                                                        |
| Frame     | 2400 us header, 7 command bits, 5 address bits, LSB first. 1 = 1200 us mark, 0 = 600 us mark, each followed by a 600 us space |
| Address   | 1                                                                                                                             |
| Key press | 4 frames, 45 ms start to start                                                                                                |

Frame spacing is critical: the TV ignores frames sent about 49 ms apart.

| Command | Function          |
|---------|-------------------|
| 18 / 19 | Volume up / down  |
| 16 / 17 | Channel up / down |
| 20      | Mute              |
| 37      | Input select      |
| 21      | Power             |
