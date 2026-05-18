import discord
from discord.ext import commands
import paho.mqtt.client as mqtt
import os
from dotenv import load_dotenv

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
MQTT_BROKER   = os.getenv("MQTT_BROKER", "broker.emqx.io")
MQTT_PORT     = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TOPIC    = os.getenv("MQTT_TOPIC", "discordbot/relay/command")

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

mqtt_client = mqtt.Client(client_id="discord-bot", clean_session=True)
mqtt_client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)
mqtt_client.loop_start()


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")


@bot.command(name="light")
async def light(ctx, state: str = None):
    if state is None or state.lower() not in ("on", "off"):
        await ctx.send("Usage: `!light on` or `!light off`")
        return

    state = state.upper()
    result = mqtt_client.publish(MQTT_TOPIC, state)

    if result.rc == mqtt.MQTT_ERR_SUCCESS:
        emoji = "on" if state == "ON" else "off"
        await ctx.send(f"Light turned **{state}**")
    else:
        await ctx.send("Failed to send command — MQTT error. Check bridge connection.")


bot.run(DISCORD_TOKEN)