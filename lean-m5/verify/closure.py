import re
P='/mnt/data/xdev-cache/lean-m5/TauCeti'
IMP=re.compile(r'^(?:public\s+)?(?:meta\s+)?import\s+(?:all\s+)?(TauCeti\.[^\s]+)',re.M)
deps={}; todo=['TauCeti.NumberTheory.ModularForms.ThetaSeries.Leech']
while todo:
    m=todo.pop()
    if m not in deps:
        deps[m]=IMP.findall(open(P+'/'+m.replace('.','/')+'.lean').read()); todo+=deps[m]
open('/mnt/data/xdev-cache/lean-m5/verify/tools/closure.txt','w').write('\n'.join(sorted(deps))+'\n')
def strip(s):
    # remove nested block comments, line comments, strings
    out=[];i=0;d=0
    while i<len(s):
        if s.startswith('/-',i): d+=1;i+=2;continue
        if d and s.startswith('-/',i): d-=1;i+=2;continue
        if d:
            if s[i]=='\n': out.append('\n')
            i+=1;continue
        if s.startswith('--',i):
            while i<len(s) and s[i]!='\n': i+=1
            continue
        out.append(s[i]);i+=1
    return ''.join(out)
pat=re.compile(r'(?<![\w.])(sorry|admit|native_decide|axiom|opaque|unsafe|implemented_by|extern|csimp|ofReduceBool|ofReduceNat|trustCompiler|skipKernelTC|addDecl|run_cmd|run_elab|run_meta|initialize|builtin_initialize|macro_rules|macro|elab|syntax|notation3)(?![\w])|\+native|debug\.')
n=0; hits={}
for m in sorted(deps):
    s=strip(open(P+'/'+m.replace('.','/')+'.lean').read()); n+=s.count('\n')
    for i,l in enumerate(s.split('\n')):
        for h in pat.finditer(l): hits.setdefault(h.group(0),[]).append(f'{m}:{i+1}: {l.strip()[:120]}')
    for l in s.split('\n'):
        if 'set_option' in l: hits.setdefault('set_option '+l.split('set_option')[1].split()[0],[]).append(m)
print(len(deps),'modules')
for k,v in hits.items(): print(k,len(v), v[:6])
