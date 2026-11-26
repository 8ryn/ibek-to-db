import os

import epicsdbbuilder

from builder import requirements, startup
from builder.support import module_path


class Device():

    # RELEASE macro naming the support module providing the files below
    Module = None
    # dbd files and libraries the IOC needs for this class (see requirements)
    DbdFileList = []
    LibFileList = []
    _loaded_dbds = set()

    # Startup script ordering: lower phases are initialised first, and devices
    # within a phase in creation order.
    startup_phase = 0

    @classmethod
    def load_dbd_list(cls):
        requirements.require(cls)
        for module, dbd in requirements.dbd_files(cls):
            dbdpath = os.path.join(module_path(module), 'dbd', dbd + '.dbd')
            cls.load_dbd(dbdpath)

    @classmethod
    def load_dbd(cls, dbd):
        if dbd not in cls._loaded_dbds:
            print("Loading dbd file: %s" % dbd)
            epicsdbbuilder.LoadDbdFile(dbd)
            cls._loaded_dbds.add(dbd)

    def __init__(self):
        self.load_dbd_list()
        startup.register_device(self)

    def startup_commands(self):
        '''Startup script lines run before iocInit to initialise this device.'''
        return []

    def post_init_commands(self):
        '''Startup script lines run after iocInit.'''
        return []


def autodepends(*devices):
    def device_wrapper(f):
        def wrapped_function(*args, **kargs):
            for device in devices:
                device.load_dbd_list()
            return f(*args, **kargs)
        wrapped_function.__name__ = f.__name__
        wrapped_function.__doc__  = f.__doc__
        return wrapped_function
    return device_wrapper
