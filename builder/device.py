import os

import epicsdbbuilder

from builder.support import module_path


class Device():

    # RELEASE macro naming the support module providing DbdFileList
    Module = None
    DbdFileList = []
    _loaded_dbds = set()

    @classmethod
    def load_dbd_list(cls):
        for klass in reversed(cls.__mro__):
            for dbd in klass.__dict__.get('DbdFileList', []):
                dbdpath = os.path.join(
                    module_path(klass.Module), 'dbd', dbd + '.dbd')
                cls.load_dbd(dbdpath)

    @classmethod
    def load_dbd(cls, dbd):
        if dbd not in cls._loaded_dbds:
            print("Loading dbd file: %s" % dbd)
            epicsdbbuilder.LoadDbdFile(dbd)
            cls._loaded_dbds.add(dbd)

    def __init__(self):
        self.load_dbd_list()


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
