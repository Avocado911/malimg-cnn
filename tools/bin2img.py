#!/usr/bin/env python3
# Convierte cualquier fichero (un ejecutable, una dll, lo que sea) en una imagen en gris
# como en el articulo de Nataraj et al. (2011): cada byte es un pixel de 0 (negro) a 255 (blanco)
# Solo usa la libreria estandar, asi que no hace falta instalar nada
#
# Uso: python3 tools/bin2img.py /bin/ls [-o ls.png]
import argparse
import struct
import sys
import zlib
from pathlib import Path

# ancho de la imagen segun el tamano del fichero en KB (tabla del articulo)
WIDTHS = [(10, 32), (30, 64), (60, 128), (100, 256), (200, 384), (500, 512), (1000, 768)]


def pick_width(size_kb):
    for limit, width in WIDTHS:
        if size_kb < limit:
            return width
    return 1024


def binary_to_rows(data):
    # corto la lista de bytes en filas; los bytes que no llenan la ultima fila se tiran
    width = pick_width(len(data) / 1024)
    height = len(data) // width
    return [data[r * width:(r + 1) * width] for r in range(height)], width, height


def write_png(path, rows, width, height):
    # png en gris de 8 bits escrito a mano: cabecera, datos comprimidos con zlib y fin
    def chunk(kind, body):
        return (struct.pack(">I", len(body)) + kind + body
                + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF))

    # cada fila empieza con un 0 (filtro "ninguno" del formato png)
    raw = b"".join(b"\x00" + row for row in rows)
    header = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)  # 8 bits, gris
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(chunk(b"IHDR", header))
        f.write(chunk(b"IDAT", zlib.compress(raw, 9)))
        f.write(chunk(b"IEND", b""))


def main():
    parser = argparse.ArgumentParser(description="Turn any binary into a grayscale image (Nataraj et al., 2011).")
    parser.add_argument("binary", type=Path, help="file to convert")
    parser.add_argument("-o", "--output", type=Path, help="output PNG (default: <name>.png)")
    args = parser.parse_args()

    data = args.binary.read_bytes()
    rows, width, height = binary_to_rows(data)
    if height == 0:
        sys.exit(f"{args.binary}: too small, not even one row of {width} bytes")

    out = args.output or Path(args.binary.name + ".png")
    write_png(out, rows, width, height)
    print(f"{args.binary}: {len(data) / 1024:.0f} KB -> {width}x{height} -> {out}")


if __name__ == "__main__":
    main()
