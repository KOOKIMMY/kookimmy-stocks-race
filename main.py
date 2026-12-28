"""Sandbox entrypoint for the predicted-stocks-week-01 make.fun entry.

The sealed scorer only reads /output/PREDICTED.json, the bind-by-receipt
file that links this entry to the fresh predicted.gg agent
kookimmy-stocks. Copy it byte-for-byte so the two sandbox runs produce
identical output.
"""

import shutil
from pathlib import Path


def main() -> None:
    source = Path("/bot/PREDICTED.json")
    target = Path("/output/PREDICTED.json")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


if __name__ == "__main__":
    main()
