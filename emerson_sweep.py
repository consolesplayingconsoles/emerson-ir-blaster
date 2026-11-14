# emerson_sweep.py - unused sweep of newer Emerson models' codes.
#
# Sends all 256 commands at the two addresses (0xE084, 0x2287) used by newer
# Emerson models in Flipper-IRDB. The TV-14096 does not respond to them;
# it uses the protocol IRMP names Grundig (see emerson_remote.py).
# Command 255 at 0xE084 is listed as a Service key on a Funai remote.

from machine import Pin
from time import ticks_ms, ticks_diff, ticks_add, sleep_ms
from ir_tx.nec import NEC

nec = NEC(Pin(27, Pin.OUT, value=0))   # LED driver on D27
print("aim at the Emerson, starting in 10 seconds")
sleep_ms(10000)
for addr in (0xE084, 0x2287):
    for cmd in range(256):
        print(hex(addr), hex(cmd))
        # Key press: one full frame, then a repeat code 108 ms after it.
        nec.transmit(addr, cmd)
        next_t = ticks_add(ticks_ms(), 107)
        while ticks_diff(next_t, ticks_ms()) > 0:
            pass
        nec.repeat()
        sleep_ms(400)
print("done")
