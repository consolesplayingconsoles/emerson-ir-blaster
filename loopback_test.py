# loopback_test.py - check what the LED really sends, with the VS1838B.
#
# Sends 5 Sony volume-up frames from the LED while the receiver records
# them. The LED doesn't face the receiver: a sheet of white paper about 5 cm
# above both reflects the light across.
#
# A clean run is 130 edges (26 per frame), followed by the first frame's
# burst/gap times in us.

from machine import Pin
from time import ticks_us, ticks_diff, sleep_ms
from ir_tx.sony import SONY_12

power = Pin(33, Pin.OUT, value=1)       # powers the receiver at 3.3 V
rx = Pin(25, Pin.IN, Pin.PULL_UP)       # receiver output, idles high
s = SONY_12(Pin(27, Pin.OUT, value=0))  # LED driver on D27
sleep_ms(200)

times = []


def edge(p, t=times, f=ticks_us):
    # Interrupt handler: log the time of every edge.
    t.append(f())


rx.irq(handler=edge, trigger=Pin.IRQ_FALLING | Pin.IRQ_RISING)
for n in range(5):
    s.transmit(1, 18)
    sleep_ms(100)
rx.irq(handler=None)

print("edges seen:", len(times), "(5 clean frames would be 130)")
i = 1
while i < len(times) and i < 27:
    print(ticks_diff(times[i], times[i - 1]))
    i += 1
print("done")
