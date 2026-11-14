# main.py - runs by itself every time the ESP32 powers up.
#
# Sends one press of command 432, which switches the Emerson TV-14096 to AV.
# Plug the ESP32 in (or switch its USB strip on) once the TV is on.
#
# The Emerson's IR protocol (named Grundig in the IRMP protocol table, see
# README.md):
# Manchester bits of 528 us, a 528 us pre-pulse and a 2639 us pause,
# then a start bit and 9 command bits. No address.
#
# Functions take everything as arguments or default values because code run
# from Thonny's editor can't see module-level names inside a function.

from machine import Pin
from time import ticks_ms, ticks_diff
from ir_tx import Player

AV = 432


def build(cmd):
    # Turn a 9-bit command into the list of mark/space durations (us) that
    # ir_tx.Player sends, starting with a mark (carrier on).
    t = 528
    runs = [[1, t], [0, 2639]]       # pre-pulse, then the long pause
    bits = [1]                       # start bit
    for i in range(8, -1, -1):       # 9 command bits, high bit first
        bits.append((cmd >> i) & 1)
    for b in bits:
        # Manchester: a 1 is mark then space, a 0 is space then mark.
        for level in ((1, 0) if b else (0, 1)):
            if runs[-1][0] == level:
                runs[-1][1] += t     # same level as before: merge
            else:
                runs.append([level, t])
    if runs[-1][0] == 0:
        runs.pop()                   # a trailing space is just silence
    out = []
    for r in runs:
        out.append(r[1])
    return out


def send(p, pre, data, now=ticks_ms, diff=ticks_diff):
    # One key press, timed like the captured remote:
    # pre-frame, data, data, pre-frame, starting at 0, 35, 165 and 295 ms.
    t0 = now()
    for at, frame in ((0, pre), (35, data), (165, data), (295, pre)):
        while diff(now(), t0) < at:
            pass
        p.play(frame)


p = Player(Pin(27, Pin.OUT, value=0), freq=38000)   # LED driver on D27
send(p, build(511), build(AV))                      # 511 = pre-frame (all ones)
