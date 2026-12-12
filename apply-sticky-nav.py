from pathlib import Path
import re
p=Path("index.html")
s=p.read_text(encoding="utf-8")
marker='<style id="mif-sticky-tva-v1">'
if marker in s:
    print("Already applied")
    raise SystemExit(0)
def replace_once(old,new):
    global s
    assert s.count(old)==1, (old[:120],s.count(old))
    s=s.replace(old,new,1)
css="""<style id="mif-sticky-tva-v1">
:root{--mif-brand-height:46px;--mif-menu-height:55px;--mif-tools-height:65px;--mif-sticky-height:calc(var(--mif-menu-height) + var(--mif-tools-height))}
html{scroll-padding-top:calc(var(--mif-sticky-height) + 10px)}
#mif-global-tva{position:sticky;top:calc(0px - var(--mif-brand-height));z-index:90;background:#10131a;box-shadow:0 6px 16px #0005}
#mif-global-tva .mif-global-menu{background:#171820}
body>header{top:var(--mif-menu-height);z-index:10}
.sidebar{top:calc(var(--mif-sticky-height) + 12px);max-height:calc(100vh - var(--mif-sticky-height) - 24px)}
#timeline .card,#timeline .card[data-secondary].is-compact,#timeline .card:not(.is-compact),.section,.saga,#mission-control,#multiverse-map{scroll-margin-top:8px}
.tva-news-link[hidden]{display:none!important}
@media(max-width:700px){:root{--mif-brand-height:42px;--mif-menu-height:44px;--mif-tools-height:76px}#mif-global-tva{padding:0 6px}#mif-global-tva .mif-global-menu{grid-template-columns:minmax(0,2fr) minmax(40px,.8fr) minmax(0,3fr);overflow:visible}#mif-global-tva .mif-global-group{min-width:0}#mif-global-tva .mif-global-menu a,#mif-global-tva .mif-global-menu span{flex:1 1 0;min-width:0;min-height:44px;padding:5px 2px;font-size:9px;letter-spacing:0;line-height:1.15}#mif-global-tva .mif-global-menu small{font-size:7px}#mif-global-tva .mif-global-home svg{width:14px;height:14px}}
</style>"""
js="""<script id="mif-sticky-tva-measure">
(function(){
 const nav=document.getElementById('mif-global-tva'),brand=nav.querySelector('.mif-global-top'),menu=nav.querySelector('.mif-global-menu'),tools=document.querySelector('body>header'),root=document.documentElement;
 const size=()=>{root.style.setProperty('--mif-brand-height',Math.ceil(brand.getBoundingClientRect().height)+'px');root.style.setProperty('--mif-menu-height',Math.ceil(menu.getBoundingClientRect().height)+'px');root.style.setProperty('--mif-tools-height',Math.ceil(tools.getBoundingClientRect().height)+'px')};
 size();window.addEventListener('resize',size);if(window.ResizeObserver){const ro=new ResizeObserver(size);[brand,menu,tools].forEach(el=>ro.observe(el));}
})();
</script>"""
replace_once('</head>',css+'</head>')
replace_once('</body>',js+'</body>')
old='<div class="tva-news-link"><a target="_blank" rel="noopener noreferrer" href="${e(tvaNewsUrl(id,title))}">📰 Notizie su questa produzione ↗</a></div>'
new='${tvaUpcomingNewsHTML(id,title)}'
replace_once(old,new)
anchor="function timelineReleaseClock(id){const x=releaseById.get(id);return x?releaseClockHTML(x,'timeline'):'';}"
helper="""function tvaNewsIsUpcoming(id,now=Date.now()){const x=releaseById.get(id);if(!x)return false;const st=releaseState(x,now);return !st.past&&st.kind!=='today';}
function tvaUpcomingNewsHTML(id,title){return tvaNewsIsUpcoming(id)?`<div class="tva-news-link" data-news-release="${e(id)}"><a target="_blank" rel="noopener noreferrer" href="${e(tvaNewsUrl(id,title))}">📰 Notizie su questa produzione ↗</a></div>`:'';}"""
replace_once(anchor,anchor+'\n'+helper)
anchor2="if(el.classList.contains('release-clock-timeline'))el.hidden=st.past;}"
replace_once(anchor2,anchor2+"\n for(const el of document.querySelectorAll('[data-news-release]'))el.hidden=!tvaNewsIsUpcoming(el.dataset.newsRelease,now);")
replace_once("const top=(header?.getBoundingClientRect().height||60)+16;","const top=(header?.getBoundingClientRect().bottom||60)+16;")
assert s.count(marker)==1 and s.count("function tvaNewsIsUpcoming")==1
assert s.count('data-news-release="')==1
p.write_text(s,encoding="utf-8")
# Execute original calendar functions and the new filter in isolation.
start=s.index("const releaseCalendar=[")
end=s.index("function releaseClockHTML",start)
fn=re.search(r"function tvaNewsIsUpcoming\(id,now=Date.now\(\)\)\{[^\n]+\}",s).group()
Path('/tmp/tva-release-test.js').write_text(s[start:end]+"\n"+fn+"""
const assert=require('node:assert/strict');
const now=Date.parse('2026-12-12T12:00:00Z');
assert.equal(tvaNewsIsUpcoming('cap',now),false);
assert.equal(tvaNewsIsUpcoming('brand',now),false);
assert.equal(tvaNewsIsUpcoming('doom',now),true);
assert.equal(tvaNewsIsUpcoming('doom',Date.parse('2026-12-16T12:00:00Z')),false);
assert.equal(tvaNewsIsUpcoming('secretwars',now),true);
assert.equal(tvaNewsIsUpcoming('born3',now),true);
assert.equal(tvaNewsIsUpcoming('born3',Date.parse('2027-04-01T12:00:00Z')),false);
console.log('Release filter: 7/7 PASS');
""",encoding="utf-8")
print("Mobile/desktop sticky navigation and upcoming-only links applied")
