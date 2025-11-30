import discord
from discord.ext import commands
import asyncio
import io
import re

TOKEN = ""

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

URL_REGEX = re.compile(r"https?://\S+")

@bot.event
async def on_ready():
    print(f"Kirjautunut sisään nimellä {bot.user}")

@bot.command(name="sendtxt")
async def sendtxt(ctx):
    if not ctx.message.attachments:
        await ctx.send("Liitä mukaan tekstitiedosto.")
        return

    attachment = ctx.message.attachments[0]

    if not attachment.filename.lower().endswith(".txt"):
        await ctx.send("Tiedoston pitää olla .txt.")
        return

    data = await attachment.read()
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        await ctx.send("En saanut luettua tiedostoa utf 8 muodossa.")
        return

    lines = text.splitlines()

    if not lines:
        await ctx.send("Tiedosto on tyhjä.")
        return

    for line in lines:
        line = line.strip()
        if not line:
            continue
        await ctx.send(line)
        await asyncio.sleep(0.3)

@bot.command(name="clean_noembed")
async def clean_noembed(ctx, limit: int = 500):
    deleted = 0
    async for msg in ctx.channel.history(limit=limit):
        if msg.author == bot.user and not msg.embeds:
            try:
                await msg.delete()
                deleted += 1
                await asyncio.sleep(0.2)
            except discord.Forbidden:
                pass
            except discord.HTTPException:
                pass

    await ctx.send(f"Poistettu {deleted} botin viestiä ilman embed.")

@bot.command(name="collect_links")
async def collect_links(ctx, limit: int = 500):
    """
    Kerää viestit joissa on linkki mutta ei embed
    ja lähettää ne aina links.txt tiedostona
    """
    collected = []

    async for msg in ctx.channel.history(limit=limit):
        if msg.embeds:
            continue
        if URL_REGEX.search(msg.content):
            if msg.content.strip():
                collected.append(msg.content.strip())

    if not collected:
        await ctx.send("Ei löytynyt viestejä joissa on linkki mutta ei embed.")
        return

    all_text = "\n".join(collected)

    fp = io.StringIO(all_text)
    discord_file = discord.File(fp, filename="links.txt")
    await ctx.send(
        content=f"Löytyi {len(collected)} viestiä, tässä tiedosto:",
        file=discord_file
    )

bot.run(TOKEN)
