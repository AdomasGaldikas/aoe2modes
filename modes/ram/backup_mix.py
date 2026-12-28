"""Mix the original RAM announcer with the deployment horn and six-shot volley."""

from __future__ import annotations

import hashlib
import io
import json
import sys
import wave
from array import array
from pathlib import Path

SAMPLE_RATE = 48_000
VOICE_START = 24_000
# Piper masters include a short quiet tail. The volley starts just after the last syllable.
TAIL_OVERLAP = 6_240
EFFECTS = Path(__file__).parent / "assets" / "backup_effects"


def read_samples(data: bytes) -> array:
    with wave.open(io.BytesIO(data), "rb") as handle:
        if handle.getparams()[:3] != (1, 2, SAMPLE_RATE):
            raise ValueError("Expected mono 48 kHz signed PCM16")
        pcm = array("h", handle.readframes(handle.getnframes()))
        if len(pcm) != handle.getnframes() or not any(pcm):
            raise ValueError("Incomplete or silent Backup recording")
    if sys.byteorder == "big":
        pcm.byteswap()
    return pcm


def mix_backup(voice: bytes, effects: Path = EFFECTS) -> tuple[bytes, dict]:
    """Return canonical PCM WAV and source hashes. Keep the three layers on one playback timer."""
    horn = (effects / "horn.wav").read_bytes()
    volley = (effects / "volley.wav").read_bytes()
    speech = read_samples(voice)
    if len(speech) < SAMPLE_RATE or max(map(abs, speech[-TAIL_OVERLAP:])) > 128:
        raise ValueError("Backup speech needs a quiet 130 ms tail before the volley")
    release = VOICE_START + len(speech) - TAIL_OVERLAP
    shots = read_samples(volley)
    samples = [0] * (release + len(shots))
    for start, layer in ((0, read_samples(horn)), (VOICE_START, speech), (release, shots)):
        if start + len(layer) > len(samples):
            raise ValueError("Backup layer exceeds the recording")
        for i, value in enumerate(layer, start):
            samples[i] += value
    # Leave at least 2 dB of sample headroom and never raise the voice level.
    gain = min(1.0, 26000 / max(map(abs, samples)))
    pcm = array("h", (round(x * gain) for x in samples))
    if sys.byteorder == "big":
        pcm.byteswap()
    output = io.BytesIO()
    with wave.open(output, "wb") as handle:
        handle.setparams((1, 2, SAMPLE_RATE, 0, "NONE", "not compressed"))
        handle.writeframes(pcm.tobytes())
    return output.getvalue(), {
        "voice_sha256": hashlib.sha256(voice).hexdigest(),
        "horn_sha256": hashlib.sha256(horn).hexdigest(),
        "volley_sha256": hashlib.sha256(volley).hexdigest(),
        "voice_start_sample": VOICE_START,
        "volley_start_sample": release,
    }


def render_backup(master: Path, metadata: dict) -> tuple[str, dict]:
    """Keep Piper masters as build inputs. Only v4 mixes appear in the game manifest."""
    color = metadata["color"]
    if metadata["kind"] != "backup" or master.name != f"ram_scorpion_p{color}_v3.wav":
        raise ValueError(f"Invalid dry Backup source {master.name}")
    destination = master.with_name(f"ram_scorpion_p{color}_v4.wav")
    data, sources = mix_backup(master.read_bytes())
    destination.write_bytes(data)
    return destination.name, {
        "kind": "backup", "color": color, "text": metadata["text"],
        "seconds": (len(data) - 44) / (SAMPLE_RATE * 2),
        "sha256": hashlib.sha256(data).hexdigest(),
        "pcm_sha256": hashlib.sha256(data[44:]).hexdigest(),
        "mix": sources,
    }


def remix(directory: Path) -> None:
    path = directory / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    entries = {}
    for name, item in manifest["clips"].items():
        if item.get("kind") == "backup":
            source = directory / f"ram_scorpion_p{item['color']}_v3.wav"
            name, item = render_backup(source, item)
        entries[name] = item
    manifest["clips"] = entries
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    remix(Path(__file__).parent / "assets" / "audio")
