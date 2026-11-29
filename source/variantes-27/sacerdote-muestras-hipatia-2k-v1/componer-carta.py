import pathlib,json,sys,io,base64,math,html,hashlib
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
ROOT=pathlib.Path(__file__).resolve().parent
W,H=2160,3017
BLEED=103
DPI=W/63*25.4
FONTS=pathlib.Path('C:/Windows/Fonts')
def font(n,s):return ImageFont.truetype(str(FONTS/n),s)
def uri(im):
 b=io.BytesIO();im.save(b,format='PNG')
 return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode('ascii')
def wrap(text,ft,width):
 out=[];line=''
 for word in text.split():
  test=(line+' '+word).strip()
  if ft.getlength(test)>width and line:out.append(line);line=word
  else:line=test
 if line:out.append(line)
 return out
def icon(ref,kind,crop=None):
 im=Image.open(ref).convert('RGBA').resize((713,950),Image.Resampling.LANCZOS)
 if crop:
  part=im.crop(tuple(crop));m=Image.new('L',part.size)
  if kind=='force':
   pts=[(76,10),(83,12),(84,24),(88,26),(88,43),(94,46),(94,56),(83,58),(98,65),(105,76),(109,57),(111,43),(122,34),(124,37),(117,50),(116,67),(120,87),(120,108),(112,126),(96,137),(110,139),(110,147),(45,147),(45,136),(57,134),(41,122),(32,102),(32,85),(36,65),(37,52),(34,42),(29,35),(31,31),(40,37),(46,48),(46,70),(57,61),(69,56),(63,53),(63,43),(70,43),(71,26),(75,25)]
   ImageDraw.Draw(m).polygon([(x-crop[0],y-crop[1]) for x,y in pts],fill=255)
  else:ImageDraw.Draw(m).ellipse((1,1,part.width-2,part.height-2),fill=255)
 elif kind=='force':
  part=im.crop((48,25,145,141));m=Image.new('L',part.size)
  ImageDraw.Draw(m).polygon([(7,10),(48,1),(95,11),(94,69),(77,93),(49,115),(21,94),(4,65)],fill=255)
 elif kind=='cost':
  part=im.crop((546,25,659,139));m=Image.new('L',part.size)
  ImageDraw.Draw(m).ellipse((2,2,111,112),fill=255)
 else:
  part=im.crop((524,770,628,912));m=Image.new('L',part.size)
  ImageDraw.Draw(m).ellipse((2,2,102,140),fill=255)
 part.putalpha(m.filter(ImageFilter.GaussianBlur(.7)))
 return part
def render(c):
 art=Image.open(c['art']).convert('RGB')
 bg=ImageOps.fit(art,(W,H),method=Image.Resampling.LANCZOS).convert('RGBA')
 # Uniform soft white contour, separated from the sharp illustration.
 mask=Image.new('L',(W,H));d=ImageDraw.Draw(mask)
 for i in range(75):
  a=int(240*(1-i/75)**1.25)
  d.rounded_rectangle((i,i,W-1-i,H-1-i),radius=max(20,110-i),outline=a,width=1)
 mask=mask.filter(ImageFilter.GaussianBlur(8))
 mist=Image.new('RGBA',(W,H),(243,193,42,0));mist.putalpha(mask);bg=Image.alpha_composite(bg,mist)
 if c.get('ability'):
  pm=Image.new('L',(W,H));pd=ImageDraw.Draw(pm)
  pd.rounded_rectangle((90,2360,2070,2855),radius=55,fill=245)
  pm=pm.filter(ImageFilter.GaussianBlur(40))
  paper=Image.new('RGBA',(W,H),(249,235,207,0));paper.putalpha(pm)
  bg=Image.alpha_composite(bg,paper)
  # Fine paper grain: intentionally confined to parchment, never blur artwork.
  grain=Image.effect_noise((W,H),7).convert('L')
  grainlayer=Image.new('RGBA',(W,H),(90,62,26,0))
  ga=Image.eval(grain,lambda p:int(abs(p-128)*.10))
  from PIL import ImageChops
  ga=ImageChops.multiply(ga,pm)
  grainlayer.putalpha(ga);bg=Image.alpha_composite(bg,grainlayer)
 draw=ImageDraw.Draw(bg)
 svg=[]
 def imgasset(im,x,y,w,h):
  im=im.resize((w,h),Image.Resampling.LANCZOS)
  bg.alpha_composite(im,(x,y))
  svg.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="{uri(im)}"/>')
 def text(t,x,y,ft,fill,anchor='mm',stroke=0,shadow=False,family='Palatino Linotype',italic=False):
  if shadow:draw.text((x+2,y+3),t,font=ft,fill=(0,0,0,220),anchor=anchor,stroke_width=3,stroke_fill=(0,0,0,180))
  draw.text((x,y),t,font=ft,fill=fill,anchor=anchor,stroke_width=stroke,stroke_fill=(35,27,21,255))
  anch={'mm':'middle','lm':'start','rm':'end'}[anchor]
  color='#%02x%02x%02x'%fill[:3]
  svg.append(f'<text x="{x}" y="{y}" text-anchor="{anch}" dominant-baseline="central" font-family="{family}" font-size="{ft.size}" font-style="{"italic" if italic else "normal"}" fill="{color}" {"stroke=\"#241b15\" stroke-width=\"2\" paint-order=\"stroke fill\"" if shadow or stroke else ""}>{html.escape(t)}</text>')
 # Save compositing background before icons and text.
 background=bg.copy()
 if c['type']=='Aliado':
  imgasset(icon(c.get('forceReference',c['reference']),'force',c.get('forceCrop')),100,70,265,317)
  text(c.get('race','Faerie'),232,460,font('palai.ttf',65),(255,244,216,255),shadow=True,italic=True)
 elif c['type']!='Oro':
  text(c['type'],115,165,font('palai.ttf',76),(255,236,182,255),anchor='lm',shadow=True,italic=True)
 imgasset(icon(c.get('costReference',c['reference']),'cost',c.get('costCrop')),1735,65,322,325)
 if c.get('ability'):imgasset(icon(c.get('badgeReference',c['reference']),'badge',c.get('badgeCrop')),c.get('badgeX',1720),c.get('badgeY',2401),c.get('badgeW',298),c.get('badgeH',407))
 # Vertical gold name, centered halfway down the illustrated area.
 title=c['name'].upper();sz=128
 while font('GARA.TTF',sz).getlength(title)>1130:sz-=2
 ft=font('GARA.TTF',sz);box=ft.getbbox(title)
 tile=Image.new('RGBA',(int(ft.getlength(title))+32,sz+50))
 td=ImageDraw.Draw(tile)
 td.text((16,10-box[1]),title,font=ft,fill=(255,231,163),stroke_width=2,stroke_fill=(35,25,15))
 tile=tile.rotate(90,expand=True)
 bg.alpha_composite(tile,(114,1350-tile.height//2))
 svg.append(f'<text transform="translate(190 1350) rotate(-90)" text-anchor="middle" dominant-baseline="central" font-family="Garamond" font-size="{sz}" fill="#ffe7a3" stroke="#23190f" stroke-width="2" paint-order="stroke fill">{html.escape(title)}</text>')
 # Story uses a labeled faithful adaptation when the external prose is lengthy.
 story=c.get('story','')
 if story:
  sf=font('palai.ttf',c.get('storyFont',54));lines=wrap(story,sf,c.get('storyWidth',1060));lh=sf.size+11
  assert len(lines)*lh<=470,(c['name'],'historia demasiado extensa',len(lines))
  start=c.get('storyBottom',2240)-len(lines)*lh
  for n,line in enumerate(lines):text(line,c.get('storyX',300),start+n*lh+lh/2,sf,(255,247,224,255),anchor='lm',shadow=True,italic=True)
 # Exact ability text, fit against a fixed common size.
 ability=c.get('ability','');lines=[]
 if ability:
  af=font('palai.ttf',64);lines=wrap(ability,af,1490);lh=74
  assert len(lines)*lh<=490,(c['name'],'habilidad no cabe',len(lines))
  start=2611-len(lines)*lh/2
  for n,line in enumerate(lines):text(line,925,start+n*lh+lh/2,af,(20,17,13,255),italic=True)
 # Copyright directly on the artwork: no additional edge strip.
 cp='© SALO S.A. TODOS LOS DERECHOS RESERVADOS';cf=font('arial.ttf',30)
 cw=int(cf.getlength(cp))+20;ct=Image.new('RGBA',(cw,52));cd=ImageDraw.Draw(ct)
 cd.text((8,4),cp,font=cf,fill='white',stroke_width=2,stroke_fill='#202020')
 ct=ct.rotate(90,expand=True);bg.alpha_composite(ct,(2085,411))
 svg.append(f'<text transform="translate(2110 411) rotate(-90)" text-anchor="end" font-family="Arial" font-size="30" fill="white" stroke="#202020" stroke-width="2" paint-order="stroke fill">{html.escape(cp)}</text>')
 # Small disconnected flourishes around the bottom area, never an enclosing rectangle.
 if ability:
  gold=(201,154,62,210)
  for xx,sgn in [(110,1),(2050,-1)]:
   draw.line([(xx,2400),(xx+sgn*20,2373),(xx+sgn*60,2362)],fill=gold,width=3)
   draw.line([(xx,2820),(xx+sgn*20,2848),(xx+sgn*60,2860)],fill=gold,width=3)
  svg.append('<path d="M110 2400 Q130 2370 170 2362 M2050 2400 Q2030 2370 1990 2362 M110 2820 Q130 2850 170 2860 M2050 2820 Q2030 2850 1990 2860" fill="none" stroke="#c99a3e" stroke-width="3"/>')
 text('ILUSTRADOR: MUNRRAK',180,2920,font('times.ttf',42),(249,242,220,255),anchor='lm',shadow=True,family='Times New Roman')
 text(c['code'],1990,2920,font('times.ttf',42),(249,242,220,255),anchor='rm',shadow=True,family='Times New Roman')
 foot=f"RA26 · MUESTRA {c['id']}/02 · {c.get('variant','')} · NO OFICIAL"
 text(foot,W/2,2974,font('arial.ttf',27),(235,231,219,255),shadow=True,family='Arial')
 # Rounded preview corners. Full rectangular image with real background extension for bleed.
 corner=Image.new('L',(W,H));ImageDraw.Draw(corner).rounded_rectangle((0,0,W,H),radius=110,fill=255)
 preview=bg.copy();preview.putalpha(corner)
 name=c['id']+'-'+c['slug']
 out=ROOT/'cartas-2k'/(name+'.png');preview.save(out,dpi=(DPI,DPI))
 proof=preview.copy();proof.thumbnail((1060,1484));proof.save(ROOT/'revision'/(name+'-vista.png'))
 bleed=ImageOps.fit(art,(W+2*BLEED,H+2*BLEED),method=Image.Resampling.LANCZOS).convert('RGBA')
 bleed.alpha_composite(bg,(BLEED,BLEED))
 bleedout=ROOT/'sangrado-3mm'/(name+'-sangrado.png');bleed.save(bleedout,dpi=(DPI,DPI))
 # Self-contained editable SVG, text remains editable and graphics are embedded.
 vector=f'<svg xmlns="http://www.w3.org/2000/svg" width="63mm" height="88mm" viewBox="0 0 {W} {H}"><defs><clipPath id="card"><rect width="{W}" height="{H}" rx="110"/></clipPath></defs><g clip-path="url(#card)"><image width="{W}" height="{H}" href="{uri(background)}"/>'+''.join(svg)+'</g></svg>'
 editable=ROOT/'editables'/(name+'.svg');editable.write_text(vector,encoding='utf-8')
 result={'id':c['id'],'slug':c['slug'],'png':str(out),'bleed':str(bleedout),'svg':str(editable),'pixels':[W,H],'bleedPixels':[W+2*BLEED,H+2*BLEED],'dpi':DPI,'nativeArt':list(art.size),'artResampled':art.size!=(W,H),'abilityLines':len(lines),'abilityExact':ability,'sha256':hashlib.sha256(out.read_bytes()).hexdigest()}
 (ROOT/'revision'/(name+'-render.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':
 for p in sys.argv[1:]:
  c=json.loads(pathlib.Path(p).read_text(encoding='utf-8'));render(c)

