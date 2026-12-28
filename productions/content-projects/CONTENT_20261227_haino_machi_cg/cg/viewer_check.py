"""Exercise the delivered local viewer in a fresh muted Microsoft Edge process.

Run with the Playwright Python bindings. No network, profile, web server, or
system clipboard is needed. The browser reports the media timestamp of each
presented frame. The test never writes to any files inside the delivery.
"""
from reel import *
from playwright.sync_api import sync_playwright
import argparse, re
import cv2
import numpy as np

DEST=QC/'output'/'playwright'
READY='()=>!swapping&&!video.seeking&&video.readyState>=2&&requested===null'
PROBE="""()=>{
  window.presented=-1;
  function snap(t,m){
    window.presented=Math.round(m.mediaTime*24);
    video.requestVideoFrameCallback(snap);
  }
  video.requestVideoFrameCallback(snap)
}"""
def actor_pixels(page):
    # Element screenshots include fractional edge pixels rounded outwards.
    # On a fine wire mesh an extra row changes the interpolation of every
    # line. Use the actual device-pixel bounds on a 1:1 browser screenshot.
    actor=page.locator('#actorFrame')
    actor.scroll_into_view_if_needed()
    box=actor.bounding_box()
    viewport=page.viewport_size
    assert page.evaluate('window.devicePixelRatio')==1
    left,top,right,bottom=[int(np.floor(v+.5)) for v in
        (box['x'],box['y'],box['x']+box['width'],box['y']+box['height'])]
    assert 0<=left<right<=viewport['width'] and 0<=top<bottom<=viewport['height'],box
    raw=page.screenshot(animations='disabled')
    image=cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_COLOR)
    assert image.shape[:2]==(viewport['height'],viewport['width'])
    actual=image[top:bottom,left:right]
    assert actual.shape[0]>=200 and actual.shape[1]>=200
    return actual


def arc_difference(capture,path):
    h,w=capture.shape[:2]
    source=cv2.imread(str(path),cv2.IMREAD_COLOR)
    assert source is not None
    match=cv2.resize(source,(w,h),interpolation=cv2.INTER_LINEAR)
    err=cv2.absdiff(match,capture)[h//6:h*5//6,w//6:w*5//6]
    return round(float(err.mean()),4)


def case(view,extended):
    if view is None:
        view=DST/'START_HERE.html'
    else:
        view=view.resolve()
        assert 'Scratch' in view.parts and not view.is_relative_to(DST) and view.suffix=='.html'
    base=DEST/(view.stem+'-'+sha(view)[:12])
    base.mkdir(exist_ok=True,parents=True)
    # A failed attempt may already have taken screenshots of the same page.
    attempt=1
    dest=base
    while any(dest.glob('*.png')):
        attempt+=1
        dest=base/f'run-{attempt:02d}'
    dest.mkdir(exist_ok=True,parents=True)
    errors=[]
    external=set()
    placed=[]
    counters=dict()
    result=dict(page=sha(view),extended=extended,engine='msedge',captured=placed,checks=counters,
                screenshots=dest.name if dest!=base else '.')
    with sync_playwright() as toolkit:
        browser=toolkit.chromium.launch(channel='msedge',headless=True,args=['--mute-audio','--disable-gpu'])
        result['version']=browser.version
        context=browser.new_context(viewport={'width':1440,'height':900},locale='ja-JP',offline=True)
        pg=context.new_page()
        pg.set_default_timeout(25000)
        def error(e):errors.append(str(e)[:500])
        pg.on('pageerror',error)
        pg.on('request',lambda r:external.add(r.url[:35]) if not r.url.startswith(('file:///','data:','blob:')) else None)
        pg.on('console',lambda m:error(m.text) if m.type=='error' else None)
        pg.add_init_script("""Object.defineProperty(window.navigator,'clipboard',{
            configurable:true,value:{writeText:async s=>{window.probeCopy=s}}
        })""")
        def click(sel):
            pg.locator(sel).click()
        def ready():pg.wait_for_function(READY)
        def state(expr):return pg.evaluate('()=>('+expr+')')
        def save(key):
            out=dest/(key+'.png')
            pg.wait_for_timeout(100)
            if not out.exists():pg.screenshot(path=out,animations='disabled')
            placed.append(key)
        def measure(f):
            ready()
            pg.wait_for_function('f=>presented===f',arg=f)
            info=state('[frame,current,video.paused,Math.floor(video.currentTime*d.rate),Number(seek.value),presented,video.videoWidth,track.mode]')
            c=next(c for c in CUTS.values() if c.start<=f<c.stop)
            assert info[:6]==[f,c.n-1,True,f,f,f],(f,info)
            assert state("document.querySelector('.shot[aria-current=true] .idx').textContent")==c.code
            assert state("document.getElementById('stamp').textContent")==tc(f)
            assert state("document.getElementById('project').href.endsWith(d.cuts[current].shot.split('/').pop())")
            counters['frame_positions']=counters.get('frame_positions',0)+1
        def jump_to(frame):
            pg.eval_on_selector('#seek',"(seek,i)=>{seek.value=i;seek.dispatchEvent(new Event('input'))}",frame)
            measure(frame)
        def nav(tab):
            click('nav [href="#'+tab+'"]')
            pg.wait_for_function('tab=>!document.getElementById(tab).hidden',arg=tab)
            pg.wait_for_timeout(140)
            assert state('video.paused && window.scrollY===0')
        pg.goto(view.as_uri(),wait_until='load')
        ready()
        assert state("d.rehearsal")==('Scratch' in view.parts)
        assert state('d.cuts.length===36 && d.cues.length===48 && !video.error && video.duration===179')
        assert state('video.videoWidth===1080 && video.videoHeight===1920')
        pg.evaluate(PROBE)
        save('01-room')
        click('#volume')
        click('#start')
        pg.wait_for_function('()=>frame>=9 && presented>5')
        click('#toggle')
        ready()
        assert state('video.paused && video.muted')
        click('#sub')
        assert state("track.cues.length===48 && track.mode==='showing'")
        pg.select_option('#rate','.5')
        jump_to(3860)
        assert state('track.activeCues.length')==1
        save('02-subtitles')
        click('#duo')
        measure(3860)
        assert state("video.muted && track.activeCues.length===1 && video.playbackRate===.5")
        if not state('d.rehearsal'):assert state('video.videoWidth===1920 && video.videoHeight===1080')
        save('03-comparison')
        # Compare actual Edge pixels. Native canvases loaded via file:// can be
        # opaque to script. Screenshots also detect a plate hidden behind a poster.
        click('#wipe')
        measure(3860)
        assert state("split && mode===1 && divider===50 && !align.hidden && track.activeCues.length===1")
        assert state("document.querySelector('#wipeWords span').textContent===track.activeCues[0].text")
        def plate_pixels():
            buf=pg.locator('#alignedFrame').screenshot(animations='disabled')
            return cv2.imdecode(np.frombuffer(buf,np.uint8),cv2.IMREAD_COLOR)
        def pair(f,tag):
            measure(f)
            save(tag)
            both=plate_pixels()
            click('#originalOnly')
            assert state('divider===100')
            before=plate_pixels()
            click('#cgOnly')
            assert state('divider===0')
            after=plate_pixels()
            click('#cgOnly')
            assert state('divider===50')
            h,w=both.shape[:2]
            assert h>240 and abs(w/h-608/1080)<.01
            left=np.s_[int(.16*h):int(.65*h),int(.09*w):int(.43*w)]
            right=np.s_[int(.16*h):int(.65*h),int(.57*w):int(.91*w)]
            def diff(a,b,r):return round(float(cv2.absdiff(a[r],b[r]).mean()),4)
            same=[diff(both,before,left),diff(both,after,right)]
            opposite=[diff(both,after,left),diff(both,before,right)]
            src=view.parent/'in-progress-parallel.mp4' if state('d.rehearsal') else AB
            v=cv2.VideoCapture(str(src))
            try:
                v.set(cv2.CAP_PROP_POS_FRAMES,f)
                ok,decoded=v.read()
                assert ok and round(v.get(cv2.CAP_PROP_POS_FRAMES))==f+1
            finally:v.release()
            xy=state('d.split')
            raw=[cv2.resize(decoded[:,xy[side]:xy[side]+xy['width']],(w,h),interpolation=cv2.INTER_LINEAR) for side in ('left','right')]
            centre=np.s_[int(.16*h):int(.65*h),int(.09*w):int(.91*w)]
            source=[diff(a,b,centre) for a,b in zip((before,after),raw)]
            print('Wipe',f,w,h,same,opposite,source,flush=True)
            assert max(same)<.5 and min(opposite)>1.5 and max(source)<9
            counters.setdefault('divider_pixels',[]).append(dict(frame=f,dimensions=[w,h],same=same,opposite=opposite,decoded=source))
        pair(3860,'03a-wipe')
        pg.locator('#wipeRange').focus()
        for key,value in [('Home',0),('End',100),('Enter',50),('Shift+ArrowRight',60),('ArrowLeft',59),('Enter',50)]:
            pg.keyboard.press(key)
            assert state('[divider,frame]')==[value,3860]
        box=pg.locator('#wipeRange').bounding_box()
        def move_to(f):pg.mouse.move(box['x']+f*box['width'],box['y']+.36*box['height'])
        move_to(.50)
        pg.mouse.down()
        move_to(.24)
        pg.mouse.up()
        assert state('divider===24')
        pg.mouse.dblclick(box['x']+.32*box['width'],box['y']+.35*box['height'])
        assert state('divider===50')
        pg.keyboard.press('b')
        measure(3860)
        assert state('!split && mode===1 && align.hidden')
        counters['divider_keys']=6
        counters['divider_drag']=True
        click('#forward')
        measure(3861)
        pg.keyboard.press('v')
        measure(3861)
        pg.keyboard.press('ArrowLeft')
        measure(3860)
        click('#back')
        measure(3859)
        pg.keyboard.press('Shift+ArrowRight')
        measure(CUTS[34].start)
        pg.keyboard.press('Shift+ArrowLeft')
        measure(CUTS[33].start)
        pg.select_option('#rate','1')
        jump_to(835)
        pg.keyboard.press('b')
        pair(835,'03b-wipe-nagi')
        click('#sub')
        assert state("!cc && !document.querySelector('#wipeWords span').textContent")
        click('#sub')
        click('#toggle')
        pg.wait_for_function('()=>frame>=846 && presented>=844 && !video.paused')
        click('#toggle')
        ready()
        assert state("split && video.paused && video.muted && frame>835")
        click('#solo')
        ready()
        counters['divider_playback']=True
        # Every boundary is sought from the same timecode in both MP4 files.
        checkpoints=list(CUTS.values()) if extended else [CUTS[n] for n in (1,13,19,25,33,36)]
        for c in checkpoints:
            jump_to(c.start)
            if extended:
                jump_to(c.stop-1)
                if c.n!=36:
                    pg.keyboard.press('ArrowRight')
                    measure(c.stop)
                    pg.keyboard.press('ArrowLeft')
                    measure(c.stop-1)
            if c.n%6==0:print('Boundary',c.code,flush=True)
        click('#duo')
        ready()
        for c in checkpoints:
            jump_to(c.start)
            jump_to(c.stop-1)
        counters['cut_boundaries']=len(checkpoints)
        for c in [CUTS[n] for n in [1,13,25,33,36]]:
            pg.locator('.shot').nth(c.n-1).click()
            pg.wait_for_function('i=>!video.paused && !video.seeking && current===i',arg=c.n-1)
            click('#toggle')
            ready()
            assert c.start<=state('frame')<c.stop
        counters['shot_buttons']=5
        click('#solo')
        ready()
        for index in range(3):
            pg.locator('#chapter button').nth(index).click()
            pg.wait_for_function('i=>current===d.chapter[i] && !video.paused && !video.seeking',arg=index)
            click('#toggle')
            ready()
        counters['chapters']=3
        click('#loop')
        for n in (12,33,36):
            c=CUTS[n]
            jump_to(c.stop-8)
            click('#toggle')
            pg.wait_for_function('f=>!video.paused&&!video.seeking&&frame>=f&&frame<f+40',arg=c.start)
            click('#toggle')
            ready()
        counters['loops']=3
        click('#loop')
        jump_to(TOTAL-4)
        click('#toggle')
        pg.wait_for_function('()=>video.ended && video.paused')
        assert state('frame')==TOTAL-1
        click('#start')
        pg.wait_for_function('()=>!video.paused && current===0')
        click('#toggle')
        ready()
        click('#help')
        assert state("document.querySelector('#shortcuts').open")
        pg.keyboard.press('Escape')
        jump_to(2199)
        click('#full')
        pg.wait_for_function('()=>document.fullscreenElement===deck')
        pg.mouse.move(42,251)
        click('#toggle')
        pg.mouse.move(42,251)
        pg.wait_for_function("()=>deck.classList.contains('cinema')")
        save('04-cinema')
        pg.keyboard.press('k')
        pg.wait_for_function('()=>video.paused')
        pg.keyboard.press('f')
        pg.wait_for_function('()=>!document.fullscreenElement')
        nav('models')
        pg.wait_for_function("()=>document.querySelector('#mesh img').naturalWidth>0")
        if state('!!d.arc'):
            pg.wait_for_function("()=>document.querySelector('#actorFrame').dataset.shown?.length>0")
        save('05-models')
        def shown(n,style,degrees):
            i=0 if n==7 else 3
            i+=['color','clay','wire'].index(style)
            pg.wait_for_function("""([i,deg])=>{
                const p=document.querySelector('#actorFrame'),k=d.arc.angles.indexOf(deg);
                return k>=0 && p.dataset.shown===d.arc.groups[i].urls[k] && p.dataset.shown===p.dataset.requested &&
                       document.querySelector('#openAngle').getAttribute('href')===p.dataset.shown &&
                       Number(document.querySelector('#arcRange').value)===deg;
            }""",arg=[i,degrees])
            assert state("document.querySelector('#arcWarn').hidden")
            assert state("document.querySelector('#getActor').getAttribute('href')===d.files."+('nagi' if n==7 else 'scientist'))
        if state('!!d.arc'):
            angles=state('d.arc.angles')
            assert angles==list(range(-84,85,42 if state('d.rehearsal') else 3))
            assert state("d.arc.groups.length===6 && document.querySelectorAll('#arcPicks img').length===5")
            shown(7,'color',-42)
            box=pg.locator('#actorFrame').bounding_box()
            pg.mouse.move(box['x']+.26*box['width'],box['y']+.5*box['height'])
            pg.mouse.down()
            pg.mouse.move(box['x']+.76*box['width'],box['y']+.5*box['height'],steps=9)
            pg.mouse.up()
            shown(7,'color',42)
            pg.locator('#arcRange').focus()
            for key,deg in [('Home',-84),('ArrowRight',angles[1]),('End',84),('Enter',0)]:
                pg.keyboard.press(key)
                shown(7,'color',deg)
            counters['arc_drag']=True
            samples=angles if extended else angles[::len(angles)//2]
            for role in [7,34]:
                click('[data-role="'+str(role)+'"]')
                for style in ('color','clay','wire'):
                    click('[data-look="'+style+'"]')
                    for deg in samples:
                        pg.eval_on_selector('#arcRange',"""(e,a)=>{e.value=a;e.dispatchEvent(new Event('input'))}""",deg)
                        shown(role,style,deg)
                    counters['arc_views']=counters.get('arc_views',0)+len(samples)
                    pg.locator('#arcPicks button').nth(1 if role==7 else 3).click()
                    shown(role,style,-42 if role==7 else 42)
                    pg.evaluate("()=>Promise.all(Array.from(document.querySelectorAll('#arcPicks img'), im=>im.decode()))")
                    if (role,style) in [(7,'clay'),(34,'wire')]:save('05-'+str(role)+'-'+style)
                    capture=actor_pixels(pg)
                    path=Path(state("document.querySelector('#actorFrame').dataset.shown"))
                    if state('d.rehearsal'):
                        from urllib.parse import urlparse,unquote
                        path=Path(unquote(urlparse(state("document.querySelector('#actorFrame').dataset.shown")).path).lstrip('/'))
                    else:path=DST/path
                    mae=arc_difference(capture,path)
                    assert mae<7,(role,style,mae)
                    if not state('d.rehearsal'):
                        centre=angles.index(-42 if role==7 else 42)
                        assert path.stem==f'{centre:02d}'
                        neighbours=[arc_difference(capture,path.with_name(f'{centre+k:02d}.webp')) for k in [-1,1]]
                        assert min(neighbours)>mae,(role,style,mae,neighbours)
                        counters.setdefault('arc_neighbour_mae',[]).append(neighbours)
                    counters.setdefault('arc_display_mae',[]).append(mae)
                click('#inFilm')
                pg.wait_for_function('()=>location.hash==="#room" && !document.querySelector("#room").hidden')
                measure(835 if role==7 else 3980)
                assert state('mode===0 && !split && video.paused')
                counters['arc_links']=counters.get('arc_links',0)+1
                nav('models')
            click('[data-role="7"]')
            click('[data-look="color"]')
            click('#arcPicks [data-angle="-42"]')
            shown(7,'color',-42)
        else:assert state('d.rehearsal')
        if not state('d.rehearsal'):
            assert state('d.studies.length===9 && d.studies[4].path.endsWith("Scientist_Current_Comparison.jpg")')
            assert state('d.studies[5].path.endsWith("Action_Comparison.jpg") && d.studies[6].path.endsWith("Rooftop_Comparison.jpg") && d.studies[7].path.endsWith("Visor_Comparison.jpg")')
            assert state('d.studies[8].path.endsWith("Glance_Comparison.jpg")')
            assert pg.locator('#studies figure').count()==7
            for i in range(7):
                item=pg.locator('#studies img').nth(i)
                item.scroll_into_view_if_needed()
                assert item.evaluate('im=>im.decode().then(()=>im.naturalWidth>500 && im.naturalHeight>500)')
            save('05b-actions')
        nav('publish')
        pg.wait_for_function("()=>document.querySelector('.poster img').naturalWidth>0")
        save('06-publish')
        for idx in range(4):
            pg.locator('#assets .assetbar button').nth(idx).click()
            assert state('window.probeCopy')==pg.locator('#assets .copytext').nth(idx).text_content()
        counters['clipboard_mock']=4
        nav('room')
        jump_to(2199)
        for w,h in [(1280,720),(1024,768),(872,652),(820,1180),(390,844),(360,800),(320,568)]:
            pg.set_viewport_size(dict(width=w,height=h))
            for k in ('solo','duo','wipe'):
                click('#'+k)
                measure(2199)
                diff=state("""[document.documentElement.scrollWidth-window.innerWidth,
                    deck.scrollWidth-deck.clientWidth,
                    ...Array.from(document.querySelectorAll('.bar,.deckt,.playhead,header')).map(e=>e.scrollWidth-e.clientWidth)]""")
                assert max(diff)<=1,(w,k,diff)
                if w in (390,1280):save('news-'+k+'-'+str(w))
            counters['player_layouts']=counters.get('player_layouts',0)+3
        for tab in ('publish','models'):
            nav(tab)
            assert state('document.documentElement.scrollWidth-window.innerWidth')<=1
            pg.set_viewport_size(dict(width=390,height=844))
            save('mobile-'+tab)
        if state('!!d.arc'):
            nav('models')
            for width,height in [(320,568),(360,800),(390,844),(768,1024),(801,623),(1024,768),(1280,720)]:
                pg.set_viewport_size(dict(width=width,height=height))
                diff=state("""[document.documentElement.scrollWidth-window.innerWidth,
                    ...Array.from(document.querySelectorAll('#arc,.arcSelect,.arcLooks,.arcTitle,.arcLinks,#arcPicks,#arcPicks button')).map(e=>e.scrollWidth-e.clientWidth)]""")
                assert max(diff)<=1,(width,diff)
                assert pg.locator('#arcRange').bounding_box()['height']>=31
                if width in (390,801,1280):save('models-'+str(width))
            counters['arc_layouts']=7
        for p in ('models','publish'):
            nav(p)
            for im in pg.locator('#'+p+' img').all():
                im.scroll_into_view_if_needed()
                im.evaluate('im=>im.decode()')
                assert im.evaluate('im=>im.naturalWidth>0')
                counters['images']=counters.get('images',0)+1
        assert not errors,errors
        assert not external,sorted(external)
        context.close()
        browser.close()
    result.update(offline=True,script_errors=len(errors),external_requests=len(external),passed=True)
    name='status.json' if extended else 'quick.json'
    print(json.dumps(result,ensure_ascii=False),flush=True)
    jput(base/name,result)
    return result
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--rehearsal',type=Path)
    args.add_argument('--extended',action='store_true')
    o=args.parse_args()
    case(o.rehearsal,o.extended)
