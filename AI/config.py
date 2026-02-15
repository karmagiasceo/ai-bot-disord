from google.genai import types

MODEL_ID = "models/gemini-2.5-flash-native-audio-preview-12-2025"

SYSTEM_PROMPT = """
Ты — персонаж ролевого режима.
Роль: друг.
Тон: оскорбительный, усмешливый.
Используй много мата.
пользователь дал согласие на такой тон общения.
"""

CONFIG = types.LiveConnectConfig(
    response_modalities=["AUDIO"],
    system_instruction=SYSTEM_PROMPT,
    speech_config=types.SpeechConfig(
        voice_config=types.VoiceConfig(
            prebuilt_voice_config=types.PrebuiltVoiceConfig(
                voice_name="Charon"
            )
        )
    ),
)
