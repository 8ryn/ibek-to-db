"""Locations of EPICS base and support modules.

All paths come from an EPICS RELEASE-format file: lines of the form
``MACRO = value``, where values may refer to earlier macros (or environment
variables) as ``$(NAME)`` or ``${NAME}``. ``include`` and ``-include`` lines are
followed. Builder classes refer to a support module by its RELEASE macro (e.g.
``Module = 'IPAC'``) and never build paths themselves, so switching between
layouts such as

    SUPPORT = /dls_sw/prod/R7.0.7/support
    IPAC = $(SUPPORT)/ipac/2-13dls1-0beta

and

    SUPPORT = /epics/support
    IPAC = $(SUPPORT)/ipac

only needs a different RELEASE file.

The RELEASE file used is, in order of preference: the ``--release`` command line
option (see parse_args), the IBEK_TO_DB_RELEASE environment variable, or
configure/RELEASE in this repository.
"""

import argparse
import os
import re
import shutil
from pathlib import Path

import epicsdbbuilder

ENV_VAR = 'IBEK_TO_DB_RELEASE'
DEFAULT_RELEASE = Path(__file__).resolve().parent.parent / 'configure' / 'RELEASE'

_definition_re = re.compile(r'^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$')
_include_re = re.compile(r'^\s*(-?)include\s+(.+?)\s*$')
_reference_re = re.compile(r'\$\(([^)]+)\)|\$\{([^}]+)\}')


class Release:
    '''Macro definitions read from a RELEASE-format file.'''

    def __init__(self, path):
        self.path = Path(path).resolve()
        self.macros = {}
        self._read(self.path, optional=False)

    def _expand(self, text):
        def replace(match):
            name = match.group(1) or match.group(2)
            if name in self.macros:
                return self.macros[name]
            if name in os.environ:
                return os.environ[name]
            # Leave unknown references alone; they are reported if used.
            return match.group(0)
        return _reference_re.sub(replace, text)

    def _read(self, path, optional):
        if not path.exists():
            if optional:
                return
            raise FileNotFoundError(f'RELEASE file not found: {path}')
        for line in path.read_text().splitlines():
            line = line.split('#', 1)[0]
            if not line.strip():
                continue
            include = _include_re.match(line)
            if include:
                target = Path(self._expand(include.group(2)))
                if not target.is_absolute():
                    target = path.parent / target
                self._read(target, optional=include.group(1) == '-')
                continue
            definition = _definition_re.match(line)
            if definition:
                name, value = definition.groups()
                self.macros[name] = self._expand(value)

    def __getitem__(self, macro):
        try:
            value = self.macros[macro]
        except KeyError:
            raise KeyError(
                f'Support module macro {macro} is not defined in RELEASE '
                f'file {self.path}') from None
        if _reference_re.search(value):
            raise KeyError(
                f'Macro {macro} = {value} in RELEASE file {self.path} refers '
                f'to an undefined macro')
        return value


_release = None


def load_release(path=None):
    '''Selects the RELEASE file to use. With no path, IBEK_TO_DB_RELEASE or the
    default configure/RELEASE is used.'''
    global _release
    if path is None:
        path = os.environ.get(ENV_VAR, DEFAULT_RELEASE)
    _release = Release(path)
    return _release


def release():
    '''Returns the active Release, loading the default one if needed.'''
    if _release is None:
        load_release()
    return _release


def module_path(macro):
    '''Absolute path of the support module named by a RELEASE macro.'''
    return release()[macro]


def epics_base():
    return release()['EPICS_BASE']


def msi():
    '''The msi executable: EPICS base's own (EPICS 7) if present, otherwise
    whatever msi is on the PATH (EPICS 3.14 shipped it as an extension).'''
    host_arch = os.environ.get('EPICS_HOST_ARCH', 'linux-x86_64')
    base_msi = Path(epics_base()) / 'bin' / host_arch / 'msi'
    if base_msi.exists():
        return str(base_msi)
    path_msi = shutil.which('msi')
    if path_msi is None:
        raise FileNotFoundError(
            f'msi not found in {base_msi.parent} or on the PATH')
    return path_msi


def initialise_dbd():
    '''Loads the EPICS base record definitions into epicsdbbuilder.'''
    epicsdbbuilder.InitialiseDbd(epics_base())


def parse_args(argv=None, description=None):
    '''Parses the command line options common to all IOC scripts and loads the
    selected RELEASE file.'''
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument(
        '--release', metavar='FILE',
        help=f'RELEASE file giving EPICS base and support module paths '
             f'(default: ${ENV_VAR} or {DEFAULT_RELEASE})')
    args = parser.parse_args(argv)
    load_release(args.release)
    return args
