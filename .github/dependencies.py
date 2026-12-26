"""Apply Arch's gcc-libs split to Koushi's generated PKGBUILD."""

import re
import shlex
import sys
from pathlib import Path


def migrate(recipe):
    # Upstream emits a literal array. Refuse to rewrite shell expressions.
    arrays = list(re.finditer(r"^depends=\(([^()]*)\)$", recipe, re.MULTILINE))
    if len(arrays) != 1:
        raise ValueError("expected one depends array")
    array = arrays[0]
    deps = shlex.split(array[1])
    if not all(re.fullmatch(r"[a-zA-Z0-9@._+:<>=-]+", dep) for dep in deps):
        raise ValueError("expected literal package names")
    deps = [dep for dep in deps if not re.match(r"gcc-libs(?:[<>=]|$)", dep)]
    if not any(re.match(r"libgcc(?:[<>=]|$)", dep) for dep in deps):
        deps.append("libgcc")
    return recipe[:array.start(1)] + " ".join(f"'{dep}'" for dep in deps) + recipe[array.end(1):]


if __name__ == "__main__":
    path = Path(sys.argv[1])
    path.write_text(migrate(path.read_text()))
