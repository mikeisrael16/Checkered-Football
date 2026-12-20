#!/usr/bin/env python3
"""Checkered Football — automated test cases.
Usage:  python3 tests/run_tests.py [path/to/index.html] [--quick]
Needs:  pip install playwright && playwright install chromium
Every case prints PASS/FAIL; exit code 1 if anything failed. See TEST_CASES.md."""
import asyncio, sys, os, time, json
from playwright.async_api import async_playwright
HERE=os.path.dirname(os.path.abspath(__file__))
PATH=next((a for a in sys.argv[1:] if a.endswith('.html')),os.path.join(HERE,'..','index.html'))
URL='file://'+os.path.abspath(PATH); QUICK='--quick' in sys.argv
results=[]
def rec(tc,ok,info=''):
    results.append((tc,ok,info));print(('PASS ' if ok else 'FAIL ')+tc+(' — '+str(info) if info else ''),flush=True)

async def page(b,w=400,h=820,lang=None):
    pg=await b.new_page(viewport={'width':w,'height':h},has_touch=True);pg._errs=[]
    pg.on('pageerror',lambda e:pg._errs.append(str(e)))
    await pg.add_init_script("try{localStorage.clear()}catch(e){}" + (f"localStorage.setItem('fvk_lang','{lang}');" if lang else "") + "localStorage.setItem('fvk_norules','1');")
    await pg.goto(URL);await pg.wait_for_timeout(500);return pg

AUTOCLICK="""()=>{const pk=document.getElementById('picker');if(pk&&!pk.classList.contains('hidden')){const bs=pk.querySelectorAll('.po:not(.cx)');if(bs.length)bs[Math.floor(Math.random()*bs.length)].click();}
 const ad=document.getElementById('adClose');if(ad&&!document.getElementById('adOv').classList.contains('hidden')&&!ad.disabled)ad.click();
 const S=__T.S;if(!S)return null;if(S.freeTouch&&!S.busy)S.freeTouch=null;
 if(__T.isHuman(S.team)&&!S.busy&&!S.over&&!S.picking&&!S.replay){S.sel=null;__T.aiTurn();}
 return {over:S.over,score:S.score.join(':'),turns:S.turns.join('/'),ad:!document.getElementById('adOv').classList.contains('hidden')};}"""

async def play_to_end(pg,limit=900):
    ads=0;was=False;st=None
    for i in range(limit):
        st=await pg.evaluate(AUTOCLICK)
        if st and st['ad'] and not was: ads+=1
        was=bool(st and st['ad'])
        if await pg.is_visible('#end'): break
        await pg.wait_for_timeout(250)
    return st,ads

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        # TC01 load
        pg=await page(b)
        v=await pg.evaluate("()=>__T.VERSION");vis=await pg.is_visible('#menu')
        rec('TC01 game loads, menu visible, no JS errors',vis and not pg._errs and bool(v),f'version {v} {pg._errs[:1]}')
        # TC02 teams in picker
        await pg.click('#playBtn');await pg.wait_for_timeout(200)
        n=await pg.locator('.pc2').count()
        blank=await pg.evaluate("()=>[...document.querySelectorAll('.pc2 canvas')].filter(c=>{const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let s=0;for(let i=3;i<d.length;i+=40)s+=d[i];return s===0}).length")
        rec('TC02 65 national teams in picker, every flag drawn',n==65 and blank==0,f'{n} teams, {blank} blank flags')
        # TC03 rosters & names
        r=await pg.evaluate("""()=>{const bad=[];for(const c of __T.TEAMIDS){const t=__T.makeTeam(c,0);const all=[...t.field,...t.bench];if(all.length<9)bad.push(c+':size');
          for(const pl of all){if(!pl.nm||!pl.nm[0]||!pl.nm[1])bad.push(c+':name');} if(!__T.AU.vo['name_'+c])bad.push(c+':voice');if(!__T.AU.ch[c])bad.push(c+':chant');}return bad}""")
        rec('TC03 every team: full roster, RU+HE names, commentary voice and chant',not r,r[:5])
        # TC04 kit clash
        r=await pg.evaluate("""()=>{const ids=__T.TEAMIDS;let worst=999,pair='';const cd=(a,b)=>{const x=parseInt(a.slice(1),16),y=parseInt(b.slice(1),16);return Math.abs((x>>16)-(y>>16))+Math.abs((x>>8&255)-(y>>8&255))+Math.abs((x&255)-(y&255));};
          for(const a of ids)for(const c of ids){if(a===c)continue;const A=__T.makeTeam(a,0),B=__T.makeTeam(c,1);__T.kitColors(A,B);const d=cd(A.kit.body,B.kit.body);if(d<worst){worst=d;pair=a+'-'+c;}}return [worst,pair]}""")
        rec('TC04 kits never clash (all 4160 pairings)',r[0]>=100,f'min colour distance {r[0]} ({r[1]})')
        # TC05 languages
        r=await pg.evaluate("""()=>{const out={};const keys=Object.keys(__T.D);for(const l of ['ru','he','en','fr','de','it','es','zh']){__T.setLang(l);const miss=keys.filter(k=>__T.T(k)===k);
          const btn=document.getElementById('wcBtn').textContent.trim();out[l]=[miss.length,btn.length>0,document.documentElement.dir,__T.cname('ger')];}__T.setLang('ru');return out}""")
        ok=all(v[0]==0 and v[1] for v in r.values()) and r['he'][2]=='rtl' and all(r[l][2]=='ltr' for l in r if l!='he')
        rec('TC05 8 languages: every string translated, RTL only for Hebrew',ok,json.dumps(r,ensure_ascii=False))
        # TC06 language menu button
        await pg.goto(URL);await pg.wait_for_timeout(400)
        await pg.click('#langBtn');await pg.wait_for_timeout(150);lc=await pg.locator('#langGrid .btn').count()
        await pg.click('#langGrid [data-lg="de"]');de=await pg.text_content('#playBtn');await pg.click('#langGrid [data-lg="ru"]');await pg.click('#langBack')
        rec('TC06 language screen opens from menu and switches language',lc==8 and 'Freundschaft' in de,f'{lc} langs, de button: {de}')
        # TC07 offside
        r=await pg.evaluate("""()=>{const S={};return 1}""")
        await pg.click('#playBtn');await pg.click('.pc2[data-c="esp"]');await pg.click('.pc2[data-c="mar"]');await pg.click('#kickBtn');await pg.wait_for_timeout(1500)
        r=await pg.evaluate("""()=>{const S=__T.S,f=S.T[0].field.filter(p=>!p.gk),car=f[0],q=f[1];S.players.forEach(o=>{if(o.team===1&&!o.gk){o.r=6;}});car.c=5;car.r=5;q.c=4;q.r=1;
          const a=__T.offside(car,q);const d=S.T[1].field.find(o=>!o.gk);d.c=6;d.r=2;const b=__T.offside(car,q);d.r=6;const c=__T.offside(car,{c:5,r:5});return [a,b,c]}""")
        rec('TC07 offside: pass into box with no outfield defender blocked, allowed with one (GK ignored)',r==[True,False,False],r)
        # TC08 ability cooldown
        r=await pg.evaluate("""()=>{const S=__T.S,p=S.T[0].field.find(x=>x.ab&&x.ab!=='wall');if(!p)return 'no star';__T.useAb(p);const c0=p.cd;return [p.ab,c0]}""")
        rec('TC08 special ability goes on 3–4 turn cooldown after use',isinstance(r,list) and r[1] in (3,4),r)
        await pg.close()
        # TC09 hot-seat
        pg=await page(b)
        await pg.click('#hotBtn');t1=await pg.text_content('#pickTitle');await pg.click('.pc2[data-c="bra"]');t2=await pg.text_content('#pickTitle');await pg.click('.pc2[data-c="arg"]')
        tabs=await pg.locator('#setupBody [data-side]').count();await pg.click('#kickBtn');await pg.wait_for_timeout(2500)
        await pg.evaluate("()=>{__T.endTurn()}");await pg.wait_for_timeout(1800)
        r=await pg.evaluate("()=>{const S=__T.S;return [S.hot,S.team,S.busy,document.getElementById('endBtn').disabled]}")
        rec('TC09 two players on one screen: player 2 controls the second team (no AI)',r[0] and r[1]==1 and not r[2] and not r[3] and tabs==2 and t1!=t2,f'{r} tabs={tabs} titles={t1}|{t2}')
        await pg.close()
        # TC10 error report
        pg=await page(b)
        await pg.evaluate("()=>setTimeout(()=>{null.boom()},10)");await pg.wait_for_timeout(300)
        vis=await pg.is_visible('#errOv');body=await pg.text_content('#errBody')
        await pg.click('#errClose');closed=not await pg.is_visible('#errOv')
        rec('TC10 crash opens a bug report with version, device and stack; can be closed',vis and 'version:' in body and 'boom' in body and closed,body.splitlines()[1] if body else '')
        await pg.click('#reportBtn');man=await pg.is_visible('#errOv')
        rec('TC11 manual “report a bug” button in the menu works',man)
        await pg.close()
        # TC12 World Cup draw
        pg=await page(b)
        r=await pg.evaluate("""()=>{const bad=[];for(const me of ['tun','esp','isr','nir']){__T.wcNew(me);const W=__T.WC,all=[];for(const g of 'ABCDEFGH')all.push(...W[g]);
          const set=new Set(all);if(all.length!==32||set.size!==32)bad.push(me+':size');if(!__T.TOP16.every(c=>set.has(c)))bad.push(me+':top16');if(W.A[0]!==me)bad.push(me+':groupA');}
          const W=__T.WC;let g=0;while(W.stage!=='done'&&!W.out&&g++<20){const m=__T.wcMyMatch();const G=W.stage==='group'?'A':({r16:'R16',qf:'QF',sf:'SF',final:'F'})[W.stage];W.res.push({g:G,a:W.me,b:m.opp,ga:2,gb:0,pen:null});__T.wcSimOthers();__T.wcAdvance();}
          return [bad,W.stage,W.champ,W.res.length]}""")
        rec('TC12 World Cup: 32 teams = top-16 + your team + random, 8 groups, full bracket to a champion',not r[0] and r[1]=='done' and r[3]==63,r)
        await pg.close()
        # TC13 responsive
        bad=[]
        for w,h in [(320,568),(360,640),(390,844),(412,915),(768,1024),(1280,800)]:
            pg=await page(b,w,h);await pg.click('#playBtn');await pg.click('.pc2[data-c="fra"]');await pg.click('.pc2[data-c="jpn"]');await pg.click('#kickBtn');await pg.wait_for_timeout(1200)
            m=await pg.evaluate("()=>{const r=document.getElementById('cv').getBoundingClientRect();const o=[...document.querySelectorAll('#app button')].filter(b=>{const q=b.getBoundingClientRect();return q.width>0&&(q.right>innerWidth+1||q.bottom>innerHeight+1||q.left<-1)}).map(b=>b.id);return [r.width,r.height,o]}")
            if m[0]<250 or m[1]<300 or m[2]: bad.append((w,h,m))
            await pg.close()
        pg=await page(b,844,390);rot=await pg.is_visible('#rotate');await pg.close()
        rec('TC13 layout fits phones/tablets/desktop; landscape phone asks to rotate',not bad and rot,bad or 'ok')
        # TC14 training
        pg=await page(b);await pg.click('#trainBtn');await pg.wait_for_timeout(900);tv=await pg.is_visible('#train')
        rec('TC14 training mode starts',tv and not pg._errs,pg._errs[:1]);await pg.close()
        # TC15/16 full matches (with test ads) in two languages
        for lang in (['ru'] if QUICK else ['ru','zh']):
            pg=await page(b,lang=lang);t0=time.time()
            await pg.click('#playBtn');await pg.click('.pc2[data-c="ger"]');await pg.click('.pc2[data-c="kor"]');await pg.click('#kickBtn');await pg.wait_for_timeout(1500)
            st,ads=await play_to_end(pg)
            end=await pg.is_visible('#end')
            rec(f'TC15 full AI match plays to the final whistle [{lang}], test ads after each half',end and ads>=2 and not pg._errs,f'score {st and st["score"]}, ads {ads}, {int(time.time()-t0)}s {pg._errs[:1]}')
            await pg.close()
        # TC17 WC match recorded & saved
        pg=await page(b)
        await pg.click('#wcBtn');await pg.click('.pc2[data-c="uru"]');await pg.wait_for_timeout(200);await pg.click('#wcPlay');await pg.click('#kickBtn');await pg.wait_for_timeout(1500)
        await pg.evaluate("()=>{__T.S.score=[2,1];__T.finish()}")
        for i in range(60):
            await pg.evaluate(AUTOCLICK)
            if await pg.is_visible('#end'):break
            await pg.wait_for_timeout(250)
        saved=await pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('fvk_wc_v3')||'null');return s&&s.res.length}")
        rec('TC17 World Cup progress is saved after a finished match',bool(saved) and saved>=16,f'results saved: {saved}')
        await pg.close()
        await b.close()
    fails=[r for r in results if not r[1]]
    print(f"\n{len(results)-len(fails)}/{len(results)} passed")
    sys.exit(1 if fails else 0)
asyncio.run(main())
