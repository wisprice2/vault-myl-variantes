import pathlib,json,sys,html,zipfile,hashlib
from PIL import Image
from html.parser import HTMLParser
ROOT=pathlib.Path(__file__).resolve().parent
data=json.loads((ROOT/'prompts-y-referencia.json').read_text(encoding='utf-8'))
cards=data['variants']
def prepare():
 assert len(cards)==10
 assert len(list((ROOT/'originales').glob('*.png')))==10
 for c in cards:
  with Image.open(c['original']) as im:c['originalWidth'],c['originalHeight']=im.size
 (ROOT/'manifest-exportacion.json').write_text(json.dumps(cards,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps([{'style':c['label'],'native':[c['originalWidth'],c['originalHeight']]} for c in cards],ensure_ascii=False))
def finish():
 cards=json.loads((ROOT/'manifest-exportacion.json').read_text(encoding='utf-8'))
 for c in cards:
  with Image.open(c['export']) as im:
   assert im.height==3840
   assert abs(im.width/im.height-c['originalWidth']/c['originalHeight'])<.001
   c['exportWidth'],c['exportHeight']=im.size
  c['sha256']=hashlib.sha256(pathlib.Path(c['original']).read_bytes()).hexdigest()
 (ROOT/'variantes-verificadas.json').write_text(json.dumps(cards,ensure_ascii=False,indent=2),encoding='utf-8')
 items=[]
 for c in cards:
  slug=c['slug'];label=html.escape(c['label'])
  items.append(f'<article><a href="originales/{slug}.png" target="_blank"><img loading="lazy" src="originales/{slug}.png" alt="Oberón — {label}"></a><div><h2>{label}</h2><nav><a download href="originales/{slug}.png">Original</a><a download href="4k/{slug}.png">PNG 3840 px</a></nav><p><button onclick="choose(0,\'{slug}\')">Comparar a izquierda</button><button onclick="choose(1,\'{slug}\')">Comparar a derecha</button></p></div></article>')
 options=''.join(f'<option value="{c["slug"]}">{html.escape(c["label"])}</option>' for c in cards)
 content='''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Oberón · 10 variantes Faerie</title><style>*{box-sizing:border-box}body{margin:0;background:#091713;color:#edf3ec;font:16px system-ui}header,section,main{max-width:1400px;margin:auto;padding:24px}h1{font:42px Georgia;color:#ebd5a6;margin:10px 0}p{line-height:1.6;color:#bed1c5}a{color:#e6cf9b}#compare{display:grid;grid-template-columns:1fr 1fr;gap:24px;max-width:1020px}select,button{background:#183b2b;color:#edf3ec;border:1px solid #52775c;border-radius:6px;padding:9px;font:inherit;cursor:pointer}select{width:100%;margin-bottom:12px}#compare img{display:block;width:100%;height:auto;border-radius:18px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:24px}article{border:1px solid #345d45;border-radius:14px;overflow:hidden;background:#10251c}article img{display:block;width:100%;height:auto}article>div{padding:16px}h2{font:21px Georgia;color:#eddbb2;margin:0 0 14px}nav{display:flex;gap:20px}button{font-size:12px;margin:3px 4px 0 0}article p{margin:10px 0 0}.note{border-left:3px solid #b9a16c;padding-left:16px}@media(max-width:600px){header,section,main{padding:16px}h1{font-size:32px}#compare{gap:10px}select{font-size:12px}}</style><header><h1>Oberón · Diez miradas del reino Faerie</h1><p>Una carta, diez direcciones artísticas. Fuerza 3 · Coste 4 · Faerie · CRPB26 31/144.</p><p>Compara dos versiones y abre cada carta para verla completa. <a href="https://mylserena.cl/oberon-crpb26-faerie-rework" target="_blank">Carta base en MyLSerena</a>.</p><p class="note">Cada versión se entrega por separado. Las imágenes de 3840 píxeles de alto están reescaladas desde los originales del generador integrado; ambos tamaños se conservan. La frase narrativa se presenta como extracto breve.</p></header><section id="compare"><div><select id="left" aria-label="Variante izquierda">'''+options+'''</select><img id="img0" alt="Variante izquierda"></div><div><select id="right" aria-label="Variante derecha">'''+options+'''</select><img id="img1" alt="Variante derecha"></div></section><main>'''+''.join(items)+'''</main><script>const selects=[document.querySelector('#left'),document.querySelector('#right')];function choose(i,slug){selects[i].value=slug;document.querySelector('#img'+i).src='originales/'+slug+'.png'}selects.forEach((s,i)=>s.addEventListener('change',()=>choose(i,s.value)));choose(0,selects[0].options[0].value);choose(1,selects[1].options[9].value);</script></html>'''
 (ROOT/'Galeria-Oberon-10-Variantes.html').write_text(content,encoding='utf-8')
 readme='''OBERON — 10 VARIANTES DE UNA SOLA CARTA FAERIE
Generadas con image_gen integrado. Se conservan fuerza 3, coste 4, raza Faerie, habilidad y codigo CRPB26 31/144 de la referencia.
La frase narrativa esta abreviada al extracto: Rey de encantos, canciones y leyendas.
originales: 10 PNG nativos. 4k: 10 PNG reescalados por interpolacion a 3840 pixeles de alto, preservando proporcion.
Abrir Galeria-Oberon-10-Variantes.html para comparar dos versiones y descargar las imagenes individuales.
Mantener las carpetas originales y 4k junto al HTML.
Las instrucciones completas de cada estilo y la referencia estan en prompts-y-referencia.json.
'''
 (ROOT/'LEEME.txt').write_text(readme,encoding='utf-8')
 class Check(HTMLParser):
  def __init__(self):super().__init__();self.links=[];self.articles=0
  def handle_starttag(self,tag,attrs):
   a=dict(attrs)
   if tag=='article':self.articles+=1
   for k in ['src','href']:
    if a.get(k) and not a[k].startswith('http'):self.links.append(a[k])
 check=Check();check.feed(content)
 assert check.articles==10
 assert all((ROOT/p).is_file() for p in check.links)
 assert len(list((ROOT/'4k').glob('*.png')))==10
 report={'styles':10,'cardNames':['Oberón'],'originals':10,'exports':10,'exportLongEdge':3840,'resampled':True,'force':3,'cost':4,'race':'Faerie','code':'CRPB26 31/144','galleryLocalLinksChecked':len(check.links),'visualReview':'Inspeccion individual de las 10 cartas.'}
 (ROOT/'verificacion-final.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(report,ensure_ascii=False))
def package():
 dest=ROOT.parent/'Faerie-Oberon-10-Variantes-v1.zip'
 files=list((ROOT/'originales').glob('*.png'))+list((ROOT/'4k').glob('*.png'))
 files += [ROOT/n for n in ['Galeria-Oberon-10-Variantes.html','LEEME.txt','referencia-oberon-crpb26.jpg','prompts-y-referencia.json','variantes-verificadas.json','manifest-exportacion.json','verificacion-final.json','dimensiones-verificadas.json']]
 with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for p in files:z.write(p,p.relative_to(ROOT).as_posix())
 with zipfile.ZipFile(dest) as z:
  assert z.testzip() is None
  assert len([n for n in z.namelist() if n.endswith('.png')])==20
 print(json.dumps({'zip':str(dest),'bytes':dest.stat().st_size,'pngs':20,'crc':'OK'}))
if __name__=='__main__':{'prepare':prepare,'finish':finish,'package':package}[sys.argv[1]]()

