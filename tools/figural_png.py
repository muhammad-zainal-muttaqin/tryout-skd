"""Draw the original TIU figure panels as local PNG images."""

from hashlib import sha256
from struct import pack
from zlib import compress, crc32, decompress, error as ZlibError

GAP = 13
PITCH = 27
SIZE = 3 * PITCH + 1
INK = (30, 46, 38)
GRID = (139, 158, 147)
WHITE = (255, 255, 255)


def png_chunk(kind, data):
    return pack(">I", len(data)) + kind + data + pack(">I", crc32(kind + data))


def render_grid(panels, columns, style):
    rows = (len(panels) + columns - 1) // columns
    width = columns * SIZE + (columns - 1) * GAP
    height = rows * SIZE + (rows - 1) * GAP
    rgb = bytearray(WHITE * width * height)

    def pixel(x, y, color):
        start = 3 * (y * width + x)
        rgb[start:start+3] = bytes(color)

    for panel_index, panel in enumerate(panels):
        panel_row, panel_col = divmod(panel_index, columns)
        left = panel_col * (SIZE + GAP)
        top = panel_row * (SIZE + GAP)
        for gridline in range(0, SIZE, PITCH):
            for point in range(SIZE):
                pixel(left + gridline, top + point, GRID)
                pixel(left + point, top + gridline, GRID)
        if panel is None:
            # Draw a centered question mark as geometric strokes.
            question = ["01110", "10001", "00001", "00010", "00100",
                        "00100", "00000", "00100"]
            for row, line in enumerate(question):
                for col, bit in enumerate(line):
                    if bit == "1":
                        for dy in range(3):
                            for dx in range(3):
                                pixel(left + 33 + col * 3 + dx, top + 29 + row * 3 + dy, INK)
            continue
        for index, mark in enumerate(panel):
            if mark == "0":
                continue
            row, col = divmod(index, 3)
            center_x = left + col * PITCH + PITCH // 2
            center_y = top + row * PITCH + PITCH // 2
            if style == "tile":
                for y in range(-8, 9):
                    for x in range(-8, 9):
                        pixel(center_x + x, center_y + y, INK)
                continue
            for y in range(-9, 10):
                for x in range(-9, 10):
                    # Sample each edge at four subpixel positions.
                    hits = sum(
                        (x + dx) ** 2 + (y + dy) ** 2 <= 8.8 ** 2
                        and (mark == "1" or (x + dx) ** 2 + (y + dy) ** 2 >= 6.1 ** 2)
                        for dx in (-.25, .25) for dy in (-.25, .25)
                    )
                    if hits:
                        shade = tuple((w * (4 - hits) + i * hits) // 4 for w, i in zip(WHITE, INK))
                        pixel(center_x + x, center_y + y, shade)

    stride = width * 3
    raw = b"".join(b"\x00" + rgb[start:start+stride] for start in range(0, len(rgb), stride))
    image = b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    return image + png_chunk(b"IDAT", compress(raw)) + png_chunk(b"IEND", b""), width, height


def image_content(image):
    # Compare the metadata and pixel stream, not zlib's platform-specific encoding.
    signature = bytes.fromhex("89504e470d0a1a0a")
    if not image.startswith(signature):
        return None
    chunks = []
    offset = len(signature)
    try:
        while offset + 12 <= len(image):
            size = int.from_bytes(image[offset:offset+4], "big")
            kind = image[offset+4:offset+8]
            payload = image[offset+8:offset+8+size]
            chunks.append((kind, decompress(payload) if kind == b"IDAT" else payload))
            offset += size + 12
    except ZlibError:
        return None
    return chunks if offset == len(image) else None


def save_image(directory, panels, columns, style="circle"):
    fingerprint = sha256(repr((panels, columns, style)).encode()).hexdigest()[:20]
    destination = directory / f"figural-{fingerprint}.png"
    image, width, height = render_grid(panels, columns, style)
    existing = destination.read_bytes() if destination.exists() else b""
    if existing != image and image_content(existing) != image_content(image):
        directory.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(image)
    return f"images/{destination.name}", width, height
