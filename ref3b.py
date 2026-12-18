"""Reference solutions for the study 3b candidates; validates that every hidden check is satisfiable."""
REF = {
"evalexpr": '''
def eval_expr(s):
    t=[c for c in s if c!=' ']; i=0
    def expr():
        nonlocal i
        v=term()
        while i<len(t) and t[i] in '+-':
            op=t[i]; i+=1; r=term(); v=v+r if op=='+' else v-r
        return v
    def term():
        nonlocal i
        v=factor()
        while i<len(t) and t[i] in '*/':
            op=t[i]; i+=1; r=factor()
            if op=='*': v*=r
            else:
                q=abs(v)//abs(r); v=q if (v>=0)==(r>=0) else -q
        return v
    def factor():
        nonlocal i
        if t[i]=='-': i+=1; return -factor()
        if t[i]=='(':
            i+=1; v=expr(); i+=1; return v
        j=i
        while i<len(t) and t[i].isdigit(): i+=1
        return int(''.join(t[j:i]))
    return expr()
''',
"numwords": '''
def number_to_words(n):
    o="zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
    te="_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
    def h(x):
        p=[]
        if x>=100: p+=[o[x//100],"hundred"]; x%=100
        if x>=20: p.append(te[x//10]+("-"+o[x%10] if x%10 else ""))
        elif x>0: p.append(o[x])
        return p
    if n==0: return "zero"
    p=[]
    if n>=1000: p+=h(n//1000)+["thousand"]
    p+=h(n%1000)
    return " ".join(p)
''',
"justify": '''
def justify(words,width):
    res=[];line=[];n=0
    for w in words:
        if line and n+len(w)+len(line)>width:
            gaps=len(line)-1
            if gaps==0: res.append(line[0].ljust(width))
            else:
                sp=width-n; q,r=divmod(sp,gaps); s=""
                for k,x in enumerate(line[:-1]): s+=x+" "*(q+(1 if k<r else 0))
                res.append(s+line[-1])
            line=[];n=0
        line.append(w);n+=len(w)
    if line: res.append(" ".join(line).ljust(width))
    return res
''',
"romanstrict": '''
def from_roman(s):
    v=[(1000,'M'),(900,'CM'),(500,'D'),(400,'CD'),(100,'C'),(90,'XC'),(50,'L'),(40,'XL'),(10,'X'),(9,'IX'),(5,'V'),(4,'IV'),(1,'I')]
    for n in range(1,4000):
        x=n;r=''
        for a,b in v:
            while x>=a: r+=b;x-=a
        if r==s: return n
    return None
''',
"addmonths": '''
import calendar
def add_months(date,n):
    y,m,d=map(int,date.split('-')); t=y*12+(m-1)+n; y,m=divmod(t,12); m+=1
    d=min(d,calendar.monthrange(y,m)[1])
    return "%04d-%02d-%02d"%(y,m,d)
''',
"simplifypath": '''
def simplify_path(p):
    ab=p.startswith('/'); st=[]
    for s in p.split('/'):
        if s in ('','.'): continue
        if s=='..':
            if st and st[-1]!='..': st.pop()
            elif not ab: st.append('..')
        else: st.append(s)
    if ab: return '/'+'/'.join(st)
    return '/'.join(st) or '.'
''',
"formatbytes": '''
from decimal import Decimal, ROUND_HALF_UP
def format_bytes(n):
    if n<1024: return "%d B"%n
    u=["KB","MB","GB","TB"]; v=Decimal(n); i=-1
    while v>=1024 and i<3: v/=1024; i+=1
    return "%s %s"%(v.quantize(Decimal("0.1"),rounding=ROUND_HALF_UP),u[i])
''',
"parseranges": '''
import re
def parse_range_list(s):
    s=s.replace(' ',''); out=set()
    if not s: return []
    for part in s.split(','):
        m=re.fullmatch(r'(-?\\d+)(?:-(-?\\d+))?',part)
        a=int(m.group(1)); b=int(m.group(2)) if m.group(2) is not None else a
        out.update(range(min(a,b),max(a,b)+1))
    return sorted(out)
''',
"compressranges": '''
def compress_ranges(nums):
    v=sorted(set(nums)); out=[]; i=0
    while i<len(v):
        j=i
        while j+1<len(v) and v[j+1]==v[j]+1: j+=1
        if j-i>=2: out.append("%d-%d"%(v[i],v[j]))
        else: out+= [str(x) for x in v[i:j+1]]
        i=j+1
    return ",".join(out)
''',
"fraction": '''
def fraction_to_decimal(n,d):
    if n==0: return "0"
    neg=(n<0)!=(d<0); n,d=abs(n),abs(d); q,r=divmod(n,d); s=("-" if neg else "")+str(q)
    if r==0: return s
    seen={}; dig=[]
    while r and r not in seen:
        seen[r]=len(dig); r*=10; dig.append(str(r//d)); r%=d
    if r: k=seen[r]; return s+"."+"".join(dig[:k])+"("+"".join(dig[k:])+")"
    return s+"."+"".join(dig)
''',
"ipv4": '''
def is_valid_ipv4(s):
    p=s.split('.')
    if len(p)!=4: return False
    for x in p:
        if not x or any(c not in '0123456789' for c in x): return False
        if len(x)>1 and x[0]=='0': return False
        if int(x)>255: return False
    return True
''',
"titlecase": '''
def title_case(s):
    small={'a','an','the','of','in','and','or'}; w=s.split(); out=[]
    def cap(x):
        if len(x)>=2 and x.isalpha() and x.isupper(): return x
        return x[:1].upper()+x[1:].lower()
    for i,x in enumerate(w):
        if len(x)>=2 and x.isupper() and x.isalpha(): out.append(x); continue
        if x.lower() in small and 0<i<len(w)-1: out.append(x.lower()); continue
        out.append('-'.join(cap(p) for p in x.split('-')))
    return ' '.join(out)
''',
"halfeven": '''
from decimal import Decimal, ROUND_HALF_EVEN
def round_half_even(x,places):
    q=Decimal(1).scaleb(-places); v=Decimal(x).quantize(q,rounding=ROUND_HALF_EVEN)
    if v==0: v=abs(v)
    return format(v,'f')
''',
"wildcard": '''
def wildcard_match(pattern,s):
    toks=[];i=0
    while i<len(pattern):
        c=pattern[i]
        if c=='\\\\' and i+1<len(pattern): toks.append(('L',pattern[i+1])); i+=2; continue
        toks.append(('Q',None) if c=='?' else ('S',None) if c=='*' else ('L',c)); i+=1
    n,m=len(toks),len(s); dp=[[False]*(m+1) for _ in range(n+1)]; dp[0][0]=True
    for a in range(1,n+1):
        k,ch=toks[a-1]
        if k=='S': dp[a][0]=dp[a-1][0]
        for b in range(1,m+1):
            if k=='S': dp[a][b]=dp[a-1][b] or dp[a][b-1]
            elif k=='Q' or ch==s[b-1]: dp[a][b]=dp[a-1][b-1]
    return dp[n][m]
''',
"lru": '''
from collections import OrderedDict
def lru_trace(capacity,ops):
    c=OrderedDict(); out=[]
    for op in ops:
        if op[0]=='get':
            if op[1] in c: c.move_to_end(op[1]); out.append(c[op[1]])
            else: out.append(-1)
        elif capacity>0:
            if op[1] in c: c.move_to_end(op[1])
            elif len(c)>=capacity: c.popitem(last=False)
            c[op[1]]=op[2]
    return out
''',
"humanize": '''
def humanize_duration(seconds):
    if seconds==0: return "now"
    parts=[]
    for name,size in (("year",31536000),("day",86400),("hour",3600),("minute",60),("second",1)):
        q,seconds=divmod(seconds,size)
        if q: parts.append("%d %s%s"%(q,name,"s" if q!=1 else ""))
    return parts[0] if len(parts)==1 else ", ".join(parts[:-1])+" and "+parts[-1]
''',
}
