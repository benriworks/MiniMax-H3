"""Optional pixel test for all character study views in the local screening room.

Use after viewer_check.py --extended. The release and the earlier test log
are read-only inputs. Renders are not regenerated.
"""
from viewer_check import (DEST, DST, actor_pixels, arc_difference, jget,
                          jput, sha, sync_playwright)


def verify_gallery():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    page_file = DST / 'START_HERE.html'
    digest = sha(page_file)
    folder = DEST / ('START_HERE-' + digest[:12])
    status = jget(folder / 'status.json')
    assert status['page'] == digest and status['extended'] and status['passed']
    entries = []
    errors = []
    external = []
    with sync_playwright() as manager:
        browser = manager.chromium.launch(
            channel='msedge', headless=True, args=['--disable-gpu', '--mute-audio'])
        engine = browser.version
        context = browser.new_context(
            viewport={'width': 1440, 'height': 900}, offline=True, locale='ja-JP')
        page = context.new_page()
        page.on('pageerror', lambda exc: errors.append(str(exc)[:250]))
        page.on('console', lambda m: errors.append(m.text[:250]) if m.type == 'error' else None)
        page.on('request', lambda r: external.append(r.resource_type)
                if not r.url.startswith(('file:///', 'data:', 'blob:')) else None)
        page.goto(page_file.as_uri(), wait_until='load')
        page.locator('nav [href="#models"]').click()
        page.wait_for_function("()=>document.querySelector('#actorFrame').dataset.shown?.length>0")
        assert page.evaluate('d.arc.angles') == list(range(-84, 85, 3))
        groups = page.evaluate('d.arc.groups')
        assert len(groups) == 6
        assert len({url for g in groups for url in g['urls']}) == 342
        for group, (shot, look) in zip(groups, [(s, v) for s in [7, 34]
                                               for v in ['color', 'clay', 'wire']]):
            assert group['shot'] == shot and group['kind'] == look
            page.locator(f'[data-role="{shot}"]').click()
            page.locator(f'[data-look="{look}"]').click()
            items = group['urls']
            assert len(items) == 57
            block = []
            # Exercise both slow scrubbing and rapid reversals. Only the
            # last choice of a burst should appear after decoding settles.
            for i in [*range(len(items)), 14, 42, 28]:
                steps = ([56, 0, 41, 4, 29, 28, 16, i]
                         if len(block) >= len(items) else [i])
                page.eval_on_selector('#arcRange', """(slider,steps)=>{
                    for(const k of steps) {
                        slider.value = d.arc.angles[k];
                        slider.dispatchEvent(new Event('input'));
                    }
                }""", steps)
                page.wait_for_function("""url=>{
                    const actor = document.querySelector('#actorFrame');
                    return actor.dataset.requested===url && actor.dataset.shown===url
                        && document.querySelector('#openAngle').getAttribute('href')===url;
                }""", arg=items[i])
                assert page.locator('#arcWarn').is_hidden()
                capture = actor_pixels(page)
                gap = arc_difference(capture, DST / items[i])
                other = min(arc_difference(capture, DST / items[j]) for j in (i-1, i+1)
                            if 0 <= j < len(items))
                assert gap < 7 and gap < other, (shot, look, i, gap, other)
                block.append([i, gap, other])
            entries.append({'shot': shot, 'style': look, 'samples': block})
            print(shot, look, len(block), max(v[1] for v in block),
                  min(v[2] - v[1] for v in block), flush=True)
        assert not errors and not external, (errors, external)
        context.close()
        browser.close()
    assert digest == sha(page_file)
    result = {'page': digest, 'engine': engine, 'views': 342, 'bursts': 18,
              'passed': True, 'records': entries}
    index = 1
    while (folder / f'arc-check-{index:02d}.json').exists():
        index += 1
    path = folder / f'arc-check-{index:02d}.json'
    jput(path, result)
    assert jget(path) == result
    print(path.name, sha(path), flush=True)


if __name__ == '__main__':
    verify_gallery()
