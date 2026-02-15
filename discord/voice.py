import discord
from discord.ext import voice_recv
from audio.dsp import AudioUtils

class DiscordListener(voice_recv.AudioSink):
    def __init__(self, loop, in_queue):
        super().__init__()
        self.loop = loop
        self.in_queue = in_queue # Это janus.Queue

    def wants_opus(self) -> bool:
        return False

    def write(self, user, data):
        if user is None: return
        
        pcm_16k = AudioUtils.pcm_48k_stereo_to_16k_mono(data.pcm)
        # Кладем в синхронную очередь без блокировки
        self.in_queue.sync_q.put(
            {"data": pcm_16k, "mime_type": "audio/pcm"}
        )
    def cleanup(self):
        pass

class GeminiAudioSource(discord.AudioSource):
    FRAME_SIZE = 3840 # 20ms @ 48k stereo

    def __init__(self, out_queue):
        self.out_queue = out_queue # Это janus.Queue
        self.buffer = bytearray()

    def read(self) -> bytes:
        # Пока в локальном буфере не хватает на один фрейм (20мс)
        while len(self.buffer) < self.FRAME_SIZE:
            try:
                # Ждем данные из Gemini (блокируем поток аудио на макс 5мс)
                # sync_q.get позволяет безопасно брать данные из asyncio в потоке Discord
                raw_audio = self.out_queue.sync_q.get(timeout=0.005)
                converted = AudioUtils.pcm_24k_mono_to_48k_stereo(raw_audio)
                self.buffer.extend(converted)
            except:
                # Если данных в очереди нет - выходим из цикла ожидания
                break

        if len(self.buffer) >= self.FRAME_SIZE:
            data = self.buffer[:self.FRAME_SIZE]
            del self.buffer[:self.FRAME_SIZE]
            return bytes(data)

        # Если Gemini молчит, возвращаем тишину
        return b"\x00" * self.FRAME_SIZE