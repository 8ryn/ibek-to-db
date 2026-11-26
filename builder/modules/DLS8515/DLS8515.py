from builder.device import Device
from builder.modules.asyn.asyn import AsynSerial
from builder.modules.ipac.Carrier import IpDevice


class DLS8515(IpDevice):
    '''Configure a Hy8515 ip module for RS232 serial communication'''
    Module = 'DLS8515'
    DbdFileList = ['DLS8515']
    LibFileList = ['DLS8515']

    ConfigureCommand = 'DLS8515Configure'

    def __init__(self, carrier, ipslot):
        super().__init__(carrier, ipslot, None)

    def startup_commands(self):
        # The RTEMS driver creates /dev/tty<card><channel> for each channel.
        return [
            f'{self.ConfigureCommand}({self.cardid}, '
            f'{self.carrier.carrier_index()}, {self.vector})']

    def channel(self, *pargs, **kargs):
        return DLS8515channel(self, *pargs, **kargs)


class DLS8516(DLS8515):
    '''Configure a Hy8516 ip module for RS422/RS485 serial communication'''

    ConfigureCommand = 'DLS8516Configure'

    def channel(self, *pargs, **kargs):
        return DLS8516channel(self, *pargs, **kargs)


class DLS8515channel(Device):
    '''Setup a single channel on a DLS8515 for RS232 serial communication.
    The serial settings are applied to the asyn port made by asyn_port().'''

    _parity = {'N': 'none', 'E': 'even', 'O': 'odd'}

    def __init__(self, card, channel,
                 baud = 9600,
                 data = 8,
                 parity = 'N',
                 stop = 1,
                 flow = 'N'):

        super().__init__()
        assert channel in range(8), 'Channel out of range'
        assert parity in self._parity, 'Invalid parity'
        self.card = card
        self.channel = channel
        self.baud = baud
        self.data = data
        self.parity = parity
        self.stop = stop
        self.flow = flow
        self.device = '/dev/tty%d%d' % (card.cardid, channel)
        self.port_name = 'ty_%d_%d' % (card.cardid, channel)

    # Returns the associated device name.
    def DeviceName(self):
        return self.device

    def asyn_port(self, **kwargs):
        '''Creates the asyn serial port for this channel, named
        ty_<card>_<channel>, with this channel's serial settings.'''
        return AsynSerial(
            self.device, name=self.port_name,
            baud=self.baud, bits=self.data, stop=self.stop,
            parity=self._parity[self.parity], clocal='Y',
            crtscts='N' if self.flow == 'N' else 'Y', **kwargs)


class DLS8516channel(DLS8515channel):
    '''Setup a single channel on a DLS8516 for RS422/RS485 serial
    communication'''
    def __init__(self, card, channel, delay = 0, fullduplex = False, **args):
        super().__init__(card, channel, **args)
        assert delay in range(16), 'Delay out of range'
        self.delay = delay
        self.fullduplex = fullduplex

    def startup_commands(self):
        # card, channel, transmit delay, duplex
        return [
            f'DLS8516DevConfigure({self.card.cardid}, {self.channel}, '
            f'{self.delay}, {int(self.fullduplex)})']
