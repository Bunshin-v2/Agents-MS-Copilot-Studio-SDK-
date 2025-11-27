# Tutorial 01: Building Your First Agent

## 🎯 Learning Objectives

By the end of this tutorial, you will:
- Understand the basic anatomy of an agent
- Create a functional echo agent from scratch
- Deploy and test your agent locally
- Understand the request/response lifecycle
- Grasp core concepts: Activities, TurnContext, and Handlers

**Estimated Time:** 30-45 minutes
**Difficulty:** Beginner
**Prerequisites:** Basic programming knowledge in C#, JavaScript, or Python

---

## 📚 What You'll Build

A simple echo agent that:
1. Receives messages from users
2. Responds by echoing the message back
3. Greets users when they join
4. Demonstrates core agent patterns

This is your foundation for building sophisticated COMMAND CENTER MCE agents.

---

## 🏗️ Conceptual Overview

### What is an Agent?

An **agent** is a conversational application that:
- Receives **activities** (messages, events, commands)
- Processes them through **handlers**
- Sends **responses** back to users
- Maintains **state** across conversations

### The Activity Lifecycle

```
┌─────────┐         ┌─────────┐         ┌──────────────┐
│  User   │────────>│ Channel │────────>│   Adapter    │
└─────────┘         └─────────┘         └──────────────┘
                                               │
                                               ↓
                                        ┌──────────────┐
                                        │ TurnContext  │
                                        └──────────────┘
                                               │
                                               ↓
                                        ┌──────────────┐
                                        │   Handler    │
                                        └──────────────┘
                                               │
                                               ↓
                                        ┌──────────────┐
                                        │   Response   │
                                        └──────────────┘
```

---

## 🛠️ Step 1: Environment Setup

### Option A: .NET (C#)

**1.1 Install .NET SDK**
```bash
# Verify installation
dotnet --version
# Should be 8.0 or higher
```

**1.2 Create Project**
```bash
mkdir CommandCenterEchoAgent
cd CommandCenterEchoAgent
dotnet new web -n CommandCenterEchoAgent
cd CommandCenterEchoAgent
```

**1.3 Add NuGet Packages**
```bash
dotnet add package Microsoft.Agents.Builder
dotnet add package Microsoft.Agents.Hosting.AspNetCore
dotnet add package Microsoft.Agents.Authentication.Msal
```

**1.4 Verify Package Installation**
```bash
dotnet list package
```

### Option B: Node.js (TypeScript)

**1.1 Install Node.js**
```bash
# Verify installation
node --version
# Should be 18.0 or higher
```

**1.2 Create Project**
```bash
mkdir CommandCenterEchoAgent
cd CommandCenterEchoAgent
npm init -y
```

**1.3 Install Packages**
```bash
npm install @microsoft/agents-hosting @microsoft/agents-activity
npm install -D typescript @types/node tsx
```

**1.4 Initialize TypeScript**
```bash
npx tsc --init
```

### Option C: Python

**1.1 Install Python**
```bash
# Verify installation
python --version
# Should be 3.8 or higher
```

**1.2 Create Virtual Environment**
```bash
mkdir CommandCenterEchoAgent
cd CommandCenterEchoAgent
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

**1.3 Install Packages**
```bash
pip install microsoft-agents[all]
pip install aiohttp
```

---

## 📝 Step 2: Configuration Setup

### .NET - appsettings.json

Create `appsettings.json`:

```json
{
  "Logging": {
    "LogLevel": {
      "Default": "Information",
      "Microsoft.AspNetCore": "Warning"
    }
  },
  "AllowedHosts": "*",
  "TokenValidation": {
    "Enabled": false
  },
  "AgentApplication": {
    "StartTypingTimer": true,
    "RemoveRecipientMention": false
  }
}
```

**Configuration Explained:**
- `TokenValidation.Enabled: false` - For local development only (enable in production)
- `StartTypingTimer: true` - Shows "typing" indicator while processing
- `RemoveRecipientMention: false` - Keeps @mentions in message text

### Node.js - config.json

Create `config.json`:

```json
{
  "port": 3978,
  "tokenValidation": {
    "enabled": false
  },
  "agentApplication": {
    "startTypingTimer": true
  }
}
```

### Python - config.py

Create `config.py`:

```python
import os

class Config:
    PORT = int(os.environ.get("PORT", 3978))
    TOKEN_VALIDATION_ENABLED = False
    START_TYPING_TIMER = True
```

---

## 💻 Step 3: Implement the Agent

### .NET Implementation

**Program.cs:**

```csharp
using Microsoft.Agents.Builder;
using Microsoft.Agents.Hosting.AspNetCore;
using Microsoft.Agents.Protocols.Primitives;
using Microsoft.Agents.Core;

var builder = WebApplication.CreateBuilder(args);

// Register storage (in-memory for development)
builder.Services.AddSingleton<IStorage, MemoryStorage>();

// Add agent application configuration
builder.AddAgentApplicationOptions();

// Register our agent
builder.AddAgent<CommandCenterEchoAgent>();

// Add authentication (disabled for development)
builder.Services.AddAgentAspNetAuthentication(builder.Configuration);

var app = builder.Build();

// Map agent endpoint
app.MapAgent<CommandCenterEchoAgent>();

app.Run();

// ============================================
// Agent Implementation
// ============================================

public class CommandCenterEchoAgent : AgentApplication
{
    public CommandCenterEchoAgent(AgentApplicationOptions options) : base(options)
    {
        // Register handler for when users join the conversation
        OnConversationUpdate(
            ConversationUpdateEvents.MembersAdded,
            WelcomeUserAsync
        );

        // Register handler for incoming messages
        OnActivity(ActivityTypes.Message, HandleMessageAsync);
    }

    /// <summary>
    /// Handles when new members join the conversation
    /// </summary>
    private async Task WelcomeUserAsync(
        ITurnContext turnContext,
        CancellationToken cancellationToken)
    {
        foreach (var member in turnContext.Activity.MembersAdded!)
        {
            // Don't greet the bot itself
            if (member.Id != turnContext.Activity.Recipient.Id)
            {
                var welcomeMessage =
                    "🎯 **COMMAND CENTER Echo Agent Online**\n\n" +
                    "I'm ready to assist. Send me any message and I'll echo it back.\n\n" +
                    "This is your foundation for building sophisticated agents!";

                await turnContext.SendActivityAsync(
                    MessageFactory.Text(welcomeMessage),
                    cancellationToken
                );
            }
        }
    }

    /// <summary>
    /// Handles incoming messages
    /// </summary>
    private async Task HandleMessageAsync(
        ITurnContext turnContext,
        CancellationToken cancellationToken)
    {
        var userMessage = turnContext.Activity.Text?.Trim();

        if (string.IsNullOrEmpty(userMessage))
        {
            await turnContext.SendActivityAsync(
                "I received an empty message. Please send some text!",
                cancellationToken: cancellationToken
            );
            return;
        }

        // Echo the message back with metadata
        var responseText =
            $"**COMMAND CENTER Echo**\n\n" +
            $"📨 **Received:** {userMessage}\n" +
            $"📊 **Length:** {userMessage.Length} characters\n" +
            $"🕐 **Timestamp:** {DateTime.UtcNow:yyyy-MM-dd HH:mm:ss} UTC\n" +
            $"👤 **From:** {turnContext.Activity.From.Name ?? "Unknown"}";

        await turnContext.SendActivityAsync(
            MessageFactory.Text(responseText),
            cancellationToken
        );
    }
}
```

**Key Concepts Explained:**

1. **AgentApplication Base Class**
   - Inherits from `AgentApplication`
   - Constructor accepts `AgentApplicationOptions`
   - Provides handler registration methods

2. **Handler Registration**
   - `OnConversationUpdate(event, handler)` - For join/leave events
   - `OnActivity(activityType, handler)` - For specific activity types
   - Handlers are async methods accepting `ITurnContext` and `CancellationToken`

3. **TurnContext**
   - Represents the current conversation turn
   - Provides access to incoming activity via `turnContext.Activity`
   - Provides methods to send responses: `SendActivityAsync()`

4. **Activity**
   - Core message format
   - Contains: `Text`, `Type`, `From`, `Recipient`, `ChannelId`, etc.
   - Protocol-agnostic representation

### Node.js Implementation

**index.ts:**

```typescript
import {
  AgentApplication,
  ApplicationTurnState,
  MemoryStorage,
  TurnContext,
  ActivityTypes,
  ConversationUpdateEvents
} from '@microsoft/agents-hosting';
import * as restify from 'restify';

// Create storage
const storage = new MemoryStorage();

// Create agent application
const agentApp = new AgentApplication<ApplicationTurnState>({
  storage
});

// ============================================
// Handler: Welcome new users
// ============================================
agentApp.conversationUpdate(
  ConversationUpdateEvents.MembersAdded,
  async (context: TurnContext) => {
    const membersAdded = context.activity.membersAdded || [];

    for (const member of membersAdded) {
      // Don't greet the bot itself
      if (member.id !== context.activity.recipient.id) {
        const welcomeMessage =
          '🎯 **COMMAND CENTER Echo Agent Online**\n\n' +
          'I\'m ready to assist. Send me any message and I\'ll echo it back.\n\n' +
          'This is your foundation for building sophisticated agents!';

        await context.sendActivity(welcomeMessage);
      }
    }
  }
);

// ============================================
// Handler: Echo messages
// ============================================
agentApp.activity(ActivityTypes.Message, async (context: TurnContext) => {
  const userMessage = context.activity.text?.trim();

  if (!userMessage) {
    await context.sendActivity('I received an empty message. Please send some text!');
    return;
  }

  // Echo the message back with metadata
  const responseText =
    `**COMMAND CENTER Echo**\n\n` +
    `📨 **Received:** ${userMessage}\n` +
    `📊 **Length:** ${userMessage.length} characters\n` +
    `🕐 **Timestamp:** ${new Date().toISOString()}\n` +
    `👤 **From:** ${context.activity.from.name || 'Unknown'}`;

  await context.sendActivity(responseText);
});

// ============================================
// HTTP Server Setup
// ============================================
const server = restify.createServer();
server.use(restify.plugins.bodyParser());

server.post('/api/messages', async (req, res) => {
  await agentApp.run(req, res);
});

const PORT = process.env.PORT || 3978;
server.listen(PORT, () => {
  console.log(`🚀 COMMAND CENTER Echo Agent listening on port ${PORT}`);
  console.log(`📡 Endpoint: http://localhost:${PORT}/api/messages`);
});
```

### Python Implementation

**app.py:**

```python
from datetime import datetime, timezone
from aiohttp import web
from microsoft_agents.hosting.core import AgentApplication, TurnContext
from microsoft_agents.hosting.aiohttp import AgentAioHttpAdapter
from microsoft_agents.activity import ActivityTypes, ConversationUpdateEvents
from microsoft_agents.storage import MemoryStorage

# ============================================
# Create Agent Application
# ============================================
storage = MemoryStorage()
agent_app = AgentApplication(storage=storage)

# ============================================
# Handler: Welcome new users
# ============================================
@agent_app.conversation_update(ConversationUpdateEvents.MEMBERS_ADDED)
async def welcome_user(context: TurnContext):
    for member in context.activity.members_added or []:
        # Don't greet the bot itself
        if member.id != context.activity.recipient.id:
            welcome_message = (
                "🎯 **COMMAND CENTER Echo Agent Online**\n\n"
                "I'm ready to assist. Send me any message and I'll echo it back.\n\n"
                "This is your foundation for building sophisticated agents!"
            )
            await context.send_activity(welcome_message)

# ============================================
# Handler: Echo messages
# ============================================
@agent_app.activity(ActivityTypes.MESSAGE)
async def handle_message(context: TurnContext):
    user_message = context.activity.text.strip() if context.activity.text else ""

    if not user_message:
        await context.send_activity("I received an empty message. Please send some text!")
        return

    # Echo the message back with metadata
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    from_name = context.activity.from_property.name or "Unknown"

    response_text = (
        f"**COMMAND CENTER Echo**\n\n"
        f"📨 **Received:** {user_message}\n"
        f"📊 **Length:** {len(user_message)} characters\n"
        f"🕐 **Timestamp:** {timestamp} UTC\n"
        f"👤 **From:** {from_name}"
    )

    await context.send_activity(response_text)

# ============================================
# HTTP Server Setup
# ============================================
async def messages(request):
    """Handle incoming HTTP requests"""
    adapter = AgentAioHttpAdapter()
    return await adapter.process(request, agent_app)

# Create web application
app = web.Application()
app.router.add_post('/api/messages', messages)

if __name__ == '__main__':
    PORT = 3978
    print(f"🚀 COMMAND CENTER Echo Agent listening on port {PORT}")
    print(f"📡 Endpoint: http://localhost:{PORT}/api/messages")
    web.run_app(app, port=PORT)
```

---

## 🚀 Step 4: Run Your Agent

### .NET

```bash
dotnet run
```

Expected output:
```
info: Microsoft.Hosting.Lifetime[14]
      Now listening on: http://localhost:5000
info: Microsoft.Hosting.Lifetime[0]
      Application started. Press Ctrl+C to shut down.
```

### Node.js

```bash
npx tsx index.ts
```

Expected output:
```
🚀 COMMAND CENTER Echo Agent listening on port 3978
📡 Endpoint: http://localhost:3978/api/messages
```

### Python

```bash
python app.py
```

Expected output:
```
🚀 COMMAND CENTER Echo Agent listening on port 3978
📡 Endpoint: http://localhost:3978/api/messages
======== Running on http://0.0.0.0:3978 ========
```

---

## 🧪 Step 5: Test Your Agent

### Option 1: Agent Playground (Recommended)

**5.1 Install Agent Playground**
```bash
# .NET
dotnet tool install -g Microsoft.Agents.Playground

# Node.js / Python
npm install -g @microsoft/agents-playground
```

**5.2 Configure Endpoint**

Create `.agent-playground.json`:
```json
{
  "endpoint": "http://localhost:5000/api/messages",
  "tokenValidation": false
}
```

**5.3 Launch Playground**
```bash
agents-playground
```

**5.4 Test Interactions**

Try these messages:
1. `Hello` - Should see welcome and echo
2. `Testing COMMAND CENTER` - Should see metadata
3. Empty message - Should see error handling

### Option 2: Bot Framework Emulator

**5.1 Download**
- [Bot Framework Emulator](https://github.com/Microsoft/BotFramework-Emulator/releases)

**5.2 Connect**
- Endpoint URL: `http://localhost:5000/api/messages` (or 3978 for Node/Python)
- Leave Microsoft App ID and Password blank (development mode)

**5.3 Test**
Send messages and observe responses.

### Option 3: cURL (Manual Testing)

```bash
curl -X POST http://localhost:3978/api/messages \
  -H "Content-Type: application/json" \
  -d '{
    "type": "message",
    "id": "test-001",
    "timestamp": "2025-01-01T00:00:00.000Z",
    "channelId": "test",
    "from": {
      "id": "user-123",
      "name": "Test User"
    },
    "recipient": {
      "id": "agent-001",
      "name": "Echo Agent"
    },
    "conversation": {
      "id": "conv-001"
    },
    "text": "Hello COMMAND CENTER!"
  }'
```

---

## 📊 Step 6: Understanding What Happened

### Request Flow Analysis

```
1. HTTP POST → /api/messages
   ↓
2. Adapter receives Activity JSON
   ↓
3. AgentApplication processes through middleware
   ↓
4. Activity type matched: "message"
   ↓
5. HandleMessageAsync() invoked
   ↓
6. Handler extracts text, creates response
   ↓
7. SendActivityAsync() sends response
   ↓
8. Adapter converts response to HTTP
   ↓
9. HTTP 200 OK returned to channel
```

### Activity Structure

The incoming activity looks like:
```json
{
  "type": "message",
  "id": "abc123",
  "timestamp": "2025-11-27T10:00:00.000Z",
  "channelId": "test",
  "from": {
    "id": "user-123",
    "name": "John Doe"
  },
  "recipient": {
    "id": "agent-001",
    "name": "Echo Agent"
  },
  "conversation": {
    "id": "conv-001"
  },
  "text": "Hello!"
}
```

Your handler receives this via `turnContext.Activity`.

---

## 🎓 Concepts Learned

### 1. AgentApplication Pattern
- Base class for all agents
- Handler registration in constructor
- Event-driven architecture

### 2. Activities
- Protocol-agnostic message format
- Types: message, conversationUpdate, event, invoke
- Contains metadata: from, recipient, timestamp

### 3. TurnContext
- Scoped to single request/response cycle
- Provides activity access
- Provides response methods

### 4. Handlers
- Async methods matching signatures
- Registered via `On*()` methods
- Executed when activity matches

### 5. Dependency Injection
- Services registered in builder
- IStorage, IConfiguration, custom services
- Injected into agent constructor

---

## 🔍 Troubleshooting

### Issue: "Failed to bind to address"
**Solution:** Port already in use. Change port in config or kill existing process:
```bash
# Find process
lsof -i :3978  # or :5000
# Kill process
kill -9 <PID>
```

### Issue: "No handler registered"
**Solution:** Ensure handlers are registered in constructor before `base(options)` returns.

### Issue: "Activity is null"
**Solution:** Check incoming JSON format matches Activity schema.

### Issue: Agent doesn't respond
**Solution:**
1. Check logs for errors
2. Verify endpoint URL
3. Confirm token validation is disabled
4. Test with cURL to isolate channel issues

---

## ✅ Success Criteria

You've completed this tutorial when:
- ✅ Agent runs without errors
- ✅ Responds to messages with echo
- ✅ Greets new users
- ✅ Handles empty messages gracefully
- ✅ You understand the activity lifecycle

---

## 🚀 Next Steps

Now that you have a working agent, proceed to:

→ **[Tutorial 02: AI-Powered Multi-Turn Agent](./02-ai-powered-multiturn-agent.md)** - Add intelligence with Semantic Kernel

### Enhancements to Try

1. **Add Command Handling**
   ```csharp
   if (userMessage.StartsWith("/"))
   {
       // Handle commands like /help, /status
   }
   ```

2. **Add Logging**
   ```csharp
   private readonly ILogger<CommandCenterEchoAgent> _logger;

   public CommandCenterEchoAgent(
       AgentApplicationOptions options,
       ILogger<CommandCenterEchoAgent> logger) : base(options)
   {
       _logger = logger;
   }
   ```

3. **Add Rich Formatting**
   ```csharp
   var card = new HeroCard
   {
       Title = "Echo Response",
       Text = userMessage
   };
   ```

---

## 📚 Additional Resources

- [Activity Protocol Specification](../reference/activity-protocol.md)
- [AgentApplication API Reference](../reference/agentapplication-api.md)
- [Agent Concepts & Philosophy](../explanation/agent-concepts.md)

---

**Congratulations! You've built your first COMMAND CENTER agent!** 🎉

This foundation enables you to build sophisticated agents for operational excellence in your MCE environment.
