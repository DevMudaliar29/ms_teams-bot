import sys
import traceback
from datetime import datetime

from aiohttp import web
from botbuilder.core import (
    BotFrameworkAdapterSettings,
    TurnContext,
    BotFrameworkAdapter,
    MemoryStorage,
    ConversationState
)
from botbuilder.schema import Activity, ActivityTypes

from bot import SnowflakeAIBot
import os
from dotenv import load_dotenv

load_dotenv()

# Set up Bot credentials (will be empty for local testing)
APP_ID = os.environ.get("MicrosoftAppId", "")
APP_PASSWORD = os.environ.get("MicrosoftAppPassword", "")

# Set up Adapter (The bridge between Teams/Emulator and your bot)
settings = BotFrameworkAdapterSettings(APP_ID, APP_PASSWORD)
adapter = BotFrameworkAdapter(settings)

# Catch-all for errors
async def on_error(context: TurnContext, error: Exception):
    print(f"\n [on_turn_error] unhandled error: {error}", file=sys.stderr)
    traceback.print_exc()
    await context.send_activity("The bot encountered an error or bug.")

adapter.on_turn_error = on_error

# Set up State Management (using in-memory storage for development)
# In production in Azure, you would use Azure Blob Storage or Cosmos DB here
memory = MemoryStorage()
conversation_state = ConversationState(memory)

# Create the Bot instance
bot = SnowflakeAIBot(conversation_state, adapter, APP_ID)

# API Endpoint for incoming messages from Teams
async def messages(req: web.Request) -> web.Response:
    # Main bot message handler
    if "application/json" in req.headers["Content-Type"]:
        body = await req.json()
    else:
        return web.Response(status=415)

    activity = Activity().deserialize(body)
    auth_header = req.headers["Authorization"] if "Authorization" in req.headers else ""

    try:
        response = await adapter.process_activity(activity, auth_header, bot.on_turn)
        if response:
            return web.json_response(data=response.body, status=response.status)
        return web.Response(status=201)
    except Exception as e:
        raise e

# Start the web server
app = web.Application()
app.router.add_post("/api/messages", messages)

if __name__ == "__main__":
    try:
        print("Bot is running at http://localhost:3978/api/messages")
        web.run_app(app, host="localhost", port=3978)
    except Exception as error:
        raise error
