"""Render the synthetic comparison. Requires Pillow, FFmpeg, Ubuntu fonts and libflite1."""
import ctypes as c
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import subprocess
import tempfile
import wave

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 960, 540
RATE, FPS = 48000, 20
CALLER = "Can I move my appointment to Friday?"
ANSWER = "Friday at two is available."
BRIDGE = "Let me check."
OUT = Path(__file__).resolve().parent / "prerendering.mp4"
FONT_DIR = Path("/usr/share/fonts/truetype/ubuntu")
INK, QUIET, GREEN, GOLD = "#eef5f3", "#a8bec2", "#82efd0", "#ffd589"


@dataclass(frozen=True)
class Case:
    title: str
    rule: str
    useful: float
    bridge: bool = False

    @property
    def first_audio(self):
        return 0.5 if self.bridge else self.useful


CASES = [
    Case("Generate after the turn", "Start preparing the reply when the caller stops.", 7.0),
    Case("Prerender the approved answer", "Check the final request, then play the saved reply.", 0.5),
    Case("Prerender only the acknowledgment", "Play a saved acknowledgment while the answer renders.", 7.0, True),
]


@lru_cache
def font(size, bold=False):
    return ImageFont.truetype(str(FONT_DIR / ("Ubuntu-B.ttf" if bold else "Ubuntu-R.ttf")), size)


def synthesize(directory):
    flite = c.CDLL("libflite.so.1", mode=c.RTLD_GLOBAL)
    flite.flite_init()
    flite.flite_text_to_speech.argtypes = [c.c_char_p, c.c_void_p, c.c_char_p]
    flite.flite_text_to_speech.restype = c.c_float
    clips = {}
    for name, profile, line in [
        ("caller", "rms", CALLER), ("answer", "slt", ANSWER), ("bridge", "slt", BRIDGE)
    ]:
        library = c.CDLL(f"libflite_cmu_us_{profile}.so.1")
        register = getattr(library, f"register_cmu_us_{profile}")
        register.argtypes = [c.c_char_p]
        register.restype = c.c_void_p
        voice = register(None)
        wav = directory / f"{name}.wav"
        flite.flite_text_to_speech(line.encode(), voice, bytes(wav))
        clips[name] = subprocess.check_output([
            "ffmpeg", "-v", "error", "-i", str(wav), "-af",
            "silenceremove=start_periods=1:start_threshold=-48dB,areverse,"
            "silenceremove=start_periods=1:start_threshold=-48dB,areverse",
            "-ar", str(RATE), "-ac", "1", "-f", "s16le", "-"
        ])
        assert clips[name], name
    return clips


def frame(index, case, elapsed, bridge_length, answer_length):
    image = Image.new("RGB", (WIDTH, HEIGHT), "#101d24")
    draw = ImageDraw.Draw(image)

    def label(x, y, text, size=23, color=INK, bold=False):
        draw.text((x, y), text, font=font(size, bold), fill=color, anchor="lt")

    label(48, 39, "CALL CENTER OF THE FUTURE", 20, GREEN, True)
    label(660, 41, "SCRIPTED TIMING DEMO", 19, QUIET)
    if case is None:
        label(48, 106, "What did prerendering buy?", 49, INK, True)
        for y, heading, detail in [
            (213, "Saved answer", "Useful speech starts sooner when the final request still matches."),
            (302, "Saved acknowledgment", "The caller hears something sooner. The answer can still be late."),
            (391, "Caller changes the request", "Discard the old reply and prepare the answer for the new request."),
        ]:
            label(48, y, heading, 25, GREEN, True)
            label(48, y + 31, detail, 22, QUIET)
        label(48, 494, "Synthetic voices. Delays set for illustration.", 19, QUIET)
        return image

    label(48, 94, f"{index}. {case.title}", 41, INK, True)
    label(48, 153, case.rule, 25, QUIET)
    draw.rounded_rectangle((48, 210, 912, 340), 16, fill="#192c35")
    if elapsed < 0:
        caption, speaker, color = CALLER, "CALLER", INK
    elif elapsed >= case.useful:
        caption, speaker, color = ANSWER, "AGENT  /  USEFUL ANSWER", GREEN
    elif case.bridge and 0.5 <= elapsed < 0.5 + bridge_length:
        caption, speaker, color = BRIDGE, "AGENT  /  ACKNOWLEDGMENT", GOLD
    else:
        caption, speaker, color = "Waiting for the reply…", "SILENCE", QUIET
    label(72, 231, speaker, 19, color, True)
    label(72, 275, caption, 30, INK)
    snapshot = min(max(0, elapsed), case.useful + answer_length)
    label(48, 363, f"{snapshot:.1f} s since caller stopped" if elapsed >= 0 else "Caller is speaking", 21, INK)
    draw.rounded_rectangle((49, 402, 910, 413), 5, fill="#344951")
    scale = 861 / 8
    if case.bridge:
        draw.line((49 + 0.5 * scale, 407, 49 + min(8, 0.5 + bridge_length) * scale, 407), fill=GOLD, width=8)
    draw.line((49 + case.useful * scale, 407, 49 + min(8, case.useful + answer_length) * scale, 407), fill=GREEN, width=8)
    cursor = 49 + min(8, snapshot) * scale
    if elapsed >= 0:
        draw.ellipse((cursor - 6, 401, cursor + 6, 413), fill=INK)
    for second in (0, 2, 4, 6, 8):
        draw.text((49 + second * scale, 426), f"{second} s", font=font(17), fill=QUIET, anchor="mt")
    label(48, 478, f"FIRST AUDIO   {case.first_audio:.1f} s", 22, GOLD if case.bridge else INK, True)
    label(505, 478, f"USEFUL ANSWER   {case.useful:.1f} s", 22, GREEN, True)
    return image


def render(directory):
    clips = synthesize(directory)
    caller_samples = len(clips["caller"]) // 2
    answer_samples = len(clips["answer"]) // 2
    bridge_length = len(clips["bridge"]) / (2 * RATE)
    assert 0.5 + bridge_length < 7
    frame_samples = RATE // FPS
    cases = []
    for case in CASES:
        samples = caller_samples + round(case.useful * RATE) + answer_samples + RATE
        frames = (samples + frame_samples - 1) // frame_samples
        cases.append((case, frames))

    def place(destination, onset, clip):
        offset = onset * 2
        assert offset + len(clip) <= len(destination)
        destination[offset:offset + len(clip)] = clip

    wav = directory / "combined.wav"
    with wave.open(str(wav), "wb") as audio:
        audio.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        first_frame = 0
        for case, frames in cases:
            pcm = bytearray(frames * frame_samples * 2)
            place(pcm, 0, clips["caller"])
            if case.bridge:
                place(pcm, caller_samples + RATE // 2, clips["bridge"])
            onset = caller_samples + round(case.useful * RATE)
            place(pcm, onset, clips["answer"])
            assert pcm[onset * 2:onset * 2 + len(clips["answer"])] == clips["answer"]
            audio.writeframes(pcm)
            print(f"{first_frame / FPS:05.2f}s  {case.title}")
            first_frame += frames
        audio.writeframes(bytes(5 * RATE * 2))
        print(f"{first_frame / FPS:05.2f}s  Summary")

    command = [
        "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pixel_format", "rgb24",
        "-video_size", f"{WIDTH}x{HEIGHT}", "-framerate", str(FPS), "-i", "pipe:0",
        "-i", str(wav), "-c:v", "libx264", "-crf", "23", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(OUT)
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        for index, (case, frames) in enumerate(cases, start=1):
            for tick in range(frames):
                elapsed = (tick * frame_samples - caller_samples) / RATE
                image = frame(index, case, elapsed, bridge_length, answer_samples / RATE)
                encoder.stdin.write(image.tobytes())
        summary = frame(0, None, 0, 0, 0).tobytes()
        for _ in range(5 * FPS):
            encoder.stdin.write(summary)
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("FFmpeg failed to encode the demo.")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temporary:
        render(Path(temporary))
