# emerson_sweep_check.py - unused timing check for emerson_sweep.py.
#
# Checks the sender's timing on the VS1838B: one frame plus 3 repeat
# codes, which should be 80 edges with about 108000 us between frame starts.
# Needs white paper above the LED and receiver to reflect the light.

from machine import Pin
from time import ticks_ms, ticks_us, ticks_diff, ticks_add, sleep_ms
from ir_tx.nec import NEC

power = Pin(33, Pin.OUT, value=1)       # powers the receiver at 3.3 V
rx = Pin(25, Pin.IN, Pin.PULL_UP)       # receiver output, idles high
nec = NEC(Pin(27, Pin.OUT, value=0))    # LED driver on D27
sleep_ms(200)

times = []


def edge(p, t=times, f=ticks_us):
    # Interrupt handler: log the time of every edge.
    t.append(f())


rx.irq(handler=edge, trigger=Pin.IRQ_FALLING | Pin.IRQ_RISING)
nec.transmit(0xE084, 0x50)
next_t = ticks_add(ticks_ms(), 107)
for n in range(3):
    while ticks_diff(next_t, ticks_ms()) > 0:
        pass
    nec.repeat()
    next_t = ticks_add(next_t, 108)
sleep_ms(200)
rx.irq(handler=None)

print("edges seen:", len(times), "(a clean run is 80)")
if len(times) == 80:
    print("frame to repeat 1:", ticks_diff(times[68], times[0]), "us, target 108000")
    print("repeat 1 to 2:", ticks_diff(times[72], times[68]), "us, target 108000")
    print("repeat 2 to 3:", ticks_diff(times[76], times[72]), "us, target 108000")
i = 1
while i < len(times) and i < 69:
    print(ticks_diff(times[i], times[i - 1]))
    i += 1
print("done")
