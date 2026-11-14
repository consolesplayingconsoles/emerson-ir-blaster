# capture_remote.py - record what a remote sends, with the VS1838B.
#
# Wiring: receiver OUT -> D25, VCC <- D33 (set high here), GND -> GND.
# Run, aim the remote at the receiver from about 30 cm and press one key
# within 8 seconds.
#
# Prints the number of edges, then the time in us between consecutive edges:
# burst, gap, burst, gap... The receiver removes the carrier, so this is the
# burst/gap pattern only.

from machine import Pin
from time import ticks_us, ticks_diff, sleep_ms

power = Pin(33, Pin.OUT, value=1)       # powers the receiver at 3.3 V
rx = Pin(25, Pin.IN, Pin.PULL_UP)       # receiver output, idles high
sleep_ms(200)

times = []


def edge(p, t=times, f=ticks_us):
    # Interrupt handler: log the time of every edge (up to 300).
    if len(t) < 300:
        t.append(f())


rx.irq(handler=edge, trigger=Pin.IRQ_FALLING | Pin.IRQ_RISING)
print("press one key within 8 seconds")
sleep_ms(8000)
rx.irq(handler=None)

print("edges seen:", len(times))
i = 1
while i < len(times) and i < 80:
    print(ticks_diff(times[i], times[i - 1]))
    i += 1
print("done")
