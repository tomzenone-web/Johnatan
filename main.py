# main.py
import os
import random
import discord
from discord import app_commands
from aiohttp import web

TOKEN = os.environ.get("TOKEN")
GUILD_ID = int(os.environ.get("GUILD_ID", "0"))

if not TOKEN:
    raise RuntimeError("TOKEN environment variable not set")

intents = discord.Intents.default()
intents.members = True  # needed to list members
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)


@tree.command(name="random",
              description="Ping a random person from the server")
async def random_user(interaction: discord.Interaction):
    # Make sure it's run in a server
    if interaction.guild is None:
        await interaction.response.send_message(
            "❌ This command only works inside a server!", ephemeral=True)
        return

    members = [m for m in interaction.guild.members if not m.bot]
    if not members:
        await interaction.response.send_message("No members found!",
                                                ephemeral=True)
        return

    chosen = random.choice(members)
    await interaction.response.send_message(f"Hey {chosen.mention}")


async def start_webserver():

    async def handle(request):
        return web.Response(text="OK")

    app = web.Application()
    app.router.add_get("/", handle)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 5000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    print(f"Web server running on port {port}")


@client.event
async def on_ready():
    # sync commands to your server (fast registration)
    if GUILD_ID:
        guild = discord.Object(id=GUILD_ID)
        tree.copy_global_to(guild=guild)
        await tree.sync(guild=guild)
    else:
        await tree.sync()
    # start keep-alive webserver
    client.loop.create_task(start_webserver())
    assert client.user is not None
    print(f"Logged in as {client.user} (ID: {client.user.id})")


client.run(TOKEN)
