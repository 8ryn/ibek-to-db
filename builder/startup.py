"""Generation of RTEMS IOC startup scripts.

This is a much reduced version of iocbuilder's startup script support,
targeting only the EPICS 7 iocsh on RTEMS. The script is written to be run from
the IOC's directory (RTEMS changes to the directory holding the script before
running it), so all files are referred to by relative paths:

    dbd/<dbd_name>.dbd      from the IOC binary build
    db/*.db                 generated databases
    data/                   autosave request files, protocol files, etc.

Devices contribute startup commands by overriding Device.startup_commands()
and Device.post_init_commands(). Commands are emitted in device creation order
within each Device.startup_phase, lower phases first.
"""

import re
import shutil
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from builder.support import module_path

_env = {}
_devices = []
_commands = []
_post_init_commands = []
_todos = []
_data_files = {}
_next_vector = 0xC0


def quote(text):
    '''Quotes a string as an iocsh argument.'''
    text = str(text).replace('\\', '\\\\').replace('"', '\\"')
    return f'"{text}"'


_escapes = {'\r': 'r', '\n': 'n', '\t': 't', '"': '"', '\\': '\\'}


def quote_escaped(text):
    '''Quotes a string as an iocsh argument for commands that interpret C
    style escapes (such as asynOctetSetInputEos), escaping control characters.
    '''
    def escape(char):
        if char in _escapes:
            return '\\' + _escapes[char]
        if not ' ' <= char <= '~':
            return '\\x%02x' % ord(char)
        return char
    return '"' + ''.join(map(escape, str(text))) + '"'


@dataclass
class NfsMount:
    '''An explicit RTEMS NFS mount of server:export at mount_point,
    authenticating as uid.gid.'''
    server: str
    export: str
    mount_point: str
    uid: int
    gid: int

    def command(self):
        return (f'nfsMount({quote(f"{self.uid}.{self.gid}@{self.server}")}, '
                f'{quote(self.export)}, {quote(self.mount_point)})')


def epics_env_set(key, value):
    '''Sets an environment variable at the start of the startup script.'''
    if key in _env and _env[key] != value:
        print(f'Changing environment variable {key} from {_env[key]!r} to '
              f'{value!r}')
    _env[key] = value


def ioc_command(command, post_init=False):
    '''Adds a raw command to the startup script: after all device
    initialisation, or after iocInit if post_init is set. Prefer giving a
    Device startup_commands() where there is a device to attach it to.'''
    (_post_init_commands if post_init else _commands).append(command)


def todo(text):
    '''Marks something still to be done for this IOC: prints a warning and
    puts a TODO comment in the startup script and the build manifest.'''
    print(f'WARNING: TODO: {text}')
    _todos.append(text)
    _commands.extend(['', *(f'# TODO: {line}' for line in text.splitlines())])


def todos():
    return list(_todos)


def add_data_file(path, macro=None):
    '''Copies a file into the IOC's data/ directory. path is relative to the
    support module named by RELEASE macro macro, if given. Returns the path the
    IOC will use to read the file.'''
    source = Path(module_path(macro), path) if macro else Path(path)
    source = source.resolve()
    if not source.is_file():
        raise FileNotFoundError(f'Data file {source} not found')
    existing = _data_files.setdefault(source.name, source)
    if existing != source:
        raise ValueError(
            f'Data files {existing} and {source} would both be data/{source.name}')
    return f'data/{source.name}'


def copy_data_files(data_dir):
    data_dir = Path(data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    for name, source in _data_files.items():
        shutil.copyfile(source, data_dir / name)


def allocate_vector(count=1):
    '''Allocates count consecutive VME interrupt vectors, returning the first.
    Vectors are handed out from 0xC0 in the same way as iocbuilder.'''
    global _next_vector
    vector = _next_vector
    assert vector + count <= 255, 'No more interrupt vectors left to allocate'
    _next_vector += count
    return vector


def register_device(device):
    _devices.append(device)


def _device_commands():
    lines = []
    devices = sorted(_devices, key=lambda device: device.startup_phase)
    for device in devices:
        commands = device.startup_commands()
        if commands:
            lines += ['', *commands]
    return lines


def _post_init_device_commands():
    lines = []
    for device in _devices:
        commands = device.post_init_commands()
        if commands:
            lines += ['', *commands]
    return lines


def write_startup(path, ioc_name, dbd_name, db_files):
    '''Writes the startup script. db_files are paths relative to the IOC
    directory, in load order.'''
    register_function = re.sub(r'\W', '_', dbd_name)
    lines = [
        f'# Startup script for {ioc_name}, generated by ibek-to-db on '
        f'{datetime.now():%a %d %b %Y %H:%M:%S}',
        f'# from {Path(sys.argv[0]).resolve()}',
        '#',
        '# *** Please do not edit this file: edit the source file instead. ***',
    ]
    if _env:
        lines += ['']
        lines += [f'epicsEnvSet({quote(k)}, {quote(v)})' for k, v in _env.items()]
    lines += [
        '',
        f'dbLoadDatabase "dbd/{dbd_name}.dbd"',
        f'{register_function}_registerRecordDeviceDriver(pdbbase)',
    ]
    lines += _device_commands()
    lines += _commands
    lines += ['', '# Final IOC initialisation', '# ------------------------']
    lines += [f'dbLoadRecords {quote(db)}' for db in db_files]
    lines += ['iocInit']
    lines += _post_init_device_commands()
    if _post_init_commands:
        lines += ['', *_post_init_commands]
    Path(path).write_text('\n'.join(lines) + '\n')
    print(f'Wrote {path}')
