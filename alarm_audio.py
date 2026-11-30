from pathlib import Path

from PyQt6.QtCore import QUrl
from PyQt6.QtMultimedia import QSoundEffect

def get_ringtone_path(ringtone):
    built_in_sounds = {
        'Default': 'default.wav',
        'Bell': 'bell.wav',
        'Chime': 'chime.wav'
    }

    filename = built_in_sounds.get(ringtone, ringtone)

    return Path(__file__).parent / 'sounds' / filename

def preview_ringtone(sound_effect, ringtone, volume):
    sound_path = get_ringtone_path(ringtone)

    sound_effect.stop()
    sound_effect.setSource(QUrl.fromLocalFile(str(sound_path)))
    sound_effect.setVolume(volume / 100.0)
    sound_effect.play()

def play_alarm(sound_effect, ringtone):
    sound_path = get_ringtone_path(ringtone)
    sound_effect.setSource(QUrl.fromLocalFile(str(sound_path)))
    sound_effect.play()

def create_sound_effect(parent, loop_count):
    effect = QSoundEffect(parent)
    effect.setSource(QUrl.fromLocalFile(str(get_ringtone_path('Default'))))
    effect.setLoopCount(loop_count)
    effect.setVolume(0.5)
    return effect