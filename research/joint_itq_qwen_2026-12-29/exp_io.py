#!/usr/bin/env python3
"""Small helpers shared by the experiment scripts: safe loading and atomic saving."""
import json
import os
import tempfile
import time


def load_json(path, default):
    """Load results for resuming. A corrupt/partial file is kept aside, not overwritten."""
    if not os.path.exists(path):
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        backup = f"{path}.corrupt-{time.strftime('%Y%m%d-%H%M%S')}"
        os.replace(path, backup)
        print(f"[resume] {path} is unreadable ({exc}); moved to {backup}; starting fresh", flush=True)
        return default
    if not isinstance(data, type(default)):
        raise ValueError(f"{path}: expected {type(default).__name__}, got {type(data).__name__}")
    return data


def save_json(path, data):
    """Write to a temp file in the same directory, then rename (atomic)."""
    folder = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(prefix=".tmp-", suffix=".json", dir=folder)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
