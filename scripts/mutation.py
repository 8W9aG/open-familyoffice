"""Mutation testing of the package code that a branch changes (#5856).

``make mutation BASE=origin/main`` runs this script. It finds the ``.py`` files in the
packages of ``[tool.mutmut] source_paths`` that the branch changes against the base. That
covers committed, uncommitted and untracked changes, but not deleted files. It mutates only
those files. Of their mutants, it runs only those on the lines that the branch changes, and
at most :data:`CAP` of them, a seeded sample (#5857, #3821). It runs them in two stages
(``mutation_stages.py``): first with the changed modules' own tests, then, for the mutants
that are left, with every test file that imports a changed module. mutmut reads its config
from ``pyproject.toml`` alone, so the script overrides keys in the process that runs mutmut,
and it does not change the file. Without ``--base``, mutmut runs the fixed verdict-code
config of ``[tool.mutmut]`` (#5763).

The script prints each mutant that survives, or that no test reaches. It exits with 1 when
there is one, so the run can gate a pull request. A mutant that changes nothing a caller can
see is recorded on its line with mutmut's pragma and the reason:
``# pragma: no mutate, equivalent: <why>``.

``--runs N`` repeats the run N times, each in its own test order (``mutation_runs.py``,
#6359). ``make mutation RUNS=5`` installs pytest-randomly for the runs.

    uv run python scripts/mutation.py --base origin/main
    uv run python scripts/mutation.py --base origin/main show <mutant>
    uv run --with pytest-randomly python scripts/mutation.py --runs 5
"""

from __future__ import annotations

import ast
import contextlib
import io
import random
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mutation_stages  # noqa: E402  (a script beside this one, as the next two are)
from mutation_runs import repeat  # noqa: E402
from mutation_stages import git_lines as _git  # noqa: E402
from repo_config import not_copied, packages, verdict_code  # noqa: E402

FAILING = ("survived", "no tests", "timeout", "suspicious")
# With --base, at most this many mutants run, a seeded sample of those on the changed
# lines. So a large change still takes minutes, not most of an hour (#5857).
CAP = 100
SEED = 0
HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", re.M)


def changed_files(base: str, root: Path = Path(".")) -> list[str]:
    """The package's ``.py`` files that differ from ``base``, and the new ones.

    Args:
        base: The git ref to compare with, such as ``origin/main``.
        root: The repository's root.

    Returns:
        The paths relative to ``root``, sorted. A deleted file is left out.
    """
    names = set(_git(root, "diff", "--name-only", "--diff-filter=d", f"{base}...HEAD"))
    names |= set(_git(root, "diff", "--name-only", "--diff-filter=d", "HEAD"))
    names |= set(_git(root, "ls-files", "--others", "--exclude-standard"))
    ours = (
        n
        for n in names
        if n.startswith(tuple(f"{p}/" for p in packages(root))) and n.endswith(".py")
    )
    return sorted(n for n in ours if (root / n).exists())


def changed_lines(base: str, path: str, root: Path = Path(".")) -> set[int] | None:
    """The lines of ``path`` that the branch adds or changes, against its merge base.

    A deletion counts as a change of the line after it. Committed and uncommitted
    changes both count.

    Args:
        base: The git ref to compare with.
        path: A path relative to ``root``.
        root: The repository's root.

    Returns:
        The 1-based line numbers, or None for a file that git doesn't track yet.
    """
    if not _git(root, "ls-files", path):
        return None
    merge_base = _git(root, "merge-base", base, "HEAD")[0]
    old = renamed_from(merge_base, path, root)  # a moved file: only its edits count (#6628)
    diff = _git(root, "diff", "-U0", "-C", merge_base, "--", *old, path)
    # A copy's diff also holds the old path's own change. Read only the hunks of ``path``.
    mine = [line for line, name in zip(diff, _file_of_each(diff), strict=True) if name == path]
    lines: set[int] = set()
    for start, count in HUNK.findall("\n".join(mine)):
        first, n = int(start), int(count or 1)
        lines |= set(range(first, first + n)) if n else {first + 1}  # +c,0 follows line c
    return lines


def _file_of_each(diff: list[str]) -> list[str | None]:
    """The new path of the file that each line of a unified diff belongs to.

    Args:
        diff: The diff's lines.

    Returns:
        One path per line, from the last ``+++ b/`` header, or None before the first one.

    Examples:
        >>> _file_of_each(["+++ b/a.py", "@@ -1 +1 @@", "+++ b/b.py"])
        ['a.py', 'a.py', 'b.py']
    """
    out, name = [], None
    for line in diff:
        if line.startswith("+++ "):
            name = line[4:].removeprefix("b/")
        out.append(name)
    return out


def renamed_from(merge_base: str, path: str, root: Path = Path(".")) -> list[str]:
    """The path that git sees ``path`` moved from since ``merge_base``, if any.

    A move can leave a new, smaller module at the old path, as ``builder/css.py`` did (#6628).
    Git then sees a copy, not a rename, so copies count too.

    Args:
        merge_base: The commit to compare with.
        path: A path relative to ``root``.
        root: The repository's root.

    Returns:
        The old path, in a list, or an empty list for a file that wasn't moved.
    """
    for line in _git(root, "diff", "-C", "--name-status", "--diff-filter=RC", merge_base):
        _, old, new = line.split("\t")
        if new == path:
            return [old]
    return []


def function_spans(source: str) -> dict[str, tuple[int, int]]:
    r"""Each function's name as mutmut writes it, and its first and last line.

    mutmut names a module's function ``x_<name>`` and a class's method
    ``xǁ<class>ǁ<name>``. A nested function belongs to the one around it.

    Args:
        source: A module's code.

    Returns:
        ``{mangled name: (first line, last line)}``.

    Examples:
        >>> function_spans("def f():\n    pass\n\nclass C:\n    def m(self):\n        pass\n")
        {'x_f': (1, 2), 'xǁCǁm': (5, 6)}
    """
    spans = {}
    for node in ast.parse(source).body:
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            spans[f"x_{node.name}"] = (node.lineno, node.end_lineno)
        elif isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, ast.FunctionDef | ast.AsyncFunctionDef):
                    spans[f"xǁ{node.name}ǁ{item.name}"] = (item.lineno, item.end_lineno)
    return spans


def touched(names: list[str], spans: dict[str, tuple[int, int]], lines: set[int] | None,
            code: dict[str, tuple[int, int]]) -> list[str]:  # fmt: skip
    """The mutant names whose code holds a changed line; all of them when ``lines`` is None.

    A changed function can have no mutant on its changed lines, for example when the branch
    only deletes a line. Then all of that function's mutants count.

    Args:
        names: mutmut's mutant names for one file, such as ``x_f__mutmut_3``.
        spans: :func:`function_spans` of the file.
        lines: :func:`changed_lines` of the file.
        code: The first and last line of the code that each mutant changes.

    Returns:
        The names, in their order.

    Examples:
        >>> spans, code = {"x_f": (1, 3)}, {"x_f__mutmut_1": (2, 2), "x_f__mutmut_2": (3, 3)}
        >>> touched(list(code), spans, {3}, code), touched(list(code), spans, {1}, code)
        (['x_f__mutmut_2'], ['x_f__mutmut_1', 'x_f__mutmut_2'])
    """
    if lines is None:
        return list(names)

    function = {n: n.partition("__mutmut_")[0] for n in names}
    changed = {f for f in function.values() if _holds(spans.get(f), lines)}
    hit = {n for n in names if function[n] in changed and _holds(code.get(n), lines)}
    whole = changed - {function[n] for n in hit}  # no mutant on their changed lines
    return [n for n in names if n in hit or function[n] in whole]


def _holds(span: tuple[int, int] | None, lines: set[int]) -> bool:
    """Whether ``span`` holds any of ``lines``.

    Args:
        span: A first and a last line, or None, which holds nothing.
        lines: Line numbers.

    Returns:
        True when a line is in the span.
    """
    return span is not None and any(span[0] <= line <= span[1] for line in lines)


def sample(keys: list[str], cap: int = CAP, seed: int = SEED) -> list[str]:
    """``keys``, or a seeded sample of ``cap`` of them when there are more.

    Args:
        keys: The mutants' full names.
        cap: The most to keep.
        seed: The sample's seed, so a rerun tests the same mutants.

    Returns:
        The names, sorted.

    Examples:
        >>> sample(["b", "a"]), len(sample([str(i) for i in range(5)], cap=2))
        (['a', 'b'], 2)
    """
    keys = sorted(keys)
    return keys if len(keys) <= cap else sorted(random.Random(seed).sample(keys, cap))


def selected(paths: list[str], base: str,
             root: Path = Path(".")) -> tuple[list[str], int, list[str]]:  # fmt: skip
    """The mutants to run: those on the changed lines of ``paths``, at most :data:`CAP`.

    Args:
        paths: The changed package files.
        base: The git ref to compare with.
        root: The repository's root.

    Returns:
        The mutants' full names, how many the changed lines hold before the cap, and the
        files that hold any. A file changed only outside its functions, such as in its imports,
        holds none. mutmut then copies it as it is, so a strategy module whose text a
        fingerprint hashes keeps its record current in ``mutants/`` (#2151).
    """
    from mutmut.mutation.file_mutation import mutate_file_contents
    from mutmut.utils.format_utils import get_mutant_name

    keys, files = [], []
    for path in paths:
        source = (root / path).read_text(encoding="utf-8")
        mutated = mutate_file_contents(path, source)
        code = {n: (s.start_line, s.end_line)
                for n, s in mutated.source_span_by_mutant_name.items()}  # fmt: skip
        found = touched(list(mutated.mutant_names), function_spans(source),
                        changed_lines(base, path, root), code)  # fmt: skip
        keys += [get_mutant_name(Path(path), n) for n in found]
        files += [path] if found else []
    return sample(keys), len(keys), files


def module_name(path: str) -> str:
    """The dotted module of a package path.

    Args:
        path: A path such as ``aproject/core/stats.py``.

    Returns:
        The module's dotted name.

    Examples:
        >>> module_name("aproject/core/stats.py")
        'aproject.core.stats'
        >>> module_name("aproject/interference/__init__.py")
        'aproject.interference'
    """
    parts = Path(path).with_suffix("").parts
    return ".".join(parts[:-1] if parts[-1] == "__init__" else parts)


def imports(text: str, module: str) -> bool:
    """Whether a test file's ``text`` imports ``module`` or names it.

    A file counts when it names the module's dotted path. It also counts when it imports the
    module's last part from its package, as in ``from aproject.core import stats``.

    Args:
        text: The test file's source.
        module: The dotted module name.

    Returns:
        True when the file uses the module.

    Examples:
        >>> imports("from pkg.core import stats, schemas", "pkg.core.stats")
        True
        >>> imports("from pkg.core import statsmodels", "pkg.core.stats")
        False
    """
    if re.search(rf"\b{re.escape(module)}\b", text):
        return True
    package, _, name = module.rpartition(".")
    for match in re.finditer(
        rf"from {re.escape(package)} import \(?([^)\n]*(?:\n[^)]*)?)\)?", text
    ):
        if re.search(rf"\b{re.escape(name)}\b", match.group(1)):
            return True
    return False


def tests_for(paths: list[str], tests: Path = Path("tests")) -> list[str]:
    """The test files that import any of ``paths``.

    Args:
        paths: The changed package files.
        tests: The test folder.

    Returns:
        The test files, sorted.
    """
    modules = [module_name(p) for p in paths]
    return sorted(str(t) for t in tests.rglob("test_*.py")
                  if any(imports(t.read_text(encoding="utf-8"), m) for m in modules))  # fmt: skip


def copied(root: Path = Path(".")) -> list[str]:
    """What mutmut copies beside the package, so that any selected test finds its files.

    The fixed config copies only what the verdict tests read. A changed file can bring in
    any test, so this copies every tracked top-level entry but the ones that
    ``repo_config.not_copied`` names. A folder that holds a left-out path is copied entry
    by entry, for the same reason.

    Args:
        root: The repository's root.

    Returns:
        The paths, relative to ``root``.
    """
    skip = not_copied(root)
    parents = {s.split("/")[0] for s in skip if "/" in s}  # copied entry by entry
    top = [n for n in _git(root, "ls-tree", "--name-only", "HEAD") if n not in skip | parents]
    inner = [
        n
        for parent in sorted(parents)
        for n in _git(root, "ls-tree", "--name-only", "HEAD", f"{parent}/")
        if n not in skip
    ]
    # mutmut copies a file into an existing folder only, so those folders go first.
    return top + sorted(inner, key=lambda n: not (root / n).is_dir())


def failing(results: str) -> list[str]:
    """The lines of ``mutmut results`` for mutants that a run must not leave.

    Args:
        results: The output of ``mutmut results``.

    Returns:
        The lines, stripped.

    Examples:
        >>> failing("    a__mutmut_1: survived\\n    b__mutmut_2: no tests\\n")
        ['a__mutmut_1: survived', 'b__mutmut_2: no tests']
    """
    return [line.strip() for line in results.splitlines()
            if line.strip().rpartition(": ")[2] in FAILING]  # fmt: skip


def _options(argv: list[str]) -> tuple[dict[str, str], list[str]]:
    """The leading ``--base``, ``--runs`` and ``--order-seed`` options, and the rest.

    Args:
        argv: The command line.

    Returns:
        ``({option: value}, the mutmut command)``.

    Examples:
        >>> _options(["--runs", "5", "--base", "main", "show", "m"])
        ({'--runs': '5', '--base': 'main'}, ['show', 'm'])
    """
    options = {}
    while argv[:1] and argv[0] in ("--base", "--runs", "--order-seed"):
        options[argv[0]], argv = argv[1], argv[2:]
    return options, argv


def _nothing(message: str) -> int:
    """Say why nothing runs, and give the exit status of a pass.

    Args:
        message: What there is no need to run, and why.

    Returns:
        0.
    """
    print(message)
    return 0


def main(argv: list[str]) -> int:
    """Run mutmut on the changed files, or on the verdict code, and report.

    Args:
        argv: ``[--base <ref>] [--runs <n> | --order-seed <k>] [<mutmut command>...]``.
            With a mutmut command, such as ``show <mutant>``, the script runs that command
            under the same selection. ``--runs`` runs ``mutation_runs.repeat``.
            ``--order-seed`` sets one run's test order.

    Returns:
        The exit status: 1 when a mutant survives or no test reaches it, else 0.
    """
    options, command = _options(argv)
    base = options.get("--base")
    if "--runs" in options:
        return repeat(int(options["--runs"]), base, Path(__file__), FAILING)
    if base is None and not command and not verdict_code():
        return _nothing("No verdict code in [tool.mutmut] only_mutate yet: nothing to mutate.")
    seed = int(options["--order-seed"]) if "--order-seed" in options else None
    if base is not None:
        return _branch(base, command, seed)
    from mutmut.__main__ import cli

    if seed is not None:
        mutation_stages.order(seed)
    if command:
        cli(command, standalone_mode=False)
        return 0
    # The verdict code's tests take 2 minutes, so this run starts clean and reuses nothing.
    shutil.rmtree(mutation_stages.MUTANTS, ignore_errors=True)
    cli(["run"], standalone_mode=False)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        cli(["results"], standalone_mode=False)
    return _verdict(failing(out.getvalue()))


def _branch(base: str, command: list[str], seed: int | None) -> int:
    """Run the stages on the branch's changes, or a mutmut command on their mutants.

    Args:
        base: The git ref to compare with.
        command: A mutmut command, such as ``show <mutant>``, or nothing for a run.
        seed: The test order's seed, or None for the usual order.

    Returns:
        The exit status: 1 when a mutant is left, else 0.
    """
    if command[:1] == ["results"]:  # mutmut has only the focused stage's
        print(*mutation_stages.report(every="--all" in command), sep="\n")
        return 0
    paths = changed_files(base)
    if not paths:
        return _nothing(f"No package file changes against {base}: nothing to mutate.")
    names, total, paths = selected(paths, base)
    if not paths:
        return _nothing("No mutant in the changed functions: nothing to run.")
    config = {"only_mutate": paths, "also_copy": copied()}
    near, every = mutation_stages.focused_tests(paths, base), tests_for(paths)
    if command:
        from mutmut.__main__ import cli

        mutation_stages.override(config)
        cli(command, standalone_mode=False)
        return 0
    print(f"Mutating {len(paths)} files:", *paths, sep="\n  ")
    print(f"Running {len(names)} of the {total} mutants on the changed lines"
          f" (at most {CAP}, sampled with seed {SEED}).")  # fmt: skip
    last = mutation_stages.run_stages(near, every, names, config, seed)
    return _verdict([f"{n}: {s}" for n, s in sorted(last.items())
                     if s in mutation_stages.FAILING])  # fmt: skip


def _verdict(bad: list[str]) -> int:
    """Print the mutants that are left, and give the exit status.

    Args:
        bad: One line for each mutant that no test killed.

    Returns:
        1 when there is one, else 0.
    """
    print(*bad, sep="\n") if bad else print("No mutant survived.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
