import pathlib,json,hashlib,zipfile,xml.etree.ElementTree as ET
from PIL import Image,ImageDraw,ImageFont
ROOT=pathlib.Path(__file__).resolve().parent
cards=[json.loads(p.read_text(encoding='utf-8')) for p in sorted((ROOT/'datos').glob('*.json'))]
assert len(cards)==2
canvas=Image.new('RGB',(1520,1140),'#14191f');d=ImageDraw.Draw(canvas)
ft=ImageFont.truetype('C:/Windows/Fonts/times.ttf',32)
for i,c in enumerate(cards):
 n=c['id']+'-'+c['slug']
 im=Image.open(ROOT/'cartas-2k'/(n+'.png'))
 assert im.size==(2160,3017)
 assert Image.open(ROOT/'sangrado-3mm'/(n+'-sangrado.png')).size==(2366,3223)
 r=json.loads((ROOT/'revision'/(n+'-render.json')).read_text(encoding='utf-8'))
 assert r['abilityExact']==c['ability']
 assert hashlib.sha256((ROOT/'cartas-2k'/(n+'.png')).read_bytes()).hexdigest()==r['sha256']
 tree=ET.parse(ROOT/'editables'/(n+'.svg'))
 texts=' '.join(x.text or '' for x in tree.iter() if x.tag.endswith('}text'))
 assert ' '.join(c['ability'].split()) in ' '.join(texts.split())
 im.thumbnail((720,1006));bg=Image.new('RGB',im.size,'#14191f');bg.paste(im,mask=im.getchannel('A'))
 canvas.paste(bg,(20+i*760,95))
 d.text((380+i*760,44),('A · Pintura mitológica' if i==0 else 'B · Gótica'),font=ft,fill='#f3d474',anchor='mm')
canvas.save(ROOT/'comparacion-hipatia.png')
(ROOT/'LEEME.txt').write_text('MUESTRAS DE HIPATIA - DOS VARIANTES PARA ELEGIR\n\nA: Pintura mitológica cálida, marfil, turquesa y oro, según el Oberón aportado.\nB: Pintura gótica, negro, violeta y oro envejecido, luz lunar.\n\nAmbas: borde amarillo uniforme y difuso; misma pose, fuerza2/coste3, raza Sacerdote y habilidad de referencia ARAX26/36.\nReferencia oficial: https://blog.myl.cl/wp-content/uploads/2026/08/ARAX_26.png\n\nSe han producido SOLAMENTE estas dos muestras. No se generaron las demás cartas del mazo Sacerdote.\n\nPNG finales 2160x3017px; ilustraciones nativas1062x1482px ampliadas al componer; textos tipográficos independientes. PNG con sangrado2366x3223px ySVG editable incluidos.\nGeneración y edición creativa mediante image_gen integrada; prompts en carpeta prompts.\nNarrativa breve adaptada de la referencia, marcada en metadatos y sin rótulo visible.\nEdición personal NO OFICIAL.\n',encoding='utf-8')
manifest={'scope':'Sólo dos variantes de Hipatia para elección, no producción del mazo completo.','variants':2,'pixels':[2160,3017],'border':'Amarillo uniforme y difuso','rulesTextExact':True,'review':'Visual propia de manos, pose y composición; control de dimensiones, texto SVG y hashes.'}
(ROOT/'verificacion-muestras.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
paths=[ROOT/'comparacion-hipatia.png',ROOT/'LEEME.txt',ROOT/'verificacion-muestras.json',ROOT/'componer-carta.py']
for folder in ['cartas-2k','sangrado-3mm','editables','arte-nativo','datos','prompts','referencias']:
 paths.extend(p for p in (ROOT/folder).glob('*') if p.is_file())
out=ROOT/'hipatia-dos-variantes-2k.zip'
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as z:
 for p in paths:z.write(p,p.relative_to(ROOT).as_posix())
with zipfile.ZipFile(out) as z:assert z.testzip() is None
print(json.dumps({'variants':2,'zipMB':round(out.stat().st_size/1024**2,1),'files':len(paths),'CRC':'correcto'}))

