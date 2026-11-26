"""Records which support modules, dbd files and libraries an IOC needs.

Builder classes declare what they need as class attributes:

    Module       RELEASE macro of the support module providing the files
    DbdFileList  dbd files (without .dbd) from that module
    LibFileList  libraries (without lib prefix / suffix) from that module

Each class only lists its own files; requirements of base classes are picked up
by walking the MRO, base classes first. Libraries are therefore recorded in
dependency order (a module after the modules it needs), and linked in the
reverse of that order.
"""

_modules = {}       # RELEASE macro -> None, in first-use order
_dbds = []
_libs = []


def _add(items, item):
    if item not in items:
        items.append(item)


def dbd_files(cls):
    '''Yields (module macro, dbd name) for cls and its base classes, base
    classes first.'''
    for klass in reversed(cls.__mro__):
        for dbd in klass.__dict__.get('DbdFileList', []):
            yield klass.Module, dbd


def require(cls):
    '''Records the requirements of cls and its base classes.'''
    for klass in reversed(cls.__mro__):
        dbds = klass.__dict__.get('DbdFileList', [])
        libs = klass.__dict__.get('LibFileList', [])
        if dbds or libs:
            _modules[klass.Module] = None
        for dbd in dbds:
            _add(_dbds, dbd)
        for lib in libs:
            _add(_libs, lib)


def require_module(macro):
    '''Records use of a support module that provides no dbds or libraries, for
    instance one only supplying templates.'''
    _modules[macro] = None


def modules():
    '''RELEASE macros of all support modules used, in first-use order.'''
    return list(_modules)


def dbds():
    '''All dbd files needed, base.dbd first.'''
    return ['base'] + [d for d in _dbds if d != 'base']


def libs():
    '''All libraries needed, in link order.'''
    return list(reversed(_libs))
