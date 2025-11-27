# Quick Reference Card - MS Copilot Studio SDK

## 🚀 Instant Lookup Guide for COMMAND CENTER MCE Developers

**Print this out or bookmark it for quick access during development**

---

## ⚡ Essential Commands

### Create New Agent (.NET)
```bash
dotnet new web -n MyAgent
cd MyAgent
dotnet add package Microsoft.Agents.Builder
dotnet add package Microsoft.Agents.Hosting.AspNetCore
```

### Run Agent Locally
```bash
# .NET
dotnet run

# Node.js
npm start

# Python
python app.py
```

### Deploy to Azure
```bash
dotnet publish -c Release -o ./publish
cd publish && zip -r ../deploy.zip . && cd ..
az webapp deployment source config-zip --src deploy.zip --name $APP_NAME --resource-group $RG
```

---

## 📋 Code Snippets

### Minimal Agent (.NET)

```csharp
var builder = WebApplication.CreateBuilder(args);
builder.AddAgent<MyAgent>();
var app = builder.Build();
app.MapAgent<MyAgent>();
app.Run();

public class MyAgent : AgentApplication
{
    public MyAgent(AgentApplicationOptions options) : base(options)
    {
        OnActivity(ActivityTypes.Message, async (context, ct) =>
        {
            await context.SendActivityAsync($"You said: {context.Activity.Text}");
        });
    }
}
```

### Register Handlers

```csharp
// Message handler
OnMessage(HandleMessageAsync);

// Conversation update
OnConversationUpdate(ConversationUpdateEvents.MembersAdded, WelcomeUserAsync);

// Invoke (for actions)
OnInvoke(HandleInvokeAsync);

// Custom event
OnEvent("customEvent", HandleCustomEventAsync);

// Error handler
OnTurnError(HandleErrorAsync);
```

### Send Messages

```csharp
// Simple text
await turnContext.SendActivityAsync("Hello!");

// With Adaptive Card
var card = new AdaptiveCard("1.5") { Body = [...] };
var attachment = new Attachment
{
    ContentType = AdaptiveCard.ContentType,
    Content = card
};
await turnContext.SendActivityAsync(MessageFactory.Attachment(attachment));

// Streaming
await turnContext.StreamingResponse.QueueInformativeUpdateAsync("Processing...");
turnContext.StreamingResponse.QueueTextChunk("Response text");
await turnContext.StreamingResponse.EndStreamAsync(ct);
```

### State Management

```csharp
// Register storage
builder.Services.AddSingleton<IStorage, MemoryStorage>();

// Access conversation state
var conversationState = turnContext.TurnState.Get<ConversationState>();
var data = await conversationState
    .CreateProperty<MyData>("MyData")
    .GetAsync(turnContext, () => new MyData());

// Modify and save (auto-saved by middleware)
data.Count++;
```

### AI Integration (Semantic Kernel)

```csharp
// Add Semantic Kernel
builder.Services.AddKernel()
    .AddAzureOpenAIChatCompletion(deploymentName, endpoint, apiKey);

// In agent handler
var result = await _kernel.InvokePromptAsync(
    $"You are a helpful assistant. User: {input}",
    cancellationToken: ct
);
await turnContext.SendActivityAsync(result.ToString());
```

---

## 🔐 Authentication Setup

### appsettings.json (Production)

```json
{
  "TokenValidation": {
    "Enabled": true,
    "Audiences": ["@Microsoft.KeyVault(SecretUri=...)"],
    "TenantId": "@Microsoft.KeyVault(SecretUri=...)"
  },
  "Connections": {
    "ServiceConnection": {
      "Settings": {
        "AuthType": "ManagedIdentity",
        "ClientId": "@Microsoft.KeyVault(SecretUri=...)"
      }
    }
  }
}
```

### Create Azure AD App

```bash
APP_ID=$(az ad app create --display-name "MyAgent" --query appId -o tsv)
az ad app credential reset --id $APP_ID --years 2
```

---

## 🎨 Adaptive Card Template

```json
{
  "type": "AdaptiveCard",
  "version": "1.5",
  "body": [
    {
      "type": "TextBlock",
      "text": "Title",
      "weight": "bolder",
      "size": "large"
    },
    {
      "type": "FactSet",
      "facts": [
        {"title": "Label", "value": "Value"}
      ]
    }
  ],
  "actions": [
    {
      "type": "Action.Submit",
      "title": "Button",
      "data": {"action": "buttonClicked"}
    }
  ]
}
```

---

## 📊 Activity Structure

```json
{
  "type": "message",
  "id": "unique-id",
  "timestamp": "2025-11-27T10:00:00Z",
  "channelId": "msteams",
  "from": {"id": "user-id", "name": "User Name"},
  "recipient": {"id": "bot-id", "name": "Bot Name"},
  "conversation": {"id": "conv-id"},
  "text": "User message",
  "attachments": [],
  "value": {}
}
```

---

## 🛠️ Common Activity Types

| Type | When to Use | Example |
|------|-------------|---------|
| `message` | User sends text/cards | User types message |
| `conversationUpdate` | User joins/leaves | New user in channel |
| `invoke` | Action button clicked | Adaptive Card button |
| `event` | Custom events | Proactive notification |
| `typing` | Show typing indicator | Agent is processing |

---

## 🔍 Debugging

### View Logs Locally

```csharp
// In Program.cs
builder.Logging.AddConsole();
builder.Logging.SetMinimumLevel(LogLevel.Debug);

// In agent
private readonly ILogger<MyAgent> _logger;
_logger.LogInformation("Processing message: {Text}", text);
```

### View Azure Logs

```bash
az webapp log tail --name $APP_NAME --resource-group $RG
```

### Test with cURL

```bash
curl -X POST http://localhost:5000/api/messages \
  -H "Content-Type: application/json" \
  -d '{"type":"message","text":"test","from":{"id":"user1"},"recipient":{"id":"bot1"},"conversation":{"id":"conv1"},"channelId":"test"}'
```

---

## 🚨 Common Issues & Fixes

| Issue | Cause | Fix |
|-------|-------|-----|
| 401 Unauthorized | Token validation enabled locally | Set `TokenValidation.Enabled: false` in appsettings.Development.json |
| Activity is null | Invalid JSON | Validate Activity schema |
| State not persisting | AutoSaveStateMiddleware missing | Add `builder.Services.AddSingleton<IMiddleware, AutoSaveStateMiddleware>()` |
| Slow responses | Blocking operations | Use async/await, enable streaming |
| Agent doesn't respond | Handler not registered | Verify `OnMessage()` called in constructor |

---

## 📦 Package Versions (.NET)

```xml
<PackageReference Include="Microsoft.Agents.Builder" Version="1.*" />
<PackageReference Include="Microsoft.Agents.Hosting.AspNetCore" Version="1.*" />
<PackageReference Include="Microsoft.Agents.Authentication.Msal" Version="1.*" />
<PackageReference Include="Microsoft.Agents.Storage" Version="1.*" />
<PackageReference Include="Microsoft.SemanticKernel" Version="1.*" />
```

---

## 🌐 Useful URLs

| Service | URL Template |
|---------|--------------|
| Bot Framework Emulator | Download from GitHub |
| Azure Portal | https://portal.azure.com |
| Teams Admin | https://admin.teams.microsoft.com |
| Copilot Studio | https://copilotstudio.microsoft.com |
| Adaptive Cards Designer | https://adaptivecards.io/designer/ |

---

## 🎯 Testing Checklist

- [ ] Agent responds to "Hello"
- [ ] Welcome message on conversation start
- [ ] Adaptive Cards render correctly
- [ ] State persists across turns
- [ ] Authentication works (production)
- [ ] Logs appear in Application Insights
- [ ] Health endpoint returns 200
- [ ] Works in Teams/M365/WebChat
- [ ] Performance < 500ms (p95)
- [ ] Error handling graceful

---

## 📞 Support Escalation Path

1. **Search Documentation:** [Table of Contents](./TABLE-OF-CONTENTS.md)
2. **Check How-To Guides:** [How-To Guides](./how-to-guides/)
3. **Official Docs:** https://aka.ms/M365-Agents-SDK-Docs
4. **Community:** Microsoft Tech Community
5. **Internal Support:** COMMAND CENTER MCE Team

---

## 🔑 Key Concepts (One-Liners)

- **Activity:** Protocol-agnostic message format
- **Turn:** Single request/response cycle
- **TurnContext:** Context object for current turn
- **Handler:** Method that processes specific activity types
- **Middleware:** Cross-cutting concern (auth, logging, state)
- **State:** Persisted data (conversation/user/temporary scopes)
- **Adapter:** Bridges channel protocols and agent logic
- **Streaming:** Progressive response delivery

---

## 📐 Architecture Pattern (Quick Ref)

```
Client → Channel → Adapter → Middleware → Agent → Handler → Response
                                  ↕
                               Storage
```

---

## 💡 Best Practices (Top 10)

1. ✅ Always use async/await
2. ✅ Enable token validation in production
3. ✅ Store secrets in Key Vault
4. ✅ Use streaming for long responses
5. ✅ Implement proper error handling
6. ✅ Log to Application Insights
7. ✅ Use Adaptive Cards for rich UI
8. ✅ Test with multiple channels
9. ✅ Implement health checks
10. ✅ Monitor performance metrics

---

**Print this page and keep it handy! 📄**

**For complete documentation, see:** [Table of Contents](./TABLE-OF-CONTENTS.md)
