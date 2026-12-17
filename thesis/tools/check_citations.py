"""Cross-check in-text citations and bibliography entries of the working copy (T16).

    python3 thesis/tools/check_citations.py thesis/MRW3_AntonAliaksandrau.docx [-v]

Finds APA parenthetical "(Author, Year; ...)" and narrative "Author (Year)" citations in the body
(everything before the Bibliography heading) and matches them to ThesisReference paragraphs by first
author (or title-author) and year. Prints citations without an entry and entries never cited.
"""
import re,sys,zipfile
d=zipfile.ZipFile(sys.argv[1]).read('word/document.xml').decode('utf8')
paras=re.findall(r'<w:p[ >].*?</w:p>',d,re.S)
texts=[(('ThesisReference' in p and 'w:val="ThesisReference"' in p), ''.join(re.findall(r'<w:t(?: [^>]*)?>([^<]*)</w:t>',p)).replace('&amp;','&')) for p in paras]
# body = before Bibliography heading (last Heading1 'Bibliography')
bib_i=max(i for i,p in enumerate(paras) if 'Heading1' in p and 'Bibliography' in texts[i][1])
body=' \n'.join(t for i,(r,t) in enumerate(texts) if i<bib_i and not r)
refs=[t for i,(r,t) in enumerate(texts) if i>bib_i and r and t.strip()]
print('refs',len(refs))
yr=r'(?:\d{4}[a-z]?|n\.d\.)'
cites=set()
# parenthetical groups
for g in re.findall(r'\(([^()]*?'+yr+r'[^()]*)\)',body):
    for part in g.split(';'):
        part=part.strip()
        m=re.match(r'(?:e\.g\.,\s*|see\s+)?(.+?),\s*((?:'+yr+r')(?:,\s*'+yr+r')*)',part)
        if m:
            for y in re.split(r',\s*',m.group(2)): cites.add((m.group(1).strip(),y))
# narrative Name (Year) / Name et al. (Year) / A and B (Year)
for m in re.finditer(r"([A-Z][\w’'\-ąčęėįšųūžÀ-ÿ]+(?: et al\.| (?:and|&) [A-Z][\w’'\-À-ÿ]+)?) \(("+yr+r")\)",body):
    cites.add((m.group(1),m.group(2)))
def key(a): 
    a=a.replace(' and ',' & ')
    return a.split(',')[0].split(' et al')[0].split(' & ')[0].strip()
refkeys=[]
for r in refs:
    m=re.match(r'(.+?)\s*\(('+yr+r')(?:,[^)]*)?\)',r)
    if not m: print('UNPARSED REF',r[:80]); continue
    first=m.group(1).split(',')[0].strip(); refkeys.append((first,m.group(2),r[:70]))
ck=sorted(set((key(a),y) for a,y in cites))
print('citations',len(ck))
for a,y in ck:
    hits=[k for k in refkeys if k[1]==y and (k[0].lower().startswith(a.lower()[:6]) or a.lower() in k[2].lower())]
    if not hits: print('NO REF FOR CITE:',a,y)
for k in refkeys:
    used=[c for c in ck if c[1]==k[1] and (k[0].lower().startswith(c[0].lower()[:6]) or c[0].lower() in k[2].lower())]
    if not used: print('UNCITED REF:',k[2])
if '-v' in sys.argv:
    for c in sorted(cites): print(c)
