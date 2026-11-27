import asyncio
import logging
import os

import discord
from discord.ext.native_voice import FFmpegMediaSource, StreamClient, VoiceClient

# Set to INFO to reduce console spam
logging.basicConfig(level=logging.INFO) 

TOKEN = os.getenv("TOKEN")
if not TOKEN:
    print("Token not entered in environment variables.")
    exit()

CHANNEL_ID = 1575118260515635221  # Must be an integer
VIDEO_FILE = "test.mp4"

client = discord.Client()
started = False  # on_ready can fire more than once

@client.event
async def on_ready():   
    global started
    if started:
        return
    started = True
    print(f"[+] Logged in as {client.user}")

    try:
        channel = client.get_channel(CHANNEL_ID) or await client.fetch_channel(CHANNEL_ID)
        print(f"[*] Joining {channel.name}...")
        
        # 1. Join Voice
        voice = await channel.connect(cls=VoiceClient)
        print("[+] Joined voice.")

        print("[*] Creating Go Live stream...")
        
        # 2. Create Stream
        stream = await voice.create_stream(cls=StreamClient)
        
        # 3. Load Video (matching your 720p testsrc2 video)
        source = FFmpegMediaSource.from_file(
            VIDEO_FILE,
            "H264",
            width=1280,
            height=720,
            fps=30,
            bitrate=2_500_000, # 2.5Mbps is a good balance for 720p
        )
        
        # 4. Play
        stream.play(source)
        print("[+] Playing. Press Ctrl+C to stop.")
        
        # Keep the script alive while the stream runs
        while True:
            await asyncio.sleep(3600)

    except Exception as e:
        logging.exception("Failed to start stream")
        await client.close()

client.run(TOKEN)
