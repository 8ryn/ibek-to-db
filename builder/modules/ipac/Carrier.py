from builder.device import Device
from builder.startup import allocate_vector


# The ipacAdd<carrier> commands number carriers in the order they are called,
# and IP device configure commands refer to their carrier by that number. So a
# carrier is given its number when its startup commands are generated, which
# keeps the numbering right whatever order carriers are created in.
_next_carrier_index = 0


# Base class for IP carrier card: both the 8001 and 8002 can act as IP
# carrier cards (though the 8001 only supports slots A and B).
class IpCarrier(Device):
    '''Support for IP carrier cards.'''

    Module = 'IPAC'
    DbdFileList = ['drvIpac']
    LibFileList = ['Ipac']

    def __init__(self, slot, ip_support=True):
        super().__init__()

        self.slot = slot
        self.IPACid = 'IPAC%d' % slot
        # Record whether this instance actually supports IP cards
        self.ip_support = ip_support
        # ipac carrier number, assigned by add_carrier_commands()
        self.index = None

    def add_carrier_commands(self, command):
        '''Returns the startup lines registering this card with the ipac
        driver using command (an ipacAdd... call), and numbers the carrier.'''
        global _next_carrier_index
        self.index = _next_carrier_index
        _next_carrier_index += 1
        return [f'# {self.IPACid} is ipac carrier {self.index}', command]

    def carrier_index(self):
        assert self.index is not None, \
            f'{self.IPACid} must be initialised before the IP cards it carries'
        return self.index


class IpDevice(Device):
    '''All the IP cards installed in a carrier card should be declared as
    sub-classes of this class.'''

    Module = 'IPAC'
    DbdFileList = ['drvIpac']
    LibFileList = ['Ipac']

    def __init__(self, carrier: IpCarrier, ipslot, cardid=None, interrupts=1):
        '''Every IP device is attached to a specific carrier card in a
        specified ipslot.  By default an EPICS card id and one interrupt
        are allocated.'''

        super().__init__()

        assert 0 <= ipslot < carrier.MaxIpSlots, 'Invalid IP slot: %d' % ipslot
        assert carrier.ip_support, 'Carrier card not configured for IP cards'

        # The standard algorithm for assigning card identifers is used.  This
        # can be overridden by the caller, but shouldn't normally be.
        if cardid is None:
            cardid = 10 * carrier.slot + ipslot
        self.IPACid = carrier.IPACid
        self.ipslot = ipslot
        self.cardid = cardid
        self.carrier = carrier

        # Allocate one or more interrupt vectors as required.
        if interrupts:
            self.vector = allocate_vector(interrupts)
