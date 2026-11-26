# Helper functions for adding autosave comments and parser to create .req files
#
# DLS IOCs use three autosave request files: file 0 is restored in pass 0
# (before record initialisation), file 1 in both passes and file 2 in pass 1
# (after record initialisation). See builder.modules.autosave.

import re
from contextlib import ExitStack
from pathlib import Path

from epicsdbbuilder.recordbase import Record

_record_re = re.compile(r'\s*record\s*\(\s*\w+\s*,\s*"?([^",)\s]+)"?\s*\)')

# Templates from the wider EPICS community mark fields for autosave with info
# tags rather than "#% autosave" comments. These are mapped to the request file
# restored in the same autosave passes.
_info_re = re.compile(
    r'\s*info\s*\(\s*"?autosaveFields(_pass[01])?"?\s*,\s*"([^"]*)"\s*\)')
_info_file = {None: 1, '_pass0': 0, '_pass1': 2}


def add_autosave(record: Record, field = 'VAL', pass_num = 0):
    """Add autosave metadata to a record. pass_num is the request file number
    (0, 1 or 2)."""
    record.add_metadata(f'autosave {pass_num} {field}')

def db_to_req(db_file_names: str | list[str], passes = [0,1,2], ioc_name: str|None = None,
              out_dir='.'):
    """Writes {ioc_name}_{n}.req for each request file number n in passes,
    listing the fields marked for autosave in the given databases, either by
    "#% autosave n FIELD" comments before a record or by autosaveFields info
    tags within it."""
    if isinstance(db_file_names, (str, Path)):
        db_file_names = [db_file_names]
    if ioc_name is None:
        ioc_name = Path(db_file_names[0]).name.split('.')[0].split('_')[0]
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    req_file_names = {pass_num: out_dir / f"{ioc_name}_{pass_num}.req" for pass_num in passes}
    with ExitStack() as stack: #Allows automatic closing of files when done
        req_files = {pass_num: stack.enter_context(open(name, 'w')) for pass_num, name in req_file_names.items()}

        def add(pass_num, record_name, field):
            if pass_num in passes:
                req_files[pass_num].write(f"{record_name}.{field}\n")
            else:
                print(f"Warning: Found autosave for pass {pass_num} which is not in passes {passes}. Ignoring.")

        for fname in db_file_names:
            # Autosave comments waiting for the record they precede
            pending = []
            record_name = None
            with open(fname, 'r') as db_file:
                for line in db_file:
                    if line.startswith('#% autosave'):
                        split_line = line.split()
                        pending.append((int(split_line[2]), split_line[3]))
                    elif line.startswith('#') or not line.strip():
                        continue
                    elif match := _record_re.match(line):
                        record_name = match.group(1)
                        for pass_num, field in pending:
                            add(pass_num, record_name, field)
                        pending = []
                    elif match := _info_re.match(line):
                        for field in match.group(2).split():
                            add(_info_file[match.group(1)], record_name, field)
                    elif pending:
                        print("Warning: Expected record definition after autosave comments, but found: ", line)
                        pending = []
            if pending:
                print(f"Warning: Autosave comments at end of {fname} ignored")


if __name__ == "__main__":
    # To test
    db_to_req(['linac.db', 'linac_expanded.db'])
