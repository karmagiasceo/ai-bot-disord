from discord.ext import commands
from discord.ext import voice_recv

from .voice import DiscordListener, GeminiAudioSource


class VoiceCommands(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot


    @commands.command()
    async def join(self, ctx: commands.Context):
        if not ctx.author.voice:
            return await ctx.send("Жду попущенцев!")

        bridge = self.bot.voice_bridge

        try:
            vc = await ctx.author.voice.channel.connect(
                cls=voice_recv.VoiceRecvClient
            )

            vc.listen(
                DiscordListener(
                    loop=self.bot.loop,
                    in_queue=bridge.in_queue
                )
            )

            vc.play(
                GeminiAudioSource(
                    out_queue=bridge.out_queue
                )
            )

            if not bridge.running:
                self.bot.loop.create_task(bridge.run())

            await ctx.send("Начинается петушилово!")

        except Exception as e:
            await ctx.send(f"Ошибка подключения: {e}")

    @commands.command()
    async def leave(self, ctx: commands.Context):
        bridge = self.bot.voice_bridge
        bridge.stop()
        
        # Очищаем очереди, чтобы не было старых сообщений
        while not bridge.in_queue.async_q.empty():
            bridge.in_queue.async_q.get_nowait()
        while not bridge.out_queue.async_q.empty():
            bridge.out_queue.async_q.get_nowait()

        if ctx.voice_client:
            await ctx.voice_client.disconnect()
        await ctx.send("С петухами не общаюсь.")