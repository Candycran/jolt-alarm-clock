"""Download original upstream fonts/licences and exact Material Symbols PNGs.
Run once while online. No system fonts are installed by this script.
"""
from pathlib import Path
from urllib.request import Request, urlopen
from tempfile import TemporaryDirectory
import argparse
import sys

ASSETS = Path(__file__).resolve().parent / 'assets'
GOOGLE = 'https://raw.githubusercontent.com/google/fonts/main/ofl/chakrapetch/'
JETBRAINS = 'https://raw.githubusercontent.com/JetBrains/JetBrainsMono/v2.304/'
MATERIAL = 'https://raw.githubusercontent.com/google/material-design-icons/master/'
SYMBOL = 'variablefont/MaterialSymbolsOutlined%5BFILL%2CGRAD%2Copsz%2Cwght%5D'
NAMES = ('add','alarm','alarm_off','edit','delete','alarm_add','close','keyboard_arrow_down','keyboard_arrow_up','volume_up','snooze')
COLORS = {'white':'#FFFFFF','muted':'#A1A1AA','dark':'#09090B','yellow':'#FACC15','orange':'#F97316','danger':'#FF5449'}

def download(url):
    print('Downloading', url, flush=True)
    with urlopen(Request(url, headers={'User-Agent':'Jolt-asset-setup/1.0'}), timeout=60) as response:
        return response.read()

def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_bytes(data)
    temp.replace(path)

def font(url, path):
    data = download(url)
    if data[:4] not in (b'\x00\x01\x00\x00', b'OTTO', b'true'):
        raise ValueError(f'Invalid font response: {url}')
    save(path, data)

def get_fonts():
    for family, base, prefix, folder in [('ChakraPetch', GOOGLE, '', 'chakra_petch'), ('JetBrainsMono', JETBRAINS, 'fonts/ttf/', 'jetbrains_mono')]:
        target = ASSETS/'fonts'/folder
        license_data = download(base+'OFL.txt')
        if b'OPEN FONT LICENSE' not in license_data.upper():
            raise ValueError('Unexpected licence response')
        save(target/'OFL.txt', license_data)
        for weight in ('Regular','Medium','SemiBold','Bold'):
            name = f'{family}-{weight}.ttf'
            font(base+prefix+name,target/name)

def get_icons():
    from PIL import Image, ImageDraw, ImageFont
    license_data = download(MATERIAL+'LICENSE')
    if b'Apache License' not in license_data:
        raise ValueError('Unexpected Material Symbols licence response')
    codes = dict(line.split() for line in download(MATERIAL+SYMBOL+'.codepoints').decode().splitlines() if len(line.split()) == 2)
    with TemporaryDirectory() as tmp:
        fp = Path(tmp)/'symbols.ttf'
        font(MATERIAL+SYMBOL+'.ttf',fp)
        face=ImageFont.truetype(str(fp),96)
        face.set_variation_by_axes([0,0,24,400])
        results={}
        for name in NAMES:
            char=chr(int(codes[name],16)); box=face.getbbox(char)
            mask=Image.new('L',(96,96));draw=ImageDraw.Draw(mask)
            draw.text(((96-(box[2]-box[0]))//2-box[0], (96-(box[3]-box[1]))//2-box[1]),char,font=face,fill=255)
            if not mask.getbbox(): raise ValueError(f'Empty icon: {name}')
            for color, hexcode in COLORS.items():
                pic=Image.new('RGBA',mask.size,hexcode);pic.putalpha(mask)
                results[(color,name)]=pic
        # Save only after all names are rendered successfully.
        save(ASSETS/'icons'/'MATERIAL_SYMBOLS_LICENSE.txt',license_data)
        for (color,name),pic in results.items():
            path=ASSETS/'icons'/'interface'/color/f'{name}.png'
            path.parent.mkdir(parents=True,exist_ok=True); pic.save(path)
        save(ASSETS/'icons'/'ICON_SOURCE.txt', b'Interface PNGs: Google Material Symbols Outlined, Apache 2.0. SVG source folder contains custom fallback artwork, not official Google vectors.\n')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonts-only',action='store_true',help='Skip replacement of fallback interface icons')
    args=parser.parse_args()
    try:
        get_fonts()
        if not args.fonts_only: get_icons()
    except Exception as exc:
        print(f'Asset setup incomplete: {exc}. Check your connection and rerun.',file=sys.stderr)
        return 1
    print('Asset setup complete:',ASSETS)
    return 0

if __name__=='__main__':
    raise SystemExit(main())
