"""The commands of AI UN.

aiun run experiments/first.toml    start a new run in a new folder
aiun resume runs/<folder>          continue after a pause or a stop
aiun replay runs/<folder>          check that the record gives the same run again, with no model call
"""

import argparse
import logging
import sys
from pathlib import Path

from aiun import setup
from aiun.calls import Stop
from aiun.record import Mismatch
from aiun.run import Run


def main():
    parser = argparse.ArgumentParser("aiun", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("run", "resume", "replay"))
    parser.add_argument("path", type=Path, help="a run file for `run`, or the folder of a run")
    options = parser.parse_args()
    if not options.path.exists():
        parser.error(f"there is no {options.path}")
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    folder = setup.make_folder(setup.read(options.path)) if options.command == "run" else options.path
    print(f"The folder of this run is {folder}")
    try:
        Run(folder, adapters={} if options.command == "replay" else None).play()
    except (Mismatch, ValueError) as error:
        sys.exit(f"Cannot {options.command} this run: {error}")
    except (Stop, KeyboardInterrupt) as stop:
        if options.command == "replay":
            sys.exit(f"Replay stopped: {str(stop) or 'by hand'}.")
        sys.exit(f"Stopped: {str(stop) or 'by hand'}.\nTo continue: uv run aiun resume {folder}")
    print("The replay is the same as the record." if options.command == "replay" else "The run is complete.")


if __name__ == "__main__":
    main()
