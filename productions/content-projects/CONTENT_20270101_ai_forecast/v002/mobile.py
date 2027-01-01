"""Streamable review copy. Keep the AAC, frame count, geometry and original master."""
from edit import *
def mobile():
    folder=EXP/'review'
    folder.mkdir(exist_ok=False)
    src=EXP/(NAME+'.mp4')
    dst=folder/(NAME+'-review.mp4')
    ff('-n','-v','error','-i',src,'-map','0:v','-map','0:a','-c:v','libx264','-preset','medium',
       '-threads','10','-crf','19','-maxrate','4050k','-bufsize','6000k','-g','48',
       '-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
       '-c:a','copy','-movflags','+faststart',dst)
    stats=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,nb_frames,width,height,avg_frame_rate,duration,sample_rate,channels','-of','json',dst]))['streams']
    v,a=stats
    assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1080,1920,'24/1',load(HERE/'edit.json')['frames'])
    assert np.array_equal(pcm(dst),pcm(src))
    ff('-v','error','-xerror','-i',dst,'-f','null','-')
    data=dict(path=dst.relative_to(HOME).as_posix(),bytes=dst.stat().st_size,sha256=digest(dst),streams=stats,same_decoded_audio=True,master=digest(src))
    save(HERE/'review.json',data)
    print(data)
if __name__=='__main__':mobile()
