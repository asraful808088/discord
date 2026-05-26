async def kick_member(guild, data: dict):
    """Kick a member from server"""
    user_id = data.get("user_id")
    reason = data.get("reason", "No reason provided")
    
    if not user_id:
        return {"type": "error", "message": "user_id required"}
    
    try:
        member = await guild.fetch_member(int(user_id))
        if member:
            await member.kick(reason=reason)
            return {
                "type": "member_kicked",
                "data": {
                    "success": True,
                    "user": member.name,
                    "user_id": member.id,
                    "reason": reason
                }
            }
        else:
            return {"type": "error", "message": "Member not found"}
    except Exception as e:
        return {"type": "error", "message": str(e)}

async def ban_member(guild, data: dict):
    """Ban a member from server"""
    user_id = data.get("user_id")
    reason = data.get("reason", "No reason provided")
    delete_days = data.get("delete_days", 0)
    
    if not user_id:
        return {"type": "error", "message": "user_id required"}
    
    try:
        member = await guild.fetch_member(int(user_id))
        if member:
            await member.ban(reason=reason, delete_message_days=delete_days)
            return {
                "type": "member_banned",
                "data": {
                    "success": True,
                    "user": member.name,
                    "user_id": member.id,
                    "reason": reason,
                    "delete_days": delete_days
                }
            }
        else:
            return {"type": "error", "message": "Member not found"}
    except Exception as e:
        return {"type": "error", "message": str(e)}

async def add_role(guild, data: dict):
    """Add role to a member"""
    user_id = data.get("user_id")
    role_id = data.get("role_id")
    
    if not user_id or not role_id:
        return {"type": "error", "message": "user_id and role_id required"}
    
    try:
        member = await guild.fetch_member(int(user_id))
        role = guild.get_role(int(role_id))
        
        if member and role:
            await member.add_roles(role)
            return {
                "type": "role_added",
                "data": {
                    "success": True,
                    "user": member.name,
                    "role": role.name,
                    "role_id": role.id
                }
            }
        else:
            return {"type": "error", "message": "Member or role not found"}
    except Exception as e:
        return {"type": "error", "message": str(e)}