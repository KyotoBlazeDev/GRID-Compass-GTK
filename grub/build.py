"""Rebuild the GRUB menu and 1101 activity glyphs."""
from argparse import ArgumentParser
from pathlib import Path
from struct import pack
from subprocess import run
from shutil import copyfile
from PIL import Image

root = Path(__file__).resolve().parent
out = root / 'compass'
parser = ArgumentParser(description=__doc__)
parser.add_argument('--splash', type=Path, help='Optional 320×240 or 512×240 Compass II startup image')
args = parser.parse_args()
background = out / 'startup.png'
if args.splash:
    with Image.open(args.splash) as frame:
        if frame.size not in ((320, 240), (512, 240)):
            parser.error('--splash needs a 320×240 or 512×240 image without window borders')
        frame.convert('RGB').save(background)
else:
    copyfile(root / 'startup-1139.png', background)
(out / "startup.png").chmod(0o644)
run(['grub-mkfont', '-s', '20', '-r', '0x20-0x7e', '-o', out / 'menu.pf2',
     root.parent / 'GRiD-Compass/Compass1101.ttf'], check=True)

# GRUB renders the remaining seconds in a one-character, edge-aligned
# label. Alternate the ROM's two diagonal states with the displayed digit.
def section(tag, data):
    return tag.encode() + pack('>I', len(data)) + data

def indicator():
    size = 18
    font = section('FILE', b'PFF2')
    for tag, value in [('NAME','Compass Activity Regular 18'), ('FAMI','Compass Activity'),
                       ('WEIG','normal'), ('SLAN','normal')]:
        font += section(tag, value.encode() + bytes(1))
    for tag in ('PTSZ','MAXW','MAXH','ASCE','DESC'):
        font += section(tag, pack('>H', 1 if tag=='DESC' else size))
    data = index = b''
    start = len(font) + 8 + 10*9 + 8
    for digit in range(10):
        index += pack('>IBI', 48+digit, 0, start+len(data))
        data += pack('>HHhhH', size, size, 0, 0, size)
        bits = ''.join(str((x//9) ^ (y//9) ^ (digit%2))
                       for y in range(size) for x in range(size))
        data += int(bits+'0000', 2).to_bytes(41,'big')
    return font + section('CHIX', index) + b'DATA' + bytes([255])*4 + data

(out/'activity.pf2').write_bytes(indicator())
for name, color in [('select', '#f6a900'), ('panel','#000000'), ('track','#000000'), ('thumb','#f6a900')]:
    Image.new('RGB',(4,4),color).save(out/(name+'_c.png'))
