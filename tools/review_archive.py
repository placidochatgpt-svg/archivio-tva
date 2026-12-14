from pathlib import Path
import json,re,hashlib,subprocess,tempfile
p=Path('index.html')
before=p.read_text(encoding='utf-8')
s=before
pairs=[
 ("'https://placidochatgpt-svg.github.io/marvel-news/'","'/marvel-news/'"),
 ("function savePersonal(){try{","function savePersonal(){if(!window.MIFProgress.same()){window.MIFProgress.checkScope();return false;}try{"),
 ("function save(){try{","function save(){if(!window.MIFProgress.same()){window.MIFProgress.checkScope();return;}try{"),
 ("function setRoute(mode,rerender=true){if(!Object.hasOwn","function setRoute(mode,rerender=true){if(!window.MIFProgress.same()){window.MIFProgress.checkScope();return;}if(!Object.hasOwn"),
 ("window.addEventListener('load',()=>{const id=new URLSearchParams(location.search).get('tva');if(id&&lookup.has(id)){requestAnimationFrame(()=>openPersonalProject(id));}},{once:true});","function openLinkedTVAProject(){const query=new URLSearchParams(location.search).get('tva');let hash='';try{hash=decodeURIComponent(location.hash.slice(1));}catch{}const id=hash.startsWith('title-')?hash.slice(6):query;if(id&&lookup.has(id)){requestAnimationFrame(()=>openPersonalProject(id));}}\nwindow.addEventListener('load',openLinkedTVAProject,{once:true});window.addEventListener('hashchange',()=>{if(location.hash.startsWith('#title-'))openLinkedTVAProject();});")
]
applied=[]
for old,new in pairs:
    if new in s:
        assert s.count(new)==1,new[:100]
        continue
    assert s.count(old)==1,(old[:100],s.count(old))
    s=s.replace(old,new,1)
    applied.append((old,new))
restored=s
for old,new in reversed(applied):
    restored=restored.replace(new,old,1)
assert restored==before,'Unrelated archive changes'
def literal(name,html):
    m=re.search(r'^const '+re.escape(name)+r'=(.*);$',html,re.M)
    assert m,name
    return json.loads(m.group(1))
catalog=literal('catalogo',s)
ids=[line.split('|')[0] for line in catalog.splitlines() if line]
assert len(ids)==len(set(ids)) and len(ids)>=157,'Duplicate or missing productions'
sections=literal('sections',s)
chron=literal('chronoGroups',s)
roster=literal('characterRoster',s)
assert sorted(ids)==sorted(x for sec in sections for x in sec[4])
assert sorted(ids)==sorted(x for group in chron for x in group['ids'])
assert set(roster)==set(ids)
assert sum(map(len,roster.values()))>=2448
for name in ['catalogo','sections','chronoGroups','characterRoster','photoOverrides26','reviewedEntityPhotos']:
    assert literal(name,before)==literal(name,s),name
for base in ['marvel-italia-fans-visti-v1','marvel-italia-fans-episodes-v1','marvel-atlas-personal-v1','marvel-atlas-watch-route-v1']:
    assert "window.MIFProgress.key('"+base+"')" in s
assert 'https://placidochatgpt-svg.github.io/marvel-news/' not in s
with tempfile.TemporaryDirectory() as tmp:
    for i,m in enumerate(re.finditer(r'<script\b([^>]*)>([\s\S]*?)</script>',s,re.I)):
        if 'application/json' in m[1] or 'application/ld+json' in m[1] or not m[2].strip():continue
        js=Path(tmp)/f'script-{i}.js'
        js.write_text(m[2],encoding='utf-8')
        subprocess.run(['node','--check',str(js)],check=True)
p.write_text(s,encoding='utf-8')
print(f'PASS: {len(ids)} productions; {sum(map(len,roster.values()))} character appearances; timeline and chronological references complete; protected content unchanged.')
print('Photo reference records:',len(literal('photoOverrides26',s)),len(literal('reviewedEntityPhotos',s)))
print('Photo availability and visual identity require separate browser verification.')
