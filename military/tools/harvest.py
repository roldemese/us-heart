import json,re,sys,os
A='/cursor/stores/user/grok-bot/agents/647ef941-cf38-4907-a823-f9618254b1f3/assets/'
ROOT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'raw','pc')
for pair in sys.argv[1:]:
    n,f=pair.split(':')
    try:
        t=open(A+f+'.txt').read(); o,_=json.JSONDecoder(strict=False).raw_decode(t[t.index('{'):])
        md=o.get('markdown') or ''; md=re.sub(r'\]\((https?://[^)]*\.(?:jpg|JPG|png|PNG|jpeg|gif|svg)[^)]*)\)',']',md)
        url=o.get('metadata',{}).get('sourceURL') or o.get('metadata',{}).get('url') or ''
        open(os.path.join(ROOT,n+'.md'),'w').write(f"SOURCE: {url}\nSTATUS: {o.get('metadata',{}).get('statusCode')}\n\n"+md)
        print(n,len(md),o.get('metadata',{}).get('statusCode'))
    except Exception as e: print(n,'ERR',e)
