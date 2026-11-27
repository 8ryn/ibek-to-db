from epicsdbbuilder import records
from builder.record_factory import RecordFactory
from builder.modules.ipac.Carrier import IpDevice

class DLS8512(IpDevice):
    Module = 'DLS8512'
    DbdFileList = ['DLS8512']
    LibFileList = ['DLS8512']

    def __init__(self, carrier, ipslot, cardid=None,
                 timer=False, ignoreoverflow=True):
        super().__init__(carrier, ipslot, cardid)

        # The two features of interest supported by this card are whether
        # register 15 is an automatic timer and whether counters stop or
        # automatically continue when they overflow.
        self.features = ((not timer) << 0) | (ignoreoverflow << 2)

    def startup_commands(self):
        return [
            f'DLS8512Configure({self.cardid}, {self.carrier.carrier_index()}, '
            f'{self.ipslot}, {self.vector}, {self.features})']

    def channel(self, channel):
        return _DLS8512channel(self, channel)

class _DLS8512channel:
    def __init__(self, scaler, channel):
        print("Creating DLS8512 channel %d for card %d" % (channel, scaler.cardid))
        assert 0 <= channel  and  channel < 16, 'Channel out of range'
        address = '#C%d S%d @' % (scaler.cardid, channel)

        # Reads the current value of the selected counter channel
        self.ai = RecordFactory(records.ai, 'DLS8512', 'INP', address)
        # Writes a new value into the selected counter
        self.ao = RecordFactory(records.ao, 'DLS8512', 'OUT', address)
        # Resets the entire counter card.  The channel is ignored
        self.bo = RecordFactory(records.bo, 'DLS8512', 'OUT', address)
