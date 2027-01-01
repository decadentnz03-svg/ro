"""GitHub Actions motion check. Read the audio-only track supplied by the owner."""
import argparse
import os
import json
import subprocess
from pathlib import Path

import numpy as np
import stage
from check_routes11v4 import check_poses, pixels, routes
from episodes.ep11v4_clock import END
import render11v4 as movie


def review(source, target):
    if os.environ.get('GITHUB_ACTIONS') != 'true':
        raise RuntimeError('Use the GitHub Actions runner for this cut.')
    if target.exists() or target.resolve() == source.resolve():
        raise FileExistsError(target)
    gate = json.loads((target.parent/'lighting-qa-v5.json').read_text())
    if gate.get('passed') is not True or len(gate['shots']) != 10:
        raise RuntimeError('V5 lighting gate is closed')
    report = routes()
    report['version'] = 'EP11 V5'
    stage.select_cast('jax20_ai1')
    movie.setup(1080)
    poses = {}
    tmp = target.with_suffix('.partial.mp4')
    cmd = [
        'ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y',
        '-f','rawvideo','-pixel_format','rgb24','-video_size','1080x1920',
        '-framerate','30','-i','pipe:0','-i',str(source),
        '-map','0:v:0','-map','1:a:0','-map_metadata','-1',
        '-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
        '-c:v','libx264','-threads','2','-crf','15','-preset','fast',
        '-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709',
        '-c:a','copy','-movflags','+faststart',str(tmp)
    ]
    previous = None
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        with proc.stdin as pipe:
            for frame in range(END):
                rgb = movie.frame(frame)
                pixels(frame, rgb)
                if np.array_equal(previous, rgb):
                    raise ValueError(f"Frozen at {frame}")
                previous = rgb
                poses[str(frame)] = movie.performance()
                pipe.write(rgb.tobytes())
                if frame % 30 == 0:
                    print(frame, flush=True)
        if proc.wait():
            raise RuntimeError("Workprint encoding failed")
    report['motion'] = check_poses(poses)
    probe = subprocess.check_output([
        'ffprobe','-v','error','-show_streams','-of','json',str(tmp)])
    video, audio = json.loads(probe)['streams']
    if (video['width'],video['height'],video['avg_frame_rate'],int(video['nb_frames'])) != (1080,1920,'30/1',END):
        raise ValueError("Unexpected review geometry or timing")
    if audio['channels'] != 2 or int(audio['sample_rate']) != 44100:
        raise ValueError("Expected the supplied stereo audio")
    report['sync_ms'] = round(1000*(float(video['duration'])-float(audio['duration'])), 3)
    if abs(report['sync_ms']) >= 1000/30:
        raise ValueError("Sound duration differs by at least one frame")
    def audio_digest(path):
        return subprocess.check_output([
            'ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-c','copy',
            '-f','hash','-hash','sha256','-']).decode().strip()
    if audio_digest(source) != audio_digest(tmp):
        raise ValueError("The AAC packets have changed")
    report['audio_packets_match'] = True
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(tmp),
                    '-map','0:v','-map','0:a','-f','null','-'],check=True)
    tmp.replace(target)
    target.with_suffix('.json').write_text(json.dumps(report, indent=2))
    print(report)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('target', type=Path)
    args = parser.parse_args()
    review(args.source, args.target)
