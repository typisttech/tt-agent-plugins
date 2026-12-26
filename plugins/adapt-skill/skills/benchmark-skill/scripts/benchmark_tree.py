"""Use the same inventory format on the host and inside the isolated runtime."""

import hashlib
import json
import sys
from pathlib import Path


def tree(root, *, modes=0o111):
    """Record every entry. A null digest denotes a directory, including empty ones."""
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError(root)
    entries = {}
    pending = [root]
    while pending:
        for path in pending.pop().iterdir():
            if path.is_symlink():
                raise ValueError(path)
            if path.is_dir():
                pending.append(path)
                content = None
            elif path.is_file():
                content = hashlib.sha256(path.read_bytes()).hexdigest()
            else:
                raise ValueError(path)
            entries[str(path.relative_to(root))] = [content, path.stat().st_mode & modes]
    return entries


if __name__ == "__main__":
    print(
        json.dumps(
            {root: tree(root, modes=0o777 if root == "/work" else 0o111) for root in sys.argv[1:]}
        )
    )
