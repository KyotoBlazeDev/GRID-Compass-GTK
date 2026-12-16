"""Extract the GRiD Compass 1101 BIOS 0.25 character generator."""
import argparse
from hashlib import sha1
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FONT = ROOT / 'GRiD-Compass/Compass1101.ttf'
OFFSET, COUNT, HEIGHT = 0x3358, 222, 8
DIGEST = '4c52c62fa9bc2f9a9a0a1e7f3beddef6809b9eed'


def extract(path):
    rom = path.read_bytes()
    if sha1(rom).hexdigest() != DIGEST:
        raise ValueError('Expected bios1101_0_25.bin, SHA-1 ' + DIGEST)
    bitmap = rom[OFFSET:OFFSET + COUNT * HEIGHT]
    return [bitmap[i::COUNT] for i in range(COUNT)]


def outline(rows):
    pen = TTGlyphPen(None)
    left = 6
    for j, row in enumerate(rows):
        assert row & 3 == 0
        for i in range(6):
            if row & (128 >> i):
                left = min(i, left)
                x, y = i*100, 700-j*100
                pen.moveTo((x, y))
                pen.lineTo((x, y+100))
                pen.lineTo((x+100, y+100))
                pen.lineTo((x+100, y))
                pen.closePath()
    return pen.glyph(), (600, 100*(left % 6))


def build(rows):
    names = [f'rom{i:02X}' for i in range(COUNT)]
    mapping = {0xE000+i: name for i, name in enumerate(names)}
    mapping.update({i: names[i] for i in range(32, 127)})
    # Visual aliases only. Preserve ambiguous symbols exclusively in the PUA.
    for start, chars in [(0x7f, '■↵▶◀'), (0x85, '▲…'), (0x90, '↑↓→←┌┐└┘'),
                         (0x9b, '≈¢¶§Σ'), (0xa0, 'àèìòùáéíóúäëïöüÿ'),
                         (0xb0, 'âêîôû'), (0xb8, 'Ññ¿£¥'), (0xbe, 'çß'),
                         (0xc0, 'å'), (0xc2, 'ÅÄÆÉæ°ÖÜ'), (0xcb, '±≤≥≠π'), (0xd0, '∫√')]:
        for i, ch in enumerate(chars, start):
            mapping[ord(ch)] = names[i]
    mapping[0xa0] = names[32]
    glyphs, metrics = {}, {}
    glyphs['.notdef'], metrics['.notdef'] = outline(rows[0x99])
    for name, cell in zip(names, rows):
        glyphs[name], metrics[name] = outline(cell)
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(mapping)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=800, descent=-200)
    fb.setupNameTable(dict(familyName='Compass 1101', styleName='Regular',
                           psName='Compass1101-Regular', fullName='Compass 1101 Regular',
                           version='Version 2.000', uniqueFontIdentifier='Compass1101-ROM-025-2'))
    fb.setupOS2(sTypoAscender=800, sTypoDescender=-200, usWinAscent=800, usWinDescent=200)
    fb.setupPost(isFixedPitch=1)
    fb.setupHead(fontRevision=2.0)
    from fontTools.ttLib import newTable
    from fontTools.ttLib.tables.ttProgram import Program
    # Disable grid fitting so FreeType preserves the ROM pixel grid.
    prep = newTable("prep")
    prep.program = Program()
    prep.program.fromAssembly(["PUSHB[ ] 1 1", "INSTCTRL[ ]"])
    fb.font["prep"] = prep
    fb.save(FONT)


def verify(rows):
    font = ImageFont.truetype(str(FONT), 40)
    sheet = Image.new('RGB', (620, 590))
    draw = ImageDraw.Draw(sheet)
    for code, cell in enumerate(rows):
        char = chr(0xe000+code)
        mask = Image.new('L', (24, 40))
        ImageDraw.Draw(mask).text((0, 0), char, font=font, fill=255, anchor='la')
        assert font.getlength(char) == 24
        for y in range(40):
            for x in range(24):
                expected = y < 32 and cell[y//4] & (128 >> (x//4))
                assert mask.getpixel((x, y)) == (255 if expected else 0), (code,x,y)
        x, y = 40+36*(code%16), 22+40*(code//16)
        if not code%16:
            draw.text((5,y), f'{code:02X}', fill='white')
        if code < 16:
            draw.text((x,0), f'{code:X}', fill='white')
        sheet.paste('#f6a900', (x,y,x+24,y+40), mask)
    sheet.save(ROOT / 'assets/rom-font.png')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bios', type=Path)
    cells = extract(parser.parse_args().bios)
    build(cells)
    verify(cells)
    print(f'Verified all {COUNT} slots in {FONT}')
