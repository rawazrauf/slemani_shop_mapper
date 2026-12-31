"""python3 tests/shops_page.py: The shops page of section 198 against a fake OSM: old ticks, types, floors, other photos, two uploads, login.
Needs Leaflet 1.9.4 in /tmp/leaf/package (npm pack leaflet@1.9.4). Pictures go to /tmp."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import json,re,subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(["python3","-m","http.server","8769","-d",ROOT+"/shop_mapper"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
els=[e for e in json.load(open(ROOT+'/data/s198/osm_now.json')) if not (e['type']=='node' and 'check_date' in (e.get('tags') or {}))]   # as it was before the 68 shops went up
nodes={e['id']:e for e in els if e['type']=='node'}; up=[]; errs=[]
def osm(r):
    u,m=r.request.url,r.request.method
    J=lambda o:r.fulfill(json=o,headers={'access-control-allow-origin':'*'})
    T=lambda t:r.fulfill(body=t,headers={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*'})
    if m=='OPTIONS': return T('')
    if 'map.json' in u: return J({'elements':els})
    if 'ways.json' in u: return J({'elements':[]})
    if re.search(r'/node/\d+\.json',u): return r.fulfill(status=410,headers={'access-control-allow-origin':'*'})   # an older point that isn't in the box: deleted
    if 'changeset/create' in u: up.append(('cs',r.request.post_data)); return T('999')
    if '/upload' in u:
        b=r.request.post_data; up.append(('up',b))
        return T('<diffResult>'+''.join(f'<node old_id="{i}" new_id="{10**10-int(i)}" new_version="1"/>' for i in re.findall(r'<node id="(-\d+)"',b))+'</diffResult>')
    return T('')
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2)
    c.route(re.compile(r'https://api\.openstreetmap\.org/.*'),osm)
    c.route(re.compile(r'.*leaflet\.(js|css)$'),lambda r:r.fulfill(path='/tmp/leaf/package/dist/'+r.request.url.split('/')[-1]))
    c.route(re.compile(r'.*(mapillary|virtualearth)\.(com|net)/.*'),lambda r:r.abort())
    g=c.new_page(); g.on('pageerror',lambda e:errs.append(str(e)))
    g.goto('http://localhost:8769/shops.html?s=s198'); g.wait_for_timeout(2000)
    g.screenshot(path='/tmp/a.png')
    n=g.evaluate('S.findIndex(s=>s.id=="s198_R27")'); g.evaluate(f'go({n})'); g.wait_for_timeout(500); g.screenshot(path='/tmp/b.png',full_page=True)
    print(g.evaluate('S.map(s=>state(s)).reduce((a,k)=>(a[k]=(a[k]||0)+1,a),{})'), g.evaluate('document.documentElement.scrollWidth'))
    ok=lambda n,c:print('ok  ' if c else 'FAIL',n)
    # ticks from the old page: strings only, no "more"
    g.evaluate("""()=>{const o={};S.slice(0,8).forEach(s=>o[s.id]={v:'q',held:''});o[S[0].id].tag='shop=car';localStorage.setItem('ssm_shops_s198',JSON.stringify(o))}"""); g.reload(); g.wait_for_timeout(1500)
    ok('old ticks kept', g.inner_text('#bUp')=='Upload 8' and g.evaluate('tagsOf(S[0]).shop')=='car')
    print('not in the list:',g.evaluate('S.filter(s=>typeOf(cur(s).tag)<0).map(s=>cur(s).tag)'), 'types',g.evaluate('TYPES.length'))
    print('changed tags:',g.evaluate('S.filter(s=>cur(s).tag!==s.tag).map(s=>s.name+": "+cur(s).tag)'))
    g.evaluate('go(8)'); g.wait_for_timeout(300); ok('AHMAD detailing', g.eval_on_selector('#fType','e=>e.selectedOptions[0].text')=='Car detailing (polish, film)' and 'phone=+964 770 853 9697;+964 750 124 4448' in g.inner_text('#pre') and 'service:vehicle:detailing=yes' in g.inner_text('#pre')); g.screenshot(path='/tmp/b.png',full_page=True)
    g.select_option('#fType',label='Car parts'); ok('car parts', 'shop=car_parts' in g.inner_text('#pre') and 'shop=yes' not in g.inner_text('#pre'))
    g.select_option('#fType',label='Döner and pizza (fast food)'); ok('several tags', 'amenity=fast_food\ncuisine=kebab;pizza' in g.inner_text('#pre'))
    g.click('#lv button:text-is("1")'); ok('floor', 'level=1' in g.inner_text('#pre') and g.inner_text('#lv .on')=='1'); g.click('#lv button:text-is("0")')
    g.fill('[data-k=more]','opening_hours=24/7\nwebsite=https://x.iq/?a=b'); ok('more tags','opening_hours=24/7' in g.inner_text('#pre') and 'website=https://x.iq/?a=b' in g.inner_text('#pre'))
    g.select_option('#fType',label='Other tag…'); g.click('#bOk'); ok('empty type refused', g.inner_text('#pick option:checked').find('9.')>=0 and 'Choose a type' in g.inner_text('#toast'))
    g.fill('[data-k=tag]','shop=car_repair'); g.click('#bOk'); ok('ticked, next', g.inner_text('#bUp')=='Upload 9'); g.evaluate('go(8)'); ok('typed tag is found in the list', g.eval_on_selector('#fType','e=>e.selectedOptions[0].text')=='Car repair' and not g.is_visible('#oRow'))
    # photos
    g.evaluate('go(11)'); g.click('button:text("Other photos")'); g.wait_for_timeout(300); print('days',g.inner_text('#vDay').replace('\n',', ')[:400]); src=lambda: g.get_attribute('#pics iframe','src')
    a=src(); g.click('[aria-label="Next photo"]'); ok('next photo', src()!=a); g.select_option('#vDay',index=0); day0=g.eval_on_selector('#vDay','e=>e.selectedOptions[0].text'); g.screenshot(path='/tmp/d.png'); g.click('#vUse')
    ok('photo and newer date '+day0, g.evaluate('tagsOf(S[11]).mapillary') in src() and g.evaluate('tagsOf(S[11]).check_date')>='2026-11-07' and g.evaluate('state(S[11])')!='q')
    d1=g.evaluate('tagsOf(S[11]).check_date'); g.fill('#fPic','https://www.mapillary.com/app/?pKey=900831429240601&focus=photo'); g.press('#fPic','Tab'); ok('pasted link, date stays the newest', 'mapillary=900831429240601' in g.inner_text('#pre') and g.evaluate('tagsOf(S[11]).check_date')==d1)
    g.fill('#fPic','hello'); g.press('#fPic','Tab'); ok('nonsense refused','mapillary=900831429240601' in g.inner_text('#pre') and g.input_value('#fPic')=='900831429240601')
    g.fill('#fSeen','2026-12-20'); ok('last seen by hand','check_date=2026-12-20' in g.inner_text('#pre')); g.fill('#fPic',''); g.press('#fPic','Tab'); ok('empty goes back to ours', g.evaluate('tagsOf(S[11]).mapillary==S[11].mapillary'))
    g.set_viewport_size({'width':1180,'height':820}); g.wait_for_timeout(300); g.screenshot(path='/tmp/c.png'); g.set_viewport_size({'width':390,'height':844}); print('width',g.evaluate('document.documentElement.scrollWidth'))
    # tick everything, upload in two goes
    g.evaluate('localStorage.setItem("ssm_osm_token",JSON.stringify("fake")); S.forEach(s=>set(s,{v:"q"})); draw()')
    for k in range(3):
        if g.is_disabled('#bUp'): break
        g.click('#bUp'); g.wait_for_timeout(2500); print(g.inner_text('#dlg')[:120].replace('\n',' | '))
        if g.is_visible('#dok'): g.click('#dok'); g.wait_for_timeout(2500)
        else: g.click('#dx'); break
    print(g.evaluate('S.filter(s=>cur(s).held).map(s=>s.id+": "+cur(s).held)'))
    print(g.inner_text('#prog'))
x=[d for k,d in up if k=='up']; print([(len(re.findall('<node id="-',d)),len(re.findall('<node id="[0-9]',d))) for d in x])
import xml.dom.minidom
for d in x:
    xml.dom.minidom.parseString(d)
    for i in ('7961867985','4621196720'):
        m=re.search(f'<node id="{i}".*?</node>',d)
        if m: print(m[0])
print('errors',errs); srv.kill()
