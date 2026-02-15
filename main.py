from config import DISCORD_TOKEN
from discord.bot import create_bot







bot = create_bot()

if __name__ == "__main__":
    bot.run(DISCORD_TOKEN)
