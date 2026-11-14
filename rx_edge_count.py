# rx_edge_count.py - check the VS1838B receiver works.
#
# Run, then press remote keys aimed at the receiver for 10 seconds.
# Idle level should print 1. Edges should be 0 with nothing pressed and
# hundreds or thousands while a key is held.

from machine import Pin
from time import ticks_ms, ticks_diff, sleep_ms

power = Pin(33, Pin.OUT, value=1)       # powers the receiver at 3.3 V
rx = Pin(25, Pin.IN, Pin.PULL_UP)       # receiver output, idles high
sleep_ms(200)
print("idle level (should be 1):", rx.value())
print("press remote buttons for 10 seconds")
t = ticks_ms()
last = rx.value()
n = 0
while ticks_diff(ticks_ms(), t) < 10000:
    v = rx.value()
    if v != last:
        n += 1
        last = v
print("edges seen:", n)
