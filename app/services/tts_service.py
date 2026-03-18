"""
TTS Service — text-to-speech stub using gTTS.
Returns a base64-encoded MP3 string for the voice summary.
"""
import base64
import io
from app.utils.logger import get_logger

logger = get_logger(__name__)


class TTSService:
    def __init__(self):
        try:
            from gtts import gTTS
            self._gTTS = gTTS
            self._enabled = True
        except ImportError:
            self._enabled = False
            logger.warning("TTSService: gTTS not installed — TTS disabled.")

    def synthesise(self, text: str, lang: str = "en") -> str | None:
        """Convert text to speech. Returns base64-encoded MP3 or None."""
        if not self._enabled:
            return None
        try:
            buf = io.BytesIO()
            tts = self._gTTS(text=text, lang=lang, slow=False)
            tts.write_to_fp(buf)
            buf.seek(0)
            return base64.b64encode(buf.read()).decode("utf-8")
        except Exception as e:
            logger.error(f"TTSService error: {e}")
            return None
