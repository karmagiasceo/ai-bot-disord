import numpy as np

from .constants import (
    DISCORD_SAMPLE_RATE,
    GEMINI_INPUT_SAMPLE_RATE,
    GEMINI_OUTPUT_SAMPLE_RATE,
)

class AudioUtils:
    """
    Утилиты для преобразования PCM потоков с использованием интерполяции.
    Все расчеты ведутся динамически на основе констант.
    """

    @staticmethod
    def pcm_48k_stereo_to_16k_mono(data: bytes) -> bytes:
        if not data:
            return b""

        audio = np.frombuffer(data, dtype=np.int16).astype(np.float32)
    
        # 1. Stereo to Mono
        audio = audio.reshape(-1, 2)
        mono = audio.mean(axis=1)

        # 2. Downsample (48k -> 16k)
        factor = 3
        # ВАЖНО: Обрезаем лишнее, чтобы reshape не упал
        new_size = mono.size // factor
        mono = mono[:new_size * factor]
    
        # Усредняем группы по 3 семпла
        mono_16k = mono.reshape(-1, factor).mean(axis=1)

        return mono_16k.astype(np.int16).tobytes()

    @staticmethod
    def pcm_24k_mono_to_48k_stereo(data: bytes) -> bytes:
        """
        Gemini (24kHz Mono) -> Discord (48kHz Stereo)
        Использует линейную интерполяцию для сглаживания звука.
        """
        if not data:
            return b""

        audio = np.frombuffer(data, dtype=np.int16).astype(np.float32)
        if audio.size == 0:
            return b""

        # Динамический расчет коэффициента апсемплинга (напр. 48000 / 24000 = 2.0)
        upsample_factor = DISCORD_SAMPLE_RATE / GEMINI_OUTPUT_SAMPLE_RATE
        new_len = int(len(audio) * upsample_factor)

        # 1. Upsample (линейная интерполяция)
        old_indices = np.arange(len(audio))
        new_indices = np.linspace(0, len(audio) - 1, new_len)
        audio_48k = np.interp(new_indices, old_indices, audio)

        # 2. Mono to Stereo
        stereo = np.column_stack((audio_48k, audio_48k)).flatten()

        # Защита от переполнения (clipping)
        return np.clip(stereo, -32768, 32767).astype(np.int16).tobytes()

    @staticmethod
    def pcm_bytes_to_ndarray(data: bytes) -> np.ndarray:
        if not data:
            return np.array([], dtype=np.int16)
        return np.frombuffer(data, dtype=np.int16)

    @staticmethod
    def ndarray_to_pcm_bytes(arr: np.ndarray) -> bytes:
        if arr.size == 0:
            return b""
        return arr.astype(np.int16).tobytes()