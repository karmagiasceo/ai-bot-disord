import discord
from discord.ext import commands
from AI.voice_bridge import VoiceBridge
from .commands import VoiceCommands

# Создаем класс-наследник Bot
class BoarBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.voice_states = True
        
        super().__init__(
            command_prefix="!",
            intents=intents,
        )
        
        # Dependency Injection (переносим сюда)
        self.voice_bridge = VoiceBridge()

    # Это стандартный метод для инициализации асинхронных частей (вместо setup)
    async def setup_hook(self):
        print("[Discord] Настройка расширений...")
        await self.add_cog(VoiceCommands(self))

    # Событие on_ready внутри класса
    async def on_ready(self):
        print(f"[Discord] {self.user} ready")

def create_bot() -> commands.Bot:
    # Теперь функция просто возвращает экземпляр нашего класса
    return BoarBot()