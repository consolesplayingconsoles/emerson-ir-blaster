# emerson_test.py - send a range of Emerson commands, one after another.
#
# Set START and END (inclusive) and the pause between commands, then Run.
# It prints each number before sending it, so when the TV reacts, the last
# printed number (or the one before) is the command. Same signal as
# emerson_remote.py.

from machine import Pin
from time import ticks_ms, ticks_diff, sleep_ms
from ir_tx import Player

START = 313
END = 510
DELAY_MS = 1000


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
for cmd in range(START, END + 1):
    print(cmd)
    send(p, pre, build(cmd))
    sleep_ms(DELAY_MS)
print("done")
