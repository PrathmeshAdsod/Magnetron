"""Trusted isolated parser. Inputs and FFmpeg output remain bounded; no semantic judge."""
import base64
import io
import json
import math
import subprocess
import sys
import wave
from PIL import Image, ImageOps


def run(args, timeout=8):
    # Outer worker also bounds time, bytes, memory and container lifetime.
    result = subprocess.run(args, capture_output=True, timeout=timeout)
    if result.returncode:
        raise ValueError('Decoder rejected input')
    return result.stdout


def inspect(kind):
    path = '/input/media.bin'
    if kind == 'image':
        Image.MAX_IMAGE_PIXELS = 4_000_000
        with Image.open(path) as original:
            if original.format not in {'PNG', 'JPEG', 'WEBP'} or getattr(original, 'n_frames', 1) != 1:
                raise ValueError('Only still PNG/JPEG/WebP admitted')
            if original.width * original.height > 4_000_000:
                raise ValueError('Pixel budget exceeded')
            original.load()
            image = ImageOps.exif_transpose(original).convert('RGB')
            dimensions = list(image.size)
            image.thumbnail((960, 960))
            # Fresh image omits EXIF, comments and other source metadata.
            clean = Image.new('RGB', image.size)
            clean.paste(image)
            buffer = io.BytesIO()
            clean.save(buffer, 'JPEG', quality=85)
            return {'kind':kind, 'dimensions':dimensions, 'orientation_applied':True,
                    'semantic_understanding':'not_established', 'derivative':base64.b64encode(buffer.getvalue()).decode(),
                    'derivative_type':'image/jpeg', 'observation_coverage':'full_still_pixels'}
    probe = json.loads(run(['ffprobe','-v','error','-protocol_whitelist','file',
        '-format_whitelist','wav,flac,mp3,ogg,mov,matroska,webm','-show_streams','-show_format','-of','json',path]))
    streams = probe['streams']
    duration = float(probe['format'].get('duration', 0))
    if not math.isfinite(duration) or not 0 < duration <= 30 or len(streams) > 3:
        raise ValueError('Duration/stream budget exceeded')
    common = ['ffmpeg','-v','error','-xerror','-nostdin','-threads','1','-max_alloc','32000000',
        '-protocol_whitelist','file','-format_whitelist','wav,flac,mp3,ogg,mov,matroska,webm','-i',path]
    if kind == 'speech':
        audio = [s for s in streams if s['codec_type'] == 'audio']
        if len(audio) != 1 or any(s['codec_type'] != 'audio' for s in streams) or int(audio[0]['channels']) > 2:
            raise ValueError('One mono/stereo audio stream required')
        raw = run(common + ['-map','0:a:0','-vn','-t','30.01','-ac','1','-ar','16000','-f','s16le','pipe:1'])
        if not 0 < len(raw) <= 960_320 or len(raw) % 2:
            raise ValueError('Audio sample budget exceeded')
        import array
        samples = array.array('h',raw)
        if sys.byteorder != 'little': samples.byteswap()
        rms = math.sqrt(sum(v*v for v in samples)/len(samples))
        buffer = io.BytesIO()
        with wave.open(buffer,'wb') as handle:
            handle.setnchannels(1); handle.setsampwidth(2); handle.setframerate(16000); handle.writeframes(raw)
        return {'kind':kind,'duration_ms':len(samples)/16,'source_channels':int(audio[0]['channels']),
            'peak':max(map(abs,samples)), 'rms':round(rms,3),
            'clipped_samples':sum(abs(v)>=32767 for v in samples),'downmix':'mono_reference_preview_only',
            'semantic_understanding':'not_established','derivative':base64.b64encode(buffer.getvalue()).decode(),
            'derivative_type':'audio/wav','observation_coverage':'decoded_full_audio'}
    video = [s for s in streams if s['codec_type'] == 'video']
    if len(video) != 1 or any(s['codec_type'] not in {'video','audio'} for s in streams):
        raise ValueError('One video track and optional audio required')
    v = video[0]
    if int(v['width'])*int(v['height']) > 1280*720:
        raise ValueError('Video pixel budget exceeded')
    # Decode every video frame in the admitted window. This establishes integrity, not content absence.
    run(common + ['-map','0:v:0','-t','30.01','-an','-f','null','-'])
    # A normalized playable preview retains audio, strips metadata and uses bounded dimensions/rate.
    raw = run(common + ['-map','0:v:0','-map','0:a:0?','-t','30','-map_metadata','-1',
        '-vf','scale=640:360:force_original_aspect_ratio=decrease:force_divisible_by=2','-r','12',
        '-c:v','libx264','-threads','1','-preset','ultrafast','-crf','28','-c:a','aac','-ac','2',
        '-movflags','frag_keyframe+empty_moov','-f','mp4','pipe:1'])
    if len(raw)>3_000_000: raise ValueError('Preview byte budget exceeded')
    return {'kind':kind,'duration_ms':duration*1000,'dimensions':[int(v['width']),int(v['height'])],
        'source_time_base':v['time_base'],'rotation_normalized':True,'semantic_understanding':'not_established',
        'derivative':base64.b64encode(raw).decode(),'derivative_type':'video/mp4',
        'observation_coverage':'full_video_decode_content_requires_full_source_review'}


try:
    print(json.dumps({'ok':True,'inspection':inspect(sys.argv[1])},allow_nan=False))
except Exception:
    print(json.dumps({'ok':False,'reason':'Input is corrupt, unsupported or exceeds the bounded decoder contract'}))
    sys.exit(2)
