"""The game's lettering (GameText): the user's own font, Bubble Trouble Reef (2026-12-25, their BubbleTrouble_Font.zip), taken
out of its file as shapes -> src/game/gameFont.ts.

    python -I art-source/game-font.py

The font is a colour one: each character is six shapes on one another, each in a colour of its own. Three of them are written
down as they are (the outline, the face and the shine on it); the other three come from the face, and this stops if they
don't: its side is the face again, lower, and its two lighter bands are the face from a height up. Drawn from the shapes, a
character is sharp at any size and can have any colours, and needs no font to be loaded.

(The zip's other files aren't used: its pictures of the letters have the bottom of the outline cut off.)
"""

import json
import os
import statistics
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, 'BubbleTroubleReef.ttf')
OUT = os.path.join(HERE, '..', 'src', 'game', 'gameFont.ts')

# how far apart two edges may be and still be the same, font units (1000 in an em)
NEAR = 1.5

HEAD = """// Made by art-source/game-font.py from the user's font, Bubble Trouble Reef: change it there. Its characters as shapes
// (SVG paths), in the font's units, 1000 to an em, y down from the line the letters stand on; drawn by GameText. `capital`: where
// a capital's outline starts and ends; `side`: how much lower than its face its side is; `bands`: its face is lighter over
// each of these heights; `colors`: its own, from the back: outline, side, face, its two bands, shine. A glyph: how wide it is
// set, its box (left, top, right, bottom, its outline included) and its shapes.
export type FontGlyph = {
	advance: number;
	box: number[];
	outline: string;
	face: string;
	shine: string;
};

export const GAME_FONT: {
	capital: { top: number; bottom: number };
	side: number;
	bands: number[];
	space: number;
	colors: string[];
	glyphs: Record<string, FontGlyph>;
} =
	// prettier-ignore
	"""


class Font:
    def __init__(self, path):
        with open(path, 'rb') as file:
            data = file.read()
        self.tables = {}
        for index in range(struct.unpack_from('>H', data, 4)[0]):
            at = 12 + index * 16
            start, length = struct.unpack_from('>II', data, at + 8)
            self.tables[data[at:at + 4].decode()] = data[start:start + length]
        long = self.read('head', 'H', 50)[0]
        loca = self.tables['loca']
        self.places = struct.unpack(f'>{len(loca) // 4}I', loca) if long else [
            2 * place for place in struct.unpack(f'>{len(loca) // 2}H', loca)]
        self.chars = self.read_chars()
        self.layers = self.read_layers()
        self.colors = self.read_colors()

    def read(self, table, form, at):
        return struct.unpack_from('>' + form, self.tables[table], at)

    def read_chars(self):
        chars = {}
        for index in range(self.read('cmap', 'H', 2)[0]):
            at = self.read('cmap', 'I', 4 + index * 8 + 4)[0]
            if self.read('cmap', 'H', at)[0] != 4:
                continue
            count = self.read('cmap', 'H', at + 6)[0] // 2
            for part in range(count):
                end = self.read('cmap', 'H', at + 14 + 2 * part)[0]
                start = self.read('cmap', 'H', at + 16 + 2 * (count + part))[0]
                delta = self.read('cmap', 'h', at + 16 + 2 * (2 * count + part))[0]
                offset_at = at + 16 + 2 * (3 * count + part)
                offset = self.read('cmap', 'H', offset_at)[0]
                for code in range(start, end + 1):
                    if code == 0xFFFF:
                        continue
                    if offset:
                        code_at = offset_at + offset + 2 * (code - start)
                        chars[chr(code)] = self.read('cmap', 'H', code_at)[0]
                    else:
                        chars[chr(code)] = (code + delta) & 0xFFFF
        return chars

    # each character's shapes, from the back: (glyph, colour)
    def read_layers(self):
        _, bases, bases_at, layers_at, _ = self.read('COLR', 'HHIIH', 0)
        layers = {}
        for index in range(bases):
            glyph, first, count = self.read('COLR', '3H', bases_at + 6 * index)
            layers[glyph] = [self.read('COLR', 'HH', layers_at + 4 * (first + part)) for part in range(count)]
        return layers

    def read_colors(self):
        count, at = self.read('CPAL', 'H', 2)[0], self.read('CPAL', 'I', 8)[0]
        colors = [self.read('CPAL', '4B', at + 4 * index) for index in range(count)]
        return [f'#{red:02x}{green:02x}{blue:02x}' for blue, green, red, _ in colors]

    def advance(self, glyph):
        last = self.read('hhea', 'H', 34)[0] - 1
        return self.read('hmtx', 'H', 4 * min(glyph, last))[0]

    # its outlines, each a list of (x, y, on the line or a bend's handle)
    def outlines(self, glyph):
        at, end = self.places[glyph], self.places[glyph + 1]
        if at == end:
            return []
        count = self.read('glyf', 'h', at)[0]
        assert count >= 0, 'made of other glyphs: not read here'
        ends = self.read('glyf', f'{count}H', at + 10)
        at += 10 + 2 * count
        at += 2 + self.read('glyf', 'H', at)[0]
        flags = []
        while len(flags) <= ends[-1]:
            flag = self.tables['glyf'][at]
            at += 1
            times = 1
            if flag & 8:
                times += self.tables['glyf'][at]
                at += 1
            flags += [flag] * times
        axes = []
        for short, same in ((2, 16), (4, 32)):
            value, values = 0, []
            for flag in flags:
                if flag & short:
                    value += self.tables['glyf'][at] * (1 if flag & same else -1)
                    at += 1
                elif not flag & same:
                    value += self.read('glyf', 'h', at)[0]
                    at += 2
                values.append(value)
            axes.append(values)
        points = [(x, y, bool(flag & 1)) for x, y, flag in zip(*axes, flags)]
        return [points[start:stop + 1] for start, stop in zip((0, *(end + 1 for end in ends)), ends)]


# an SVG path, y down from the line the letters stand on
def path(outlines):
    written = []
    for points in outlines:
        # (between two handles is a point on the line)
        full = []
        for index, point in enumerate(points):
            before = points[index - 1]
            if not point[2] and not before[2]:
                full.append(((before[0] + point[0]) / 2, (before[1] + point[1]) / 2, True))
            full.append(point)
        first = next(index for index, point in enumerate(full) if point[2])
        full = full[first:] + full[:first + 1]
        line = [f'M{full[0][0]:g} {-full[0][1]:g}']
        index = 1
        while index < len(full):
            x, y, on = full[index]
            if on:
                line.append(f'L{x:g} {-y:g}')
                index += 1
            else:
                to = full[index + 1]
                line.append(f'Q{x:g} {-y:g} {to[0]:g} {-to[1]:g}')
                index += 2
        written.append(''.join(line) + 'Z')
    return ''.join(written)


def box(outlines):
    points = [point for points in outlines for point in points]
    xs, ys = [point[0] for point in points], [point[1] for point in points]
    return min(xs), min(ys), max(xs), max(ys)


def near(one, other):
    return all(abs(a - b) <= NEAR for a, b in zip(one, other))


def main():
    font = Font(SOURCE)
    glyphs, sides, bands = {}, set(), [set(), set()]
    for char, glyph in sorted(font.chars.items()):
        if char.isspace() or char != char.upper():
            assert char.isspace() or font.chars[char] == font.chars[char.upper()], char
            continue
        layers = font.layers[glyph]
        assert [color for _, color in layers] == list(range(6))[:len(layers)] or len(layers) < 6, (char, layers)
        shapes = {color: font.outlines(layer) for layer, color in layers}
        face = shapes[2]
        left, bottom, right, top = box(face)
        # its side: the face, lower
        side = box(shapes[1])
        sides.add(bottom - side[1])
        assert near(side, (left, bottom - (bottom - side[1]), right, top - (bottom - side[1]))), (char, 'side')
        # its lighter bands: the face from a height up
        for index, color in enumerate((3, 4)):
            if color in shapes and shapes[color]:
                band = box(shapes[color])
                assert abs(band[3] - top) <= NEAR, (char, 'band')
                if band[1] > bottom + NEAR:
                    bands[index].add(band[1])
        outline = box(shapes[0])
        glyphs[char] = {
            'advance': font.advance(glyph),
            'box': [outline[0], -outline[3], outline[2], -outline[1]],
            'outline': path(shapes[0]),
            'face': path(face),
            'shine': path(shapes.get(5, [])),
        }
    assert len(sides) == 1 and len(bands[1]) == 1, (sides, bands)
    # a capital with its outline, where most of them start and end
    capitals = [glyphs[char]['box'] for char in 'BDEHILMNPRTUVXYZ']
    top, bottom = (round(statistics.median(box[edge] for box in capitals)) for edge in (1, 3))
    font_data = {
        'capital': {'top': top, 'bottom': bottom},
        'side': sides.pop(),
        # (a character that has nothing at that height starts its band higher)
        'bands': [-min(bands[0]), -bands[1].pop()],
        'space': font.advance(font.chars[' ']),
        'colors': font.colors,
        'glyphs': dict(sorted(glyphs.items())),
    }
    with open(OUT, 'w', encoding='utf-8', newline='\n') as file:
        file.write(HEAD + json.dumps(font_data, ensure_ascii=False, separators=(',', ':')) + ';\n')
    print(len(glyphs), 'characters,', os.path.getsize(OUT), 'bytes', {
        key: value for key, value in font_data.items() if key != 'glyphs'})


main()
