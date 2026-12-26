# SPDX-License-Identifier: MPL-2.0
"""A sample bank of eight short generated tones: make_samples.py DRIVE_DIR."""
import math
import pathlib
import struct
import sys
import wave

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from app.samples import bank as b

root = b.samples_root(pathlib.Path(sys.argv[1]))
folder = root / b.BANKS_DIRECTORY / "DEV"
folder.mkdir(parents=True, exist_ok=True)
for pad in range(8):
    pitch = 220 * 2 ** (pad / 8)
    tone = [int(9000 * math.exp(-n / 6000) * math.sin(2 * math.pi * pitch * n / 44100)) for n in range(22050)]
    with wave.open(str(folder / b.pad_file_name(pad)), "wb") as out:
        out.setnchannels(2)
        out.setsampwidth(2)
        out.setframerate(44100)
        out.writeframes(b"".join(struct.pack("<hh", v, v) for v in tone))
(folder / b.CONFIG_NAME).write_text(b.settings_text(b.Bank(name="DEV")), encoding="ascii")
(root / b.ACTIVE_NAME).write_text("DEV\n", encoding="ascii")
