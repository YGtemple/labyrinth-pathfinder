"""JSON savegame load/save with corruption fallback."""

import json
import os

DEFAULTS = {
    "high_score": 0,
    "total_runs": 0,
    "settings": {"sound_on": True},
}


def _merge(default, data):
    out = dict(default)
    for k, v in data.items():
        if isinstance(v, dict) and isinstance(default.get(k), dict):
            out[k] = {**default[k], **v}
        else:
            out[k] = v
    return out


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return dict(DEFAULTS)
        return _merge(DEFAULTS, data)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return dict(DEFAULTS)


def save(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except OSError:
        pass
