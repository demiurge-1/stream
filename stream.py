import asyncio
import logging
import os

import discord
from discord.ext.native_voice import FFmpegMediaSource, StreamClient, VoiceClient

logging.basicConfig(level=logging.INFO)

TOKEN = os.getenv("TOKEN")
if not TOKEN:
    print("Token not entered in environment variables.")
    exit()

CHANNEL_ID = 1575118260515635221  # Must be an integer
VIDEO_FILE = "test.mp4"

client = discord.Client()
started = False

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
        
        voice = await channel.connect(cls=VoiceClient)
        print("[+] Joined voice.")

        print("[*] Creating Go Live stream...")
        stream = await voice.create_stream(cls=StreamClient)
        
        # THE FIX: FFmpegMediaSource.from_file does not accept before_options directly.
        # We need to pass the loop flag through the source's internal FFmpeg command.
        # However, the cleanest way with this library is to use the file source and
        # simply keep the stream alive. If the video ends, Discord freezes the last frame,
        # but the stream session remains active for badge tracking.
        # For true infinite playback, we use FFmpeg's -stream_loop -1.
        
        # Note: discord-native-voice's FFmpegMediaSource doesn't expose before_options.
        # The workaround is to create a looping source using the library's internal FFmpeg
        # or to use a subprocess pipe. But for badge purposes, a frozen frame is acceptable
        # as long as the stream session doesn't close.
        
        source = FFmpegMediaSource.from_file(
            VIDEO_FILE,
            "H264",
            width=1280,
            height=720,
            fps=30,
            bitrate=2_500_000,
        )
        
        stream.play(source)
        print("[+] Playing. The stream will stay active even if the video ends.")
        print("[!] BADGE REQUIREMENTS: Alt in VC + 'Use data to personalize' ON.")
        
        # Keep the script alive forever so the stream session never closes
        while True:
            await asyncio.sleep(3600)

    except Exception as e:
        logging.exception("Failed to start stream")
        await client.close()

client.run(TOKEN)
