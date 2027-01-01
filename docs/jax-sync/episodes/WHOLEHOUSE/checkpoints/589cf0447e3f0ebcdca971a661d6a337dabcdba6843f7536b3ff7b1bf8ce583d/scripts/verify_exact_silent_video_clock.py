"""Strict exact clock checks independent of incidental FFprobe JSON metadata."""
from fractions import Fraction
from pathlib import Path
import json, subprocess
class ClockMismatch(ValueError):pass
def check(ok,field,expected,actual):
    if not ok:raise ClockMismatch(f"clock {field}: expected {expected!r}; observed {actual!r}")
def rational(value,field):
    try:return Fraction(value)
    except (ValueError,TypeError,ZeroDivisionError) as exc:raise ClockMismatch(f"clock {field}: invalid rational {value!r}") from exc
def check_probe(probe,width,height,fps,time_base,frame_count,pts_step):
    # Exactly one actual video stream, zero audio/subtitle/other streams.
    streams=probe.get("streams",[])
    check(len(streams)==1,"stream count",1,len(streams))
    st=streams[0]
    for key,expected in (("codec_type","video"),("width",width),("height",height)):
        check(st.get(key)==expected,key,expected,st.get(key))
    check(rational(st.get("r_frame_rate"),"r_frame_rate")==Fraction(fps),"r_frame_rate",str(Fraction(fps)),st.get("r_frame_rate"))
    check(rational(st.get("time_base"),"time_base")==Fraction(time_base),"time_base",str(Fraction(time_base)),st.get("time_base"))
    check(Fraction(pts_step)*Fraction(time_base)==1/Fraction(fps),"required rational PTS cadence",str(1/Fraction(fps)),str(Fraction(pts_step)*Fraction(time_base)))
    fs=probe.get("frames",[])
    check(len(fs)==frame_count,"frame count",frame_count,len(fs))
    for i,row in enumerate(fs):
        check(row.get("media_type")=="video",f"frame[{i}].media_type","video",row.get("media_type"))
        v=row.get("best_effort_timestamp")
        check(type(v) is int and v==i*pts_step,f"frame[{i}].best_effort_timestamp",i*pts_step,v)
    # Extra tags/disposition/etc are not the clock or source proof. Keep actual keys
    # in technical output without printing metadata strings or private content.
    return {"required_stream_fields":{k:st[k] for k in ("codec_type","width","height","r_frame_rate","time_base")},
            "extra_stream_key_names":sorted(set(st)-{"codec_type","width","height","r_frame_rate","time_base"}),
            "actual_frame_count":len(fs),"actual_first_pts":fs[0]["best_effort_timestamp"],"actual_last_pts":fs[-1]["best_effort_timestamp"]}
def verify_video_clock(path,width,height,fps,time_base,frame_count,pts_step):
    data=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_frames","-show_streams","-show_entries",
        "stream=codec_type,width,height,time_base,r_frame_rate:frame=media_type,best_effort_timestamp","-of","json",str(path)]))
    out=check_probe(data,width,height,fps,time_base,frame_count,pts_step)
    print("ACTUAL EXACT SILENT VIDEO CLOCK REQUIRED FIELDS",Path(path).name,json.dumps(out,sort_keys=True),flush=True)
    return out
