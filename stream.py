import asyncio
import logging
import os

import discord
from discord.ext.native_voice import FFmpegMediaSource, StreamClient, VoiceClient

# Set to INFO to reduce console spam once it works
logging.basicConfig(level=logging.INFO) 

TOKEN = os.getenv("TOKEN")
if not TOKEN:
    print("token not entered")
    exit()

CHANNEL_ID = 1575118260515635221 # voice channel id (fixed to int)
VIDEO_FILE = "test.mp4"

client = discord.Client()
started = False  # on_ready can fire more than once
stream_active = True

@client.event
async def on_ready():   
    global started
    if started:
        return
    started = True
    print(f"[+] Logged in as {client.user}")

    try:
        channel = client.get_channel(CHANNEL_ID) or await client.fetch_channel(CHANNEL_ID)
        print(f"[*] Joining {channel}...")
        voice = await channel.connect(cls=VoiceClient)
        print("[+] Joined voice.")

        print("[*] Creating Go Live stream...")
        
        # We loop this to bypass the 5-hour Discord cutoff for badges
        while stream_active:
            stream = await voice.create_stream(cls=StreamClient)
            
            # LOWERED RESOLUTION: 480p is much more compatible for viewers
            source = FFmpegMediaSource.from_file(
                VIDEO_FILE,
                "H264",
                width=854,
                height=480,
                fps=30,
                bitrate=1_500_000,
            )
            
            stream.play(source)
            print("[+] Playing at 480p. Will restart in 4 hours to ensure badge counts.")
            
            # Wait 4 hours (14,400 seconds)
            await asyncio.sleep(4 * 60 * 60)
            
            # Stop the current stream to close the session
            print("[*] Restarting stream session to reset Discord's 5h limit...")
            try:
                # This closes the current broadcast so the next one is fresh
                await stream.stop() 
            except Exception:
                pass

    except Exception as e:
        logging.exception("Failed")
        await client.close()

client.run(TOKEN)
