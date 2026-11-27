# Database generator for BR03

from builder import support

from builder.DLSRecordName import SetDLSRecordNames, SetDomain
from builder.modules.ipac import Hy8001, DIRECTION_INPUT, DIRECTION_OUTPUT
from builder.modules.DLS8512 import DLS8512
from builder.writer_helper import parse_args, write_ioc

import components.timing as timing
import components.actuator as actuator
import components.pin as pin
import components.camera as camera
import components.fanMonitor as fanMonitor
import components.common as common



# ---------------------------------------------------------------------------
#     IOC hardware resources
# ---------------------------------------------------------------------------

# See drawing number 1007178, issue A for the underlying hardware associated
# with these definitions.

'''Booster Ring 3 (BR03C) Hardware Layout

VME   IP
Slot  Slot  Description          Transition    Interface
  3         Event Receiver       EVR TTB-200
  4         8001 Digital I/O & IP     8301
      A      8512 Scaler                       PIN crate
      C                                        8901-CC  (PIM1)
      D                                        Actuator crate
  5   C     8001 Digital I/O          8213     Actuator crate
  7         IOC (for camera)

Hardware connections:
  4.A   <- PIN diode radiation detector
  4.C   <- Fan status control
  4.D   <- Actuator control crate
  5.C   -> Actuator control crate
'''
IocLocation = 'BR03C'
IocArea = 'DI'
IocNumber = 1
args = parse_args('%s-%s-IOC-%02d' % (IocLocation, IocArea, IocNumber))
IocName = args.ioc_name

support.initialise_dbd()
SetDLSRecordNames()

common.setup_ioc(IocName, IocLocation)

# Card 4: PIN radiation detectors, fan monitor, crate status inputs
# ======
card4 = Hy8001(4, DIRECTION_INPUT, invertin=1, ip_support=True)    # Sheet 10

pin_scaler = DLS8512(card4, 0)
pin_counters = [pin_scaler.channel(i) for i in range(16)]

fan_monitor = card4.register(32, 16)    # Port C
screen_inputs = card4.register(48, 16)  # Port D


# Card 5: Digital outputs for screens control
# ======
card5 = Hy8001(5, DIRECTION_OUTPUT, invertout=1)     # Sheet 8
screen_outputs = card5.register(32, 16)



# ---------------------------------------------------------------------------
#     Booster ring devices
# ---------------------------------------------------------------------------

SetDomain('BR03C', 'DI')
fanMonitor.FanMonitor(1, fan_monitor.register(0,4))

timing.BoosterEvents(3)

# Screen controls go through interface records generated here.
(pim1,), (pim2,) = actuator.InterfaceRecords(
    1, (screen_inputs,), (screen_outputs,))

br_otr2 = actuator.OTR(2, pim1.register(0, 3), pim2.register(0, 1))
br_otr3 = actuator.OTR(3, pim1.register(3, 3), pim2.register(1, 1))

camera.CameraPower(1, pim2.register(2, 1))

pins = pin.PINs(pin_counters)

write_ioc(IocName, args.out_dir)
