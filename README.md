# Fish Project Call

Run a trusted project's Fish autoload function with the intended directory
order, without changing the caller's `fish_function_path`. The tool starts a
new Fish process with `--no-config`, sets its global function path, and checks
that the selected function resolves to a script from a supplied directory.
It does not fall back to executable programs with the same name.

    python3 fish_project_call.py --path './team functions' --path ./fallback build_docs --clean

The first matching directory wins. Arguments after the function name are
forwarded. This is a separate process, not a sandbox. Use only function files
you trust. They still run with your permissions and can change files or execute
other programs. The wrapper does not install Fish or change its internals.

With Fish 4.9.3, a function-scoped or block-local assignment can show one path
even when autoload uses the global path (fish-shell issue #13157). The two
synthetic directories in the tests define the same function differently; the
baseline prints `A` despite the local path pointing to `B`. The wrapper
loads `B` when supplied that directory. Tested with the official x86-64
Linux 4.9.3 binary.

    FISH_TEST_BIN=/path/to/fish python3 -m unittest -v

The baseline test records the reported Fish 4.9.3 behavior; use that version
to reproduce it. The wrapper tests also cover directory order, arguments,
missing functions and a nonzero function exit code.
