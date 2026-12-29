"""Sidecar domain_index.csv: one row per catalog row with the Master Domain Index domain for its id.
Columns: id, domain_numeral, domain_name, csv_section, section_matches_index, note.
Rows outside the Master Domain Index id ranges (1501+) get a domain in this order: intended_domains.json (overflow rows of a full domain),
then domain_assignments.csv (content-based assignment of 2026-12-14, domains I-XXII or the added domains XXIII+ in added_domains.json),
else blank. Rows inside an id range follow that range, except explicit owner-approved moves listed in domain_assignments.csv with fit=override, which take precedence. Never edits catalog.csv. Added domains have no id ranges (ids are never renumbered)."""
import csv,re,json,os
IDX=[]
for l in open('master_domain_index.md',encoding='utf-8'):
    m=re.match(r'^\* \*\*Domain ([IVXL]+): (.+?) \((\d{4})\u2013(\d{4})\)\*\*$',l.strip())
    if m: IDX.append((m[1],m[2],int(m[3]),int(m[4])))
assert len(IDX)==22, len(IDX)
INTENDED=json.load(open('intended_domains.json')) if os.path.exists('intended_domains.json') else {}
ADDED={k:v['name'] for k,v in json.load(open('added_domains.json')).items() if not k.startswith('_')} if os.path.exists('added_domains.json') else {}
NAMES={n:nm for n,nm,_,_ in IDX}; NAMES.update(ADDED)
ASSIGN={}
if os.path.exists('domain_assignments.csv'):
    for a in csv.DictReader(open('domain_assignments.csv',encoding='utf-8',newline='')):
        assert a['domain_numeral'] in NAMES, a
        ASSIGN[a['id']]=a
def dom(i):
    for num,name,lo,hi in IDX:
        if lo<=i<=hi: return num,name
    return None
norm=lambda s:re.sub(r'[^a-z0-9]+',' ',s.lower().replace('mathematical','mathematics')).strip()
rows=list(csv.DictReader(open('catalog.csv',encoding='utf-8',newline='')))
ALLOWED_STATUS={'unreviewed','proposed','range-judged','judged','not-applicable'}
assert all(r['status'] in ALLOWED_STATUS for r in rows), 'invalid status in catalog.csv'
out=[];dis=[]
for r in rows:
    i=int(r['id']); d=dom(i); sec=r['section']
    # explicit owner-approved moves: domain_assignments.csv rows with fit=override take precedence over id ranges
    ov=ASSIGN.get(r['id'])
    override=bool(ov and ov['fit']=='override')
    if override: d=(ov['domain_numeral'],NAMES[ov['domain_numeral']])
    secname=sec.split(': ',1)[1] if ': ' in sec else sec
    if d:
        num,name=d
        # domains XXII: CSV uses sub-sections LII-LXVI; compare by id range only
        if num=='XXII':
            ok=sec.split(':')[0] in ['LII','LIII','LIV','LV','LVI','LVII','LVIII','LIX','LX','LXI','LXII','LXIII','LXIV','LXV','LXVI']
            note='Domain XXII sub-section (CSV section)'
        else:
            ok=norm(secname)==norm(name)
            note='' if ok else 'CSV section name differs from index name'
            if ok and secname.upper()!=name.upper(): note=f'minor wording difference: CSV "{secname}" vs index "{name}"'
            if ok and num in ('I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV') and sec.split(':')[0]!=num:
                ok=False; note='numeral differs'
            if num in ('XV','XVI','XVII','XVIII','XIX','XX','XXI') and ok:
                note=(note+'; ' if note else '')+f'CSV numeral {sec.split(":")[0]} (index {num})'
        if override: note=(note+'; ' if note else '')+'override from domain_assignments.csv: '+ov['reason']
        out.append({'id':r['id'],'domain_numeral':num,'domain_name':name,'csv_section':sec,'section_matches_index':'yes' if ok else 'NO','note':note})
        if not ok: dis.append((r['id'],num,name,sec))
    else:
        lab='outside index (1501-1999: later CSV sections)' if i<2000 else 'outside index (2000+: ORIG list-A import rows)'
        if r['id'] in INTENDED:
            n=INTENDED[r['id']]
            out.append({'id':r['id'],'domain_numeral':n,'domain_name':NAMES[n],'csv_section':sec,'section_matches_index':'n/a','note':(f"assigned from intended_domains.json (new row, home domain {n}, no id range)" if n=='XXVIII' else f"assigned from intended_domains.json (overflow row, domain {n} range full)")})
        elif r['id'] in ASSIGN:
            a=ASSIGN[r['id']]; n=a['domain_numeral']
            kind='existing domain' if n in dict((x[0],1) for x in IDX) else 'added domain (2026-12-14)'
            note=f"assigned 2026-12-14 by content ({kind}): {a['reason']}"+('; borderline' if a['fit']=='borderline' else '')
            out.append({'id':r['id'],'domain_numeral':n,'domain_name':NAMES[n],'csv_section':sec,'section_matches_index':'n/a','note':note})
        else:
            out.append({'id':r['id'],'domain_numeral':'','domain_name':'','csv_section':sec,'section_matches_index':'n/a','note':lab})
with open('domain_index.csv','w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0].keys()),lineterminator='\r\n'); w.writeheader(); w.writerows(out)
print('rows',len(out),'disagreements',len(dis))
for x in dis: print(' ',x)
