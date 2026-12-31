"""Use the same inventory format on the host and inside the isolated runtime."""

import hashlib
import stat
from pathlib import Path


def tree(root):
    """Record every entry. A null digest denotes a directory, including empty ones."""
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError(root)
    entries = {".": [None, stat.S_IMODE(root.stat().st_mode)]}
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
            entries[str(path.relative_to(root))] = [content, stat.S_IMODE(path.stat().st_mode)]
    return entries
