import urllib.request as u,certifi,ssl,re,concurrent.futures as cf,pathlib
urls={'dsr.pdf':'https://ftp.festo.com/public/pneumatic/SOFTWARE_SERVICE/Documentation/2007/EN/DSR_EN.PDF','delta.html':'https://deltaacdrives.com/delta-dvp32es200t-dvp-es-series-plc/','mits.html':'https://www.mitsubishielectric.com/fa/products/faspec/download.page?category=ex&formNm=FX3U-_M-E-_FX3U-32MT%2FES_85&id=spec&kisyu=%2Fplc_fx&lang=2&sub=cad','community.fbx':'https://raw.githubusercontent.com/mingtsung86/FESTO-MPS-DIGITAL-TWIN/HEAD/Assets/3D/festo_model.fbx','LICENSE':'https://raw.githubusercontent.com/mingtsung86/FESTO-MPS-DIGITAL-TWIN/HEAD/LICENSE'}
def dl(pair):
 n,url=pair
 try:
  d=u.urlopen(url,context=ssl.create_default_context(cafile=certifi.where()),timeout=9).read()
  print(n,len(d),d[:20]);pathlib.Path('references/'+n).write_bytes(d)
  if n.endswith('html'): print([x[:220] for x in re.findall(rb'[^<>]*(?:stp|STP|\.zip|\.step|\.STEP)[^<>]*',d)][:8])
 except Exception as e:print(n,e)
with cf.ThreadPoolExecutor(6) as ex:list(ex.map(dl,urls.items()))
