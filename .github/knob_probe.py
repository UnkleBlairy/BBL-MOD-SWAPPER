import urllib.request,re
for p in ('pla-basic-filament','pla-matte'):
    try:
        r=urllib.request.urlopen(urllib.request.Request('https://au.store.bambulab.com/products/'+p,headers={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/130 Safari/537.36'}),timeout=60); s=r.read().decode('utf8','replace')
        print('PROBE',p,r.status,r.geturl(),len(s),'title',re.findall(r'<title[^>]*>([^<]*)',s)[:1],'avail',len(re.findall(r'schema\.org/InStock',s)),len(re.findall(r'schema\.org/OutOfStock',s)),'currency',sorted(set(re.findall(r'priceCurrency\\?":\s*\\?"(\w+)',s))),'challenge','challenge' in s.lower())
        i=s.replace('\\"','"').find('PLA Basic - ' if 'basic' in p else 'PLA Matte - '); print('PROBE sample',repr(s.replace('\\"','"')[max(0,i-60):i+520]))
    except Exception as e: print('PROBE',p,'ERR',e)
