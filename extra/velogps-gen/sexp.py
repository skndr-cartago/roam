import re
class Sym(str):
    pass
TOK = re.compile(r'\s*(?:(\()|(\))|("(?:[^"\\]|\\.)*")|([^\s()"]+))', re.S)
def parse(s):
    pos=0; stack=[[]]
    while True:
        m=TOK.match(s,pos)
        if not m: break
        pos=m.end()
        o,c,q,a=m.groups()
        if o: stack.append([])
        elif c:
            x=stack.pop(); stack[-1].append(x)
        elif q is not None:
            stack[-1].append(q[1:-1].encode().decode('unicode_escape') if '\\' in q else q[1:-1])
        else:
            stack[-1].append(Sym(a))
    return stack[0]
def esc(s):
    return '"'+s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"'
def dump(x, ind=0):
    if isinstance(x,list):
        if not x: return '()'
        simple = all(not isinstance(e,list) for e in x)
        if simple:
            return '('+' '.join(dump(e) for e in x)+')'
        out='('+dump(x[0])
        for e in x[1:]:
            if isinstance(e,list): out+='\n'+'\t'*(ind+1)+dump(e,ind+1)
            else: out+=' '+dump(e)
        return out+'\n'+'\t'*ind+')'
    if isinstance(x,Sym): return str(x)
    if isinstance(x,bool): return 'yes' if x else 'no'
    if isinstance(x,(int,float)):
        if isinstance(x,float):
            s=('%.4f'%x).rstrip('0').rstrip('.')
            return s if s not in ('-0','') else '0'
        return str(x)
    return esc(str(x))
def find(x,key):
    for e in x:
        if isinstance(e,list) and e and e[0]==key: return e
def findall(x,key):
    return [e for e in x if isinstance(e,list) and e and e[0]==key]
