import json, pathlib, urllib.request, concurrent.futures, re, html
from html.parser import HTMLParser
ROOT=pathlib.Path(__file__).resolve().parent
class Meta(HTMLParser):
 def __init__(self):super().__init__();self.meta={};self.texts=[];self.ignore=0
 def handle_starttag(self,t,a):
  a=dict(a)
  if t=='meta':self.meta[a.get('property',a.get('name',''))]=a.get('content','')
 def handle_data(self,d):self.texts.append(d)
def fetch(c):
 try:
  req=urllib.request.Request(c['url'],headers={'User-Agent':'Mozilla/5.0'})
  raw=urllib.request.urlopen(req,timeout=45).read().decode('utf-8')
  (ROOT/'fuentes'/(c['slug']+'.html')).write_text(raw,encoding='utf-8')
  p=Meta();p.feed(raw)
  image=p.meta.get('og:image')
  if not image:raise ValueError('og:image ausente')
  if image.startswith('//'):image='https:'+image
  image=re.sub(r'/resize/\d+/\d+', '/resize/713/950',image)
  ref=ROOT/'referencias'/(c['slug']+'.jpg')
  ref.write_bytes(urllib.request.urlopen(urllib.request.Request(image,headers={'User-Agent':'Mozilla/5.0'}),timeout=45).read())
  title=p.meta.get('og:title');desc=p.meta.get('description',p.meta.get('og:description'))
  txt=re.sub(r'\s+',' ',' '.join(p.texts))
  (ROOT/'fuentes'/(c['slug']+'.txt')).write_text(txt,encoding='utf-8')
  return {**c,'title':title,'description':desc,'image_url':image,'reference':str(ref),'status':'downloaded'}
 except Exception as e:return {**c,'status':'error','error':str(e)}
if __name__=='__main__':
 (ROOT/'referencias').mkdir(exist_ok=True);(ROOT/'fuentes').mkdir(exist_ok=True)
 cards=json.loads((ROOT/'lista-base.json').read_text(encoding='utf-8'))
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:results=list(ex.map(fetch,cards))
 (ROOT/'fuentes-descargadas.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
 for c in results:print(json.dumps({k:c.get(k) for k in ['id','name','title','description','status','error']},ensure_ascii=False))

