from .voice_channels import *
from .messages import *
from .members import get_members, get_member_details
from .moderation import kick_member, ban_member, add_role

# Task registry
TASKS = {
    # Voice channel tasks
    "get_voice_channels": get_voice_channels,
    
    
    # Message tasks
    "send_message": send_message,
    "send_dm": send_dm,
    
    # Member tasks
    "get_members": get_members,
    "get_member_details": get_member_details,
    
    # Moderation tasks
    "kick_member": kick_member,
    "ban_member": ban_member,
    "add_role": add_role,
    # Voice channel tasks
    "get_voice_channels": get_voice_channels,
    "send_to_voice_channel": send_to_voice_channel,
    "broadcast_to_all_voice_channels": broadcast_to_all_voice_channels,

    "get_text_channels": get_text_channels,
     "get_all_channels": get_all_channels,
    "send_to_multiple_channels": send_to_multiple_channels,
     "get_active_users": get_active_users,
    "get_realtime_stats": get_realtime_stats,
    "subscribe_voice_events": subscribe_voice_events,
    "get_active_users_list": get_active_users_list,
     "shake_users": shake_users,
   




   
    
    "shake_single_user": shake_single_user,
    "shake_multiple_users": shake_multiple_users,
    "get_mentionable_roles": get_mentionable_roles,  
    "get_all_roles": get_all_roles,  
    
    
}