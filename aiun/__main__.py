"""The commands of AI UN.

aiun run experiments/first.toml    start a new run in a new folder
aiun resume runs/<folder>          continue after a pause or a stop
aiun replay runs/<folder>          check that the record gives the same run again, with no model call
aiun library library/pages.toml    build the library: pages of Wikipedia, without the years after 1997

A run of an earlier version plays with the copy of the code in its own folder.
"""

import argparse
import logging
import os
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

from aiun import library, setup
from aiun.calls import Stop
from aiun.record import Mismatch
from aiun.run import Run


def main():
    parser = argparse.ArgumentParser("aiun", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("run", "resume", "replay", "library"))
    parser.add_argument(
        "path", type=Path, help="a run file for `run`, the list of pages for `library`, or the folder of a run"
    )
    options = parser.parse_args()
    if not options.path.exists():
        parser.error(f"there is no {options.path}")
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    if options.command == "library":
        return library.build(options.path)
    folder = setup.make_folder(setup.read(options.path)) if options.command == "run" else options.path
    if setup.open_folder(folder).get("version") != setup.VERSION:
        play_with_its_own_code(options.command, folder.resolve())
    for warning in setup.open_folder(folder)["world"].get("warnings", []):
        logging.warning("Data note: %s", warning)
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


def play_with_its_own_code(command: str, folder: Path):
    """Start the copy of the program that the run folder holds, and wait for its end."""
    if not (folder / "code" / "__main__.py").is_file():
        sys.exit(
            "This run is of another version of the rules, and its folder holds no copy of the code. Nobody can play it."
        )
    signal.signal(signal.SIGINT, lambda *_: None)  # Ctrl+C reaches the copy too, and it stops by itself
    with tempfile.TemporaryDirectory(prefix="aiun-") as place:
        (Path(place) / "aiun").symlink_to(folder / "code")
        copy = [sys.executable, "-P", "-m", "aiun", command, str(folder)]
        sys.exit(subprocess.run(copy, env=os.environ | {"PYTHONPATH": place}).returncode)


if __name__ == "__main__":
    main()
