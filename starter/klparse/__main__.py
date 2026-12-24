"""Command-line entry point:  python -m klparse EXPORTS_DIR --growers growers.csv --out out

The argument parsing is done for you. Finish run().
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .parser import load_growers, parse_file  # noqa: F401


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="klparse", description="Parse KL-3 analyser export files.")
    p.add_argument("exports_dir", type=Path, help="folder that contains the .kl3 files")
    p.add_argument("--growers", type=Path, required=True, help="path to growers.csv")
    p.add_argument("--out", type=Path, default=Path("out"), help="output folder (created if missing)")
    return p


def run(exports_dir: Path, growers_path: Path, out_dir: Path) -> int:
    """Parse every .kl3 file in exports_dir (sorted by name) and write:

      out/collections.jsonl   one JSON object per accepted record, sorted by
                              centre_id, date, shift (M before E), token
      out/rejects.csv         header: source_file,line_no,reason,raw_line
                              sorted by source_file, then line_no
      out/summary.json        see README.md for the exact keys

    Print a short human-readable summary too. Return 0 on success.
    Return 1 (and print a clear message, no traceback) if exports_dir or
    the growers file does not exist.
    """
    # TODO
    raise NotImplementedError("run")


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)
    return run(args.exports_dir, args.growers, args.out)


if __name__ == "__main__":
    sys.exit(main())
