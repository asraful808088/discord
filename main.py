from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from contextlib import asynccontextmanager
import asyncio
import os
import json
from dotenv import load_dotenv
import discord
from discord.ext import commands

load_dotenv()

TOKEN = os.getenv("DISCORD_BOT_TOKEN")
DEFAULT_SERVER_ID = os.getenv("SERVER_ID", "0")  # Keep as string




if not TOKEN:
    raise ValueError("Missing Discord bot token")

# Global variables
bot = None
bot_ready = False

class DiscordBot:
    def __init__(self, token):
        self.token = token
        self.is_ready = False
        
        intents = discord.Intents.default()
        intents.guilds = True
        intents.voice_states = True
        intents.members = True
        intents.message_content = True
        
        self.bot = commands.Bot(command_prefix='!', intents=intents)
        
        @self.bot.event
        async def on_ready():
            self.is_ready = True
            print(f"✅ Bot connected: {self.bot.user.name}")
            print(f"✅ Bot ID: {self.bot.user.id}")
            
            # Show servers
            for guild in self.bot.guilds:
                print(f"   📌 Server: {guild.name} (ID: {guild.id})")
    
    async def start(self):
        await self.bot.start(self.token)

# WebSocket manager
class ConnectionManager:
    def __init__(self):
        self.active_connections = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"✅ Client connected. Total: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        print(f"❌ Client disconnected. Total: {len(self.active_connections)}")
    
    async def send_message(self, message: dict, websocket: WebSocket):
        await websocket.send_json(message)

manager = ConnectionManager()

# Import tasks
from tools.tasks import TASKS

@asynccontextmanager
async def lifespan(app: FastAPI):
    global bot, bot_ready
    
    # Start bot
    print("🤖 Starting Discord bot...")
    bot = DiscordBot(TOKEN)
    bot_task = asyncio.create_task(bot.start())
    
    # Wait for bot to be ready
    for i in range(30):
        if bot.is_ready:
            bot_ready = True
            break
        await asyncio.sleep(1)
    
    if bot_ready:
        print("✅ Bot is ready!")
        print(f"📌 Default Server ID: {DEFAULT_SERVER_ID}")
    else:
        print("⚠️ Bot not ready")
    
    print("🚀 WebSocket server: ws://localhost:8000/ws")
    yield
    
    # Cleanup
    print("🛑 Shutting down...")
    await bot.bot.close()
    bot_task.cancel()

app = FastAPI(lifespan=lifespan)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    
    try:
        # Send welcome message
        await manager.send_message({
            "type": "connected",
            "message": "Connected to Discord Bot",
            "bot_name": bot.bot.user.name if bot_ready else "Starting...",
            "server_id": DEFAULT_SERVER_ID
        }, websocket)
        
        while True:
            # Receive command
            data = await websocket.receive_text()
            command = json.loads(data)
            
            task = command.get("task")
            
            # Get server ID (handle as string or int)
            # In the websocket endpoint, ensure server_id is handled as string
            server_id_str = command.get("server_id", DEFAULT_SERVER_ID)
            # Convert to int for Discord API
            try:
                server_id = int(str(server_id_str))  # Force string then int
            except:
                server_id = None
            
            if not server_id:
                await manager.send_message({
                    "type": "error",
                    "message": f"Invalid server_id: {server_id_str}"
                }, websocket)
                continue
            
            # Get guild
            guild = bot.bot.get_guild(server_id)
            if not guild:
                await manager.send_message({
                    "type": "error",
                    "message": f"Server {server_id} not found. Bot may not be in this server."
                }, websocket)
                continue
            
            # Handle tasks
            if task in TASKS:
                try:
                    result = await TASKS[task](guild, command)
                    await manager.send_message(result, websocket)
                except Exception as e:
                    await manager.send_message({
                        "type": "error",
                        "message": f"Task execution error: {str(e)}"
                    }, websocket)
            elif task == "ping":
                await manager.send_message({
                    "type": "pong",
                    "message": "Bot is alive",
                    "bot_ready": bot_ready
                }, websocket)
            else:
                await manager.send_message({
                    "type": "error",
                    "message": f"Unknown task: {task}. Available: {list(TASKS.keys())}, ping"
                }, websocket)
    
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        print(f"Error: {e}")
        manager.disconnect(websocket)

@app.get("/")
def root():
    return {
        "message": "Discord Bot WebSocket Server",
        "status": "running",
        "websocket_url": "ws://localhost:8000/ws",
        "bot_ready": bot_ready,
        "bot_name": bot.bot.user.name if bot_ready else None,
        "default_server_id": DEFAULT_SERVER_ID,
        "available_tasks": list(TASKS.keys()) + ["ping"]
    }

@app.post("/broadcast-event")
async def broadcast_event(event_data: dict):
    """Receive events from Discord bot and broadcast to WebSocket clients"""
    await manager.broadcast(event_data)
    return {"status": "broadcasted"}

