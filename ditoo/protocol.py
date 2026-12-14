"""Divoom Bluetooth protocol: packet framing and 16x16 frame encoding."""

ACK_ANIMATION = bytes([0x04, 0x49, 0x55])


def divoom_packet(payload: bytes) -> bytes:
    """0x01, length (LE), command + data, checksum (LE), 0x02."""
    length = len(payload) + 2
    body = bytes([length & 0xFF, length >> 8]) + payload
    crc = sum(body) & 0xFFFF
    return b"\x01" + body + bytes([crc & 0xFF, crc >> 8]) + b"\x02"


def divoom_frame(pixels, time_ms=1000) -> bytes:
    """One palette-indexed 0xAA frame. pixels: 256 RGB tuples, row-major from the top-left."""
    palette, lookup, indices = [], {}, []
    for p in pixels:
        if p not in lookup:
            lookup[p] = len(palette)
            palette.append(p)
        indices.append(lookup[p])

    bits = max(1, (len(palette) - 1).bit_length())
    data, acc, nbits = bytearray(), 0, 0
    for v in indices:
        acc |= v << nbits
        nbits += bits
        while nbits >= 8:
            data.append(acc & 0xFF)
            acc >>= 8
            nbits -= 8
    if nbits:
        data.append(acc & 0xFF)

    colors = bytes(c for rgb in palette for c in rgb)
    size = 7 + len(colors) + len(data)
    header = [0xAA, size & 0xFF, size >> 8, time_ms & 0xFF, time_ms >> 8, 0x00, len(palette) & 0xFF]
    return bytes(header) + colors + data


def animation_packets(pixels, chunk=200):
    """A one-frame 0x49 animation. The Ditoo Plus ignores the 0x44 still-image command."""
    frame = divoom_frame(pixels)
    total = len(frame)
    return [
        divoom_packet(bytes([0x49, total & 0xFF, total >> 8, index]) + frame[start:start + chunk])
        for index, start in enumerate(range(0, total, chunk))
    ]
