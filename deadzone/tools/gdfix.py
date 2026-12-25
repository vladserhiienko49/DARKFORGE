"""Розгортає однорядкові заголовки, за якими йде глибший відступ (щоб не ловити помилки парсера)."""
import sys,re
def split(l):
    d=0;q=None
    for i,c in enumerate(l):
        if q: q=None if c==q and l[i-1]!='\\' else q; continue
        if c in '"\'': q=c
        elif c in '([{': d+=1
        elif c in ')]}': d-=1
        elif c==':' and d==0 and l[i+1:i+2] in(' ',) and l[i+2:i+3]!='=' : return i
    return -1
for f in sys.argv[1:]:
    L=open(f).read().split('\n');o=[]
    ind=lambda s:len(s)-len(s.lstrip('\t'))
    for i,l in enumerate(L):
        n=next((x for x in L[i+1:] if x.strip()),'')
        s=l.strip(); code=re.sub(r'\s+#.*$','',s) if '"' not in s.split('#')[-1] else s
        if s and ind(n)>ind(l) and not code.endswith((':','(','[','{',',')) and re.match(r'(static func|func|if|elif|else|for|while|".*":)',s):
            k=split(l)
            m=re.match(r'\s*for \w+: ?[\w.\[\]]+ in ',l)
            if m: k=m.end()+split(l[m.end():])
            if k>0: o.append(l[:k+1]); o.append('\t'*(ind(l)+1)+l[k+2:]); continue
        # «висячий else»: внутрішній однорядковий if забрав би else зовнішнього
        if re.match(r'(if|elif) ',s) and ind(n)==ind(l) and re.match(r'(else|elif)\b',n.strip()):
            k=split(l)
            if k>0 and re.search(r'(^|; |: )if ',l[k+2:]): print(f,i+1); o.append(l[:k+1]); o.append('\t'*(ind(l)+1)+l[k+2:]); continue
        o.append(l)
    open(f,'w').write('\n'.join(o))
