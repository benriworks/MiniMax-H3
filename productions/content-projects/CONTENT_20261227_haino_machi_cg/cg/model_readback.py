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
    c=CUTS[24]
    d=jget(QC/f'sleeve-{c.ident}.json')
    original(24,d)
    assert d['shot']==c.ident and d['clearance_tests']==2520
    assert d['bands']==[943,1043,1130]
    keys=['sideI','gale07',c.tag]
    assert len(set(keys))==3
    for key in keys:
        assert d['scenes'][key]==sha(BUILD/key/'24.blend')
        assert d['measurements'][key]['samples']==360
    vals=[d['observations'][k] for k in ('sideI',c.tag)]
    assert all(q['count']==120 for q in vals)
    observed={key+'_mean_px':[q[key] for q in vals] for key in ['nape','shoulder','arm','upper_edges']}
    observed.update(sleeve_projected_mean_px=[d['measurements'][k]['mae'] for k in keys],
                    sleeve_samples=360,clearance_tests=d['clearance_tests'])
    colour=jget(QC/f'knit-{c.ident}.json')
    wrist=jget(QC/f'cuff-{c.ident}.json')
    prior=Cut(24,'mist04',48)
    before=sha(clip(prior)[0])
    for report in (colour,wrist):
        original(24,report)
        assert report['prior']==before and report['scene']==sha(c.scene)
    assert colour['samples']==720 and wrist['self_intersections']==0 and wrist['geometry_frames']==120
    observed['rgb_mae']=[colour[k]['mae_channels'] for k in ('before','after')]
    observed['cloth_samples']=colour['samples']
    observed['hand_height_mae_px']=[wrist[k]['height_mae_px'] for k in ('before','after')]
    observed['hand_common_frames']=wrist['all_valid']
    return observed

def sentry():
    c=CUTS[26]
    d=jget(QC/f'sentry-{c.ident}.json')
    original(26,d)
    assert d['samples']==480 and d['contact_frames']==d['hand_test']==120 and d['floor_prop_unchanged']
    assert d['negative_floor_groups']==0 and d['max_round_trip_px']<2. and d['light_samples']==22
    parts=d['measurements']
    values=[parts[k] for k in ('drain7',c.tag)]
    assert parts[c.tag]['film']==d['output'] and parts[c.tag]['scene']==sha(c.scene)
    return dict(samples=d['samples'],mean_px=[v['mean'] for v in values],
        eye_median_px=[v['median'][0] for v in values],round_trip_max_px=d['max_round_trip_px'],
        held_prop=d['floor_prop_unchanged'],checked_frames=d['contact_frames'])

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
    data={f'C{n:02d}':fn() for n,fn in [(6,guards),(10,hair),(24,outline),(26,sentry),(28,reflection),(29,eyes)]}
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
06、10、24、26は横1,080pxの画面上で測った平均のずれです。原作を調整にも使っており、
人物全体の再現率を表す値ではありません。

06  追手２人のレンズ４枚の中心は {pair('C06','lens_center_mean_px')} px。
    レンズ越しに瞳の中心まで小道具に遮られずに見えるコマ数を調べました。
    １人目の片目は17 → 120コマ、２人目は30 → 120コマ。反対の目は両者とも各120コマです。
    ４枚のレンズ内の明るさの中央値（0～255）は原作で{luminance('reference')}、
    調色後で{luminance('film')}。瞳の向きは映像に合わせて演出しました。
10  走る凪の後ろ髪の端は {pair('C10','back_mean_px')} px。頭頂の高さは {pair('C10','crown_mean_px')} px。
24  振り向く凪の肩は {pair('C24','shoulder_mean_px')} px、襟足は {pair('C24','nape_mean_px')} px。
    袖は明るさを基準にすると {pair('C24','arm_mean_px')} px。生地の反射で輪郭を誤るため、
    同じ高さ３か所で、カメラから見た袖の立体の外縁を原作の輪郭と比べました。
    360点での平均は、旧造形、中間版、今回の順で {pair('C24','sleeve_projected_mean_px')} px。
    さらに袖４か所と背中２か所の色を比べて生地の明るさを調整。720領域のRGB各成分の
    差の絶対値の平均は、調整前から今回までで {pair('C24','rgb_mae')}（0～255の尺度）です。
    袖口からのぞく手の高さのずれは平均 {pair('C24','hand_height_mae_px')} px。肌の色を検出できた
    {v['C24']['hand_common_frames']}コマでの概算です。陰や反射によって肌が一部隠れて見えることがあります。
    手や衣装は全120コマで21組の交差を検査し、対象の交差は検出されませんでした。
26  床に倒れた警備兵の閉じた目、耳、ヘルメットの鋲、あごひもの金具を比較しました。
    初めの位置を目視で指定し、原作上の動きを光学フローで追跡。CGの投影位置との距離は
    480点の平均で {pair('C26','mean_px')} px。閉じた目のずれの中央値は {pair('C26','eye_median_px')} px。
    床に残るマスクの配置を保ったまま、頭の角度とヘルメットに押される袖を調整しました。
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
