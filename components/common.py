# Settings and devices shared by all diagnostics IOCs. In the iocbuilder
# version these came from iocs/alliocs.py and makeiocs.py.

from builder.startup import epics_env_set
from builder.modules.autosave import Autosave
from builder.modules.devIocStats import IocAdminRTEMS
from builder.modules.IOCinfo import IOCinfo

from components import stats

ENGINEER = 'Michael Abbott (mga83) x8272'
RACK_NUMBER = 5

# Directory holding the autosave files of all RTEMS IOCs, as seen from the IOC.
# This is the RTEMS test area, reached through the NFS mount made at boot.
# TODO: change to the production location once decided.
AUTOSAVE_PATH = '/exports/iocs/rtems/autosave'


def set_environment(location):
    '''Sets the environment variables every diagnostics IOC defines. location
    is the IOC's location, e.g. LI or BR02C.'''
    epics_env_set('ENGINEER', ENGINEER)
    epics_env_set('LOCATION', f'CIA-{location}, RACK-{RACK_NUMBER}')
    epics_env_set('EPICS_CA_MAX_ARRAY_BYTES', '2000000')


def setup_ioc(ioc_name, location, autosave_path=AUTOSAVE_PATH):
    '''Creates what every diagnostics IOC has: its environment, autosave,
    IOCinfo and devIocStats records, and the aggregate status record. Call
    after SetDLSRecordNames().'''
    set_environment(location)
    Autosave(ioc_name, autosave_path)
    IOCinfo(device = ioc_name)
    IocAdminRTEMS(IOC = ioc_name)
    stats.status(ioc_name)
