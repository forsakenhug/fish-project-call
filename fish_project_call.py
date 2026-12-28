"""Run a trusted Fish autoload function with a project-specific search path."""
import argparse
from pathlib import Path
import re
import subprocess
import sys

CHILD = r"""
set -l directories $argv[1]
set -e argv[1]
set -l paths
for index in (seq $directories)
    set -a paths $argv[1]
    set -e argv[1]
end
set -g fish_function_path $paths
set -l target $argv[1]
set -e argv[1]
set -l resolved (functions --details -- $target)
if not contains -- $resolved $paths/$target.fish
    printf 'Function not found on the supplied search path: %s\n' "$target" >&2
    exit 127
end
$target $argv
"""


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fish", default="fish")
    parser.add_argument("--path", type=Path, action="append", required=True)
    parser.add_argument("function")
    parser.add_argument("args", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    if not re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_.-]*", args.function):
        parser.error("expected a plain Fish function name")
    paths = list(dict.fromkeys(str(p.resolve()) for p in args.path))
    if any(not Path(p).is_dir() for p in paths):
        parser.error("all --path entries must be existing directories")
    command = [args.fish, "--no-config", "-c", CHILD, "--", str(len(paths)),
               *paths, args.function, *args.args]
    try:
        return subprocess.run(command, check=False).returncode
    except OSError as exc:
        print(f"Cannot start Fish: {exc}", file=sys.stderr)
        return 126


if __name__ == "__main__":
    raise SystemExit(main())

