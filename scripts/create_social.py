"""Optional asset authoring helper (Pillow); not required by the site build."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
font_dir = Path('C:/Windows/Fonts')
regular = str(font_dir / 'segoeui.ttf')
bold = str(font_dir / 'segoeuib.ttf')
image = Image.new('RGB', (1200, 630), '#f8f9fc')
draw = ImageDraw.Draw(image)
draw.rounded_rectangle((66, 58, 128, 120), radius=18, fill='#2458da')
draw.text((75, 63), 'ek.', font=ImageFont.truetype(bold, 38), fill='white')
draw.text((148, 68), 'enesk4yh4n-lab', font=ImageFont.truetype(bold, 29), fill='#172239')
draw.text((66, 190), 'Uygulamalar', font=ImageFont.truetype(bold, 68), fill='#172239')
draw.text((66, 280), 've projeler.', font=ImageFont.truetype(bold, 68), fill='#2458da')
draw.line((66, 418, 1134, 418), fill='#e0e6ef', width=2)
draw.text((66, 460), 'Film Merkezi  ·  PDF Otomasyon  ·  XMLtoEXCEL', font=ImageFont.truetype(bold, 31), fill='#172239')
draw.text((66, 516), 'Uygulamalar, indirmeler ve adım adım rehberler.', font=ImageFont.truetype(regular, 27), fill='#526076')
image.save(ROOT / 'assets/social.png', optimize=True)
print('Created assets/social.png (1200 × 630).')
