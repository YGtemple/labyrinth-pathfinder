"""Procedural square-wave sound effects. Self-contained; no Game import."""

import math
import array

import pygame

_mixer = None
_sounds = {}
_sound_on = True


def init_audio():
    global _mixer
    try:
        pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
        _mixer = pygame.mixer
    except pygame.error:
        _mixer = None
    _build_sounds()


def set_sound_on(on):
    global _sound_on
    _sound_on = bool(on)


def is_sound_on():
    return _sound_on


def _square(freq, dur_ms=80, vol=0.3):
    rate = 22050
    n = int(rate * dur_ms / 1000)
    buf = array.array("h")
    amp = int(32767 * vol)
    period = max(1, int(rate / freq))
    for i in range(n):
        v = amp if (i % period) < (period // 2) else -amp
        buf.append(v)
    return pygame.mixer.Sound(buffer=buf.tobytes())


def _build_sounds():
    if _mixer is None:
        return
    try:
        _sounds["pickup"] = _square(880, 70, 0.25)
        _sounds["hit"] = _square(160, 150, 0.4)
        _sounds["stageclear"] = _square(660, 200, 0.3)
        _sounds["key"] = _square(1200, 90, 0.25)
    except pygame.error:
        _sounds.clear()


def play(name):
    if _mixer is None or not _sound_on:
        return
    s = _sounds.get(name)
    if s:
        try:
            s.play()
        except pygame.error:
            pass
