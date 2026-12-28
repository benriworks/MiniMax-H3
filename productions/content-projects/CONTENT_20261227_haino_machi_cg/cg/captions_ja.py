"""Optional closed captions for either film. Never burn these into the master."""
from reel import *
sys.path.insert(0,str(SRC.parents[3]))
from tools.studio.editorial_captions import phrase_lines,glyph,PROTECTED
from tools.studio.explainer_canvas import FONT

SRT='Hai-no-Machi_v01.ja.srt'
KEEP=PROTECTED+('有毒ガス','臨時ニュース','自衛隊','隔離施設','全面的に','プロジェクト')
# Only the actual speech is transcribed. For the faint voice at 105 s keep the
# fact it can be heard. No inferred message or translation from the phone prop.
CUES=[
    (0.080,3.060,'（風を切る音と荒い息）'),
    (4.020,6.850,'（低く響く音楽）'),
    (8.380,9.940,'（ドンと響く着地音）'),
    (10.520,13.740,'（凪の息が弾む）'),
    (14.870,16.650,'（衣ずれ）'),
    (20.680,23.030,'（金属の扉がきしむ）'),
    (23.280,25.420,'（重い足音）'),
    (30.120,33.160,'（弦の音が高まる）'),
    (37.830,39.960,'（遠くでサイレン）'),
    (40.680,42.500,'（布を引く音）'),
    (42.740,44.510,'（留め具がカチッと鳴る）'),
    (47.380,49.070,'（乾いた破裂音）'),
    (50.020,51.650,'（銃声）'),
    (51.770,54.410,'（激しい風の音）'),
    (56.720,59.040,'（布が勢いよく広がる音）'),
    (60.060,63.320,'（街のざわめき）'),
    (65.100,68.500,'（何かが噴き出す音）'),
    (70.300,74.670,'（何人もせき込む）'),
    (75.390,79.510,'（階段を駆け上がる足音）'),
    (80.500,83.510,'（低いうなり声）'),
    (85.110,88.330,'（いくつものうなり声が重なる）'),
    (90.252,91.461,'臨時ニュースです。',19),
    (91.461,94.636,'市内全域で、有毒ガスによる'+'\n'+'汚染が広がっています。',19),
    (95.252,97.293,'政府は自衛隊を派遣し、',20),
    (97.293,99.756,'市の境界を'+'\n'+'全面的に封鎖しました。',20),
    (100.252,102.719,'住民は、症状の有無にかかわらず、',21),
    (102.719,104.864,'全員が隔離施設へ移送されます。',21),
    (105.122,107.370,'（かすかな話し声）'),
    (107.500,109.680,'（凪が鼻をすする）'),
    (110.150,113.720,'（風の音と荒い呼吸）'),
    (120.230,122.330,'（金属の留め具が外れる音）'),
    (125.080,128.000,'（水の流れる音）'),
    (131.440,134.770,'（くぐもった声）'),
    (135.480,137.990,'（科学者が笑う）'),
    (138.640,139.970,'（電子音）'),
    (145.000,147.060,'（息をのむ音）'),
    (150.010,152.460,'（激しい水音）'),
    (152.870,154.820,'（金属がこすれる音）'),
    (155.000,157.000,'（銃声）'),
    (157.180,159.680,'（小さな破片が落ちる音）'),
    (160.198,162.116,'残念だな……。',33),
    (162.116,163.940,'私を止めても、',33),
    (164.298,166.338,'このプロジェクトは……',34),
    (166.338,167.711,'終わらない。',34),
    (168.060,170.660,'（静かな弦の音楽）'),
    (171.320,173.080,'（凪が鼻をすする）'),
    (174.090,175.930,'（足音と鳥のさえずり）'),
    (176.020,178.970,'（重い扉が閉まる）')]
WORDS={19:'臨時ニュースです。市内全域で、有毒ガスによる汚染が広がっています。',
       20:'政府は自衛隊を派遣し、市の境界を全面的に封鎖しました。',
       21:'住民は、症状の有無にかかわらず、全員が隔離施設へ移送されます。',
       33:'残念だな……。私を止めても、',34:'このプロジェクトは……終わらない。'}

def clock(s):
    t,m=divmod(round(s*1000),1000)
    return f'{t//3600:02}:{t//60%60:02}:{t%60:02},{m:03}'

def produce(check=False):
    diag=jget(SOURCE/'dialogue.json')
    assert audio_sha(MASTER)==TRACK
    rows=[];audit=[];last=0
    for i,(a,b,t,*speaker) in enumerate(CUES,1):
        assert last<=a<b<=TOTAL/FPS and b-a>=1.1,(i,a,b,t)
        last=b
        lines=phrase_lines(t,846,52,protected=KEEP)
        assert len(lines)<=2 and all(m and m[0] not in '、。，……' for m in lines),lines
        widths=[glyph(m,52,'white').width for m in lines]
        assert max(widths)<=846 and ''.join(lines)==t.replace('\n','')
        if speaker:
            n=speaker[0]
            assert CUTS[n].start/FPS<=a<b<=CUTS[n].stop/FPS
        rows.append(f'{i}\n{clock(a)} --> {clock(b)}\n'+'\n'.join(lines)+'\n')
        audit.append({'cue':i,'start':a,'end':b,'width_px':widths,'lines':lines,'speech':speaker})
    for k,w in WORDS.items():
        v=[x for x in audit if x['speech']==[k]]
        assert ''.join(''.join(x['lines']) for x in v)==w
        assert all(abs(data-diag[str(k)][key])<.00051 for data,key in [(v[0]['start'],'start'),(v[-1]['end'],'end')])
    data='\n'.join(rows).encode('utf-8')
    dest=POST/SRT
    POST.mkdir(parents=True,exist_ok=True)
    if not check and not dest.exists():
        with open(dest,'xb') as f:f.write(data)
    assert dest.read_bytes()==data
    info=inspect(dest)['streams'][0]
    assert info['codec_name']=='subrip'
    packets=json.loads(run('ffprobe','-v','error','-show_packets','-of','json',dest,stdout=sp.PIPE).stdout)['packets']
    assert len(packets)==len(audit)
    for p,x in zip(packets,audit):
        assert round(x['start']*1000)==int(p['pts']) and round(x['end']*1000)==int(p['pts'])+int(p['duration'])
    manifest={'sha256':sha(dest),'font':FONT.name,'font_sha256':sha(FONT),'font_px':52,'max_width':846,
        'reference_audio':TRACK,'timing_source':sha(SOURCE/'dialogue.json'),'cue_count':len(audit),'results':audit}
    jput(QC/'closed_captions.json',manifest)
    print(SRT,len(packets),'cues. Max width',max(max(x['width_px']) for x in audit))
    for x in audit:
        if x['speech'] or len(x['lines'])>1:print(x['cue'],x['lines'],x['width_px'])
if __name__=='__main__':produce('--check' in sys.argv)
