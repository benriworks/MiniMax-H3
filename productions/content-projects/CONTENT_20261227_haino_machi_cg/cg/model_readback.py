"""Bind selected modelling checks to delivered frames without publishing face or rig data."""
from reel import *
from finish import clip

def original(n,d):
    file=clip(CUTS[n])[0]
    assert d['source']==SOURCE_SHA and d.get('comparison',d.get('output'))==sha(file)
    return file

def guards():
    c=CUTS[6]
    digest=sha(clip(c)[0])
    d=jget(QC/f'patrol-{c.ident}-{digest[:12]}.json')
    original(6,d)
    assert d['take']==c.ident and d['shield_pairs']==4320
    vals=[d[key] for key in ('06_r50b',c.ident)]
    assert vals[0]['visible_frames']==[17,120,30,120] and vals[-1]['visible_frames']==[120]*4
    return dict(lens_center_mean_px=[q['mean_centre_error'] for q in vals],
                visible_frames=[q['visible_frames'] for q in vals],
                shield_pairs=d['shield_pairs'],
                reference_luma=[q[-1] for q in d['source_luma_upper_p94_lower_all']],
                film_luma=[q[-1] for q in vals[-1]['luma_upper_p94_lower_all']])

def hair():
    c=CUTS[10]
    d=jget(QC/'rooftop'/f'{c.ident}-hair.json')
    original(10,d)
    assert d['samples']==120
    vals=[d['errors'][key]['mean'] for key in ('view5',c.tag)]
    return {name:[v[k] for v in vals] for k,name in [
        (2,'back_mean_px'),(3,'fringe_mean_px'),(4,'crown_mean_px')]}

def outline():
    d=jget(QC/'look-back.json')
    original(24,d)
    vals=[d['observations'][k] for k in ('sideI',CUTS[24].tag)]
    assert all(q['count']==120 for q in vals)
    return {key+'_mean_px':[q[key] for q in vals] for key in ['nape','shoulder','arm','upper_edges']}

def reflection():
    d=jget(QC/'visor28.json')
    original(28,d)
    assert d['vertices']==3025 and d['samples']==120
    vals=[d['measures'][k] for k in ['lens14',CUTS[28].tag]]
    assert all(q['held_out']['count']==87 for q in vals)
    return dict(agreement_iou=[q['all']['iou'] for q in vals],
                interpolated_iou=[q['held_out']['iou'] for q in vals],interpolated_frames=87)

def eyes():
    # Repeat the measurement after conform. Match both local CSVs, including
    # the reference made before animation, to the decoded time range.
    import numpy as np,cv2 as cv
    from gaze_track import measure
    start=CUTS[29].start
    rows=[]
    for path,k in [(MASTER,'original'),(CG,'final')]:
        saved=np.loadtxt(ROOT/'qa'/'gaze'/f'{k}.csv',delimiter=',')
        assert saved.shape==(120,7 if k=='original' else 9)
        table=[]
        movie=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
        try:
            assert movie.set(cv.CAP_PROP_POS_FRAMES,start)
            for f in range(1,121):
                ok,img=movie.read()
                assert ok and movie.get(cv.CAP_PROP_POS_FRAMES)==start+f
                table.append([f]+measure(img))
        finally:movie.release()
        assert np.allclose(table,saved[:,:7],atol=.051)
        rows.append(np.array(table))
    delta=(rows[0]-rows[1])[:,[1,2,4,5]].reshape(120,2,2)
    e=np.linalg.norm(delta,axis=2)
    assert np.allclose(e,saved[:,7:],atol=.00051)
    return dict(analysed_points=240,dimensions=[405,720],median_px=round(float(np.median(e)),3),
                p95_px=round(float(np.percentile(e,95)),3),max_px=round(float(e.max()),3))

def model_summary():
    assert sha(MASTER)==SOURCE_SHA
    data={f'C{n:02d}':fn() for n,fn in [(6,guards),(10,hair),(24,outline),(28,reflection),(29,eyes)]}
    from speech_check import measured
    data.update(measured())
    data['basis']='C06 to C28 compare earlier and current takes with the fitting reference. C29 uses the final film at 405x720. C33 to C34 measure lip controls projected from the camera. No identity score.'
    return data

def description(v):
    def pair(n,key,percent=False):
        return ' → '.join(f'{x:.1%}' if percent else f'{x:.2f}' for x in v[n][key])
    g=v['C29']
    def mouth(n):return ' → '.join(f'{x:.2f}' for x in v[n]['lip_gap_px'])
    def luminance(label):return '、'.join(f'{x:g}' for x in v['C06'][label+'_luma'])
    return f"""人物の計測　OpenCVとBlender
06〜28の矢印は旧造形から今回の造形への変化です。各120コマを測定しました。
06、10、24は横1,080pxの画面上で測った平均のずれです。原作を調整にも使っており、
人物全体の再現率を表す値ではありません。

06  追手２人のレンズ４枚の中心は {pair('C06','lens_center_mean_px')} px。
    レンズ越しに瞳の中心まで小道具に遮られずに見えるコマ数を調べました。
    １人目の片目は17 → 120コマ、２人目は30 → 120コマ。反対の目は両者とも各120コマです。
    ４枚のレンズ内の明るさの中央値（0～255）は原作で{luminance('reference')}、
    調色後で{luminance('film')}。瞳の向きは映像に合わせて演出しました。
10  走る凪の後ろ髪の端は {pair('C10','back_mean_px')} px。頭頂の高さは {pair('C10','crown_mean_px')} px。
24  振り向く凪の肩は {pair('C24','shoulder_mean_px')} px、袖は {pair('C24','arm_mean_px')} px、
    襟足の下端は {pair('C24','nape_mean_px')} px。髪と衣装の境目は明るさにも左右されます。
28  科学者のゴーグルは、同じ3,025点で明部を比較しました。調整値を補間した87コマで、
    原作とCGのどちらかが明るい点のうち、両方が明るい割合は {pair('C28','interpolated_iou',True)}。
29  凪の目のアップは原作と今回の本編を405×720に縮小して比較しました。
    両目の推定中心のずれは240点で中央値 {g['median_px']:.2f} px、95パーセンタイル {g['p95_px']:.2f} px。
    光と影から推定した位置で、視線の向きを角度で測った値ではありません。

最後の台詞　科学者の唇の動き
Blenderのカメラから見た上下の唇の制御点の間隔です。矢印は時間の経過を示します。
33 「止めても」の「め」と「も」で唇が一度ずつ閉じます。
    80、82、86、88コマ目の順に {mouth('C33')} px。
34 「プロジェクト」の「プ」で唇を閉じ「ロ」に向かって開きます。
    27、29、32コマ目の順に {mouth('C34')} px。
発音と表情の自然さは、原音と合わせてお確かめください。"""

if __name__=='__main__':print(description(model_summary()))
