import logging
import numpy as np
import torch
import pyaudio

class SpeechService:
    """Handles Text-to-Speech synthesis and playback."""
    
    def __init__(self, lang_code: str, voice: str, enabled: bool):
        self.enabled = enabled
        self.is_ready = False
        if not self.enabled:
            logging.info("SpeechService is disabled by configuration.")
            return

        logging.info("Initializing TTS engine (Kokoro)...")
        try:
            from kokoro import KPipeline
            self.pyaudio = pyaudio
            device = "cuda" if torch.cuda.is_available() else "cpu"
            self.pipeline = KPipeline(lang_code=lang_code, device=device, repo_id='hexgrad/Kokoro-82M', model='Kokoro-82M')
            self.voice = voice
            self.is_ready = True
            logging.info(f"TTS engine ready on {device}.")
        except ImportError:
            logging.error("TTS dependencies (kokoro, pyaudio) not found. Disabling speech.")
        except Exception as e:
            logging.critical(f"Failed to initialize TTS engine: {e}. Disabling speech.")

    def speak(self, text: str):
        """Converts text to speech and plays it."""
        if not self.is_ready or not self.enabled:
            return

        try:
            audio_chunks = [audio for _, _, audio in self.pipeline(text, voice=self.voice)]
            if not audio_chunks:
                logging.warning("TTS generated no audio.")
                return

            full_audio = np.concatenate(audio_chunks)
            self._play_audio(full_audio)
        except Exception as e:
            logging.error(f"Error during TTS generation or playback: {e}")

    def _play_audio(self, audio_data: np.ndarray, sample_rate: int = 24000):
        """Plays audio data using PyAudio."""
        p = self.pyaudio.PyAudio()
        stream = p.open(format=self.pyaudio.paInt16,
                        channels=1,
                        rate=sample_rate,
                        output=True)
        try:
            # Convert float32 to int16 for playback
            audio_data_int16 = (audio_data * 32767).astype(np.int16)
            stream.write(audio_data_int16.tobytes())
        finally:
            stream.stop_stream()
            stream.close()
            p.terminate()