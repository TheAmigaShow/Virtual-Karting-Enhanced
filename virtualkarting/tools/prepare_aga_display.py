"""Prepare a correctly strided track crop and AGA palette for the visual probe."""
from pathlib import Path
import struct
R = Path(__file__).resolve().parents[1]
build = R / 'build'
build.mkdir(exist_ok=True)
texture = (R / 'analysis/track0.decoded.bin').read_bytes()
palette = (R / 'analysis/candidate-palette.rgb').read_bytes()
chunky = b''.join(texture[(y + 200) * 512 + 96:(y + 200) * 512 + 416] for y in range(200))
(build / 'display-input.chunky').write_bytes(chunky)
expected = b''.join(palette[c * 3:c * 3 + 3] for c in chunky)
(build / 'display-expected.ppm').write_bytes(b'P6\n320 200\n255\n' + expected)
copper = bytearray()
for bank in range(8):
    for low in [False, True]:
        copper.extend(struct.pack('>HH', 0x106, bank * 0x2000 + (0x200 if low else 0)))
        for index in range(32):
            rgb = palette[(bank * 32 + index) * 3:(bank * 32 + index + 1) * 3]
            value = 0
            for channel in rgb:
                value = (value << 4) | ((channel if low else channel >> 4) & 15)
            copper.extend(struct.pack('>HH', 0x180 + index * 2, value))
(build / 'display-palette.copper').write_bytes(copper)
