import asyncio
import janus
from .client import GeminiClient
from .config import MODEL_ID, CONFIG

class VoiceBridge:
    def __init__(self):
        self.client = GeminiClient()
        self.in_queue = janus.Queue() 
        self.out_queue = janus.Queue()
        self.running = False
        print("[VoiceBridge] Очереди инициализированы")

    async def run(self):
        print(f"[VoiceBridge] Попытка подключения к Gemini ({MODEL_ID})...")
        self.running = True
        try:
            async with self.client.aio.live.connect(model=MODEL_ID, config=CONFIG) as session:
                print("[VoiceBridge] Успешное подключение к Gemini Live API!")
                
                async def sender():
                    print("[VoiceBridge] Поток отправки запущен в режиме 24/7 (Silence Fill)")
                    
                    # 20мс тишины для 16000 Гц (320 семплов * 2 байта)
                    silence_data = b'\x00' * 640
                    silence_packet = {"data": silence_data, "mime_type": "audio/pcm;rate=16000"}

                    while self.running:
                        try:
                            # Пытаемся забрать данные из очереди. 
                            # Если за 20мс (0.02с) никто ничего не сказал, 
                            # сработает TimeoutError и мы отправим тишину.
                            try:
                                # Ждем голос из Discord
                                item = await asyncio.wait_for(
                                    self.in_queue.async_q.get(), 
                                    timeout=0.02
                                )
                                # Если голос есть — отправляем его
                                await session.send(input=item)
                                # print("[DEBUG] Отправлен голос") 

                            except asyncio.TimeoutError:
                                # Если голоса нет — отправляем тишину, чтобы Gemini не "засыпала"
                                await session.send(input=silence_packet)
                                # print("[DEBUG] Отправлена тишина")

                        except Exception as e:
                            print(f"[Sender Error] {e}")
                            break

                async def receiver():
                    print("[VoiceBridge] Поток получения (Receiver) запущен")
                    while self.running:
                        try:
                            # Получаем ответ от Gemini
                            async for response in session.receive():
                                if response.data:
                                    # print(f"[RECV] Получен звук от Gemini: {len(response.data)} байт")
                                    await self.out_queue.async_q.put(response.data)
                                
                                if response.text:
                                    print(f"[Gemini Text]: {response.text}")
                        except Exception as e:
                            print(f"[Receiver Error] {e}")
                            break

                await asyncio.gather(sender(), receiver())
        
        except Exception as e:
            print(f"[Bridge Critical Error] Ошибка сессии: {e}")
        finally:
            self.running = False
            print("[VoiceBridge] Сессия закрыта, мост остановлен")

    def stop(self):
        print("[VoiceBridge] Запрос на остановку...")
        self.running = False