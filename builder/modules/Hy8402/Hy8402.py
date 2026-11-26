from epicsdbbuilder import records
from builder.record_factory import RecordFactory
from builder.modules.ipac import IpDevice
from builder.modules.asyn import Asyn

# Digital to Analogue convert (DAC)
class Hy8402(IpDevice, Asyn):
    Module = 'HY8402IP'
    DbdFileList = ['Hy8402ip']
    LibFileList = ['Hy8402ip']

    def __init__(self, carrier, ipslot, name=None,
            doram=0, clockSource=0, clockRate=13, inhibit=0):
        '''name, if given, also creates an asyn port of that name for the
        card. doram=1 runs the card in function generator mode.'''
        super().__init__(carrier, ipslot, None)
        self.name = name
        self.doram = doram
        self.clockSource = clockSource
        self.clockRate = clockRate
        self.inhibit = inhibit

    def startup_commands(self):
        lines = [
            f'Hy8402ipConfigure({self.cardid}, {self.carrier.carrier_index()}, '
            f'{self.ipslot}, {self.vector}, {self.doram}, {self.clockSource}, '
            f'{self.clockRate}, {self.inhibit})']
        if self.name:
            lines.append(f'initHy8402ipAsyn("{self.name}", {self.cardid})')
        return lines

    def channel(self, channel):
        return _DACchannel(self, channel)

# A single DAC channel on a DAC.  This class remembers all the information
# required to create records to read from the adc
class _DACchannel:
    def __init__(self, dac, channel):
        assert 0 <= channel  and  channel < 16, 'Channel out of range'
        address = '#C%d S%d @' % (dac.cardid, channel)
        self.ao = RecordFactory(records.ao, 'Hy8402ip', 'OUT', address)
