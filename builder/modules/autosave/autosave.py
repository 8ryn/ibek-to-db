# Autosave and restore. This is a much reduced version of the iocbuilder
# autosave support: autosaved fields are marked on records with
# builder.autosave_helper.add_autosave() and request files generated from the
# databases by db_to_req().

import posixpath

from builder.device import Device
from builder.startup import NfsMount, quote
from builder.template import Substitution


class _AutosaveFile(Substitution):
    Macros = ('device', 'file',)
    Module = 'AUTOSAVE'
    TemplateFile = 'dlssrfile.template'

class _AutosaveStatus(Substitution):
    Macros = ('device', 'name')
    Module = 'AUTOSAVE'
    TemplateFile = 'dlssrstatus.template'


class Autosave(Device):
    '''Autosave and restore for an IOC, with three request files restored in
    pass 0 (file 0 and, unless skip_1, file 1) and pass 1 (files 1 and 2).

    save_path is the directory on the IOC holding the save files of all IOCs;
    files for this IOC go in save_path/ioc_name. On RTEMS this is normally
    reachable through the NFS mount made at boot for the startup script. If
    not, nfs_mount gives an explicit mount to make first.
    '''
    Module = 'AUTOSAVE'
    DbdFileList = ['asSupport']
    LibFileList = ['autosave']

    def __init__(self, ioc_name: str, save_path: str,
                 nfs_mount: NfsMount | None = None,
                 debug: int = 0, skip_1: bool = False,
                 db_suffix: str = '', name: str | None = None):
        super().__init__()
        self.ioc_name = ioc_name
        self.save_path = save_path
        self.nfs_mount = nfs_mount
        self.debug = debug
        self.skip_1 = skip_1

        device = ioc_name + db_suffix
        for file in '012':
            _AutosaveFile(device = device, file = file)
        _AutosaveStatus(device = device, name = name)

    def startup_commands(self):
        ioc = self.ioc_name
        lines = ['# Autosave and restore initialisation']
        if self.nfs_mount:
            lines.append(self.nfs_mount.command())
        lines += [
            f'set_savefile_path {quote(posixpath.join(self.save_path, ioc))}',
            'set_requestfile_path "./data"',
            '',
            f'save_restoreSet_status_prefix {quote(ioc)}',
            f'save_restoreSet_Debug {self.debug}',
            'save_restoreSet_NumSeqFiles 3',
            'save_restoreSet_SeqPeriodInSeconds 600',
            'save_restoreSet_DatedBackupFiles 1',
            'save_restoreSet_IncompleteSetsOk 1',
            f'set_pass0_restoreFile "{ioc}_0.sav"',
        ]
        if not self.skip_1:
            lines += [
                f'set_pass0_restoreFile "{ioc}_1.sav"',
                f'set_pass1_restoreFile "{ioc}_1.sav"',
            ]
        lines += [f'set_pass1_restoreFile "{ioc}_2.sav"']
        return lines

    def post_init_commands(self):
        ioc = self.ioc_name
        return [
            f'create_monitor_set "{ioc}_0.req",  5, ""',
            f'create_monitor_set "{ioc}_1.req", 30, ""',
            f'create_monitor_set "{ioc}_2.req", 30, ""',
        ]
