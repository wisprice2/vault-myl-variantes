from PIL import Image,ImageDraw
import pathlib,json
ROOT=pathlib.Path(__file__).resolve().parent
paths=sorted(ROOT.glob('*-nativo.png'))
assert len(paths)==4, len(paths)
sheet=Image.new('RGB',(1640,1190),'#181b20')
result=[]
for i,p in enumerate(paths):
 im=Image.open(p).convert('RGB')
 w=2160;h=round(im.height*w/im.width)
 out=ROOT/(p.stem.replace('-nativo','')+'.png')
 im.resize((w,h),Image.Resampling.LANCZOS).save(out,dpi=(300,300))
 thumb=im.copy();thumb.thumbnail((800,560))
 x=(i%2)*820+(820-thumb.width)//2;y=(i//2)*595+10
 sheet.paste(thumb,(x,y));ImageDraw.Draw(sheet).text(((i%2)*820+20,(i//2)*595+575),p.stem,fill='white')
 result.append({'name':out.name,'pixels':[w,h],'nativePixels':list(im.size),'nativePreserved':True})
sheet.save(ROOT/'revision-cuatro-variantes.jpg',quality=94)
(ROOT/'verificacion.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result))

