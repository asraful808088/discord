from tools.bot import bot_instance

async def get_members(guild, data: dict):
    """Get members from server"""
    limit = data.get("limit", 100)
    members = []
    
    async for member in guild.fetch_members(limit=limit):
        members.append({
            "id": member.id,
            "name": member.name,
            "display_name": member.display_name,
            "is_bot": member.bot,
            "joined_at": str(member.joined_at) if member.joined_at else None
        })
    
    return {
        "type": "members_list",
        "data": {
            "server_name": guild.name,
            "total": len(members),
            "members": members
        }
    }

async def get_member_details(guild, data: dict):
    """Get details of specific member"""
    user_id = data.get("user_id")
    if not user_id:
        return {"type": "error", "message": "user_id required"}
    
    try:
        member = await guild.fetch_member(int(user_id))
        if member:
            return {
                "type": "member_details",
                "data": {
                    "id": member.id,
                    "name": member.name,
                    "display_name": member.display_name,
                    "is_bot": member.bot,
                    "joined_at": str(member.joined_at),
                    "roles": [role.name for role in member.roles if role.name != "@everyone"],
                    "top_role": member.top_role.name,
                    "permissions": [perm[0] for perm in member.guild_permissions if perm[1]]
                }
            }
        else:
            return {"type": "error", "message": "Member not found"}
    except:
        return {"type": "error", "message": "Failed to get member details"}