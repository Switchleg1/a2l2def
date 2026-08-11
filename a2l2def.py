import sys
import os
import argparse
import lib.Constants as Constants
import lib.Helpers as Helpers
from lib.Constants import DBType, CategoryMode


def print_usage():
    """Print usage information and exit."""
    print(f"""
Usage: python a2l2def.py [A2L_FILE] [OPTIONS]

Converts every CHARACTERISTIC of an A2L into a TunerPro .xdf and an ECULeg .xml
definition.

Arguments:
  A2L_FILE              Optional path to an .a2l or .a2ldb file to load on start.

Options:
  -o, --output FILE     Write the definitions and exit without showing the window.
                        The extension is replaced with .xdf and .xml.
  -t, --title TITLE     Definition title, defaults to the EPK of the A2L.
  -m, --map MAP         Address map as "a2l:bin" pairs, for example
                        "0xA0800000:0x200000, 0x80040000:0x40000".
                        Defaults to the FLASH MEMORY_SEGMENTs of the A2L.
  -c, --category MODE   Category mode: function, group or none. Default function.
  -r, --root CATEGORY   Category every table is placed in.
  -y, --types TYPES     Comma separated characteristic types to export.
                        Default {','.join(Constants.CHARACTERISTIC_TYPES_DEFAULT)}.
  -f, --filter TEXT     Only export characteristics whose name contains TEXT.
  --xdf-only            Do not write the .xml.
  --xml-only            Do not write the .xdf.
  -h, --help            Show this help message and exit.

Examples:
  python a2l2def.py                                  # Start with an empty window
  python a2l2def.py SC8LB731.a2ldb                   # Load and show the window
  python a2l2def.py SC8LB731.a2ldb -o def/LB7        # Convert and exit
  python a2l2def.py SC8LB731.a2ldb -o def/LB7 -m 0xA0800000:0x200000
""")
    sys.exit(1)


def validate_db_file(filepath):
    """Validate that the provided file path is a valid .a2l or .a2ldb file."""
    if not filepath or filepath == "":
        return None

    if not os.path.isfile(filepath):
        print(f"Error: Database file not found: {filepath}")
        print_usage()

    _, ext = os.path.splitext(filepath)
    if ext.lower() not in ['.a2l', '.a2ldb']:
        print(f"Error: Invalid database file type '{ext}'. Expected .a2l or .a2ldb")
        print_usage()

    return os.path.abspath(filepath)


def build_cli_options(session, args, db_file):
    """Turn the command line arguments into A2LDefOptions"""
    from lib.A2LDef import A2LDefOptions
    from lib.LoadThread import address_map_from_a2l, title_from_a2l

    options = A2LDefOptions()

    options.title = args.title if args.title else title_from_a2l(session, os.path.basename(db_file))

    if args.map:
        options.baseOffsets, options.binOffsets = Helpers.parse_address_map(args.map)
    else:
        options.baseOffsets, options.binOffsets = address_map_from_a2l(session)

    categoryModes = {
        "function"  : CategoryMode.FUNCTION,
        "group"     : CategoryMode.GROUP,
        "none"      : CategoryMode.NONE,
    }
    if args.category.lower() not in categoryModes:
        print(f"Error: Invalid category mode '{args.category}'. Expected function, group or none")
        print_usage()

    options.categoryMode        = categoryModes[args.category.lower()]
    options.rootCategory        = args.root if args.root else ""
    options.nameFilter          = args.filter if args.filter else ""

    if args.types:
        options.includeTypes = [entry.strip().upper() for entry in args.types.split(",") if len(entry.strip())]

        for characteristicType in options.includeTypes:
            if characteristicType not in Constants.CHARACTERISTIC_TYPES:
                print(f"Error: Invalid characteristic type '{characteristicType}'")
                print_usage()

    return options


def run_cli(db_file, args):
    """Load the database, write the definitions and exit"""
    from lib.LoadThread import LoadThread
    from lib.ExportThread import ExportThread

    loadThread = LoadThread()
    loadThread.logMessage.connect(print)
    loadThread.filename = db_file
    loadThread.run()

    if loadThread.db_type == DBType.NONE:
        return 1

    exportThread = ExportThread()
    exportThread.logMessage.connect(print)
    exportThread.a2lsession = loadThread.a2lsession
    exportThread.options    = build_cli_options(loadThread.a2lsession, args, db_file)
    exportThread.filename   = args.output
    exportThread.writeXDF   = not args.xml_only
    exportThread.writeXML   = not args.xdf_only
    exportThread.run()

    return 0 if exportThread.tableCount else 1


def run_gui(db_file):
    from PyQt6.QtWidgets import QApplication
    from lib.UI.MainWindow import MainWindow

    app = QApplication(sys.argv)
    window = MainWindow(db_file=db_file)
    return app.exec()


# Main
if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('db_file', nargs='?', help='Optional .a2l or .a2ldb file to load')
    parser.add_argument('-o', '--output', help='Write the definitions and exit')
    parser.add_argument('-t', '--title', help='Definition title')
    parser.add_argument('-m', '--map', help='Address map as a2l:bin pairs')
    parser.add_argument('-c', '--category', default='function', help='Category mode')
    parser.add_argument('-r', '--root', help='Root category')
    parser.add_argument('-y', '--types', help='Characteristic types to export')
    parser.add_argument('-f', '--filter', help='Name filter')
    parser.add_argument('--xdf-only', action='store_true', help='Do not write the xml')
    parser.add_argument('--xml-only', action='store_true', help='Do not write the xdf')
    parser.add_argument('-h', '--help', action='store_true', help='Show help message')

    args = parser.parse_args()

    if args.help:
        print_usage()

    db_file = validate_db_file(args.db_file) if args.db_file else None

    if args.output:
        if db_file is None:
            print("Error: An A2L file is required when --output is given")
            print_usage()

        sys.exit(run_cli(db_file, args))

    sys.exit(run_gui(db_file))
