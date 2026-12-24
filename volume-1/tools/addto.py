"""addto.py FILE CODE < text : insert text before the @see line (or end) of page CODE."""
import sys,re
fn,code=sys.argv[1],sys.argv[2]; add=sys.stdin.read().rstrip('\n')+'\n'
L=open(fn).read().split('\n'); out=[];i=0;inpage=False;done=False
for k,l in enumerate(L):
    if l.startswith('@page '):
        if inpage and not done: out.append(add.rstrip('\n')); done=True
        inpage = l.split()[1]==code
    if inpage and not done and l.startswith('@see'):
        out.append(add.rstrip('\n')); done=True
    out.append(l)
if inpage and not done: out.append(add.rstrip('\n')); done=True
assert done, 'page not found'
open(fn,'w').write('\n'.join(out))
