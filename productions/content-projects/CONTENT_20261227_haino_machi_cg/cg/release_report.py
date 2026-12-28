"""Summarize the local QA results without media, paths, facial data or account identifiers."""
from reel import *
import argparse

def shots(allow_partial=False):
    out=[]
    for n,c in CUTS.items():
        if not c.checked(True):
            if allow_partial:continue
            raise ValueError(c.ident)
        packet=QC/'portable'/('C'+c.ident+'.json')
        if allow_partial and not packet.exists():continue
        meta=jget(packet)
        assert (meta['shot'],meta['tag'],meta['frames'])==(n,c.tag,c.length)
        assert meta['source_sha256']==sha(c.scene)
        dst=PROJ/'Shots'/('C'+c.ident+'.blend')
        assert meta['destination_sha256']==sha(dst) and dst.stat().st_size==meta['filesize']
        files=sorted(f.name for f in c.frames.glob('????.png'))
        assert files==[f'{f:04d}.png' for f in range(1,c.length+1)],c.ident
        log=jget(c.slate)
        dev=log['requested']['device']
        assert dev in ['gpu','cpu']
        out.append(dict(shot=n,revision=c.tag,first_frame_0=c.start,frames=c.length,
            samples=c.spp,device=dev,blender=meta['blender'],objects=meta['objects'],meshes=meta['mesh_count'],
            packed_images=meta['packed'],source_scene_sha256=meta['source_sha256'],editable_sha256=meta['destination_sha256']))
    return out

def checks(shot_status):
    assert len(shot_status)==36 and sum(q['frames'] for q in shot_status)==TOTAL
    receipt=jget(QC/'receipt.json')
    assert receipt['digest']==sha(DST/'SHA256SUMS.txt')
    assert receipt['checkedFiles']==len(receipt['files'])
    assert sha(MASTER)==SOURCE_SHA
    inputs=jget(EDIT/'conform.json')
    assert inputs['original']==SOURCE_SHA and inputs['audio_sha']==TRACK
    assert inputs['sha256']==sha(CG)
    movies=[]
    for movie in [CG,AB]:
        check=jget(QC/(movie.stem+'_audit.json'))
        assert check['name']==movie.name and check['sha256']==sha(movie)
        assert check['bytes']==movie.stat().st_size
        assert check['sha256']==receipt['files'][movie.relative_to(DST).as_posix()]['sha256']
        assert (check['display_frames'],check['seconds'],check['rate'],check['decode'])==(TOTAL,179,FPS,'passed')
        audio=check['audio']
        assert audio['matches_reference'] and audio['aac_sha']==TRACK
        assert audio['presentation_samples_per_channel']==TOTAL*48000//FPS
        assert [(k['cut'],k['frames']) for k in check['analysis']]==[(c.n,c.length) for c in CUTS.values()]
        movies.append({k:v for k,v in check.items() if k!='analysis'})
    assert movies[0]['audio']==movies[1]['audio']
    panels=jget(QC/'compare-final'/'checks.json')
    assert panels['frames']==TOTAL and panels['base']==0 and panels['sha256']==movies[1]['sha256']
    assert set(panels['panels'])=={'original','CG'}
    assert all(v['passed'] for v in panels['panels'].values())
    edges=jget(QC/'edit-all'/'edges.json')
    assert edges['shots']==36
    assert [q['frame'] for q in edges['checks']]==[k for c in CUTS.values() for k in [c.start+1,c.stop]]
    peak={k:max(v[k] for v in edges['checks']) for k in ('rgb_mae','y_mae','y_p99')}
    assert peak['y_mae']<2. and peak['rgb_mae']<3. and peak['y_p99']<=7
    edit=jget(PROJ/'Edit'/'Edit.json')
    assert edit['complete'] and edit['frames']==TOTAL and edit['fps']==FPS
    assert edit['mix']['samples']==8592000 and edit['mix']['aac_payload']==TRACK
    for status,c,m,q in zip(shot_status,CUTS.values(),edit['clips'],inputs['parts'],strict=True):
        assert (m['id'],m['tag'],m['start'],m['stop'],m['frames'])==(c.n,c.tag,c.start+1,c.stop+1,c.length)
        assert m['sha256']==q['sha256']==receipt['files']['02_BLENDER/Edit/Media/'+m['file']]['sha256']
        status['edit_sha256']=m['sha256']
    header=jget(QC/'final'/'identity.json')
    comparison=jget(QC/'final'/'comparison.json')
    assert header['reference']==SOURCE_SHA and header['comparison']==movies[0]['sha256']
    assert header['shots']==[c.ident for c in CUTS.values()]
    assert len(comparison)==36 and len(set(header['samples']))==108
    assert [j for line in comparison for j in line['index']]==header['samples']
    for i in range(1,10):assert (QC/'final'/f'group-{i:02d}.jpg').stat().st_size>0
    flow=jget(QC/'motion'/'final.json')
    assert flow['source']==SOURCE_SHA and flow['output']==movies[0]['sha256'] and flow['final']
    assert flow['steps']==TOTAL-36 and flow['triplets']==TOTAL-72
    raw=jget(QC/'render-from-edit'/'results.json')
    assert raw['render']==[288,512] and raw['measure']==[144,256]
    for evidence,c in zip(raw['checks'],CUTS.values(),strict=True):
        assert evidence['scene']==shot_status[c.n-1]['editable_sha256']
        assert evidence['device']=='CPU' and evidence['shot']==c.n
        assert evidence['source']==sha(c.path(evidence['frame']))
        shot_status[c.n-1]['cpu_proof']={k:evidence[k] for k in
            ['frame','samples','luma_mae','luma_p99','rgb_mae','luma_pearson','max_block_mae']}
    ui_hash=sha(DST/'START_HERE.html')
    web=jget(QC/'output/playwright'/('START_HERE-'+ui_hash[:12])/'status.json')
    assert web['page']==ui_hash and web['extended'] and web['offline'] and web['passed']
    assert web['external_requests']==web['script_errors']==0
    from arc_gallery import verify,files,BASE
    from model_readback import model_summary
    from frame_match import summary
    arc=verify()
    angles=arc['angles']
    images=[r for _,r in files(arc,BASE)]
    assert len(images)==web['checks']['arc_views']
    from mixcheck import summary as soundtrack
    from mixdown_check import summary as sequencer_audio
    return dict(schema=1,edition=JOB,verified_scope='local technical review',
        production='CONTENT_20261227_haino_machi_cg',reference_sha256=SOURCE_SHA,
        adoption='pending',publication='not published by this workflow',movies=movies,
        model_checks=model_summary(),presentation=summary(),stereo_check=soundtrack(),
        panel_checks=panels['panels'],timecode='24 fps, zero-based first frame',
        motion=dict(steps=flow['steps'],triplets=flow['triplets'],comparison_samples=len(header['samples'])),
        edit_proof=dict(render=raw['render'],measure=raw['measure'],per_shot=1,comparison='Ungraded production PNG, same frame, downscaled to 144x256.'),
        timeline=dict(cut_edges=len(edges['checks']),maximum_per_edge=peak,audio=sequencer_audio()),
        portrait_study=dict(roles=2,styles=['color','clay','wire'],angles_per_style=len(angles),
            range=[angles[0],angles[-1]],step=angles[1]-angles[0],images=len(images),
            dimensions=[arc['width'],arc['height']],max_compression_rgb_mae=max(r['rgb_mae'] for r in images)),
        viewer={k:web[k] for k in ['page','version','checks','extended','passed','offline','script_errors','external_requests']},
        delivery={k:receipt[k] for k in ['checkedFiles','totalBytes','digest','folders']},shots=shot_status)

def main(preflight=False):
    if not __debug__:raise RuntimeError('Use Python with assertions enabled')
    rows=shots(preflight)
    print('Confirmed editable shots',len(rows),'frames',sum(s['frames'] for s in rows),flush=True)
    if preflight:return
    out=checks(rows)
    dst=SRC.parent/f'REVIEW_{JOB}.json'
    body=json.dumps(out,ensure_ascii=False,indent=2)+'\n'
    for marker in [':/',chr(92),'http','@','token','authorization']:
        assert marker not in body.lower(),marker
    if dst.is_file():assert jget(dst)==out
    else:
        with dst.open('x',encoding='utf8',newline='\n') as fp:fp.write(body)
    print(dst.name,sha(dst),flush=True)
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--preflight',action='store_true')
    main(cli.parse_args().preflight)
