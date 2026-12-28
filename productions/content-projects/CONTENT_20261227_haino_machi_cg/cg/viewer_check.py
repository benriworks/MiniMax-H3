"""Exercise the delivered local viewer in a fresh muted Microsoft Edge process.

Run with the Playwright Python bindings. No network, profile, web server, or
system clipboard is needed. The browser reports the media timestamp of each
presented frame. The test never writes to any files inside the delivery.
"""
from reel import *
from playwright.sync_api import sync_playwright
import argparse, re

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
def case(view,extended):
    if view is None:
        view=DST/'START_HERE.html'
    else:
        view=view.resolve()
        assert 'Scratch' in view.parts and not view.is_relative_to(DST) and view.suffix=='.html'
    base=DEST/(view.stem+'-'+sha(view)[:12])
    base.mkdir(exist_ok=True,parents=True)
    errors=[]
    external=set()
    placed=[]
    counters=dict()
    result=dict(page=sha(view),extended=extended,engine='msedge',captured=placed,checks=counters)
    with sync_playwright() as toolkit:
        browser=toolkit.chromium.launch(channel='msedge',headless=True,args=['--mute-audio','--disable-gpu'])
        result['version']=browser.version
        context=browser.new_context(viewport={'width':1440,'height':900},locale='ja-JP',offline=True)
        pg=context.new_page()
        pg.set_default_timeout(9500)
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
            out=base/(key+'.png')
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
        save('05-models')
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
            for k in ('solo','duo'):
                click('#'+k)
                measure(2199)
                diff=state("""[document.documentElement.scrollWidth-window.innerWidth,
                    deck.scrollWidth-deck.clientWidth,
                    ...Array.from(document.querySelectorAll('.bar,.deckt,.playhead,header')).map(e=>e.scrollWidth-e.clientWidth)]""")
                assert max(diff)<=1,(w,k,diff)
                if w in (390,1280):save('news-'+k+'-'+str(w))
            counters['player_layouts']=counters.get('player_layouts',0)+2
        for tab in ('publish','models'):
            nav(tab)
            assert state('document.documentElement.scrollWidth-window.innerWidth')<=1
            pg.set_viewport_size(dict(width=390,height=844))
            save('mobile-'+tab)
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
