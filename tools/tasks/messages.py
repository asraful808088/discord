from tools.bot import bot_instance

async def send_message(guild, data: dict):
    """Send message to a channel"""
    channel_id = data.get("channel_id")
    content = data.get("content")
    
    if not channel_id or not content:
        return {"type": "error", "message": "channel_id and content required"}
    
    try:
        channel = bot_instance.bot.get_channel(int(channel_id))
        if not channel:
            channel = await bot_instance.bot.fetch_channel(int(channel_id))
        
        if channel:
            await channel.send(content)
            return {
                "type": "message_sent",
                "data": {
                    "success": True,
                    "channel": channel.name,
                    "channel_id": channel.id,
                    "content": content
                }
            }
        else:
            return {"type": "error", "message": "Channel not found"}
    except Exception as e:
        return {"type": "error", "message": str(e)}

async def send_dm(guild, data: dict):
    """Send direct message to user"""
    user_id = data.get("user_id")
    content = data.get("content")
    
    if not user_id or not content:
        return {"type": "error", "message": "user_id and content required"}
    
    try:
        user = await bot_instance.bot.fetch_user(int(user_id))
        if user:
            await user.send(content)
            return {
                "type": "dm_sent",
                "data": {
                    "success": True,
                    "user": user.name,
                    "user_id": user.id
                }
            }
        else:
            return {"type": "error", "message": "User not found"}
    except Exception as e:
        return {"type": "error", "message": str(e)}