import base64
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path
from queue import Empty, Queue
from threading import Event, Lock, Thread

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from utils.logger import setup_logger


class TextToSpeechService:
    def __init__(self, rate: int = 155):
        self.logger = setup_logger()
        self.engine = None
        self.last_error = ""
        self._lock = Lock()
        self._ready = Event()
        self._queue = Queue(maxsize=1)
        self._rate = int(rate)
        self._engine_kind = ""
        self._voice_name = ""
        self._powershell = ""
        self._playsound = None
        self._thread = Thread(target=self._worker, daemon=True)
        self._thread.start()
        self._ready.wait(timeout=4)

    def _worker(self) -> None:
        try:
            self._init_engine()
        except Exception as exc:
            self.last_error = str(exc)
            self.logger.exception("TTS engine unavailable")
        finally:
            self._ready.set()

        if not self.engine:
            return

        while True:
            try:
                text = self._queue.get(timeout=0.2)
            except Empty:
                continue
            try:
                self._speak_now(text)
                self.last_error = ""
            except Exception as exc:
                self.last_error = str(exc)
                self.logger.exception("Failed to speak text")
            finally:
                self._lock.release()
                self._queue.task_done()

    def _init_engine(self) -> None:
        self._powershell = shutil.which("powershell") or shutil.which("powershell.exe") or ""
        if not self._powershell:
            raise RuntimeError("powershell.exe not found")

        try:
            from playsound import playsound

            self._playsound = playsound
        except Exception as exc:
            raise RuntimeError(f"playsound unavailable: {exc}") from exc

        voices = self._run_powershell(
            "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
            "$s.GetInstalledVoices() | ForEach-Object { $_.VoiceInfo.Name }"
        )
        voice_names = [line.strip() for line in voices.splitlines() if line.strip()]
        if not voice_names:
            raise RuntimeError("No installed Windows speech voices found")

        for voice in voice_names:
            text = voice.lower()
            if "chinese" in text or "huihui" in text or "zh" in text:
                self._voice_name = voice
                break
        if not self._voice_name:
            self._voice_name = voice_names[0]

        self.engine = True
        self._engine_kind = "playsound"

    def _speak_now(self, text: str) -> None:
        wav_path = Path(tempfile.gettempdir()) / f"farmer_chinese_tts_{uuid.uuid4().hex}.wav"
        rate = max(-10, min(10, int(round((self._rate - 155) / 14))))
        script = (
            "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
            f"$s.SelectVoice('{self._ps_quote(self._voice_name)}'); "
            f"$s.Rate = {rate}; "
            f"$s.SetOutputToWaveFile('{self._ps_quote(str(wav_path))}'); "
            f"$s.Speak('{self._ps_quote(text)}'); "
            "$s.Dispose()"
        )
        try:
            self._run_powershell(script)
            self._playsound(str(wav_path))
        finally:
            try:
                wav_path.unlink(missing_ok=True)
            except Exception:
                self.logger.warning("Failed to remove temp audio file: %s", wav_path)

    def _run_powershell(self, script: str) -> str:
        full_script = f"Add-Type -AssemblyName System.Speech; {script}"
        encoded = base64.b64encode(full_script.encode("utf-16le")).decode("ascii")
        result = subprocess.run(
            [self._powershell, "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded],
            capture_output=True,
            text=True,
            encoding="utf-8",
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            check=False,
        )
        if result.returncode != 0:
            stderr = result.stderr.strip() or result.stdout.strip() or f"PowerShell exited with {result.returncode}"
            raise RuntimeError(stderr)
        return result.stdout

    def _ps_quote(self, value: str) -> str:
        return value.replace("'", "''")

    def set_rate(self, rate: int) -> None:
        self._rate = int(rate)

    def speak(self, text: str) -> tuple[bool, str]:
        if not text.strip():
            return False, "No text to speak."
        if not self.engine:
            detail = f" Detail: {self.last_error}" if self.last_error else ""
            return False, f"TTS engine is not available.{detail}"
        if not self._lock.acquire(blocking=False):
            return False, "TTS is still speaking. Please wait a moment."
        try:
            self._queue.put_nowait(text)
            return True, "Played."
        except Exception as exc:
            self._lock.release()
            self.logger.exception("Failed to queue speech")
            return False, str(exc)
