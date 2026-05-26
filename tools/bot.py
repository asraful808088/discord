import discord
from discord.ext import commands
import asyncio
import aiohttp
import json

bot_instance = None

class DiscordBot:
    def __init__(self, token: str):
        self.token = token
        self.is_ready = False
        
        # Enable ALL necessary intents
        intents = discord.Intents.default()
        intents.guilds = True
        intents.message_content = True
        intents.members = True  # REQUIRED for member list
        intents.voice_states = True  # REQUIRED for voice channel members
        intents.guild_messages = True
        
        self.bot = commands.Bot(command_prefix='!', intents=intents)
        
        @self.bot.event
        async def on_ready():
            self.is_ready = True
            print(f'✅ Bot connected as {self.bot.user.name}')
            print(f'✅ Bot ID: {self.bot.user.id}')
            
            # Print debug info about voice channels
            for guild in self.bot.guilds:
                print(f"\n📌 Server: {guild.name} (ID: {guild.id})")
                print(f"   Bot Permissions: {guild.me.guild_permissions.value}")
                
                voice_channels = [ch for ch in guild.channels if ch.type == discord.ChannelType.voice]
                print(f"   Voice Channels: {len(voice_channels)}")
                
                for vc in voice_channels:
                    # Check bot permissions in this channel
                    perms = vc.permissions_for(guild.me)
                    print(f"      - {vc.name}: {len(vc.members)} members | Connect: {perms.connect} | Move: {perms.move_members}")
                    
                    for member in vc.members:
                        print(f"         • {member.name} (ID: {member.id})")
        
        @self.bot.event
        async def on_voice_state_update(member, before, after):
            """Track voice state changes"""
            print(f"🎤 Voice Update: {member.name} - Before: {before.channel.name if before.channel else 'None'} -> After: {after.channel.name if after.channel else 'None'}")
            
            event_data = {
                "type": "voice_update",
                "event": "user_joined" if after.channel and not before.channel else "user_left" if before.channel and not after.channel else "user_moved",
                "data": {
                    "user_name": member.name,
                    "user_id": str(member.id),
                    "channel_name": after.channel.name if after.channel else before.channel.name,
                    "channel_id": str(after.channel.id if after.channel else before.channel.id),
                    "server_id": str(member.guild.id),
                    "server_name": member.guild.name
                }
            }
            
            try:
                async with aiohttp.ClientSession() as session:
                    await session.post("http://localhost:8000/broadcast-event", json=event_data)
            except:
                pass
    
    async def start(self):
        try:
            await self.bot.start(self.token)
        except Exception as e:
            print(f"❌ Connection error: {e}")