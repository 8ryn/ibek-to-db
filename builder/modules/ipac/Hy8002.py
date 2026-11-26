# Hardware definitions for 8002 and IP cards

from builder.startup import allocate_vector, quote

from .Carrier import IpCarrier

__all__ = ['Hy8002']


# ----------------------------------------------------------------------
#   Hytec 8002 IP carrier card


# General purpose carrier card
class Hy8002(IpCarrier):
    # This device supports up to 4 IP cards.
    MaxIpSlots = 4

    # vxWorks needed a (shared, unused) hot-swap interrupt vector for 8002s.
    # The RTEMS driver doesn't take one, but one is still reserved so that
    # vectors are numbered as on the existing vxWorks IOCs.
    _swap_vector = None

    def __init__(self, slot, intLevel=2):
        if Hy8002._swap_vector is None:
            Hy8002._swap_vector = allocate_vector()
        super().__init__(slot)
        self.intLevel = intLevel

    def startup_commands(self):
        return self.add_carrier_commands(
            f'ipacAddHy8002({quote(f"{self.slot}, {self.intLevel}")})')
