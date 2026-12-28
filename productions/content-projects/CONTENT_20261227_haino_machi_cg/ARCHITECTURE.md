# 『灰の街』3DCG版の構成

[制作の再開記録](RESUME_AND_KNOWHOW_JA.md) ／ [構成図](ARCHITECTURE_DIAGRAM.md)

## 原作の境界

入力はユーザーの『灰の街』の179秒版 v08、原作の設定画とローカルの動作資料。参照映像は各カットの構図・動きと音の基準、左右比較の原作側に使う。顔が大きく映るカットでは、元作品の同じ人物から選んだ数コマの肌の色を、造形した顔のUVに割り当てる。原作の連続映像や背景をCG側の映像に貼る処理はない。原作で使ったニュースと時刻の透過テロップ、完成ステレオ音声を引き継ぐ。新しい映像の人物と背景は Blender の三次元空間で構築する。人物の顔は提供された設定・原画に対応するUVを頭部の一部に使い、視線・まぶた・口・頭部の向きは各カットのキーで動かす。顔の座標、設定画像、動画、音声はリポジトリに含めない。

## 時間とデータ

- 24fps。フレームの管理はゼロ起点の半開区間。カット内のBlender時刻のみ1起点で、各カットの1フレーム目を先頭時刻に合わせる。カット33は前の原版の先頭1秒を引いた96フレーム。残りは各120フレーム。合計4,296フレーム。
- `cg/config.py` で素材と制作のルートを分離。`prepare.py` は原版と36入力のハッシュを照合し、カット対応・音声・モーションをローカルに保存する。`faces.py` はローカルのMediaPipe環境を使い、別のPythonでBlenderとの依存を分離する。
- `stage.py` はコレクション、形状、光、カメラと時間管理。`anatomy.py` は手指と手足の変形、`wardrobe.py` は衣装・装備、`portrait.py` は3D頭部・表情・風になびく毛束。`actor.py` と `movement.py` は姿勢・接地と視線を各シーンから制御する。
- `atmos.py`、`town.py`、`roof.py` と `effects.py` は屋上、建物、街路、夕空、煙と粒子を作る。俯瞰と主観で同じ街の部品を使い、カットに応じて視野に入る建物を選び、位置や縮尺を調整する。
- `opening.py` と `pursuit.py` に屋上の12カット、`streets.py` に回想の6カット、`report.py` にニュースと凪の行動の6カットを置く。`arcade.py`、`crowd.py`、`transport.py` が商店街、群衆、市境の車両と隔離施設を作る。`mobile.py` は端末、涙と表情を扱う。
- `dialogue.py` が原音と原作の発話素材を突き合わせて、カット内の口の開きと時刻を計測。音の付け直しはしない。原作の人物を補う `crowd_faces.py`、`close_faces.py` の計測値もローカルに保つ。
- `plant.py` の25〜30は `yard.py` の屋外、`mechanical.py` の配管、`pumps.py` のポンプ室で構成。`detail.py` は眉と傷を顔の表面へ合わせる。`response.py` は滑る姿勢を次のカットへ渡し、発光体、照明、煙、薬きょうを独立したキーで制御。`aftermath.py` は31〜36の進行と、33・34を通した科学者の演技を担当する。
- `film.py` はカット単位の演出を読んで、カメラとキーを持つ独立したシーンを作る。試写と本番の解像度を分離し、画像をパックした編集データを保存。`renderlib.py` でCyclesを選び、`renderbatch.py` が有限個の指定カットを順番にレンダリングする。別版は別フォルダーへ保存する。

- `sorrow_track.py` と `gaze_track.py` は原作の表情や視線と試写の位置を比較する補助。肌の基準は `prep_detail.py` から `reaction.py`、`resolve.py`、`echo.py` へ渡す。22と35の手は `clasp.py` と `turnover.py` で関節姿勢を求める。 `grip_probe.py` は保存シーンの手指の頂点と端末の筐体・カメラ等を照合する。
- `silver.py` と `parting.py` は科学者の髪、衣装、科白に対応する表情を担当。 `pendant.py`、`kneel.py`、`prop_fit.py`、`seat_fit.py` はスイッチの持ち手、膝・足、道具、腿に置いた手をそれぞれ調整する。保存シーンは個別の `*_probe.py` で実測する。
- `gate.py` は出入口と扉の機構、日差しと廊下の照明を担当。 `threshold.py` は靴の回転と接地、`threshold_probe.py` はソール・床・敷居・扉の幾何検査、`aperture_track.py` は画面での光の幅を比較する。
- `reel.py` の `PLAN` は36シーンの保存版と本描画のサンプル数の正本。映像、音声、テロップの出所とフレーム位置もここから参照する。`finish.py` はカット単位に色と拡散光、時刻、ニュースを合成し、映像だけをH.264にする。カットの選択、入力シーン、合成条件、テロップ画像の識別値が変われば別ファイルを作る。全編の連結時にv08のAACを一度だけコピーする。
- `match.py` は片側を原作に固定し、描画時の確認画像、色合わせ後の試写、実際の書き出し後のフレームを別々に比較する。1カット3時点の108組。内容と色の判断用で、演技の一致の採点には使用しない。

## OpenCVを用いた再造形

1. `actor_capture.py`、`plant_track.py` で原作とポーズの計測をカット内の時刻でそろえる。顔に関しては MediaPipe の特徴点から出発し、`cv_features.py` で OpenCV の Lucas–Kanade 法による前後追跡を照合。遮蔽や極端な寄りには個別処理が必要。
2. `read_performance.py`、`read_skeleton.py`、`read_wardrobe.py` が基準シーンの投影、骨格、衣装、指の姿勢を採取。基準シーンのSHA-256を記録し、不一致は中断する。目・膝・足などのフレーム間追跡は原作側とCG側で別に記録する。Blenderの前腕・すねはボーン原点と手首・足首が異なるため、末端の独立した姿勢を使う。
3. `camera_fit.py` は31・32の姿勢とレンズ、画面中心のずれを扱う。`reconstruction.py` は OpenCV の solvePnP と投影ヤコビアンで頭の向きと位置を推定し、目、唇、頬などの動きを顔のメッシュに補う。レンズと奥行きを同時には一意に決められない。眼鏡やマスク下など見えない部分の形状は3Dデザイン。モデルに合わせた投影の残差は、学習に使っていない特徴による精度評価や本人による映像確認とは異なる。
4. `cvplayer.py` が元シーンから別版を作る。`dermal.py` は `cv_atlas.py` で選んだ肌色と凹凸、`ocular.py` は角膜・まぶた・視線、`phoneme.py` は口元、`groom_close.py` と `crownhair.py` は髪、`respirator_fit.py` はマスクを扱う。極端な寄りの29には `gaze_track.py` を使う。
5. `dexterity.py` で親指、手のひら、4本の指を連続した面にする。端末、操作盤、膝など各場面で手指を再調整する。`hand_probe.py`、`action_probe.py`、`latex_probe.py`、`grasp_probe.py` で保存済みシーンを開き、対象の面・外接モデル・床との関係をカット別に検査する。衣装のしわや服同士については試写も使って確認する。

6. 04のフードは `read_tailoring.py` で腕を上げる動きを拾い、`raglan.py` で左右の袖と胴の共有頂点を作る。前髪の押さえと解放、布の縁、しわは別に動かす。07の肩越しの振り返りは `turning_coat.py` と `windstrands.py`、09の留め具は `selvedge.py` と `glove_seams.py` で仕上げる。
7. 29のマスクは `mould.py` の3D投影と原作21コマの陰影から表面の色を決める。33・34は `viseme.py` で原版の子音と母音の時刻を反映し、`sitting_finish.py` が座った姿勢に襟と顎を合わせる。35は `cv_handoff.py` と `cv_transfer.py` が指先と端末の追跡結果を姿勢に変換し、`grasp_fit.py` が接触と曲げ角を含む誤差を PyTorch の CPU で最小化する。画面位置の計測と3Dの干渉検査は別に実施する。

8. 02・03は `cv_deck.py` から `pov_player.py` へ接地位置を渡す。`knee_silhouette.py` が評価後の衣服を標本化し、`cv_tuck.py` が原作とカメラから見た膝の軌道を合わせる。`patella.py` と `jacket_peak.py` は裾を引き、足首を傾け、前身頃を立体化する。膝の投影誤差、靴底と基準面の距離、両手のカット間差は別の検査項目。
9. 13の鞄の持ち手と袖は `cv_swing.py` から `market_knit.py`、19のキャスターは `broadcast.py` から `cv_broadcast.py` と `on_air.py`、27の袖と機器は `pour_look.py` へ渡す。19の2度目の計測は色調整後の初回映像が入力となる。髪は頭部のローカル座標で一度造形し、くり返す瞬きやうなずきに同じ分け目を使う。
10. 28では `switch_lens.py` と `lab_fitting.py` で新しく描いた図面を反射方向に合わせ、`glove_light.py` は手袋のしわと指の曲がりに合わせた計器の返りを担当する。33・34では `age_surface.py` が目元と頬などの高低差を補い、`speech_check.py` が同じ発話の時刻に対して口の開きを点検する。推定した凹凸は実寸を測ったものではない。

11. 11は `read_dive.py` の頭部座標と `cv_dive.py` の髪の外縁を `wind_jump.py` で結び、毛束の長さを保つ14区間のガイドに変換する。`leap_gust.py` と `jump_tailor.py` が毛束、袖、鞄、姿勢、追従するカメラを更新する。`dive_check.py` で回り込みの前後の投影を確認し、手・装備・袖・靴と屋上の接触を別々に測る。

12. 35の留め具・吸気口などは `read_valve.py`、`cv_valve.py` で12点の画面位置を時系列化。元の口元とベルトの座標系に合わせ、`breathing.py` で本体、`brass.py` で紐と金具、`last_fold.py` で襟元と耳を組む。`valve_fit.py` は本体の移動・回転を調整して手の動きとの干渉を調べられる状態で保存する。
13. 24を初期シーンから作り直す場合、`north_wind.py extract` で保存済みの `r65h` から作る23部品のライブラリを使う。旧来の生成関数を置き換えた部分であり、このライブラリか制作原本の保管が必要。配布済みのシーンを開く際には不要。
14. 22は `read_hideout.py` がカメラから見た顔と袖の位置を計測し、`cv_press.py` が原版と旧3Dの差から眉間やあごの起伏、肌の色の変化、袖のしわを計算する。`weight_of_news.py` で表情、歯、涙、衣服に反映し、`shelter_light.py`、`shelter_finish.py`、`half_light.py` でパーカーの合わせと縫い目、髪の光沢、スマホの反射を作る。光源を受ける物体を限定し、肌と端末を独立に調整する。
15. 22の手元は `cradle_pivot2` の端末、カメラ、手首を保つ。`weigh_fingers.py` は原版の追跡と手作業の補助点から、3次元の関節位置をPyTorchのCPU上で最適化する。`knuckle_flow.py` は変位を手の内部まで滑らかに伝え、指を曲げた面の折り返しを抑える。`knuckle_probe.py` で下地を確認して、`weight_of_news.py` が端末の縁に当たる力を周囲に分配する。保存後に `hand_probe.py`、`closet_probe.py`、`reading_probe.py` で手指の交差、衣服や端末との干渉、投影と測定の差を別々に検査する。画面に映らない指先や関節の位置には推定が含まれる。`lining_probe.py` では視線が襟の裏の皮膚まで届く範囲を測定する。

16. 26・31・32は `plant_masks.py` と `silhouette.cpp` で3Dの服や顔を部位別に投影し、`cv_hall_light.py` で原版と明暗を比較。`hall_wash.py`、`rain_fleece.py`、`rain_hair.py`、`sunbreak.py` が室内光、濡れた布、前髪の動きと逆光、`shallow.py` が浅い水としぶきを作る。
17. 31・32では `read_brace.py` と `read_balance.py` が手足・カメラの座標を取り出し、`cv_brace.py`、`cv_heave.py`、`cv_footfall.py` が原版の基準点をフレーム間で往復追跡。`brace_fit.py`、`brace_relax.py` と `balance_fit.py` は指の接触を保った腕の動き、靴底と膝の支持、カットをまたぐ足の位置を合わせる。`lean_forward.py`、`palm_turn.py` と `balance_set.py` でシーンに反映する。
18. `brace_shapes.py` で得た形状から `brace_contacts.py`、`sliding_arms.py`、`balancing_guard.py` が服と小物を分割し、`contacts.cpp` で形状を近似する凸包同士の距離を計算。保存したシーンを再評価し、`brace_probe.py`、`floor_probe.py`、`hand_probe.py` で交差と接地を検査する。`build_flow.py` の各拡張は作業用ディレクトリにビルドし、`support_check.py` で接触と前後関係を確かめる。Blenderでの再生にはこれらの拡張は不要。

19. 工場で姿勢が大きく変わる区間は `stance_roll.py` で靴の向きを連続化し、`arm_gesture.py` と `sweep_block.py` で重心移動前の左手を調整する。`wet_fold.py`、`shirt_pattern.py`、`gathered.py` が膝の折れ、裾と胴の生地を構成し、`wet_cotton.py` が骨の動きと床の高さに合わせる。`pleat_probe.py` はヒップの内側でつなぐ縫い代を区別し、露出する部分の折り返しと体や上着との干渉を測る。`amber_pool.py` は床の反射や髪、服の光沢とカメラの寄りを調整する。
20. 35の閉眼は `read_farewell.py` でまぶたの上下9点ずつを画面に投影する。`last_blink.py` が上まぶたに追従する面の色とまつ毛の形をキーで変える。`cv_tearful.py` が同じ位置の目頭・眼球周辺や上下の皮膚の輝度を同時刻の原版と比較する。瞳や白目が隠れる時間はその測定から除外する。

21. 19の髪を `cv_sweep_news.py` で原寸の切り出しに投影し、`broadcast_return.py` と `anchor_finish.py` で分け目、額と首の明暗を調整する。比較は同じフレームの同一座標で、原作・変更前・変更後のすべてで輪郭を得たところに限定する。
22. 31・32は `read_rim.py` でカメラとマスクの金具を測り、原作の疎な目印から `cv_rim.py` が前後両方向の動きを追う。反対側のフィルターなど隠れて特定できない地点を除く。`rim_fit.py` で両カットに共通する形状と、フレームごとの位置・角度を求める。`rim_cast.py` はゴムの曲面、鼻当て、留め具、バンドを立体化する。`read_rim.py` を完成シーンにもう一度通し、画面への投影誤差を検査する。測るのは小道具の指定点とその投影。演者全体の再現率を示すものではない。
23. `service_light.py` と `factory_detail.py` で床面の光、飛沫の厚み、配管や装置の反射を調整する。`plant_masks.py` はカメラと人物を更新するたびに実際の面から部位を取り直す。`cv_hall_light.py` では同じ位置で原作と比較する。煙の遮蔽と輪郭の不一致によって、原作側で別の物体を含むことがある。
24. 35は `cv_glints.py` で光の位置を測る。`rain_iris.py` で角膜に映る光と頬を流れる涙の形を変え、`read_farewell.py` で変更前後のまぶたを再投影する。涙の太さを変えても閉じる時刻と瞳の向きを保つ。

25. `under_steam.py` から `service_hair.py`・`service_wool.py`・`knit_shadows.py`・`sleeve_high.py` を呼び、毛束と髪の反射、袖口、上着の折り目、金具の仕上げを変更する。`cuff_probe.py` でボーンに追従する両袖口が脚や胸などに食い込まないかを調べる。

### 工場での視線と手の位置

- [under_steam](cg/under_steam.py) は工場の場面の後処理。照明、布、額の髪と顔の水滴を調整する。31の水面に映り込む蛍光灯の細い光には [sliver](cg/sliver.py)、31・32共通のマスクの縁と頬や耳の接する箇所には [temple_glass](cg/temple_glass.py) を使う。目、口元の装具、小道具の奥行きを別々に保つ。
- [cv_flare](cg/cv_flare.py) と [cv_catchlight](cg/cv_catchlight.py) は原版から開閉、角膜の光、頬の明るさと光る薬きょうの短い軌跡を読む。[reflected_arc](cg/reflected_arc.py) はカメラを寄せた後の目印の誤差を頭の動きで補正し、マスクは逆の変換で保つ。薬きょうは手前を通り、地面で跳ねる。反射と陰影は [smoke_light](cg/smoke_light.py)、まぶたと袖は [return_light](cg/return_light.py) で仕上げる。
- [frame_support](cg/frame_support.py) が保存済みシーンを読み込み、マスクと肌の頂点を取得。[support_angle](cg/support_angle.py) で接触を避けるための面と最終カメラの投影を用意し、[brace_relax](cg/brace_relax.py) で左右の肩と肘、道具の位置を再計算する。袖の付け根と肘については [damp_jersey](cg/damp_jersey.py) で生地の厚みと陰影を調整する。道具に対する手の相対位置は固定し、目に重なりやすい縁の投影も制限する。探索中の近似判定とは別に、[sight_probe](cg/sight_probe.py) が目とカメラの間、[stitch_probe](cg/stitch_probe.py) が袖と胸の接続、[arc_probe](cg/arc_probe.py) が薬きょうと動作の干渉を調べる。条件は[再現手順](RUNBOOK_JA.md)に記した。

## 科学者の動作と衣装

`white_slots.py` が部品の見えている範囲と奥行きを書き出す。`cv_fiber.py` は原作から追った明暗の筋を該当する袖の面へ写す。座った姿勢の2カットでは同じ変位を引きと寄りの両方に適用する。`oil_stains.py` から衣装の重なり、膝の曲がり、支えた手、ボタン、光、レンズと髪のすき間を調整する。`coat_contact.py` は脚の周りで裾が足にめり込む場所を求め、必要な変位を近くの面にも分散する。

C30のスイッチ操作は `read_switchbox.py` の3D基準点と `cv_pendant.py` の2D観測を `hand_rise.py` で結合する。原作で隠れた金具の位置は観測に含めない。`cloth_solid.cpp` と Python で手袋の厚み・指の長さ・ケースの角と指の回り込みを調整し、スイッチ、腕、手袋に同じ時刻の変形を入れる。撮影用シーンを開くとき、この計算用DLLは不要。保存後の検査と再計算手順は[再現手順](RUNBOOK_JA.md#科学者の手姿勢と白衣を再計算する場合)を参照。

## 煙とボリューム

排水口、路地、屋上の捜索灯、煙突、配管では、流体の計算と最終描画を分ける。C++ の `vortex.cpp`、Blenderの `flow.py` 等で得た時間変化を OpenVDB 連番に保存。計算結果を使うシーンは元の連番を読み込む。煙の1コマ目しか埋め込まれない構成を避けるため、画像とフォントをパックし、煙の連番は編集用シーンに付属する別フォルダーに置く。使用する版と確認の範囲は案件記録に残す。

## 既存の作業データと新規出力

`HAI_ROOT` は既存のEドライブ作業場所。追加版は `HAI_PROJECT` 配下の Blender、Renders、Frames、Cache、Exports の各 `HAI_VERSION` に出力する。作業中にPCの保存規定が更新されたため、`config.Editions` がタグ単位で既存の保存場所を優先する。同じタグが同一用途の2箇所にあればエラーで止める。移行・削除処理はない。TEMP等はジョブプロセスにだけ指定する。

## 受け渡しと編集

- `portable_cache.py` は煙の連番を `02_BLENDER/FX` に複製し、ハッシュを取る。`delivery_scene.py` は画像を埋め込み、相対参照とカメラの初期表示を設定する。各シーンを開き直し、外部データ・アクション・シェイプキーを数え、煙がある場合は `--volume` で全コマの参照を確認できる。
- `edit_bin.py` はカラー調整と字幕を合成した36本と、原作音声の再生区間を48 kHzステレオのWAVにしたものを用意する。`timeline.py` がそれらを Blender のビデオシーケンサーに配置する。`edit_check.py` は各カットの頭と末尾をエンコード済み映像と見比べる。3Dの形状を変更したら、該当カットの再レンダーと映像の更新が必要。
- `parallel_edit.py` は合成済みの縦映像と原版を同じ時刻で並べる。`parallel_check.py` は両領域を個々の元映像と前後フレームを含めて比較。`audit.py` は各出力の時刻と復号、原音との一致を検査する。検査結果と人による試聴は分けて残す。

10・27の頭部は `side_rig.py` で別カットから取り込む。Blender の Append ではリンクがなくても取り込み元の絶対パスがデータの再利用用に残る。`delivery_scene.py` では既知の2ファイルに限定し、ローカルID、外部リンクなし、画像の内蔵を検査してから配布コピーのパスだけを空にする。元ファイル名、SHA-256、ID一覧のハッシュを残し、再読込後にも照合する。`profile_check.py` は本番と配布版の全コマで頭部の部品名、材質、各部の変換行列、評価後の頂点数と頂点座標の標本を比較する。

## 投稿用の画像・テキスト・字幕

- `posters.py final` は07の116コマ目から縦と横のサムネイルを作る。`uhd` は縦だけ同じ場面を2160×3840で再描画した静止画に切り替える。横は両者に同位置・同倍率の切り出しを適用。動画の解像度とは独立。確認用の縮小画像、使用した原版・カット・フォントのハッシュを記録。
- `captions_ja.py` は原版の5つの発話、語間の時間、試聴から採った音のキューを任意字幕にまとめる。`tools/studio/editorial_captions.py` で指定幅を確認し、FFprobeでSubRipを読み直して全区間の開始と長さを照合する。字幕のオン・オフ、各端末上の字間や自動改行はプレーヤーによる。
- `publish_materials.py` は[YouTube原稿](YOUTUBE_DRAFTS_JA.md)を基に2本分のタイトルと本文を個別に保存し、比較版の時刻をカット表と照合する。`--check --final` でメディアのハッシュや尺も照合する。いずれもアカウントの投稿・設定を行わない。

## 検査と運用

書き出した画像のサイズ・色・破損・欠番を確認する。失敗時は設定とシーンのハッシュを照合し、同じ内容の不足分から再開する。カット別の計測結果と映像・音声検査、画面レビュー、ユーザー採用、公開を個別に記録する。ローカルのBlenderアドオンや作業中のシーン、Studioの共通APIやUI、原版の公開設定には変更を加えない。
