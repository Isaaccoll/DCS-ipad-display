"""Screen rectangle to PNG using only Windows and the standard library."""
import ctypes, struct, zlib
from ctypes import wintypes as W

def png(w, h, bgra):
    rgb = bytearray(w * h * 3)
    rgb[0::3], rgb[1::3], rgb[2::3] = bgra[2::4], bgra[1::4], bgra[0::4]
    rows = b"".join(b"\0" + rgb[y * w * 3:(y + 1) * w * 3] for y in range(h))
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows, 1)) + chunk(b"IEND", b""))

def grab(x, y, w, h):
    user, gdi = ctypes.WinDLL("user32"), ctypes.WinDLL("gdi32")
    def fn(dll, name, res, *args):
        f = getattr(dll, name); f.restype, f.argtypes = res, args
        return f
    fn(user, "SetProcessDPIAware", W.BOOL)()
    screen = fn(user, "GetDC", W.HDC, W.HWND)(None)
    mem = fn(gdi, "CreateCompatibleDC", W.HDC, W.HDC)(screen)
    bmp = fn(gdi, "CreateCompatibleBitmap", W.HBITMAP, W.HDC, ctypes.c_int, ctypes.c_int)(screen, w, h)
    select = fn(gdi, "SelectObject", W.HGDIOBJ, W.HDC, W.HGDIOBJ)
    old = select(mem, bmp)
    try:
        blt = fn(gdi, "BitBlt", W.BOOL, W.HDC, *[ctypes.c_int] * 4, W.HDC, ctypes.c_int, ctypes.c_int, W.DWORD)
        if not blt(mem, 0, 0, w, h, screen, x, y, 0x00CC0020):
            raise OSError("BitBlt failed (is the PC locked or the screen off?)")
        select(mem, old)
        # BITMAPINFOHEADER, negative height = top row first, 32 bits per pixel
        info = ctypes.create_string_buffer(struct.pack("<IiiHHIIiiII", 40, w, -h, 1, 32, 0, 0, 0, 0, 0, 0))
        buf = ctypes.create_string_buffer(w * h * 4)
        got = fn(gdi, "GetDIBits", ctypes.c_int, W.HDC, W.HBITMAP, W.UINT, W.UINT,
                 ctypes.c_void_p, ctypes.c_void_p, W.UINT)(mem, bmp, 0, h, buf, info, 0)
        if got != h:
            raise OSError("GetDIBits failed")
        return png(w, h, buf.raw)
    finally:
        fn(gdi, "DeleteObject", W.BOOL, W.HGDIOBJ)(bmp)
        fn(gdi, "DeleteDC", W.BOOL, W.HDC)(mem)
        fn(user, "ReleaseDC", ctypes.c_int, W.HWND, W.HDC)(None, screen)
