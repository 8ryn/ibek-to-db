from builder.modules.asyn import Asyn
from builder.startup import add_data_file, epics_env_set


class StreamDevice(Asyn):
    '''StreamDevice support, used by modules talking to devices through
    protocol files.'''
    Module = 'STREAMDEVICE'
    DbdFileList = ['stream']
    LibFileList = ['pcre', 'stream']


def add_protocol_file(path, macro=None):
    '''Makes a StreamDevice protocol file available to the IOC: it is copied
    into the IOC's data directory, which is put on STREAM_PROTOCOL_PATH. path
    is relative to the support module named by RELEASE macro macro, if
    given.'''
    add_data_file(path, macro)
    epics_env_set('STREAM_PROTOCOL_PATH', './data')
