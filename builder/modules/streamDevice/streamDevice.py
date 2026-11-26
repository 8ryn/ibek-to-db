from builder.modules.asyn import Asyn


class StreamDevice(Asyn):
    '''StreamDevice support, used by modules talking to devices through
    protocol files.'''
    Module = 'STREAMDEVICE'
    DbdFileList = ['stream']
    LibFileList = ['pcre', 'stream']
