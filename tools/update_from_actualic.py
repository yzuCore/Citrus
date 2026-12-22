"""Copy Citrus's files from a commit of the main Actualic repository.

    python tools/update_from_actualic.py ../Actualic-studio [--commit main]

Citrus is developed inside Actualic, which runs the scripts. This copies the engine, the guide, the
example scripts and the sandbox tests. Only the files listed here are copied, never notes, keys or data.
"""

import argparse
import io
import subprocess
import tarfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
FILES = ["citrus", "tests/test_citrus.py", "tests/test_citrus_link.py", "tests/test_executor.py"]
KINDS = {".py", ".lua", ".md"}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("--commit", default="HEAD")
    args = parser.parse_args()
    packed = subprocess.run(["git", "-c", "core.autocrlf=false", "archive", "--format=tar", args.commit, *FILES],
                            cwd=args.checkout, capture_output=True, check=True, timeout=120).stdout
    wanted = {}
    with tarfile.open(fileobj=io.BytesIO(packed)) as bundle:
        for member in bundle.getmembers():
            if member.isfile() and Path(member.name).suffix in KINDS:
                wanted[member.name] = bundle.extractfile(member).read()
    for path in (PROJECT / "citrus").rglob("*.*"):
        if path.suffix in KINDS and path.relative_to(PROJECT).as_posix() not in wanted:
            path.unlink()
    for name, data in wanted.items():
        path = PROJECT / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    print(f"Copied {len(wanted)} files.")


if __name__ == "__main__":
    main()
