# sony_burst.py - Sony Trinitron transmit test.
#
# Sends volume up (SIRC 12-bit, address 1, command 18) as 10 taps of 4 frames
# each, frames 45 ms apart start to start, with 1 s between taps.
# The volume bar should appear on the TV.

from machine import Pin
from time import ticks_ms, ticks_diff, ticks_add, sleep_ms
from ir_tx.sony import SONY_12

s = SONY_12(Pin(27, Pin.OUT, value=0))   # LED driver on D27
print("aim at the Sony, starting in 5 seconds")
sleep_ms(5000)
for burst in range(10):
    print("burst", burst + 1)
    next_t = ticks_ms()
    for n in range(4):
        # Wait for the fixed 45 ms slot, then send the next frame.
        while ticks_diff(next_t, ticks_ms()) > 0:
            pass
        s.transmit(1, 18)
        next_t = ticks_add(next_t, 45)
    sleep_ms(1000)
print("done")
