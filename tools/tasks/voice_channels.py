import discord
import asyncio
import random

# ============ CHANNEL MANAGEMENT ============

async def get_voice_channels(guild, data: dict):
    """Get all voice channels from server"""
    
    voice_channels = [channel for channel in guild.channels if channel.type == discord.ChannelType.voice]
    
    result = {
        "task": "get_voice_channels",
        "status": "success",
        "data": {
            "server_name": guild.name,
            "server_id": str(guild.id),
            "total_voice_channels": len(voice_channels),
            "channels": []
        }
    }
    
    for channel in voice_channels:
        result["data"]["channels"].append({
            "name": channel.name,
            "id": str(channel.id),
            "user_limit": channel.user_limit if channel.user_limit else "No limit",
            "bitrate": f"{channel.bitrate // 1000}kbps",
            "position": channel.position,
            "members_connected": len(channel.members),
            "members": [member.name for member in channel.members],
            "member_ids": [str(member.id) for member in channel.members]
        })
    
    return result

async def get_text_channels(guild, data: dict):
    """Get all text channels in the server"""
    text_channels = [channel for channel in guild.channels if channel.type == discord.ChannelType.text]
    
    result = {
        "task": "get_text_channels",
        "status": "success",
        "data": {
            "server_name": guild.name,
            "server_id": str(guild.id),
            "total_text_channels": len(text_channels),
            "channels": []
        }
    }
    
    for channel in text_channels:
        result["data"]["channels"].append({
            "name": channel.name,
            "id": str(channel.id),
            "position": channel.position,
            "topic": channel.topic if channel.topic else "No topic"
        })
    
    return result

async def get_all_channels(guild, data: dict):
    """Get ALL channels (voice and text) from server"""
    
    all_channels = guild.channels
    voice_channels = [channel for channel in all_channels if channel.type == discord.ChannelType.voice]
    text_channels = [channel for channel in all_channels if channel.type == discord.ChannelType.text]
    
    result = {
        "task": "get_all_channels",
        "status": "success",
        "data": {
            "server_name": guild.name,
            "server_id": str(guild.id),
            "total_channels": len(all_channels),
            "voice_channels": [
                {
                    "name": channel.name,
                    "id": str(channel.id),
                    "type": "voice",
                    "user_limit": channel.user_limit if channel.user_limit else "No limit",
                    "bitrate": f"{channel.bitrate // 1000}kbps",
                    "members_connected": len(channel.members),
                    "members": [member.name for member in channel.members]
                }
                for channel in voice_channels
            ],
            "text_channels": [
                {
                    "name": channel.name,
                    "id": str(channel.id),
                    "type": "text",
                    "topic": channel.topic if channel.topic else "No topic",
                    "position": channel.position
                }
                for channel in text_channels
            ]
        }
    }
    
    return result

# ============ MESSAGE SENDING ============

async def send_to_voice_channel(guild, data: dict):
    """Send a message directly to voice channel's text chat"""
    channel_id = data.get("channel_id")
    message = data.get("message")
    send_method = data.get("send_method", "voice_chat")
    
    if not channel_id or not message:
        return {
            "task": "send_to_voice_channel",
            "status": "error",
            "message": "channel_id and message required"
        }
    
    try:
        channel_id_int = int(str(channel_id))
        voice_channel = guild.get_channel(channel_id_int)
        
        if not voice_channel or voice_channel.type != discord.ChannelType.voice:
            return {
                "task": "send_to_voice_channel",
                "status": "error",
                "message": "Voice channel not found"
            }
        
        members_in_vc = voice_channel.members
        results = {
            "voice_chat_sent": None,
            "dms_sent": [],
            "dms_failed": [],
            "text_channel_sent": None
        }
        
        # Method 1: Send to VOICE CHANNEL's text chat
        if send_method in ["voice_chat", "both"]:
            try:
                await voice_channel.send(message)
                results["voice_chat_sent"] = voice_channel.name
            except Exception as e:
                results["voice_chat_error"] = str(e)
        
        # Method 2: Send DM to each member
        if send_method in ["dm", "both"]:
            for member in members_in_vc:
                try:
                    dm_message = f"**🎤 Voice Channel: {voice_channel.name}**\n\n{message}"
                    await member.send(dm_message)
                    results["dms_sent"].append(member.name)
                except Exception as e:
                    results["dms_failed"].append({"name": member.name, "error": str(e)})
        
        # Method 3: Send to text channel
        if send_method in ["text_channel", "both"]:
            text_channel_id = data.get("text_channel_id")
            if text_channel_id:
                target_channel = guild.get_channel(int(str(text_channel_id)))
            else:
                text_channels = [ch for ch in guild.channels if ch.type == discord.ChannelType.text]
                target_channel = text_channels[0] if text_channels else None
            
            if target_channel:
                full_message = f"**🎤 Voice Channel: {voice_channel.name}**\n\n{message}"
                await target_channel.send(full_message)
                results["text_channel_sent"] = target_channel.name
        
        return {
            "task": "send_to_voice_channel",
            "status": "success",
            "data": {
                "voice_channel": voice_channel.name,
                "voice_channel_id": str(channel_id),
                "message": message,
                "send_method": send_method,
                "total_members": len(members_in_vc),
                "voice_chat_sent": results["voice_chat_sent"],
                "dms_sent": results["dms_sent"],
                "dms_failed": results["dms_failed"],
                "text_channel": results["text_channel_sent"]
            }
        }
            
    except Exception as e:
        return {
            "task": "send_to_voice_channel",
            "status": "error",
            "message": str(e)
        }

async def broadcast_to_all_voice_channels(guild, data: dict):
    """Send a message to ALL voice channels' text chats"""
    message = data.get("message")
    send_method = data.get("send_method", "voice_chat")
    
    if not message:
        return {
            "task": "broadcast_to_all_voice_channels",
            "status": "error",
            "message": "message required"
        }
    
    try:
        voice_channels = [channel for channel in guild.channels if channel.type == discord.ChannelType.voice]
        
        all_members = []
        channel_stats = []
        
        for vc in voice_channels:
            members = vc.members
            all_members.extend(members)
            channel_stats.append({
                "channel": vc.name,
                "channel_id": str(vc.id),
                "member_count": len(members),
                "members": [m.name for m in members]
            })
        
        unique_members = list(set(all_members))
        
        results = {
            "voice_chats_sent": [],
            "voice_chats_failed": [],
            "dms_sent": [],
            "dms_failed": [],
            "text_channel_sent": None
        }
        
        # Method 1: Send to ALL VOICE CHANNELS' text chats
        if send_method in ["voice_chat", "both"]:
            for vc in voice_channels:
                try:
                    await vc.send(message)
                    results["voice_chats_sent"].append(vc.name)
                except Exception as e:
                    results["voice_chats_failed"].append({"channel": vc.name, "error": str(e)})
        
        # Method 2: Send DM to each member
        if send_method in ["dm", "both"]:
            for member in unique_members:
                try:
                    dm_message = f"**📢 BROADCAST TO ALL VOICE CHANNELS**\n\n{message}\n\n**Active Voice Channels:**\n"
                    for stat in channel_stats:
                        if stat["member_count"] > 0:
                            dm_message += f"• {stat['channel']}: {stat['member_count']} members\n"
                    dm_message += f"\nTotal members in VC: {len(unique_members)}"
                    
                    await member.send(dm_message)
                    results["dms_sent"].append(member.name)
                except Exception as e:
                    results["dms_failed"].append({"name": member.name, "error": str(e)})
        
        # Method 3: Send to text channel
        if send_method in ["text_channel", "both"]:
            text_channel_id = data.get("text_channel_id")
            if text_channel_id:
                target_channel = guild.get_channel(int(str(text_channel_id)))
            else:
                text_channels = [ch for ch in guild.channels if ch.type == discord.ChannelType.text]
                target_channel = text_channels[0] if text_channels else None
            
            if target_channel:
                broadcast_msg = f"**📢 BROADCAST TO VOICE CHANNELS**\n\n{message}\n\n**📊 Voice Channels Status:**\n"
                for vc in voice_channels:
                    member_count = len(vc.members)
                    if member_count > 0:
                        member_names = ", ".join([m.name for m in vc.members])
                        broadcast_msg += f"• **{vc.name}** - {member_count} members: {member_names}\n"
                    else:
                        broadcast_msg += f"• **{vc.name}** - Empty\n"
                
                broadcast_msg += f"\n**📌 Summary:**\n"
                broadcast_msg += f"• Total Voice Channels: {len(voice_channels)}\n"
                broadcast_msg += f"• Total Members in VC: {len(unique_members)}\n"
                
                await target_channel.send(broadcast_msg)
                results["text_channel_sent"] = target_channel.name
        
        return {
            "task": "broadcast_to_all_voice_channels",
            "status": "success",
            "data": {
                "message": message,
                "send_method": send_method,
                "total_voice_channels": len(voice_channels),
                "voice_chats_sent": len(results["voice_chats_sent"]),
                "voice_chats_failed": len(results["voice_chats_failed"]),
                "total_members_found": len(unique_members),
                "dms_sent": len(results["dms_sent"]),
                "dms_failed": len(results["dms_failed"]),
                "text_channel": results["text_channel_sent"],
                "channel_stats": channel_stats
            }
        }
            
    except Exception as e:
        return {
            "task": "broadcast_to_all_voice_channels",
            "status": "error",
            "message": str(e)
        }
















# ============ ACTIVE USERS & STATS ============

async def get_active_users(guild, data: dict):
    """Get currently active users in voice channels"""
    
    voice_channels = [channel for channel in guild.channels if channel.type == discord.ChannelType.voice]
    
    active_users = []
    channels_data = []
    
    for channel in voice_channels:
        if len(channel.members) > 0:
            members_data = []
            for member in channel.members:
                members_data.append({
                    "name": member.name,
                    "display_name": member.display_name,
                    "id": str(member.id),
                    "avatar": str(member.avatar.url) if member.avatar else None,
                    "is_bot": member.bot
                })
                active_users.append(member.name)
            
            channels_data.append({
                "channel_name": channel.name,
                "channel_id": str(channel.id),
                "member_count": len(channel.members),
                "members": members_data,
                "member_names": [m.name for m in channel.members],
                "user_limit": channel.user_limit if channel.user_limit else "No limit",
                "bitrate": f"{channel.bitrate // 1000}kbps"
            })
    
    return {
        "task": "get_active_users",
        "status": "success",
        "data": {
            "server_id": str(guild.id),
            "server_name": guild.name,
            "total_active": len(active_users),
            "active_channels": len(channels_data),
            "channels": channels_data,
            "all_active_users": active_users,
            "timestamp": str(discord.utils.utcnow())
        }
    }














async def shake_users(guild, data: dict):
    """Randomly move users between selected voice channels"""
    
    channel_ids = data.get("channel_ids", [])
    duration = data.get("duration", 30)
    interval = data.get("interval", 5)
    include_bots = data.get("include_bots", False)
    
    if not channel_ids or len(channel_ids) < 2:
        return {
            "task": "shake_users",
            "status": "error",
            "message": "At least 2 channels required for shaking"
        }
    
    try:
        # Get target channels
        target_channels = []
        channel_names = []
        
        for channel_id in channel_ids:
            channel = guild.get_channel(int(channel_id))
            if channel and channel.type == discord.ChannelType.voice:
                target_channels.append(channel)
                channel_names.append(channel.name)
                print(f"DEBUG: Target channel: {channel.name} - {len(channel.members)} members")
                for m in channel.members:
                    print(f"   Member: {m.name}")
        
        if len(target_channels) < 2:
            return {
                "task": "shake_users",
                "status": "error",
                "message": "Invalid channels selected"
            }
        
        # Get all users in target channels
        all_users = []
        for channel in target_channels:
            for member in channel.members:
                if include_bots or not member.bot:
                    all_users.append({
                        "member": member,
                        "current_channel": channel,
                        "name": member.name
                    })
                    print(f"DEBUG: Adding user {member.name} from {channel.name}")
        
        print(f"DEBUG: Total users found for shaking: {len(all_users)}")
        
        if not all_users:
            return {
                "task": "shake_users",
                "status": "error",
                "message": f"No users found in selected channels. Users must be CONNECTED to voice channels. Checked: {', '.join(channel_names)}"
            }
        
        # Start shaking
        moves_log = []
        move_count = 0
        iterations = max(1, duration // interval)
        
        for i in range(iterations):
            print(f"DEBUG: Shake iteration {i+1}/{iterations}")
            
            for user_info in all_users:
                # 70% chance to move each interval
                if random.random() > 0.3:
                    current_channel = user_info["current_channel"]
                    available_targets = [ch for ch in target_channels if ch.id != current_channel.id]
                    
                    if available_targets:
                        target_channel = random.choice(available_targets)
                        try:
                            print(f"DEBUG: Moving {user_info['name']} from {current_channel.name} to {target_channel.name}")
                            await user_info["member"].move_to(target_channel)
                            user_info["current_channel"] = target_channel
                            move_count += 1
                            moves_log.append({
                                "user": user_info["name"],
                                "from": current_channel.name,
                                "to": target_channel.name,
                                "time": str(discord.utils.utcnow())
                            })
                        except discord.Forbidden:
                            print(f"ERROR: No permission to move {user_info['name']}")
                            return {
                                "task": "shake_users",
                                "status": "error",
                                "message": f"Bot doesn't have permission to move members. Need 'Move Members' permission in {current_channel.name}"
                            }
                        except Exception as e:
                            print(f"ERROR moving {user_info['name']}: {e}")
            
            await asyncio.sleep(interval)
        
        return {
            "task": "shake_users",
            "status": "success",
            "data": {
                "duration": duration,
                "interval": interval,
                "total_moves": move_count,
                "users_affected": len(all_users),
                "channels_used": channel_names,
                "moves_log": moves_log[:20],
                "message": f"Shake completed! Moved users {move_count} times over {duration} seconds"
            }
        }
        
    except Exception as e:
        return {
            "task": "shake_users",
            "status": "error",
            "message": str(e)
        }






async def get_realtime_stats(guild, data: dict):
    """Get real-time voice channel statistics with active users"""
    
    voice_channels = [channel for channel in guild.channels if channel.type == discord.ChannelType.voice]
    
    stats = []
    total_members = 0
    all_active_users = []
    
    for channel in voice_channels:
        member_count = len(channel.members)
        total_members += member_count
        
        members_list = []
        for member in channel.members:
            members_list.append({
                "name": member.name,
                "display_name": member.display_name,
                "id": str(member.id),
                "is_bot": member.bot
            })
            all_active_users.append(member.name)
        
        stats.append({
            "name": channel.name,
            "id": str(channel.id),
            "member_count": member_count,
            "members": [m.name for m in channel.members],
            "members_details": members_list,
            "user_limit": channel.user_limit if channel.user_limit else "∞",
            "bitrate": f"{channel.bitrate // 1000}kbps",
            "is_empty": member_count == 0,
            "position": channel.position
        })
    
    return {
        "task": "get_realtime_stats",
        "status": "success",
        "data": {
            "server_id": str(guild.id),
            "server_name": guild.name,
            "timestamp": str(discord.utils.utcnow()),
            "total_voice_channels": len(voice_channels),
            "active_channels": len([s for s in stats if s["member_count"] > 0]),
            "empty_channels": len([s for s in stats if s["member_count"] == 0]),
            "total_members_in_vc": total_members,
            "all_active_users": all_active_users,
            "channels": stats
        }
    }


async def subscribe_voice_events(guild, data: dict):
    """Subscribe to real-time voice events"""
    return {
        "task": "subscribe_voice_events",
        "status": "success",
        "data": {
            "message": "Subscribed to real-time voice events",
            "events": ["user_joined", "user_left", "user_moved", "channel_created", "channel_deleted"],
            "server_id": str(guild.id)
        }
    }






























async def get_active_users_list(guild, data: dict):
    """Get detailed list of active users in voice channels"""
    
    voice_channels = [channel for channel in guild.channels if channel.type == discord.ChannelType.voice]
    
    active_users = []
    for channel in voice_channels:
        for member in channel.members:
            active_users.append({
                "id": str(member.id),
                "name": member.name,
                "display_name": member.display_name,
                "current_channel": channel.name,
                "current_channel_id": str(channel.id),
                "avatar": str(member.avatar.url) if member.avatar else None
            })
    
    channels_list = []
    for channel in voice_channels:
        channels_list.append({
            "id": str(channel.id),
            "name": channel.name,
            "member_count": len(channel.members)
        })
    
    return {
        "task": "get_active_users_list",
        "status": "success",
        "data": {
            "server_id": str(guild.id),
            "server_name": guild.name,
            "total_active": len(active_users),
            "active_users": active_users,
            "available_channels": channels_list
        }
    }

async def shake_single_user(guild, data: dict):
    """Move ONE specific user randomly between selected voice channels"""
    
    user_id = data.get("user_id")  # Single user ID
    channel_ids = data.get("channel_ids", [])  # Target channels
    duration = data.get("duration", 30)  # Duration in seconds
    interval = data.get("interval", 5)  # Move every X seconds
    
    if not user_id:
        return {
            "task": "shake_single_user",
            "status": "error",
            "message": "User ID required"
        }
    
    if not channel_ids or len(channel_ids) < 2:
        return {
            "task": "shake_single_user",
            "status": "error",
            "message": "At least 2 channels required for shaking"
        }
    
    try:
        # Get the target user
        target_member = guild.get_member(int(user_id))
        if not target_member:
            return {
                "task": "shake_single_user",
                "status": "error",
                "message": f"User {user_id} not found in this server"
            }
        
        # Get target channels
        target_channels = []
        for channel_id in channel_ids:
            channel = guild.get_channel(int(channel_id))
            if channel and channel.type == discord.ChannelType.voice:
                target_channels.append(channel)
        
        if len(target_channels) < 2:
            return {
                "task": "shake_single_user",
                "status": "error",
                "message": "Invalid channels selected"
            }
        
        # Check if user is in a voice channel
        current_channel = target_member.voice.channel if target_member.voice else None
        if not current_channel:
            return {
                "task": "shake_single_user",
                "status": "error",
                "message": f"{target_member.name} is not in any voice channel"
            }
        
        # Start shaking the single user
        moves_log = []
        move_count = 0
        iterations = duration // interval
        
        for i in range(iterations):
            # Pick a random target channel (different from current)
            current = target_member.voice.channel
            available_targets = [ch for ch in target_channels if ch.id != current.id]
            
            if available_targets:
                target_channel = random.choice(available_targets)
                try:
                    await target_member.move_to(target_channel)
                    move_count += 1
                    moves_log.append({
                        "user": target_member.name,
                        "from": current.name,
                        "to": target_channel.name,
                        "time": str(discord.utils.utcnow())
                    })
                    print(f"🎲 Moved {target_member.name} from {current.name} to {target_channel.name}")
                except Exception as e:
                    print(f"Error moving: {e}")
            
            await asyncio.sleep(interval)
        
        return {
            "task": "shake_single_user",
            "status": "success",
            "data": {
                "user_name": target_member.name,
                "user_id": str(user_id),
                "duration": duration,
                "interval": interval,
                "total_moves": move_count,
                "channels_used": [ch.name for ch in target_channels],
                "moves_log": moves_log
            }
        }
        
    except Exception as e:
        return {
            "task": "shake_single_user",
            "status": "error",
            "message": str(e)
        }

async def shake_multiple_users(guild, data: dict):
    """Move MULTIPLE selected users randomly between voice channels"""
    
    user_ids = data.get("user_ids", [])  # Multiple user IDs
    channel_ids = data.get("channel_ids", [])
    duration = data.get("duration", 30)
    interval = data.get("interval", 5)
    
    if not user_ids:
        return {
            "task": "shake_multiple_users",
            "status": "error",
            "message": "At least one user required"
        }
    
    if not channel_ids or len(channel_ids) < 2:
        return {
            "task": "shake_multiple_users",
            "status": "error",
            "message": "At least 2 channels required"
        }
    
    try:
        # Get target users
        target_members = []
        for user_id in user_ids:
            member = guild.get_member(int(user_id))
            if member and member.voice and member.voice.channel:
                target_members.append(member)
        
        if not target_members:
            return {
                "task": "shake_multiple_users",
                "status": "error",
                "message": "No valid users found in voice channels"
            }
        
        # Get target channels
        target_channels = []
        for channel_id in channel_ids:
            channel = guild.get_channel(int(channel_id))
            if channel and channel.type == discord.ChannelType.voice:
                target_channels.append(channel)
        
        # Start shaking
        moves_log = []
        move_count = 0
        iterations = duration // interval
        
        for i in range(iterations):
            for member in target_members:
                if member.voice and member.voice.channel:
                    current = member.voice.channel
                    available_targets = [ch for ch in target_channels if ch.id != current.id]
                    
                    if available_targets and random.random() > 0.5:
                        target_channel = random.choice(available_targets)
                        try:
                            await member.move_to(target_channel)
                            move_count += 1
                            moves_log.append({
                                "user": member.name,
                                "from": current.name,
                                "to": target_channel.name
                            })
                        except:
                            pass
            
            await asyncio.sleep(interval)
        
        return {
            "task": "shake_multiple_users",
            "status": "success",
            "data": {
                "users_affected": len(target_members),
                "duration": duration,
                "total_moves": move_count,
                "channels_used": [ch.name for ch in target_channels]
            }
        }
        
    except Exception as e:
        return {
            "task": "shake_multiple_users",
            "status": "error",
            "message": str(e)
        }



async def send_to_multiple_channels(guild, data: dict):
    """Send message to multiple channels"""
    channel_ids = data.get("channel_ids", [])
    message = data.get("message")
    
    results = {"success": []}
    for channel_id in channel_ids:
        channel = guild.get_channel(int(channel_id))
        if channel:
            await channel.send(message)
            results["success"].append(channel.name)
    
    return {
        "task": "send_to_multiple_channels",
        "status": "success",
        "data": {"sent_to": len(results["success"])}
    }


async def get_mentionable_roles(guild, data: dict):
    """Get all roles that can mention anyone or are mentionable"""
    
    roles = []
    for role in guild.roles:
        # Check if role can mention everyone or is mentionable
        if role.mentionable or role.permissions.mention_everyone:
            roles.append({
                "id": str(role.id),
                "name": role.name,
                "color": str(role.color) if role.color else "#000000",
                "mentionable": role.mentionable,
                "can_mention_everyone": role.permissions.mention_everyone,
                "member_count": len(role.members),
                "position": role.position,
                "mention": role.mention
            })
    
    # Sort by position (higher position first)
    roles.sort(key=lambda x: x["position"], reverse=True)
    
    return {
        "task": "get_mentionable_roles",
        "status": "success",
        "data": {
            "server_id": str(guild.id),
            "server_name": guild.name,
            "total_roles": len(roles),
            "roles": roles
        }
    }

async def get_all_roles(guild, data: dict):
    """Get ALL roles in the server"""
    
    roles = []
    for role in guild.roles:
        roles.append({
            "id": str(role.id),
            "name": role.name,
            "color": str(role.color) if role.color else "#000000",
            "mentionable": role.mentionable,
            "can_mention_everyone": role.permissions.mention_everyone,
            "member_count": len(role.members),
            "position": role.position,
            "mention": role.mention
        })
    
    roles.sort(key=lambda x: x["position"], reverse=True)
    
    return {
        "task": "get_all_roles",
        "status": "success",
        "data": {
            "server_id": str(guild.id),
            "server_name": guild.name,
            "total_roles": len(roles),
            "roles": roles
        }
    }