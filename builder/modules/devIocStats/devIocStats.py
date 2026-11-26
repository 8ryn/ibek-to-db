from builder.template import Substitution


class IocAdminRTEMS(Substitution):
    '''devIocStats IOC health records for an RTEMS IOC (CPU load, memory,
    channel access connections, ...), named $(IOC):...'''
    Module = 'DEVIOCSTATS'
    TemplateFile = 'iocAdminRTEMS.db'
    Macros = ('IOC',)
    DbdFileList = ['devIocStats']
    LibFileList = ['devIocStats']
