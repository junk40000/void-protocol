"""Генератор коротких электронных звуков интерфейса."""

import math
import struct
import wave
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "sounds" / "ui"
OUTPUT.mkdir(parents=True, exist_ok=True)

SAMPLE_RATE = 44100


def generate_tone(filename, notes):
    """Создаёт WAV-файл из последовательности нот."""

    samples = []

    for frequency, duration, amplitude in notes:
        count = int(SAMPLE_RATE * duration)

        for index in range(count):
            time = index / SAMPLE_RATE
            progress = index / max(count - 1, 1)

            attack = min(1.0, time / 0.005)
            release = (1.0 - progress) ** 1.4

            envelope = attack * release

            main_tone = math.sin(
                2 * math.pi * frequency * time
            )

            harmonic = 0.18 * math.sin(
                2 * math.pi * frequency * 2 * time
            )

            value = (
                (main_tone + harmonic)
                * amplitude
                * envelope
            )

            value = max(-1.0, min(1.0, value))

            samples.append(int(value * 32767))

    output_path = OUTPUT / filename

    with wave.open(str(output_path), "wb") as sound:
        sound.setnchannels(1)
        sound.setsampwidth(2)
        sound.setframerate(SAMPLE_RATE)

        sound.writeframes(
            struct.pack(
                f"<{len(samples)}h",
                *samples,
            )
        )

    print("Создан:", output_path)


generate_tone(
    "hover.wav",
    [
        (720, 0.045, 0.13),
    ],
)

generate_tone(
    "confirm.wav",
    [
        (520, 0.055, 0.20),
        (820, 0.090, 0.18),
    ],
)

generate_tone(
    "back.wav",
    [
        (650, 0.055, 0.16),
        (400, 0.090, 0.14),
    ],
)

generate_tone(
    "volume.wav",
    [
        (490, 0.080, 0.24),
        (620, 0.080, 0.20),
        (740, 0.130, 0.18),
    ],
)

print("Генерация звуков завершена.")
