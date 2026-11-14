# emerson_remote.py - type a command number, send it to the Emerson.
#
# Run from Thonny, then enter a number from 0 to 510 at the > prompt;
# q quits. Each number is one key press in the TV's IR protocol
# (named Grundig in the IRMP protocol table).
# Known numbers (see README.md): 432 AV, 0 volume up, 8 power off,
# 16 digit 0, 272 digit 1, 496 channel down, 414 mute.
#
# Numbers are as transmitted, high bit first. The TV reads the bits
# low bit first, so its own order is the bit-reverse (432 is 27 to the TV).

from machine import Pin
from time import ticks_ms, ticks_diff
from ir_tx import Player


def build(cmd):
    # Turn a 9-bit command into mark/space durations (us) for ir_tx.Player.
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
pre = build(511)                                    # pre-frame (all ones)
print("type a command number 0 to 510, q quits")
while True:
    typed = input("> ").strip()
    if typed == "q":
        break
    if not typed.isdigit() or int(typed) > 510:     # 511 is the pre-frame
        print("not a command:", typed)
        continue
    send(p, pre, build(int(typed)))
    print("sent", typed)
print("bye")
