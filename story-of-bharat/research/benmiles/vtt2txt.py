import re,sys,glob,os
for f in sorted(glob.glob('subs/*.en-orig.vtt')):
    out=[];last=''
    for l in open(f,encoding='utf8'):
        l=l.strip()
        if not l or '-->' in l or l.startswith(('WEBVTT','Kind:','Language:')): continue
        l=re.sub(r'<[^>]+>','',l)
        if l!=last: out.append(l); last=l
    # drop rolling duplicates
    txt=' '.join(out); words=txt.split()
    open(f.replace('.en-orig.vtt','.txt'),'w',encoding='utf8').write(txt)
    print(os.path.basename(f)[:11], len(words),'words')
