#!/usr/bin/env python3
"""Build public/index.html, public/data/slice-manifest.json and public/sw.js from public/data/chronology.json (Gifts). Static, no-JS first; the page also stands alone on the GitHub Pages fallback."""
import json, html, pathlib, sys, hashlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
D = json.load(open(ROOT / 'public' / 'data' / 'chronology.json', encoding='utf-8'))
E = lambda s: html.escape(str(s or ''), quote=True)
HOLD = D['holders']; ROWS = sorted(D['rows'], key=lambda r: r['sort'])
CAT = 'https://bucklerfamily.estate/catalogue/?id='
GIFT = {'recorded': ('g-rec', '●', 'Gift (recorded)'), 'noprice': ('g-np', '◐', 'No price stated'),
        'unchecked': ('g-un', '○', 'Consideration not checked'), 'none': ('g-no', '–', 'No transfer on the record')}
def parcel_tags(p):
    t = []
    for k in ('A1', 'A2', 'A', 'B', 'C'):
        if (' ' + p.replace(',', ' ').replace('(', ' ') + ' ').find(' ' + k + ' ') >= 0 or p.startswith(k + ' ') or p == k: t.append(k)
    return ' '.join(sorted(set(t))) or 'other'
def row(r, i):
    band = [h for h in r.get('band', []) if h in HOLD]
    inb = bool(band)
    cols = [HOLD[h]['colour'] for h in band] or ['#888']
    rib = cols[0] if len(cols) == 1 else 'linear-gradient(180deg,' + ','.join(cols) + ')'
    g = r.get('gift')
    gh = ''
    if g in GIFT:
        c, sym, lab = GIFT[g]
        gh = f'<p class="gift {c}"><span class="gm" aria-hidden="true">{sym}</span> <strong>{lab}.</strong> {E(r.get("gift_note"))}</p>'
    elif r.get('gift_note'):
        gh = f'<p class="gift g-na">{E(r["gift_note"])}</p>'
    src = ' · '.join(f'<a href="{CAT}{E(s)}">{E(s)}</a>' for s in r['src'])
    ext = ' · '.join(f'<a href="{E(x["url"])}">{E(x["label"])}</a>' if x.get('url') else E(x['label']) for x in r.get('ext_sources', []))
    if ext: src = (src + ' · ' if src else '') + ext
    chips = ''.join(f'<span class="chip" style="--c:{HOLD[h]["colour"]}">{E(HOLD[h]["name"])}</span>' for h in band)
    cls = 'ev in' if inb else 'ev out'
    if g in ('recorded', 'noprice', 'unchecked'): cls += ' isgift-' + g
    return (f'<li class="{cls}" id="r{i+1}" data-parcels="{parcel_tags(r["parcels"])}" data-gift="{E(r.get("gift") or "")}" data-kind="{E(r.get("kind") or "")}" data-to="{E(r.get("to") or "")}" style="--rib:{rib}">'
            f'<div class="when">{E(r["date"])}</div><p class="what">{E(r["event"])}</p>'
            f'<div class="tc"><div><span class="lab">Title (freeholder)</span>{E(r["title"])}</div>'
            f'<div><span class="lab">Custody (tenant / occupier)</span>{E(r["custody"])}</div></div>'
            f'<p class="par"><span class="lab">Parcel</span> {E(r["parcels"])}</p>{gh}'
            + (f'<p class="chips">{chips}</p>' if chips else '') +
            f'<p class="src"><span class="lab">Our records</span> {src} <span class="seen">— {E(r["seen"])}</span></p></li>')
n = len(ROWS); cnt = {k: sum(1 for r in ROWS if r.get('gift') == k) for k in GIFT}
CAT_IDS = sorted({x for r in ROWS for x in r['src']})
REVIEWED = D.get('reviewed_as_of', 'not stated')
legend = ''.join(f'<span class="chip" style="--c:{v["colour"]}">{E(v["name"])}</span>' for v in HOLD.values())
nc = ''.join(f'<li>{E(x)}</li>' for x in D['not_checked'])
log = ''.join(f'<tr><td>{E(c["version"])}</td><td>{E(c["date"])}</td><td>{E(c["editor"])}</td><td>{E(c["change"])}</td></tr>' for c in D['changelog'])
import collections as _c
KIND = _c.Counter(r.get('kind') for r in ROWS)
TO = _c.Counter(r['to'] for r in ROWS if r.get('to'))
ACRES = sum(r.get('acres', 0) for r in ROWS)
TILES = [
 ('recorded', cnt['recorded'], 'recorded gifts & estates', 'gift', 'recorded'),
 ('estate', KIND['estate-death'], 'estates left on death', 'kind', 'estate-death'),
 ('noprice', cnt['noprice'], 'no price stated', 'gift', 'noprice'),
 ('unchecked', cnt['unchecked'], 'price not checked', 'gift', 'unchecked'),
 ('acres', f"{ACRES:g}", 'acres gifted, known', 'acres', ''),
 ('rows', n, 'dated rows', 'all', ''),
 ('notchecked', len(D['not_checked']), 'not-checked items', 'notchecked', ''),
 ('records', len(CAT_IDS), 'catalogue records linked', 'all', ''),
]
def _pct(num):
    try: return max(4,min(100,round(100*float(num)/max(n,1))))
    except Exception: return 100
tiles = ''.join(f'<button class="tile t-{k}" data-sel="{sel}" data-val="{E(v)}" style="--p:{_pct(num)}"><span class="ring"><b>{num}</b></span><span>{lab}</span></button>' for k, num, lab, sel, v in TILES)
def bars(counter, sel):
    mx = max(counter.values()) if counter else 1
    return ''.join(f'<button class="bar" data-sel="{sel}" data-val="{E(k)}"><span class="bl">{E(k)}</span><span class="bt"><i style="width:{round(100*v/mx)}%"></i></span><b>{v}</b></button>' for k, v in counter.most_common())
kindbars = bars(_c.Counter({'Gift': KIND['gift'], 'Estate on death': KIND['estate-death'], 'Price not checked': KIND['unchecked'], 'Sale': KIND['sale']}), 'kindlabel')
tobars = bars(TO, 'to')

page = f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="app-version" content="{E(D['version'])}">
<title>Gifts · title and custody of Parcels A, B and C, c.1570 onwards · Great House, Cedwyn Estate</title>
<meta name="description" content="Dashboard and chronology, c.1570 onwards, of land gifted, estates left on death, and the known title chain and custody of Parcels A, B and C at Tŷ Mawr (Great House), Llandough, with every recorded gift and every transfer whose price we have not seen marked, each linked to its record.">
<link rel="canonical" href="https://bucklerfamily.estate/gifts/">
<meta property="og:title" content="Gifts · Parcels A, B and C, c.1570 onwards">
<meta property="og:description" content="Who held the title and who held the land, side by side, with the recorded gifts marked.">
<meta property="og:url" content="https://bucklerfamily.estate/gifts/">
<link rel="alternate" type="application/json" href="data/chronology.json" title="Chronology (data)">
<script>window.__cedwynLP="/gifts/";if(location.hostname==="bucklerfamily.estate"){{var b=document.createElement("script");b.src="/_cedwyn/ghf/ghf-boot.js?v=2.1.30";document.head.appendChild(b);}}</script>
<meta name="theme-color" content="#f7f5ef" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#16161d" media="(prefers-color-scheme: dark)">
<style>
:root{{--bg:#f7f5ef;--fg:#1d1d24;--mut:#5d5d6b;--card:#fff;--line:#d9d5c8;--acc:#7a3b12;--gold:#b8860b;--goldbg:#fff4d6;--box:#fff8e6;--boxl:#d9a441}}
@media (prefers-color-scheme:dark){{:root{{--bg:#16161d;--fg:#e9e9f0;--mut:#a3a3b5;--card:#1f1f29;--line:#33333f;--acc:#f0b27a;--gold:#e7b84a;--goldbg:#2e2614;--box:#2a2416;--boxl:#b8862b}}}}
*{{box-sizing:border-box}}html{{-webkit-text-size-adjust:100%}}
body{{margin:0;font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;background:var(--bg);color:var(--fg);overflow-wrap:anywhere}}
a{{color:var(--acc)}}main{{max-width:52rem;margin:0 auto;padding:16px}}
h1{{font-size:1.5rem;line-height:1.25;margin:.2em 0 .3em}}h2{{font-size:1.08rem;margin:1.6em 0 .5em}}
.lede{{font-size:1.02rem;margin:.2em 0 .8em}}.muted,.seen{{color:var(--mut);font-size:14px}}
.key{{display:flex;flex-wrap:wrap;gap:6px 14px;margin:8px 0;font-size:14px;padding:0;list-style:none}}
.stats{{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin:12px 0}}@media(min-width:560px){{.stats{{grid-template-columns:repeat(4,1fr)}}}}
.stat{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px 10px}}.stat b{{display:block;font-size:1.3rem}}
.ctl{{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0}}.ctl button{{font:inherit;font-size:14px;padding:5px 12px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--fg);cursor:pointer}}
.ctl button[aria-pressed=true]{{background:var(--acc);color:var(--bg);border-color:var(--acc)}}
ol.chron{{list-style:none;margin:0;padding:0}}
.ev{{position:relative;padding:10px 12px 10px 20px;background:var(--card)}}
.ev::before{{content:"";position:absolute;left:0;top:0;bottom:0;width:8px;background:var(--rib)}}
.ev.in{{border-left:0;border-right:1px solid var(--line)}}
.ev.in:first-child,.ev.out+.ev.in{{border-top:1px solid var(--line);border-radius:10px 10px 0 0}}
.ev.in:has(+.ev.out),.ev.in:last-child{{border-bottom:1px solid var(--line);border-radius:0 0 10px 10px;margin-bottom:10px}}
.ev.out{{border:1px solid var(--line);border-radius:10px;margin:10px 0}}.ev.out::before{{border-radius:10px 0 0 10px}}
.when{{font-weight:700;color:var(--acc);font-size:15px}}.what{{margin:2px 0 6px}}
.tc{{display:grid;grid-template-columns:1fr 1fr;gap:0;margin:4px 0;font-size:15px}}
.tc>div{{padding:6px 8px 6px 0}}.tc>div+div{{padding-left:8px}}
.lab{{display:block;font-size:12px;letter-spacing:.04em;text-transform:uppercase;color:var(--mut)}}
.par .lab,.src .lab{{display:inline;margin-right:4px}}.par,.src{{margin:4px 0;font-size:14px}}
.gift{{margin:6px 0;padding:6px 8px;border-radius:8px;font-size:14px}}.gm{{font-size:16px}}
.g-rec{{background:var(--goldbg);border:2px solid var(--gold)}}.g-rec .gm{{color:var(--gold)}}
.g-np{{background:var(--box);border:1px dashed var(--boxl)}}.g-un{{border:1px dashed var(--line)}}.g-no,.g-na{{color:var(--mut)}}
.ev.isgift-recorded{{box-shadow:inset 0 0 0 2px var(--gold)}}
.chips{{display:flex;flex-wrap:wrap;gap:4px;margin:6px 0 2px}}.chip{{font-size:12px;padding:1px 8px;border-radius:999px;border:1px solid var(--c);color:var(--fg);background:color-mix(in srgb,var(--c) 14%,transparent)}}
.interp{{background:var(--box);border-left:4px solid var(--boxl);padding:10px 12px;border-radius:6px}}
table{{border-collapse:collapse;width:100%;font-size:13px}}td,th{{border-bottom:1px solid var(--line);padding:5px 6px;text-align:left;vertical-align:top}}
[hidden]{{display:none!important}}
@media(max-width:330px){{.tc{{grid-template-columns:1fr}}.tc>div+div{{padding-left:0}}}}
.ctl input{{font:inherit;font-size:14px;padding:5px 12px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--fg);min-width:min(16rem,100%)}}
:focus-visible{{outline:3px solid var(--acc);outline-offset:2px}}.ev:target{{box-shadow:inset 0 0 0 3px var(--acc)}}
@media print{{.ctl,.key,.dash,#infoBtn{{display:none}}body{{background:#fff}}.ev{{break-inside:avoid}}}}
.dash{{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin:12px 0}}@media(min-width:560px){{.dash{{grid-template-columns:repeat(4,1fr)}}}}
.tile{{font:inherit;text-align:left;cursor:pointer;color:var(--fg);border:1px solid var(--line);border-radius:14px;padding:12px;background:linear-gradient(160deg,color-mix(in srgb,var(--card) 82%,#fff),var(--card));box-shadow:inset 0 1px 0 color-mix(in srgb,#fff 55%,transparent),0 2px 8px var(--line)}}
.tile{{display:flex;flex-direction:column;align-items:center;gap:6px;text-align:center}}
.ring{{width:84px;height:84px;border-radius:50%;display:grid;place-items:center;background:conic-gradient(var(--gold) calc(var(--p)*1%),color-mix(in srgb,var(--line) 60%,transparent) 0);box-shadow:inset 0 2px 6px rgb(0 0 0/.18),0 2px 8px var(--line)}}
.ring b{{width:64px;height:64px;border-radius:50%;display:grid;place-items:center;background:linear-gradient(160deg,color-mix(in srgb,var(--card) 80%,#fff),var(--card));font-size:1.45rem;line-height:1}}
.tile>span:last-child{{font-size:13px;color:var(--mut)}}
.dash{{grid-template-columns:repeat(2,1fr)}}@media(min-width:560px){{.dash{{grid-template-columns:repeat(4,1fr)}}}}
h1{{text-align:center}}
.t-recorded{{border:2px solid var(--gold);background:linear-gradient(160deg,var(--goldbg),var(--card))}}
.bars{{display:grid;gap:6px;margin:8px 0 14px}}@media(min-width:560px){{.bars{{grid-template-columns:1fr 1fr}}}}
.bar{{font:inherit;cursor:pointer;color:var(--fg);display:grid;grid-template-columns:minmax(7rem,40%) 1fr 2rem;align-items:center;gap:8px;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:7px 10px;text-align:left}}
.bl{{font-size:13px}}.bt{{height:12px;border-radius:99px;background:color-mix(in srgb,var(--line) 55%,transparent);overflow:hidden}}
.bt i{{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,var(--gold),var(--acc))}}
#infoBtn{{float:right;font:inherit;width:2.2rem;height:2.2rem;border-radius:50%;border:1px solid var(--line);background:var(--card);color:var(--acc);cursor:pointer;font-weight:700}}
dialog{{max-width:min(42rem,92vw);max-height:86vh;overflow:auto;border:1px solid var(--line);border-radius:16px;background:var(--bg);color:var(--fg);padding:18px}}
dialog::backdrop{{background:rgb(0 0 0/.45)}}dialog .ev{{margin:8px 0;border:1px solid var(--line);border-radius:10px}}
.dclose{{float:right;font:inherit;cursor:pointer;border:1px solid var(--line);border-radius:99px;background:var(--card);color:var(--fg);padding:4px 12px}}
</style>
</head>
<body>
<main id="top">
<button id="infoBtn" aria-label="What this page is and does" title="What this page is and does">i</button><h1>Gifts</h1>
<div class="dash">{tiles}</div>
<h2>By kind</h2><div class="bars">{kindbars}</div>
<h2>Who it went to</h2><div class="bars">{tobars}</div>
<div class="bars"><button class="bar" data-sel="interp" data-val=""><span class="bl">Interpretation</span><span class="bt"><i style="width:100%"></i></span><b>›</b></button><button class="bar" data-sel="notchecked" data-val=""><span class="bl">Not checked</span><span class="bt"><i style="width:{round(100*len(D['not_checked'])/max(n,1))}%"></i></span><b>{len(D['not_checked'])}</b></button></div>
<div hidden>
<div class="ctl" id="ctl"><input id="q" type="search" placeholder="Search rows, holders, records" aria-label="Search rows"><span class="muted" id="shown" aria-live="polite"></span></div>
<ol class="chron" id="chron">
{''.join(row(r, i) for i, r in enumerate(ROWS))}
</ol>
<div class="interp" id="interp"><p>{E(D['interpretation'])}</p></div>
<ul id="ncList">{nc}</ul>
<div id="about"><p>Every gift of land in this story, counted: transfers recorded as gifts, estates left on death to Bute, Cardiff Corporation and others, transfers with no price stated, and transfers whose price we have not seen. Tap a gauge or bar for its rows. A lead is labelled a lead; only what a record proves is counted as a gift.</p><p>Parcels: A = the house parcel (A1 the north woods, A2 the house and garden); B = the meadow; C = the green (village green VG41). Title and custody of Parcels A, B and C at Tŷ Mawr (Great House), Llandough, c.1570 onwards.</p><p>Reviewed as at {E(REVIEWED)}. Version {E(D['version'])}.</p><p>Each record link opens our own catalogue entry. The chronology as data: <a href="data/chronology.json">data/chronology.json</a>; the catalogue slice manifest, listing every linked record ID: <a href="data/slice-manifest.json">data/slice-manifest.json</a>. Fallback copy: <a href="{E(D.get('fallback',{}).get('github_pages_url',''))}">GitHub Pages mirror</a> ({E(D.get('fallback',{}).get('status',''))}) Interpretation is our reading of the evidence, not findings of any court or authority.</p><table><thead><tr><th>Version</th><th>Date (UTC)</th><th>Editor</th><th>Change</th></tr></thead><tbody>{log}</tbody></table><p class="muted">Version {E(D['version'])} is free to read.</p></div>
</div>
</main>
<script>
(function(){{var c=document.getElementById('ctl');if(!c)return;var p='all',g=false,li=[].slice.call(document.querySelectorAll('#chron>li'));
function run(){{var q=(document.getElementById('q').value||'').toLowerCase();var shown=0;li.forEach(function(e){{var tags=(e.getAttribute('data-parcels')||'').split(' ');var okp=p==='all'||tags.indexOf(p)>=0||(p==='A'&&(tags.indexOf('A1')>=0||tags.indexOf('A2')>=0));var okg=!g||/isgift-/.test(e.className);var okq=!q||e.textContent.toLowerCase().indexOf(q)>=0;e.hidden=!(okp&&okg&&okq);if(!e.hidden)shown++;}});document.getElementById('shown').textContent=shown+' of '+li.length+' rows shown';}}
document.getElementById('q').addEventListener('input',run);run();c.addEventListener('click',function(ev){{var b=ev.target.closest('button');if(!b)return;if(b.dataset.g){{g=!g;b.setAttribute('aria-pressed',g);}}else{{p=b.dataset.p;[].forEach.call(c.querySelectorAll('button[data-p]'),function(x){{x.setAttribute('aria-pressed',x===b);}});}}run();}});}})();
</script>
<dialog id="modal"><button class="dclose" id="dclose">Close</button><h2 id="mtitle"></h2><div id="mbody"></div></dialog>
<script>
(function(){{var dlg=document.getElementById('modal'),mt=document.getElementById('mtitle'),mb=document.getElementById('mbody');
var rows=[].slice.call(document.querySelectorAll('#chron>li'));
var KINDL={{'Gift':'gift','Estate on death':'estate-death','Price not checked':'unchecked','Sale':'sale'}};
function open(title,list,html){{mt.textContent=title;mb.innerHTML=html||'';if(list){{var ol=document.createElement('ol');ol.className='chron';
list.forEach(function(r){{var c=r.cloneNode(true);c.removeAttribute('id');ol.appendChild(c);}});mb.appendChild(ol);
if(!list.length)mb.innerHTML='<p>No rows.</p>';}}if(dlg.showModal)dlg.showModal();}}
document.getElementById('dclose').addEventListener('click',function(){{dlg.close();}});
dlg.addEventListener('click',function(e){{if(e.target===dlg)dlg.close();}});
document.getElementById('infoBtn').addEventListener('click',function(){{open('What Gifts is',null,
'<p>Every gift of land in this story, counted: transfers recorded as gifts, estates left on death to Bute, Cardiff Corporation and others, transfers with no price stated, and transfers whose price we have not seen.</p><p>Under the dashboard is the full chronology, c.1570 onwards: who held the title and who held the land, side by side, each row linked to its record. A lead is labelled a lead; only what a record proves is counted as a gift.</p>');}});
document.querySelectorAll('[data-sel]').forEach(function(el){{el.addEventListener('click',function(){{
var sel=el.dataset.sel,val=el.dataset.val,label=el.textContent.replace(/\s+/g,' ').trim();
if(sel==='notchecked'){{open('Not checked',null,document.getElementById('ncList').outerHTML);return;}}
if(sel==='interp'){{open('Interpretation',null,document.getElementById('interp').outerHTML);return;}}
var list=rows.filter(function(r){{
 if(sel==='all')return true;
 if(sel==='acres')return r.dataset.gift==='recorded';
 if(sel==='gift')return r.dataset.gift===val;
 if(sel==='kind')return r.dataset.kind===val;
 if(sel==='kindlabel')return r.dataset.kind===KINDL[val];
 if(sel==='to')return r.dataset.to===val;
 return true;}});
open(label,list);}});}});}})();
</script>
<script>if("serviceWorker" in navigator){{navigator.serviceWorker.register("sw.js").catch(function(){{}});}}</script>
</body>
</html>
"""
out = ROOT / 'public' / 'index.html'
out.write_text(page, encoding='utf-8'); print('wrote', out, len(page))

raw = (ROOT / 'public' / 'data' / 'chronology.json').read_bytes()
manifest = {
 'app': D['app'], 'version': D['version'], 'reviewed_as_of': REVIEWED,
 'central_database': D.get('catalogue_slice', {}).get('central_database'),
 'slice_file': 'data/chronology.json', 'slice_sha256': hashlib.sha256(raw).hexdigest(),
 'rows': n, 'gift_counts': cnt, 'kind_counts': {k: v for k, v in KIND.items() if k}, 'recipients': dict(TO), 'acres_gifted_known': ACRES, 'not_checked_items': len(D['not_checked']),
 'catalogue_record_ids': CAT_IDS, 'catalogue_records_linked': len(CAT_IDS),
 'holders': sorted(HOLD), 'fallback': D.get('fallback'),
 'reconstruction': 'This slice holds only what pertains to Gifts. The union of every webapp slice manifest lists the catalogue record IDs each webapp draws from the centre, so the centre can be reconstructed from the slices if it is ever lost; record text itself stays in the central catalogue, not duplicated here.',
}
# Dual-DB federation (additive, flag off by default): Kissed Frogs quarantine slice beside catalogue slice.
kf = {'app': D['app'], 'version': D['version'], 'source_db': 'kissed_frogs', 'record_status': 'kissed-frogs-quarantine',
 'dual_db_flag': D.get('dual_db', {}).get('flag', 'off'), 'records': [], 'record_ids': [], 'records_linked': 0,
 'note': 'Quarantine slice: records outside Parcel A/B/A1/C root-title scope. Empty until centre schema parity + backfill; status explicit, never silently mixed with catalogue evidence. Dedupe by record ID, catalogue wins.'}
(ROOT / 'public' / 'data' / 'slice.kissed-frogs.json').write_text(json.dumps(kf, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
manifest['dual_db'] = {'flag': kf['dual_db_flag'], 'catalogue_records': len(CAT_IDS), 'kissed_frogs_records': 0,
 'deduped': 0, 'union_records': len(CAT_IDS), 'reconciliation': 'catalogue + quarantine - deduped = union',
 'source_db_values': ['catalogue', 'kissed_frogs'], 'kissed_frogs_slice': 'data/slice.kissed-frogs.json'}
mp = ROOT / 'public' / 'data' / 'slice-manifest.json'
mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8'); print('wrote', mp)
sw = 'const CACHE="gifts-' + D['version'] + '";const CORE=["./","index.html","data/chronology.json","data/slice-manifest.json"];\n'
sw += 'self.addEventListener("install",e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});\n'
sw += 'self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});\n'
sw += 'self.addEventListener("fetch",e=>{if(e.request.method!=="GET")return;e.respondWith(fetch(e.request).then(r=>{const copy=r.clone();caches.open(CACHE).then(c=>c.put(e.request,copy));return r}).catch(()=>caches.match(e.request)))});\n'
(ROOT / 'public' / 'sw.js').write_text(sw, encoding='utf-8'); print('wrote sw.js')
