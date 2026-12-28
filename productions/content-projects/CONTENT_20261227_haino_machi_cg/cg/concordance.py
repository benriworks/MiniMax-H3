"""Build the Japanese reading guide and one frame-accurate cut sheet.

Paths below are relative to the root of the export. Draft rendering lives in
scratch and uses no hard-coded standard take names. Only checked media can be
used for a real handoff.
"""
from screening_room import INDEX,CG,AB,FPS,CUTS,TOTAL,DST,RECORDS,TRACK,SOURCE_SHA,QC,PROJ,BLOG,POST,JOB,EDIT,MASTER,tc,sha,jget,jput,words
from portable_cache import SEQ
from pathlib import Path
import csv,io,argparse,sys,json
SHEET='Hai-no-Machi_Cuts_v01.csv'
GUIDE='BLENDER_JA.txt'
TRAIL='CHECKS_JA.txt'
TIMELINE='Hai-no-Machi_Timeline_v01.blend'
INTRO="""灰の街
3DCG 短編ドラマ　｜　v01

■ 映像を見る
このフォルダーの START_HERE.html を Microsoft Edge で開きます。
「本編」は縦画面。「原作と比較」は左が原作、右が3DCGです。
「重ねる」で境界を左右に動かすと、同じ位置で見比べられます。
上の「原作」「3DCG」を押すと片方だけ、もう一度押すと両方を表示します。
Bキーで「原作と比較」と「重ねる」を切り替えます。
同じ時刻で切り替えたり、カットごとに繰り返し再生したりできます。
「人物造形」では凪と科学者の顔を左右にドラッグし、3度ずつ57方向から見られます。
同じ角度で「質感」「形状」「メッシュ」を切り替えられます。
「本編のこのコマを見る」で、元になった表情の場面へ移ります。
下に進むと、顔や手を原作と比べた画像を開けます。
映像はオフラインで確認できます。ブラウザーで開けない場合は次の動画を直接再生してください。

  01_MOVIE/Hai-no-Machi_3DCG_v01.mp4
  01_MOVIE/Hai-no-Machi_COMPARISON_v01.mp4

どちらも2分59秒、24 fps、全36カットです。
原版の台詞・音楽・効果音を一つのミックスのまま使用しました。
スペースキーで再生と一時停止、左右矢印で1コマ送り、Vで比較、Cで字幕を切り替えます。
再生位置は分・秒・コマの順で表示します。02:40:00 は2分40秒の先頭を表します。

■ 編集する
  02_BLENDER/Edit      映像36本と原音を配置したタイムライン
  02_BLENDER/Shots     カットごとの人物、衣装、カメラ、光とセット
  02_BLENDER/Portraits 凪と科学者を別角度から見るシーン
  02_BLENDER/FX        煙の連番。参照元と一緒に保持してください
  03_GUIDE             比較画像、カット表、Blenderの操作と検査記録

3Dの修正方法と映像の入れ替えは 03_GUIDE/BLENDER_JA.txt にまとめました。
形状や表情の比較には 03_GUIDE の Expression、Hands、Modeling の各画像を使います。
Action_Comparison.jpg には原作、調整前、調整後の同じ時刻の手と衣装を並べました。
Rooftop_Comparison.jpg は跳躍時のフード、着地の袖、風を受ける髪と指を比べる資料です。
Glance_Comparison.jpg では防毒マスクを着けた２人の目元、振り向く凪の髪と服、床に倒れた警備兵を７つの場面で見比べられます。
Visor_Comparison.jpg は操作盤をのぞき込んだときの保護眼鏡の反射と口元を比べられます。
科学者の表情は Scientist_Current_Comparison.jpg が今回の映像の造形です。
名前に Study が付く画像、Scientist_Expression_Comparison.jpg などには調整途中の造形も残しています。
比較の時刻は１秒24コマで、各秒の最初のコマを00としています。
Study、Model_Comparison は制作途中の形状や照明を含む経過資料です。

■ 投稿の準備
  04_YOUTUBE   作品別のタイトル、概要欄、サムネイル、共通の日本語字幕と投稿メモ
  05_ARTICLE   制作過程の記事草稿、挿絵、素材の出典と一覧

試写は非公開です。このフォルダーを開いても、動画や記事は送信されません。
元の設定画と計測できる動きを基にした再制作で、髪や服、指、小道具、背景には違いがあります。
投稿前に2本を通して試聴し、音源の利用条件と投稿メモを確認してください。
"""
TEXT="""『灰の街』の人物と映像を編集する
Blender 5.1.2　｜　24 fps　｜　全4,296コマ

■ 人物の作り方
原作と設定画をもとに、BlenderのPython API（bpy）で立体を作りました。
OpenCVで輪郭や動きを追い、MediaPipeで顔の目印を拾っています。映像で見えない
後頭部や衣服の裏は補ってあります。肌には原作の静止画から得た色も使いました。
一部の姿勢や手指の調整にはPyTorchを使いました。描画はCyclesです。
下の .blend を開いて確認する際に、解析用のPython環境を別に用意する必要はありません。

■ まず顔と動きを見る
02_BLENDER/Portraits で、人物を一人ずつ開きます。
  Hai-no-Machi_Nagi_v01.blend      凪の116コマ目
  Hai-no-Machi_Scientist_v01.blend 科学者の45コマ目

1. タイムラインで上のコマへ移動します。
2. アウトライナーの「01   Five camera angles」でカメラを選びます。
3. ポインターを3Dビューへ移し、Ctrl＋テンキー0でそのカメラに切り替えます。
4. F12で1枚を描画します。テンキー0でカメラと自由視点を行き来できます。
   テンキーがない場合は、3Dビューの「ビュー」からカメラ操作を選べます。

正面、左右42度、左右84度の5台です。再生時には顔の移動にカメラが追従します。
顔を振る演技も残しています。ソリッド表示では肌の質感や髪の照り返しを再現できません。
別撮り用の人物は、耳の裏側、あご、後ろ髪、衣装などを補い、専用の照明を使っています。
顔だけを調べるときは、アウトライナーで「Performance」を検索し、
「Performance • skin」を選択します。2人ともこのメッシュが2,606頂点、4,228面です。
眼球、髪、歯などを合算した数ではありません。メッシュのデータプロパティを開くと、
120コマの表情がシェイプキーに入っています。時刻を動かして変化を確かめられます。
本編の画を確かめるときは、次の Shots を開きます。

■ 1つのカットを直す
02_BLENDER/Shots の先頭にある C と2桁の番号で選びます。
カット表 Hai-no-Machi_Cuts_v01.csv のファイル欄には、納品フォルダーからの位置を記載しました。
撮影用のカメラを切り替えずに再生するには、シーンを開いてスペースキーを押します。

  C04   手がフードに触れる位置、肘、布のたるみ
  C06   追手の目元と夕日の反射。レンズは「Curved shield」、まぶたは「Orbital contour」
  C07   凪が振り返るときの顔、髪と視線
  C10   走りながら風を受ける髪、踏み出す直前の手の開き
  C19   臨時ニュースのキャスターの発音と机の上の手
  C22   通知の後の表情、スマートフォン、手指と涙
  C24   振り向くときの髪の広がり、肩から袖口までの布とフード
  C28   科学者のゴーグル、白髪、笑みと白衣
  C29   マスクの上の視線
  C30   スイッチを握る手
  C31・32   水面から立て直す姿勢、手袋とマスク
  C33・34   科学者の台詞と口元、座り込んだときの白衣
  C35   凪の目元、涙と手にしたスマートフォン
  C36   足の運び、扉と床に落ちる光

画面上の動きから奥行きや布の裏側は一意に決まらないため、カットごとに調整しています。
顔や指は複数のシェイプキーを重ねて動かします。目、口の中、髪、装具は別々の部品です。
アウトライナーで Performance、skin、Eyelashes、Sclera、Glove、Fleece、Rig などを検索します。
名称やパーツの有無はシーンごとに異なります。メッシュのデータプロパティから
シェイプキーを選び、必要に応じてドープシートで時刻を調整します。
顔の位置を動かす場合は親と子の関係も確認してください。頂点の順序を変えると
表情が崩れる場合があります。元のシーンを残し、同じ階層で別名保存して編集します。

C33だけは1〜96、それ以外は1〜120コマです。カット表の開始と終了はタイムライン上の
両端を含む番号です。個別のシーンはどれも1から始まります。
個別の3Dシーンに音声やニュース字幕は入っていません。レンダー先は
02_BLENDER/Renders 内です。必要な空き容量と保存先を確認してから書き出してください。

■ 2分59秒の編集を直す
02_BLENDER/Edit/Hai-no-Machi_Timeline_v01.blend を開きます。
ビデオシーケンサー上で Home を押すと全体を表示します。上段は36本の色調整済み映像、
下段は48 kHzのステレオ音声1本です。どちらも1コマ目が時刻0に対応します。
一連の映像は1〜4,296コマ。1920ピクセルの辺が縦です。

このタイムラインは編集済みの映像ファイルを使います。Shots の3Dを直しても自動更新されません。
差し替えの際は、同じ長さ・解像度・フレームレートで新しい映像に書き出し、
元のカットの開始コマに合わせます。元の表示をミュートし、重複がないかを確認してください。
テロップ、色調整と発光は別の合成工程です。C13、19〜22、25は文字の出入りにもご注意ください。
書き出し直した音声は再圧縮される場合があります。MP4本編・比較版には原版のAACをそのまま使用しました。
音を変えずに別の編集ソフトで使う場合は、Edit/Media/Master_48k_Stereo.wav を読み込んでください。
Blenderから音だけを再度書き出す場合は編集後の終端に合わせます。
この版のままなら179秒です。書き出す設定によって最後のごく短い音が重複することがあります。

■ 移動と保管
02_BLENDER フォルダーは丸ごと保ちます。Edit/Media、FX をばらばらにしないでください。
C14、15、16、17、23、24、26では外部の煙の連番を使います。5種類、合計600ファイルです。
使用した歩行資料のライセンスを 02_BLENDER/Credits に収めています。
人物は本作品の演技と画角に合わせています。別のソフトへの移植や任意のポーズは未検証です。
"""
def frozen(p,body):
    data=body.encode('utf-8-sig')
    if p.exists():assert p.read_bytes()==data,p
    else:
        with p.open('xb') as out:out.write(data)
def makecsv():
    fp=io.StringIO(newline='')
    out=csv.writer(fp)
    out.writerow(['カット','内容','開始（分:秒:コマ）','終了境界（分:秒:コマ）','尺（秒）',
                  '開始コマ（通し・含む）','最終コマ（通し・含む）','コマ数','シーン内開始','シーン内最終',
                  '制作テイク','レンダーサンプル数','編集用シーン','編集用映像','煙の連番フォルダー'])
    for c in CUTS.values():
        prop='02_BLENDER/Shots/C'+c.ident+'.blend'
        rendered='02_BLENDER/Edit/Media/C'+c.ident+'.mp4'
        out.writerow(['C'+c.code,c.name,tc(c.start),tc(c.stop),f'{c.length/FPS:.3f}',c.start+1,c.stop,
            c.length,1,c.length,c.tag,c.spp,prop,rendered,'02_BLENDER/FX/'+SEQ[c.n] if c.n in SEQ else ''])
    table=fp.getvalue()
    rows=list(csv.reader(io.StringIO(table)))
    assert len(rows)==37 and all(len(row)==15 for row in rows)
    assert sum(int(q[7]) for q in rows[1:])==TOTAL
    assert rows[33][2:4]==['02:40:00','02:44:00'] and rows[36][3]=='02:59:00'
    assert all(int(a[6])+1==int(b[5]) for a,b in zip(rows[1:],rows[2:]))
    return table
def checklist():
    assert sha(MASTER)==SOURCE_SHA
    data=jget(PROJ/'Edit/Edit.json')
    assert data['complete'] and data['frames']==TOTAL
    assert data['mix']['aac_payload']==TRACK
    structure=jget(QC/'edit-all/structure.json')
    assert structure['edit']==sha(PROJ/'Edit'/TIMELINE) and structure['samples']==8592000
    assert structure['metadata']==sha(PROJ/'Edit/Edit.json')
    edges=jget(QC/'edit-all/edges.json')['checks']
    assert len(edges)==72 and [e['frame'] for e in edges]==structure['checked_frames']
    assert all(e['rgb_mae']<3 and e['y_mae']<2 and e['y_p99']<=7 for e in edges)
    bl=[]
    for c,part in zip(CUTS.values(),data['clips'],strict=True):
        assert c.checked(True)
        assert part['id']==c.n and part['tag']==c.tag and (part['start'],part['stop'])==(c.start+1,c.stop+1)
        assert part['file']==f'C{c.ident}.mp4' and part['sha256']==sha(PROJ/'Edit/Media'/part['file'])
        z=jget(QC/'portable'/('C'+c.ident+'.json'))
        assert z['source_sha256']==sha(c.scene) and z['destination_sha256']==sha(PROJ/'Shots'/('C'+c.ident+'.blend'))
        assert z['shot']==c.n and z['tag']==c.tag and z['frames']==c.length
        assert z['external']==([f'FX/{SEQ[c.n]}/fog_0001.vdb'] if c.n in SEQ else [])
        if c.n in SEQ:assert z['sequence_read_checks']==120
        bl.append(z)
    assert len(list((PROJ/'Shots').glob('*.blend')))==36
    assert len(list((PROJ/'Portraits').glob('*.blend')))==2
    assert len(list((PROJ/'FX').glob('*/*.vdb')))==600
    a,b=[jget(QC/(m.stem+'_audit.json')) for m in (CG,AB)]
    for item,film in zip([a,b],[CG,AB]):
        assert item['name']==film.name and item['sha256']==sha(film) and item['bytes']==film.stat().st_size
        assert item['display_frames']==TOTAL and item['seconds']==179 and item['decode']=='passed'
        assert item['audio']['matches_reference'] and item['audio']['aac_sha']==TRACK
    assert a['audio']==b['audio']
    compare=jget(QC/'compare-final/checks.json')
    assert compare['frames']==TOTAL and compare['base']==0 and compare['sha256']==b['sha256']
    assert all(e['passed'] for e in compare['panels'].values())
    motion=jget(QC/'motion/final.json')
    assert motion['final'] and motion['output']==a['sha256'] and motion['steps']==4260
    cues=words(POST/f'Hai-no-Machi_{JOB}.ja.srt')
    assert len(cues)==48
    from model_readback import model_summary,description
    modelling=description(model_summary())
    from frame_match import summary
    frames=summary()
    from mixcheck import report,summary as soundtrack
    stereo=report(soundtrack())
    from mixdown_check import summary as mixdown
    mix=mixdown()
    peak=max(e['y_mae'] for e in edges)
    return f"""灰の街　｜　v01　技術検査メモ

本編（縦）       1080 × 1920　H.264 / AAC
比較版（横）     1920 × 1080　H.264 / AAC
各2分59秒。24 fps。4,296コマを順に復号し、時刻、尺、色の指定を確認しました。
本編と編集用の{frames['edit_inputs']}本を同じ解像度で復号し、{frames['decoded_frames']:,}コマすべてで
明るさと色のデータ（YUV 4:2:0）の一致を確認しました。
比較版は左の原作と右のCGをそれぞれの元映像と全コマで照合しています。
並べる際の縮小と再圧縮で、見た目や画素値に差が出ます。

原音　48 kHz ステレオ
両方のMP4で、原版と同じ圧縮音声を使用しています。
AACパケットは{a['audio']['packets']:,}個。提示区間は片チャンネルあたり8,592,000サンプルです。
圧縮音声の内容、パケットの時刻と長さ、復号した左右チャンネルのデータを比較しました。
{stereo}
日本語字幕は別ファイルに48区間。プレーヤーにより表示位置や改行は変わります。

3Dと編集　Blender 5.1.2
全36シーンを開き直し、パック済みの静止画や外部ファイルを照合しました。
タイムラインの各カットの最初と最後を描画し、72枚を編集素材と比べました。
8ビットで比較した1枚ごとの平均輝度差は、最大で{peak:.3f}階調です。
編集シーンからも音声を取り出し、179秒に含まれる左右の全サンプルで原版と振幅が一致しました。
浮動小数点のゼロの符号が変わった箇所は{mix['signed_zero_changes']}個です。
Blenderの検査用WAVでは末尾の{mix['repeated_tail_samples']}サンプルが179秒の後に再度出力されました。
同梱の編集用WAVと動画の再生区間には、この余分な部分はありません。

{modelling}

制作の基準
原作　『灰の街』科学者の最期　v08
音声を含む原版のSHA-256
{SOURCE_SHA}
原音AACのペイロードのSHA-256
{TRACK}
本編のSHA-256
{a['sha256']}
比較版のSHA-256
{b['sha256']}

確認の範囲
原作での構図・時間を基準に、顔や手指の見え方、姿勢と動きをカットごとに調整しました。
隣り合う4,260組のコマの変化は、動きの前後を見直すために利用しました。
画面上から奥行きや隠れた部位の形は確定できません。髪、服、手元、小道具、背景や光には
違いがあります。人物の表情や演技の評価、端末での試聴や公開設定の確認は別に必要です。
"""
def make(trial=None):
    if trial:
        assert 'Scratch' in trial.parts and trial.drive==DST.drive and not trial.is_relative_to(DST)
        trial.mkdir(exist_ok=True,parents=True)
        folder=top=trial
    else:
        top=DST;folder=RECORDS
        report=checklist()
    table=makecsv()
    if not trial:
        for row in list(csv.reader(io.StringIO(table)))[1:]:
            for name in row[12:]:
                if name:assert (DST/name).exists()
        frozen(folder/TRAIL,report)
    frozen(folder/SHEET,table)
    frozen(folder/GUIDE,TEXT)
    frozen(top/'README.txt',INTRO)
    if not trial:
        jput(QC/'guides.json',{str(p.relative_to(top).as_posix()):sha(p) for p in
                               (top/'README.txt',folder/GUIDE,folder/SHEET,folder/TRAIL)})
    print('Guide',len(INTRO),len(TEXT),len(table.splitlines())-1,'trial' if trial else 'checked',flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--draft',type=Path)
    options=parser.parse_args()
    make(options.draft.resolve() if options.draft else None)
