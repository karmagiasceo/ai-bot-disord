"""
Audio processing package.

Содержит:
- DSP преобразования
- аудио-константы
"""

from .dsp import AudioUtils
from .constants import (
    DISCORD_SAMPLE_RATE,
    GEMINI_INPUT_SAMPLE_RATE,
    GEMINI_OUTPUT_SAMPLE_RATE,
    DISCORD_CHANNELS,
    GEMINI_CHANNELS,
)

pcm_48k_stereo_to_16k_mono = AudioUtils.pcm_48k_stereo_to_16k_mono
pcm_24k_mono_to_48k_stereo = AudioUtils.pcm_24k_mono_to_48k_stereo

__all__ = [
    "AudioUtils",
    "DISCORD_SAMPLE_RATE",
    "GEMINI_INPUT_SAMPLE_RATE",
    "GEMINI_OUTPUT_SAMPLE_RATE",
    "DISCORD_CHANNELS",
    "GEMINI_CHANNELS",
]
