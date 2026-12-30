"""Bambu Australia's PLA Basic + Matte stock -> knobs/stock.json (codes in stock). Only standard Python: runs on GitHub every 6 hours (.github/knob_stock.py).
GitHub sits in the USA and Bambu sends it to the US store; ?force=true keeps the Australian one. Any page that is not the Australian store in AUD, or can't be read = file left alone and the run fails."""
import json,re,sys,time,urllib.request
def page(r,p):
    q=urllib.request.Request('https://au.store.bambulab.com/products/'+p+'?force=true',headers={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/130 Safari/537.36'})
    a=urllib.request.urlopen(q,timeout=60); s=a.read().decode('utf8','replace').replace('\\"','"')
    if not a.geturl().startswith('https://au.store.bambulab.com/'): raise ValueError('sent to '+a.geturl())
    if set(re.findall(r'"priceCurrency":\s*"(\w+)"',s))!={'AUD'}: raise ValueError(r+': not Australian prices')
    f=re.findall(r'"name":\s*"'+r+r' - ([^"(]+?) \((\d+)\) / ([^"/]+?) / 1 kg".{0,400}?"price":\s*([\d.]+).{0,300}?"availability":\s*"https://schema\.org/(\w+)"',s,re.S)
    if len(f)<=10: raise ValueError(f'{r}: only {len(f)} found, page changed or blocked')
    return {c for _,c,_,_,a in f if a=='InStock'}
def get(r,p):
    for t in range(3):
        try: return page(r,p)
        except Exception as e: print('try',t+1,e); err=e; time.sleep(8*(t+1))
    sys.exit(f'gave up: {err}')
ins=get('PLA Basic','pla-basic-filament')|get('PLA Matte','pla-matte')
if len(ins)<10: sys.exit('too few in stock to believe: %d'%len(ins))
json.dump({'in':sorted(ins)},open(sys.argv[1],'w')); print(len(ins),'in stock')
