# sony_remote.py - type a key, send it to the Sony Trinitron.
#
# Run from Thonny, enter one of the keys listed at start; q quits.
# Sony SIRC 12-bit, address 1, 40 kHz (the ir_tx default).
# Command numbers come from real Sony remote captures in Flipper-IRDB.
#
# Each key sends 4 frames exactly 45 ms apart, start to start, like a remote
# tap. The TV ignores frames sent about 49 ms apart.

from machine import Pin
from time import ticks_ms, ticks_diff, ticks_add
from ir_tx.sony import SONY_12

s = SONY_12(Pin(27, Pin.OUT, value=0))   # LED driver on D27
events = (
    ("v+", "volume up", 18),
    ("v-", "volume down", 19),
    ("c+", "channel up", 16),
    ("c-", "channel down", 17),
    ("m", "mute", 20),
    ("i", "input select", 37),
    ("p", "power", 21),
)

for key, name, cmd in events:
    print(key, "=", name)
print("q = quit")

while True:
    typed = input("> ").strip()
    if typed == "q":
        break
    found = None
    for key, name, cmd in events:
        if key == typed:
            found = (name, cmd)
    if found is None:
        print("unknown:", typed)
        continue
    # Pace from a fixed clock so each frame starts 45 ms after the last,
    # however long transmit() takes to prepare it.
    next_t = ticks_ms()
    for n in range(4):
        while ticks_diff(next_t, ticks_ms()) > 0:
            pass
        s.transmit(1, found[1])
        next_t = ticks_add(next_t, 45)
    print("sent", found[0])
print("bye")
