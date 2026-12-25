"""What one source file's top-level definitions are, and which names each piece of code reads.

``phases.source_keys`` builds the key of a cached simulation from these (#4233). Everything
here reads text and syntax trees only, so it knows nothing about the package or about a run.
"""

from __future__ import annotations

import ast
import functools
import hashlib
from collections.abc import Mapping
from dataclasses import dataclass, field

# Decorators that keep no result between calls. Any other decorator can, such as a cache.
PLAIN = frozenset({"property", "staticmethod", "classmethod", "contextmanager", "overload",
                   "abstractmethod", "override", "setter"})  # fmt: skip

Def = ast.FunctionDef | ast.AsyncFunctionDef
ABSENT = "absent"  # the value of a table's entry that the table doesn't have, in place of a hash


@dataclass(frozen=True)
class Module:
    """One parsed source file.

    Attributes:
        lines: Its lines, with their ends.
        names: The top-level statements that bind or change each name, by the name.
        star: Whether it has a star import, which hides the names that it binds.
    """

    lines: tuple[str, ...]
    names: Mapping[str, tuple[ast.stmt, ...]]
    star: bool


def alias(node: ast.Import | ast.ImportFrom) -> dict[str, tuple[str, str]]:
    """The names that an import binds.

    Args:
        node: The import. A relative one binds nothing here, because the package has none.

    Returns:
        By bound name: the module, and the name taken from it, or "" for the module itself.
    """
    if isinstance(node, ast.ImportFrom):
        if node.level or not node.module:
            return {}
        return {a.asname or a.name: (node.module, a.name) for a in node.names}
    return {a.asname or a.name.split(".")[0]: (a.name if a.asname else a.name.split(".")[0], "")
            for a in node.names}  # fmt: skip


def binds(node: ast.stmt) -> set[str]:
    """The names that one top-level statement binds or can change.

    Args:
        node: The statement.

    Returns:
        A definition's own name, an import's names, or an assignment's targets. For any other
        statement, such as a call or an ``if``, every name in it.
    """
    if isinstance(node, Def | ast.ClassDef):
        return {node.name}
    if isinstance(node, ast.Import | ast.ImportFrom):
        return set(alias(node))
    parts: list[ast.AST] = [node]
    if isinstance(node, ast.Assign):
        parts = list(node.targets)
    elif isinstance(node, ast.AnnAssign | ast.AugAssign):
        parts = [node.target]
    out: set[str] = set()
    for inner in (i for part in parts for i in ast.walk(part)):
        if isinstance(inner, ast.Name):
            out.add(inner.id)
        elif isinstance(inner, ast.stmt) and inner is not node:
            out |= binds(inner)
    return out


@functools.cache
def parsed(text: str) -> Module:
    """Parse one file's text.

    Args:
        text: The source.

    Returns:
        The module.
    """
    names: dict[str, tuple[ast.stmt, ...]] = {}
    for node in ast.parse(text).body:
        for name in binds(node):
            names[name] = (*names.get(name, ()), node)
    return Module(tuple(text.splitlines(keepends=True)), names, "*" in names)


def caches(node: Def) -> bool:
    """Whether a function has a decorator that can keep a result between calls.

    Args:
        node: The function.

    Returns:
        True for any decorator outside :data:`PLAIN`.
    """
    names = (d.func if isinstance(d, ast.Call) else d for d in node.decorator_list)
    return any(ast.unparse(n).split(".")[-1] not in PLAIN for n in names)


def statements(module: Module, name: str) -> tuple[ast.stmt, ...]:
    """The statements that bind or change a name, or that define a method.

    Args:
        module: The module.
        name: A top-level name, or a method as ``<class>.<method>``.

    Returns:
        The statements, in order. Empty when the module has no such name.
    """
    owner, _, method = name.partition(".")
    nodes = module.names.get(owner, ())
    if not method:
        return nodes
    inner = (i for node in nodes if isinstance(node, ast.ClassDef) for i in node.body)
    return tuple(i for i in inner if isinstance(i, Def) and i.name == method)


def digest(module: Module, name: str) -> str | None:
    """The SHA-256 of a name's statements.

    Args:
        module: The module.
        name: The name, or a method's (:func:`statements`).

    Returns:
        The hash, or None when the module doesn't have the name. An import counts only what it
        binds to this name, so another name in the same statement changes nothing.
    """
    nodes = statements(module, name)
    if not nodes:
        return None
    parts = []
    for node in nodes:
        if isinstance(node, ast.Import | ast.ImportFrom):
            parts.append(f"import {alias(node)[name]}\n")
            continue
        first = min([node.lineno, *(d.lineno for d in getattr(node, "decorator_list", ()))])
        parts.append("".join(module.lines[first - 1:node.end_lineno]))  # fmt: skip
    return hashlib.sha256("".join(parts).encode()).hexdigest()


def table_entry(module: Module, name: str, key: str) -> str | None:
    """The SHA-256 of one entry of a table, so that another entry changes nothing.

    Args:
        module: The module.
        name: The table's name.
        key: The entry's key.

    Returns:
        The hash of the value's code, or :data:`ABSENT`. None when the entry can't be told
        apart: the name isn't bound by one dict literal, or a key isn't a plain constant.
    """
    nodes = module.names.get(name, ())
    table = getattr(nodes[0], "value", None) if len(nodes) == 1 else None
    if not isinstance(table, ast.Dict):
        return None
    found = ABSENT
    pairs = zip(table.keys, table.values, strict=True)  # pragma: no mutate, equivalent: same size
    for at, value in pairs:
        if not isinstance(at, ast.Constant):  # such as ``**other``
            return None
        if at.value == key:  # the last one counts, as in the dict
            found = hashlib.sha256(ast.unparse(value).encode()).hexdigest()
    return found


def plain_function(module: Module, name: str) -> bool:
    """Whether a name is one function that keeps no result between calls.

    Args:
        module: The module.
        name: The name.

    Returns:
        True for a single definition whose decorators are all in :data:`PLAIN`.
    """
    nodes = module.names.get(name, ())
    return len(nodes) == 1 and isinstance(nodes[0], Def) and not caches(nodes[0])


@dataclass
class Names(ast.NodeVisitor):
    """The names that a piece of code reads, without its annotations.

    Attributes:
        counts: Whether a function that the code names counts although it didn't run.
        calls: Whether one counts inside a call, as in a constant that is made at import.
        found: Each name with the attributes read from it, whether a function counts, and
            what an import inside the code binds to it (:func:`alias`), or None.
        aliases: The names that an import in this scope binds.
        bound: The names that this scope binds in another way, so they are not the module's.
    """

    counts: bool = False
    calls: bool = False
    found: set[tuple[str, tuple[str, ...], bool, tuple[str, str] | None]] = field(
        default_factory=set
    )
    aliases: dict[str, tuple[str, str]] = field(default_factory=dict)
    bound: set[str] = field(default_factory=set)

    def visit_Name(self, node: ast.Name) -> None:
        """Keep a bare name that is read, or note one that the scope binds.

        Args:
            node: The name.
        """
        if isinstance(node.ctx, ast.Load):
            self.found.add((node.id, (), self.counts, None))
        else:
            self.bound.add(node.id)

    def visit_Attribute(self, node: ast.Attribute) -> None:
        """Keep a name with its attributes, such as ``fetchers.BACKFILL``.

        Args:
            node: The attribute. ``(a if x else b).c`` counts as ``a.c`` and ``b.c``.
        """
        chain: list[str] = []
        base: ast.expr = node
        while isinstance(base, ast.Attribute):
            chain.insert(0, base.attr)
            base = base.value
        options = [base]
        while any(isinstance(o, ast.IfExp) for o in options):
            for o in [o for o in options if isinstance(o, ast.IfExp)]:
                options.remove(o)
                options += [o.body, o.orelse]
                self.visit(o.test)
        for option in options:
            if isinstance(option, ast.Name):
                self.found.add((option.id, tuple(chain), self.counts, None))
            else:
                self.visit(option)

    def visit_Call(self, node: ast.Call) -> None:
        """Read a call: the function and each argument can run in it.

        Args:
            node: The call.
        """
        before, self.counts = self.counts, self.counts or self.calls
        self.generic_visit(node)
        self.counts = before

    def visit_arg(self, node: ast.arg) -> None:
        """Note a parameter, and leave out its annotation.

        Args:
            node: The parameter.
        """
        self.bound.add(node.arg)

    def _scope(self, node: ast.AST) -> None:
        """Read code with names of its own, and keep only the names from outside it.

        Args:
            node: A function, a lambda or a comprehension.
        """
        inner = Names(self.counts, self.calls)
        parts = [node.args, *node.body] if isinstance(node, Def) else ast.iter_child_nodes(node)
        for part in parts:
            inner.visit(part)
        changed = {n for i in ast.walk(node) if isinstance(i, ast.Global) for n in i.names}
        for name, chain, counts, target in inner.found:
            if target is None and name in inner.aliases:
                target = inner.aliases[name]
            if target is not None or name not in inner.bound - changed:
                self.found.add((name, chain, counts, target))

    visit_Lambda = visit_ListComp = visit_SetComp = visit_DictComp = visit_GeneratorExp = _scope

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        """Read an annotated assignment without its annotation.

        Args:
            node: The assignment.
        """
        self.visit(node.target)
        if node.value is not None:
            self.visit(node.value)

    def visit_FunctionDef(self, node: Def) -> None:
        """Read a function without its return annotation.

        Args:
            node: The function.
        """
        for part in node.decorator_list:
            self.visit(part)
        self._scope(node)

    visit_AsyncFunctionDef = visit_FunctionDef

    def _import(self, node: ast.Import | ast.ImportFrom) -> None:
        """Keep the names that an inner import binds.

        Args:
            node: The import.
        """
        self.aliases |= alias(node)

    visit_Import = visit_ImportFrom = _import
