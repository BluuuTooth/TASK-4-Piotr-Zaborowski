#!/usr/bin/env python3
"""Generate a speed-limit mask (PGM + YAML) aligned with an existing Nav2 map.

Zones are rectangles in map-frame metres: (x_min, y_min, x_max, y_max, pixel_value).
Pixel value -> speed limit (scale mode): limit% = 100 - (255 - pixel) / 255 * 100.
"""
import argparse
import os

import yaml

# TODO: adjust to free areas of YOUR map (RViz "Publish Point" + /clicked_point).
ZONES = [
    (-1.8, -0.8, -0.6, 0.4, 153),  # light slowdown (~60 %)
    (0.6, -1.6, 1.6, -0.6, 76),    # very slow zone (~30 %)
]


def read_pgm_header(path):
    with open(path, 'rb') as f:
        data = f.read()
    tokens, pos = [], 0
    while len(tokens) < 4:  # magic, width, height, maxval
        while data[pos:pos + 1].isspace():
            pos += 1
        if data[pos:pos + 1] == b'#':
            while data[pos:pos + 1] != b'\n':
                pos += 1
            continue
        start = pos
        while not data[pos:pos + 1].isspace():
            pos += 1
        tokens.append(data[start:pos])
    assert tokens[0] == b'P5', 'only binary PGM (P5) is supported'
    return int(tokens[1]), int(tokens[2])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--map-yaml', required=True)
    ap.add_argument('--out-dir', default='masks')
    args = ap.parse_args()

    m = yaml.safe_load(open(args.map_yaml))
    res = float(m['resolution'])
    ox, oy = float(m['origin'][0]), float(m['origin'][1])
    img = os.path.join(os.path.dirname(args.map_yaml), m['image'])
    width, height = read_pgm_header(img)
    print(f'map: {width}x{height} px, resolution {res}, origin ({ox}, {oy})')

    pixels = bytearray([255]) * (width * height)  # 255 = no limit
    for x0, y0, x1, y1, val in ZONES:
        c0 = max(0, int((x0 - ox) / res))
        c1 = min(width - 1, int((x1 - ox) / res))
        r_top = max(0, height - 1 - int((y1 - oy) / res))
        r_bot = min(height - 1, height - 1 - int((y0 - oy) / res))
        for r in range(r_top, r_bot + 1):
            for c in range(c0, c1 + 1):
                pixels[r * width + c] = val
        print(f'zone ({x0},{y0})-({x1},{y1}) -> pixel {val}')

    os.makedirs(args.out_dir, exist_ok=True)
    with open(os.path.join(args.out_dir, 'speed_mask.pgm'), 'wb') as f:
        f.write(b'P5\n%d %d\n255\n' % (width, height))
        f.write(bytes(pixels))
    with open(os.path.join(args.out_dir, 'speed_mask.yaml'), 'w') as f:
        f.write('image: speed_mask.pgm\n'
                'mode: scale\n'
                f'resolution: {res}\n'
                f'origin: [{ox}, {oy}, 0.0]\n'
                'negate: 0\n'
                'occupied_thresh: 0.65\n'
                'free_thresh: 0.25\n')
    print('written', args.out_dir)


if __name__ == '__main__':
    main()