"""Bambu Australia's PLA Basic + Matte stock -> knobs/stock.json (codes in stock). Only standard Python: runs on GitHub every 6 hours. Page unreadable = file left alone and the run fails."""
import json,re,sys,urllib.request
out=sys.argv[1]; ins=set()
for r,p in {'PLA Basic':'pla-basic-filament','PLA Matte':'pla-matte'}.items():
    q=urllib.request.Request('https://au.store.bambulab.com/products/'+p,headers={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/130 Safari/537.36'})
    s=urllib.request.urlopen(q,timeout=60).read().decode('utf8','replace').replace('\\"','"')
    f=re.findall(r'"name":\s*"'+r+r' - ([^"(]+?) \((\d+)\) / ([^"/]+?) / 1 kg".{0,400}?"price":\s*([\d.]+).{0,300}?"availability":\s*"https://schema\.org/(\w+)"',s,re.S)
    if len(f)<=10: sys.exit(f'{r}: only {len(f)} found, page changed or blocked')
    ins|={c for _,c,_,_,a in f if a=='InStock'}
if len(ins)<10: sys.exit('too few in stock to believe: %d'%len(ins))
json.dump({'in':sorted(ins)},open(out,'w')); print(len(ins),'in stock')
