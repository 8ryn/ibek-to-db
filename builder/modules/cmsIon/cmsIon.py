from builder.device import autodepends
from builder.modules.streamDevice import StreamDevice
from builder.template import Substitution


class _cmsIon_Device(StreamDevice):
    Module = 'CMSION'
    DbdFileList = ['cmsIonSupport']
    LibFileList = ['cmsIon']

class _cmsIon_Substitution(Substitution):
    Module = 'CMSION'

class cmsIon(_cmsIon_Substitution):
    Module = 'CMSION'
    TemplateFile  = 'cmsIon.template'

    # TODO: This previously had a dependence on streamDevice and handled copying the relevant protocol file
    # Ensure that is handled correctly by ibek etc. Once certain remove the warning below
    @autodepends(_cmsIon_Device)
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        print("WARNING: cmsIon instantiated. Previous version handled copying of protocol file. Has this been handled elsewhere?")

class cmsIon_CheckReset(_cmsIon_Substitution):
    TemplateFile = 'cmsIon_CheckReset.template'

class RS4hour(_cmsIon_Substitution):
    TemplateFile = 'RS4hour.template'

class RS4hour_IFB300(_cmsIon_Substitution):
    TemplateFile = 'RS4hour-IFB300.template'

# The simulation has a slightly different db file
class cmsIon_sim(cmsIon):
    TemplateFile = 'simulation_cmsIon.template'
