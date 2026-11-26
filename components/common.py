# Settings shared by all diagnostics IOCs. In the iocbuilder version these
# came from iocs/alliocs.py and makeiocs.py.

from builder.startup import epics_env_set

ENGINEER = 'Michael Abbott (mga83) x8272'
RACK_NUMBER = 5


def set_environment(location):
    '''Sets the environment variables every diagnostics IOC defines. location
    is the IOC's location, e.g. LI or BR02C.'''
    epics_env_set('ENGINEER', ENGINEER)
    epics_env_set('LOCATION', f'CIA-{location}, RACK-{RACK_NUMBER}')
    epics_env_set('EPICS_CA_MAX_ARRAY_BYTES', '2000000')
