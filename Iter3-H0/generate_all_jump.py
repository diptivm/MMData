"""Run every per-file jump generator with a single mode.

Usage:
    python generate_all_jump.py <MODE>

MODE is one of: FIXED, FIXED+IMU-ADJ, RELATIVE, STRIDE

Invokes, in order:
- jump/anchor_find_generator_jump.py
- jump/Generate alignment_heuristics_jump.py
"""

import argparse
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).parent

GENERATORS = [
    ROOT / "jump" / "anchor_find_generator_jump.py",
    ROOT / "jump" / "Generate alignment_heuristics_jump.py",
]

MODES = ["FIXED", "FIXED+IMU-ADJ", "RELATIVE", "STRIDE"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=MODES, help="Mode to pass through to each generator.")
    args = parser.parse_args()

    failures = []
    for script in GENERATORS:
        print(f"\n=== Running {script.relative_to(ROOT)} {args.mode} ===")
        result = subprocess.run([sys.executable, str(script), args.mode])
        if result.returncode != 0:
            failures.append(script)

    if failures:
        print("\nThe following generators failed:")
        for f in failures:
            print(f"  - {f.relative_to(ROOT)}")
        sys.exit(1)

    print(f"\nAll {len(GENERATORS)} generators completed successfully for mode={args.mode}.")


if __name__ == "__main__":
    main()
