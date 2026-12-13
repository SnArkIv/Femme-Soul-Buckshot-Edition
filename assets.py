"""Convert local clips to keyed frames, short PCM lines and stereo music."""
from pathlib import Path
import json
import re
import struct
import subprocess

import cv2
import numpy as np
from scipy.signal import resample_poly
import soundfile as sf

ROOT = Path(__file__).resolve().parent
CLIPS = {*range(14, 35), 38, 39, 42, 44, 45, 48, 49, 50, 52, 53, 54, *range(61, 68)}


def decode(file, tools, scratch):
    source = file.read_bytes()
    data = bytearray(source[:28])
    # Each streaming chunk starts with its own Unreal seek table.
    position = source.index(b"SEEK")
    while position < len(source):
        count = struct.unpack_from("<I", source, position + 11)[0]
        start = position + 15 + count * 2
        if source[start:start+2] != b"\x99\x99":
            raise ValueError("Unexpected audio frame in " + file.name)
        position = source.find(b"SEEK", start)
        if position < 0:
            position = len(source)
        data.extend(source[start:position])
    struct.pack_into("<I", data, 20, len(data))
    stream = scratch / "sound.binka"
    stream.write_bytes(data)
    wav = scratch / "audio.wav"
    subprocess.run([tools/"vgm/vgmstream-cli.exe", "-o", wav.name, stream.name],
                   cwd=scratch, stdout=subprocess.DEVNULL, check=True)
    samples, rate = sf.read(wav, dtype="float32")
    if rate != 48000 or len(samples) != struct.unpack_from("<I", data, 12)[0]:
        raise ValueError("Invalid sound length in " + file.name)
    return samples


def voice(samples, destination):
    audio = resample_poly(samples.astype(float) * 32768, 1, 2)
    peak = np.max(np.abs(audio))
    active = np.where(abs(audio) > peak * .012)[0]
    audio = audio[max(0, active[0] - 1400):active[-1] + 2300]
    audio *= min(26000 / peak, 4400 / np.sqrt(np.mean(audio ** 2)))
    audio[:150] *= np.linspace(0, 1, 150)
    audio[-300:] *= np.linspace(1, 0, 300)
    destination.write_bytes(audio.astype("<i2").tobytes())


def music(samples, destination):
    gain = min(.064 / np.sqrt(np.mean(samples ** 2)), .94 / np.max(abs(samples)))
    samples *= gain
    fade = np.linspace(0, 1, 240)[:, None]
    samples[:240] *= fade
    samples[-240:] *= fade[::-1]
    with sf.SoundFile(destination, "w", samplerate=48000, channels=2, compression_level=.25) as output:
        for offset in range(0, len(samples), 8192):
            output.write(samples[offset:offset+8192])
    if abs(sf.info(destination).frames - len(samples)) > 2304:
        raise ValueError("Music conversion failed")


def frames(pak, scratch, stage):
    source = pak.read_bytes()
    cv2.setNumThreads(2)
    total = 0
    for index, match in enumerate(re.finditer(b"ftypmp42", source)):
        if index not in CLIPS:
            continue
        start = match.start() - 4
        size = struct.unpack_from("<Q", source, start - 45)[0]
        video = scratch / "clip.mp4"
        video.write_bytes(source[start:start+size])
        folder = stage / "frames" / str(index)
        folder.mkdir(parents=True)
        capture = cv2.VideoCapture(str(video))
        try:
            for number in range(int(capture.get(cv2.CAP_PROP_FRAME_COUNT))):
                ok, frame = capture.read()
                if not ok:
                    raise ValueError(f"Cannot decode clip {index} frame {number}")
                image = cv2.resize(frame[:, 320:2240], (576, 432))
                blue, green, red = cv2.split(image)
                limit = cv2.max(blue, red)
                alpha = 255 - cv2.convertScaleAbs(cv2.subtract(green, limit), alpha=1.75)
                result = cv2.merge((blue, cv2.min(green, limit), red, alpha))
                result[alpha == 0] = 0
                ok, png = cv2.imencode(".png", result, [cv2.IMWRITE_PNG_COMPRESSION, 2])
                if not ok:
                    raise ValueError("PNG encoding failed")
                (folder / f"{number}.png").write_bytes(png.tobytes())
                total += 1
        finally:
            capture.release()
        print(f"Animation {index}: {total}/1422 frames")
    if total != 1422:
        raise ValueError("Incomplete video extraction")


def extract(pak, tools, scratch, stage):
    print("Reading the local sound bank...")
    subprocess.run([tools/"node/package/bin/node.exe", ROOT/"unpack.mjs", pak.with_suffix(""),
                    scratch, tools/"ooz/package/index.js"], check=True)
    (stage/"voice").mkdir()
    (stage/"music").mkdir()
    groups = json.loads((ROOT/"lines.json").read_text())
    names = sorted(set(sum(groups.values(), [])))
    for index, name in enumerate(names, 1):
        key = name if name.startswith("BAR_") else "BATTLE_" + name
        voice(decode(scratch/(key+".bin"), tools, scratch), stage/"voice"/(name+".pcm"))
        if index % 25 == 0 or index == len(names):
            print(f"Voice {index}/{len(names)}")
    for index in range(1, 22):
        suffix = "-1" if index in range(2, 6) else ""
        file = scratch / f"bgm{index*10:03}{suffix}.bin"
        music(decode(file, tools, scratch), stage/"music"/f"{index}.mp3")
        print(f"Music {index}/21")
    frames(pak, scratch, stage)
