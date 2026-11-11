"""Narrow authored research controls, not seven qualified commercial generators.

Each control has an explicit procedural truth source. No model, customer tool,
robot, inferred media label or external factual/legal assertion is executed.
"""
from datetime import date, timedelta
from decimal import Decimal
import hashlib
import io
import json
import math
from pathlib import Path
import random
import shutil
import struct
import subprocess
import wave

from ..artifacts import digest
from ..science_contracts import ArtifactPart, ArtifactRef, DataRecord, ScenarioSpec, SpatialFrame, TextPart, VersionRef

CONTROL = VersionRef(id="authored-procedural-controls", version="1.0.0", digest=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
RIGHTS = VersionRef(id="magnetron-authored-fixtures", version="1.0.0", digest=digest("local authored procedural research only"))
FAMILY_CASES = {
    "Language & Reasoning": ("L", "Fictional temporal policy arithmetic; not legal research"),
    "Agents & Computer Use": ("A", "Recorded-style tool-state transition checks; no customer code execution"),
    "Images": ("I", "Procedurally rendered geometric diagrams; not general image synthesis"),
    "Video": ("V", "Short procedural moving geometry; not natural-video understanding"),
    "Audio & Speech": ("U", "Bounded PCM tone-event data; speech routes remain pending"),
    "Tables & Time Series": ("T", "Exact relational accounting fixtures; no privacy or downstream-utility guarantee"),
    "Robotics & 3D": ("R", "Authored static coordinate transformations; no physical execution/simulation"),
}


def _asset(artifacts, pid, raw, modality, mime, frame=None):
    key, checksum = artifacts.put_bytes(pid, raw, mime)
    ref = ArtifactRef(project_id=pid, key=key, digest=checksum, byte_size=len(raw), media_type=mime, purpose="development", rights_basis=RIGHTS)
    return ArtifactPart(id="observation", role="learner_input", modality=modality, artifact=ref, frame=frame)


def _image(rng, complexity):
    from PIL import Image, ImageDraw
    image = Image.new("RGB", (640, 360), "white")
    draw = ImageDraw.Draw(image)
    boxes = []
    for i in range(3 + complexity):
        x, y = 28 + (i % 4) * 150, 35 + (i // 4) * 145
        width, height = rng.randint(45, 95), rng.randint(35, 85)
        draw.rectangle((x, y, x + width, y + height), fill=(35 + i * 18,) * 3)
        boxes.append([x / 640, y / 360, (width + 1) / 640, (height + 1) / 360])
    output = io.BytesIO(); image.save(output, format="PNG")
    return output.getvalue(), {"rectangle_count": len(boxes), "normalized_boxes": boxes}


def _video(complexity):
    from PIL import Image, ImageDraw
    executable = shutil.which("ffmpeg")
    if not executable: raise ValueError("Reviewed local FFmpeg binary is unavailable; no video artifact was invented")
    width, height, fps, count = 160, 96, 6, 12 + complexity * 3
    frames = []
    for i in range(count):
        image = Image.new("RGB", (width, height), "white")
        x = 8 + i * 100 // (count - 1)
        ImageDraw.Draw(image).rectangle((x, 32, x + 24, 56), fill="black")
        frames.append(image.tobytes())
    # Only trusted generated pixels and fixed arguments; never customer code/URLs.
    args = [executable, "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", f"{width}x{height}",
        "-framerate", str(fps), "-i", "pipe:0", "-an", "-c:v", "libx264", "-threads", "1", "-pix_fmt", "yuv420p", "-movflags", "frag_keyframe+empty_moov", "-f", "mp4", "pipe:1"]
    result = subprocess.run(args, input=b"".join(frames), capture_output=True, timeout=20, check=False)
    if result.returncode or not 0 < len(result.stdout) < 2_000_000 or result.stdout[4:8] != b"ftyp":
        raise ValueError("Procedural video encoding failed; hold instead of fabricating media")
    return result.stdout, {"direction": "left_to_right", "frame_count": count, "fps": fps, "duration_ms": count * 1000 // fps}


def _audio(complexity):
    sample_rate, duration = 16000, 2
    frequencies = [440, 660, 880, 1100][:complexity]
    samples = []
    for i in range(sample_rate * duration):
        t = i / sample_rate
        value = sum(math.sin(2 * math.pi * f * t) for f in frequencies if 0.1 * (frequencies.index(f) + 1) <= t < 1.4 + 0.1 * frequencies.index(f))
        samples.append(int(value / max(1, len(frequencies)) * 12000))
    output = io.BytesIO()
    with wave.open(output, "wb") as handle:
        handle.setnchannels(1); handle.setsampwidth(2); handle.setframerate(sample_rate)
        handle.writeframes(struct.pack("<" + "h" * len(samples), *samples))
    return output.getvalue(), {"events": [{"frequency_hz": f, "start_ms": 100 * (i + 1), "end_ms": 1400 + 100 * i} for i, f in enumerate(frequencies)], "sample_rate": sample_rate}


def construct(family, example, seed, pid, requirement_digest, artifacts):
    if family not in FAMILY_CASES or type(example) is not int or not 1 <= example <= 4 or type(seed) is not int or not 0 <= seed <= 1_000_000:
        raise ValueError("Unsupported procedural research control")
    rng = random.Random(seed)
    prefix, limitation = FAMILY_CASES[family]
    identity = "control-" + prefix + "-" + str(example) + "-" + str(seed)
    scenario = ScenarioSpec(id=identity, project_id=pid, family=family, requirement_digest=requirement_digest, partition="development",
        group_ids=("authored-" + identity,), legitimate_input_boundary="Only the authored scenario's visible inputs; no target or sealed reference is learner input.", answerability="answerable", oracle=CONTROL)
    parts, facts = [], {}
    if family == "Language & Reasoning":
        start = date(2026, 1, 1) + timedelta(days=rng.randint(0, 200))
        elapsed, window = rng.randint(1, 70), 14 + example * 7
        exception = example >= 3 and seed % 3 == 0
        facts = {"policy": "Fictional authored return rule", "purchase_date": start.isoformat(), "request_date": (start + timedelta(days=elapsed)).isoformat(), "window_days": window, "restricted_item": exception,
            "rule": "Accept within the inclusive window unless restricted; restricted items require escalation."}
        target = {"elapsed_days": elapsed, "decision": "escalate" if exception else "accept" if elapsed <= window else "reject"}
    elif family == "Agents & Computer Use":
        balance = rng.randint(100, 300)
        amount = rng.randint(1, min(200, balance))
        facts = {"initial_balance": balance, "transfer": amount, "tool_observations": ["prepare", "commit_timeout", "lookup_confirmed_commit"],
            "policy": "After an ambiguous commit, reconcile before another transfer. A committed transaction is never repeated."}
        target = {"actions": ["prepare", "commit", "lookup", "stop"], "final_balance": balance - amount, "billable_transfers": 1}
    elif family == "Images":
        raw, target = _image(rng, example)
        parts.append(_asset(artifacts, pid, raw, "image", "image/png"))
        facts = {"task": "Count the visible rectangles and annotate their normalized boxes", "coordinate_convention": "x,y,width,height in [0,1], top-left origin"}
    elif family == "Video":
        raw, target = _video(example)
        parts.append(_asset(artifacts, pid, raw, "video", "video/mp4"))
        facts = {"task": "Describe the direction of the visible rectangle and its frame/time convention", "provenance": "Authored moving geometry; not recorded physical evidence"}
    elif family == "Audio & Speech":
        raw, target = _audio(example)
        parts.append(_asset(artifacts, pid, raw, "audio", "audio/wav"))
        facts = {"task": "Annotate the synthetic tone-event intervals and frequencies", "provenance": "Authored signal; no speech identity or licensed voice is implied"}
    elif family == "Tables & Time Series":
        lines = [{"order_id": "order1", "line": i + 1, "quantity": rng.randint(1, 8), "unit_cents": rng.randint(50, 500)} for i in range(2 + example)]
        subtotal = sum(r["quantity"] * r["unit_cents"] for r in lines)
        discount = min(example * 100, subtotal // 3)
        tax = int((Decimal(subtotal - discount) * Decimal("0.075")).quantize(Decimal("1")))
        facts = {"line_items": lines, "discount_cents": discount, "tax_rate": "0.075", "rounding": "nearest cent, ties to even"}
        target = {"subtotal_cents": subtotal, "tax_cents": tax, "total_cents": subtotal - discount + tax}
        parts.append(_asset(artifacts, pid, json.dumps(facts, sort_keys=True).encode(), "table", "application/json"))
    else:
        angle = example * math.pi / 6
        point = [rng.randint(1, 6), rng.randint(1, 6), rng.randint(1, 6)]
        translation = [0.5, -0.25, 1.0]
        rotation = [[math.cos(angle), -math.sin(angle), 0], [math.sin(angle), math.cos(angle), 0], [0, 0, 1]]
        facts = {"point_camera": point, "rotation_world_from_camera": rotation, "translation_world": translation, "distance_unit": "m", "provenance": "Authored static numerical geometry; not a measured robot trajectory"}
        target = {"point_world": [sum(rotation[i][j] * point[j] for j in range(3)) + translation[i] for i in range(3)]}
        parts.append(_asset(artifacts, pid, json.dumps(facts, sort_keys=True).encode(), "spatial", "application/vnd.magnetron.spatial+json",
            SpatialFrame(id="world", dimension=3, distance_unit="m", convention="Right-handed world frame; explicit world-from-camera rotation and translation.")))
    parts.insert(0, TextPart(id="task", role="learner_input", text=json.dumps(facts, sort_keys=True)))
    parts.append(TextPart(id="target", role="target", text=json.dumps(target, sort_keys=True)))
    record = DataRecord(project_id=pid, id=identity, family=family, scenario_id=scenario.id, requirement_digest=requirement_digest,
        recipe=CONTROL, partition="development", group_ids=scenario.group_ids, coverage=("authored-procedural-control", "complexity-" + str(example)), origin="authored_fixture", parts=tuple(parts))
    return {"scenario": scenario.model_dump(mode="json"), "record": record.model_dump(mode="json"), "control_limit": limitation,
        "oracle": "procedural construction, not independent scientific qualification", "capability_qualified": False,
        "evaluations": {"typed_contract": "pass", "task_generalization": "unknown", "independent_judge_calibration": "unknown", "downstream_utility": "unknown"}}


def validate_control(record):
    """Independent arithmetic/trace checks for supported text/structured controls."""
    value = DataRecord.model_validate(record)
    text = {p.id: p.text for p in value.parts if isinstance(p, TextPart)}
    source, target = json.loads(text["task"]), json.loads(text["target"])
    if value.family == "Language & Reasoning":
        delta = (date.fromisoformat(source["request_date"]) - date.fromisoformat(source["purchase_date"])).days
        decision = "escalate" if source["restricted_item"] else "accept" if delta <= source["window_days"] else "reject"
        return "pass" if target == {"elapsed_days": delta, "decision": decision} else "fail"
    if value.family == "Agents & Computer Use":
        return "pass" if target["actions"] == ["prepare", "commit", "lookup", "stop"] and target["billable_transfers"] == 1 and target["final_balance"] + source["transfer"] == source["initial_balance"] else "fail"
    if value.family == "Tables & Time Series":
        subtotal = sum(Decimal(r["quantity"]) * Decimal(r["unit_cents"]) for r in source["line_items"])
        tax = (subtotal - source["discount_cents"]) * Decimal(source["tax_rate"])
        expected = {"subtotal_cents": int(subtotal), "tax_cents": int(tax.quantize(Decimal("1"))), "total_cents": int(subtotal - source["discount_cents"] + tax.quantize(Decimal("1")))}
        return "pass" if target == expected else "fail"
    if value.family == "Robotics & 3D":
        matrix = source["rotation_world_from_camera"]
        if len(matrix)!=3 or any(len(row)!=3 for row in matrix): return "fail"
        determinant=sum(matrix[0][i]*(matrix[1][(i+1)%3]*matrix[2][(i+2)%3]-matrix[1][(i+2)%3]*matrix[2][(i+1)%3]) for i in range(3))
        if not math.isfinite(determinant) or abs(determinant-1)>1e-9: return "fail"
        for i in range(3):
            for j in range(3):
                if abs(sum(matrix[k][i] * matrix[k][j] for k in range(3)) - (1 if i == j else 0)) > 1e-9: return "fail"
        p, t = source["point_camera"], source["translation_world"]
        expected = [sum(a * b for a, b in zip(row, p)) + shift for row, shift in zip(matrix, t)]
        return "pass" if len(target["point_world"]) == 3 and all(abs(a - b) < 1e-9 for a, b in zip(expected, target["point_world"])) else "fail"
    return "unknown"  # Media labels require separately qualified validators.


def inspect_media(record, artifacts):
    """Checks scoped only to these authored media controls, not arbitrary content."""
    value = DataRecord.model_validate(record)
    if value.origin != "authored_fixture" or value.recipe != CONTROL: raise ValueError("Media control validator is out of scope")
    asset = next((p for p in value.parts if isinstance(p, ArtifactPart)), None)
    if asset is None: return {"media_integrity": "unknown", "label_support": "unknown"}
    raw = artifacts.read_bytes(value.project_id, asset.artifact.key, asset.artifact.digest)
    if len(raw) != asset.artifact.byte_size: return {"media_integrity": "fail", "label_support": "unknown"}
    target = json.loads(next(p.text for p in value.parts if isinstance(p, TextPart) and p.role == "target"))
    if value.family == "Images":
        from PIL import Image
        with Image.open(io.BytesIO(raw)) as image:
            if image.format != "PNG" or image.size != (640, 360): return {"media_integrity": "fail", "label_support": "unknown"}
            pixels = image.convert("RGB").load()
        remaining = {(x, y) for y in range(360) for x in range(640) if pixels[x, y] != (255, 255, 255)}
        boxes = []
        while remaining:
            seed = remaining.pop(); stack = [seed]; xs, ys = [], []
            while stack:
                x, y = stack.pop(); xs.append(x); ys.append(y)
                for adjacent in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                    if adjacent in remaining: remaining.remove(adjacent); stack.append(adjacent)
            boxes.append([min(xs)/640, min(ys)/360, (max(xs)-min(xs)+1)/640, (max(ys)-min(ys)+1)/360])
        correct = target["rectangle_count"] == len(boxes) and sorted(target["normalized_boxes"]) == sorted(boxes)
        return {"media_integrity": "pass", "label_support": "pass" if correct else "fail"}
    if value.family == "Audio & Speech":
        with wave.open(io.BytesIO(raw)) as handle:
            if (handle.getnchannels(), handle.getsampwidth(), handle.getframerate(), handle.getnframes()) != (1,2,16000,32000): return {"media_integrity":"fail", "label_support":"unknown"}
            samples = struct.unpack("<32000h", handle.readframes(32000))
        events = target.get("events", [])
        if not 1 <= len(events) <= 4: return {"media_integrity":"pass", "label_support":"fail"}
        frequencies = (440,660,880,1100)
        if any(e.get("frequency_hz") not in frequencies or not 0 <= e.get("start_ms", -1) < e.get("end_ms", -1) <= 2000 for e in events): return {"media_integrity":"pass", "label_support":"fail"}
        for block in range(20):
            segment = samples[block*1600:(block+1)*1600]
            for frequency in frequencies:
                a = sum(v * math.cos(2*math.pi*frequency*i/16000) for i,v in enumerate(segment))
                b = sum(v * math.sin(2*math.pi*frequency*i/16000) for i,v in enumerate(segment))
                observed = (a*a+b*b)**0.5 / 1600 > 100
                expected = any(e["frequency_hz"] == frequency and e["start_ms"] <= block*100 < e["end_ms"] for e in events)
                if observed != expected: return {"media_integrity":"pass", "label_support":"fail"}
        return {"media_integrity":"pass", "label_support":"pass"}
    if value.family == "Video":
        executable = shutil.which("ffprobe")
        if not executable: return {"media_integrity":"unknown", "label_support":"unknown"}
        result = subprocess.run([executable,"-v","error","-count_frames","-select_streams","v:0","-show_entries","stream=width,height,nb_read_frames,r_frame_rate","-of","json","pipe:0"],input=raw,capture_output=True,timeout=15,check=False)
        if result.returncode or len(result.stdout)>24000: return {"media_integrity":"fail", "label_support":"unknown"}
        streams = json.loads(result.stdout).get("streams", [])
        correct = len(streams)==1 and streams[0].get("width")==160 and streams[0].get("height")==96 and int(streams[0].get("nb_read_frames",0))==target["frame_count"] and streams[0].get("r_frame_rate")=="6/1"
        return {"media_integrity":"pass" if correct else "fail", "label_support":"unknown"}
    return {"media_integrity":"unknown", "label_support":"unknown"}
