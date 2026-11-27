import asyncio
import os
from pathlib import Path
import discord
from discord.ext import commands
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

BOT_TOKEN = os.getenv("BOT_TOKEN")
TARGET_BOT_ID = int(os.getenv("TARGET_BOT_ID", 0))
STATUS_CHANNEL_ID = int(os.getenv("STATUS_CHANNEL_ID", 0))

if not BOT_TOKEN or not TARGET_BOT_ID or not STATUS_CHANNEL_ID:
    raise ValueError("Missing BOT_TOKEN, TARGET_BOT_ID, or STATUS_CHANNEL_ID in .env")

intents = discord.Intents.default()
intents.members = True
intents.presences = True

bot = commands.Bot(command_prefix="!", intents=intents)

ONLINE_NAME = "🟢 𝑲𝒖𝒉𝒂𝒌𝒖 - 𝓐𝓬𝓽𝓲𝓿𝓮"
OFFLINE_NAME = "🔴 𝑲𝒖𝒉𝒂𝒌𝒖 - 𝓘𝓷𝓪𝓬𝓽𝓲𝓿𝓮"

pending_task: asyncio.Task | None = None

async def delayed_channel_update(status: discord.Status, delay: int = 15):
    await asyncio.sleep(delay)

    channel = bot.get_channel(STATUS_CHANNEL_ID)
    if not channel:
        print(f"Error: Could not find channel with ID {STATUS_CHANNEL_ID}")
        return
    
    new_name = OFFLINE_NAME if status == discord.Status.offline else ONLINE_NAME

    if channel.name != new_name:
        print(f"Attempting to rename channel to: {new_name}...")
        await channel.edit(name=new_name)
        print(f"Successfully updated channel name to: {new_name}")

def schedule_status_update(status: discord.Status, delay: int = 15):
    global pending_task

    if pending_task and not pending_task.done():
        pending_task.cancel()
    pending_task = asyncio.create_task(delayed_channel_update(status, delay))

@bot.event
async def on_ready():
    print(f"Kuhaku's Sibling logged in as {bot.user}!")

    for guild in bot.guilds:
        target_member = guild.get_member(TARGET_BOT_ID)
        if target_member:
            schedule_status_update(target_member.status, delay=0)
            break

@bot.event
async def on_presence_update(before: discord.Member, after: discord.Member):
    if after.id != TARGET_BOT_ID:
        return
    
    if before.status != after.status:
        print(f"Status changed: {before.status} -> {after.status}")
        schedule_status_update(after.status, delay=15)

bot.run(BOT_TOKEN)