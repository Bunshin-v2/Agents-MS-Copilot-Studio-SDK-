# Agent Architecture Reference

## 📋 Overview

This document provides a comprehensive anatomical breakdown of the Microsoft 365 Copilot Studio SDK agent architecture, repurposed for COMMAND CENTER MCE operational excellence.

**Document Type:** Reference / Information-Oriented
**Last Updated:** 2025-11-27
**Audience:** Architects, Senior Developers, Technical Leads

---

## 🏗️ High-Level Architecture

### System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          CHANNEL LAYER                                   │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐       │
│  │  M365      │  │   Teams    │  │  WebChat   │  │  Custom    │       │
│  │  Copilot   │  │            │  │            │  │  Channels  │       │
│  └────────────┘  └────────────┘  └────────────┘  └────────────┘       │
└────────────┬─────────────────────────────────────────────────┬──────────┘
             │                                                  │
             ↓                                                  ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                       ADAPTER LAYER                                      │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │                    CloudAdapter / IAgentHttpAdapter               │  │
│  │  • HTTP Request/Response Processing                               │  │
│  │  • Activity Serialization/Deserialization                        │  │
│  │  • Token Validation & Authentication                             │  │
│  │  • Channel Protocol Translation                                  │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└────────────┬─────────────────────────────────────────────────┬──────────┘
             │                                                  │
             ↓                                                  ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                      MIDDLEWARE PIPELINE                                 │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  1. Authentication Middleware                                     │  │
│  │     ↓                                                             │  │
│  │  2. Authorization Middleware                                      │  │
│  │     ↓                                                             │  │
│  │  3. Transcript Logging Middleware                                 │  │
│  │     ↓                                                             │  │
│  │  4. State Management Middleware (Load)                            │  │
│  │     ↓                                                             │  │
│  │  5. Custom Middleware                                             │  │
│  │     ↓                                                             │  │
│  │  6. Agent Application Logic                                       │  │
│  │     ↓                                                             │  │
│  │  7. State Management Middleware (Save)                            │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└────────────┬─────────────────────────────────────────────────┬──────────┘
             │                                                  │
             ↓                                                  ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                    AGENT APPLICATION LAYER                               │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │                    AgentApplication Base Class                    │  │
│  │  ┌─────────────────────────────────────────────────────────────┐ │  │
│  │  │              Activity Router & Handler Registry             │ │  │
│  │  │  • OnActivity(type, handler)                                │ │  │
│  │  │  • OnMessage(handler)                                       │ │  │
│  │  │  • OnConversationUpdate(event, handler)                     │ │  │
│  │  │  • OnInvoke(handler)                                        │ │  │
│  │  │  • OnEvent(name, handler)                                   │ │  │
│  │  └─────────────────────────────────────────────────────────────┘ │  │
│  │  ┌─────────────────────────────────────────────────────────────┐ │  │
│  │  │              TurnContext Management                         │ │  │
│  │  │  • Activity Access                                          │ │  │
│  │  │  • Response Methods (Send/Update/Delete)                    │ │  │
│  │  │  • Streaming Support                                        │ │  │
│  │  │  • State Access (Conversation/User/Temp)                    │ │  │
│  │  └─────────────────────────────────────────────────────────────┘ │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└────────────┬─────────────────────────────────────────────────┬──────────┘
             │                                                  │
             ↓                                                  ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                         STATE LAYER                                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                  │
│  │ Conversation │  │     User     │  │   Temporary  │                  │
│  │    State     │  │    State     │  │    State     │                  │
│  └──────────────┘  └──────────────┘  └──────────────┘                  │
│         │                  │                  │                          │
│         └──────────────────┴──────────────────┘                          │
│                            │                                             │
│                            ↓                                             │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │                    IStorage Implementations                       │  │
│  │  • MemoryStorage (Development)                                    │  │
│  │  • BlobStorage (Azure Blob Storage)                               │  │
│  │  • CosmosDbStorage (Azure Cosmos DB)                              │  │
│  │  • Custom Storage Implementations                                 │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
             │                                                  │
             ↓                                                  ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                      AI ORCHESTRATION LAYER                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                  │
│  │   Semantic   │  │    Agent     │  │   LangChain  │                  │
│  │    Kernel    │  │  Framework   │  │              │                  │
│  └──────────────┘  └──────────────┘  └──────────────┘                  │
│         │                  │                  │                          │
│         └──────────────────┴──────────────────┘                          │
│                            │                                             │
│                            ↓                                             │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │                    AI Service Providers                           │  │
│  │  • Azure OpenAI (GPT-4, GPT-3.5)                                  │  │
│  │  • OpenAI                                                         │  │
│  │  • Custom LLM Endpoints                                           │  │
│  │  • Retrieval APIs (M365 Copilot Retrieval)                        │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 🔍 Component Anatomy

### 1. Activity Protocol Layer

**Purpose:** Provides channel-agnostic message representation.

#### Activity Schema

```typescript
interface Activity {
  // Core Fields
  type: ActivityType;              // "message" | "conversationUpdate" | etc.
  id: string;                       // Unique activity identifier
  timestamp: string;                // ISO 8601 timestamp
  channelId: string;                // "msteams" | "webchat" | etc.

  // Participants
  from: ChannelAccount;             // Sender information
  recipient: ChannelAccount;        // Receiver information
  conversation: ConversationAccount; // Conversation context

  // Content
  text?: string;                    // Message text
  textFormat?: "plain" | "markdown" | "xml";
  attachments?: Attachment[];       // Rich content (cards, files)
  entities?: Entity[];              // Metadata entities

  // Metadata
  replyToId?: string;              // For threaded conversations
  value?: any;                     // Channel-specific data
  channelData?: any;               // Channel-specific extensions

  // Service
  serviceUrl: string;              // Service endpoint URL
}
```

#### Activity Types

| Type | Purpose | Example Use Case |
|------|---------|------------------|
| `message` | User messages | Text, cards, files |
| `conversationUpdate` | Membership changes | User joined/left |
| `event` | Custom events | Proactive notifications |
| `invoke` | RPC-style calls | Action execution |
| `command` | Slash commands | `/help`, `/status` |
| `typing` | Typing indicators | Showing "bot is typing..." |
| `endOfConversation` | Conversation end | Skill completion |

**File Reference:** `/specs/activity/protocol-activity.md`

---

### 2. Adapter Layer

**Purpose:** Bridges channel protocols with agent application logic.

#### CloudAdapter (.NET)

```csharp
/// <summary>
/// Azure Bot Service adapter implementing ICloudAdapter
/// </summary>
public class CloudAdapter : ICloudAdapter
{
    /// <summary>
    /// Processes incoming HTTP requests into Activities
    /// </summary>
    public Task ProcessAsync(
        HttpRequest request,
        HttpResponse response,
        IAgentApplication agent,
        CancellationToken cancellationToken);

    /// <summary>
    /// Validates JWT tokens from channels
    /// </summary>
    public Task<ClaimsIdentity> AuthenticateRequestAsync(
        Activity activity,
        string authHeader,
        CancellationToken cancellationToken);

    /// <summary>
    /// Sends proactive messages
    /// </summary>
    public Task ContinueConversationAsync(
        string appId,
        ConversationReference reference,
        BotCallbackHandler callback,
        CancellationToken cancellationToken);
}
```

**Location:** `Microsoft.Agents.Hosting.AspNetCore`

#### Adapter Responsibilities

1. **Request Processing**
   - Deserialize HTTP body to Activity
   - Validate signatures/tokens
   - Route to agent application

2. **Response Handling**
   - Serialize responses to Activity
   - Send HTTP responses
   - Handle streaming responses

3. **Authentication**
   - JWT token validation
   - Claims extraction
   - Identity verification

4. **Proactive Messaging**
   - Store conversation references
   - Resume conversations
   - Send notifications

**Configuration Example:**

```csharp
builder.Services.AddAgentAspNetAuthentication(configuration);
builder.Services.Configure<TokenValidationOptions>(options =>
{
    options.Enabled = true;
    options.Audiences = new[] { "<ClientId>" };
    options.TenantId = "<TenantId>";
    options.ValidateLifetime = true;
});
```

---

### 3. Middleware Pipeline

**Purpose:** Intercepts and processes activities before/after agent logic.

#### Middleware Interface

```csharp
public interface IMiddleware
{
    /// <summary>
    /// Processes an activity with ability to call next middleware
    /// </summary>
    Task OnTurnAsync(
        ITurnContext turnContext,
        NextDelegate next,
        CancellationToken cancellationToken);
}
```

#### Built-In Middleware

| Middleware | Purpose | Order |
|------------|---------|-------|
| `AuthenticationMiddleware` | Validates tokens | 1 (First) |
| `AuthorizationMiddleware` | Checks permissions | 2 |
| `TranscriptLoggerMiddleware` | Logs conversations | 3 |
| `AutoSaveStateMiddleware` | Loads/saves state | 4 & Last |
| `ShowTypingMiddleware` | Shows typing indicator | 5 |

#### Custom Middleware Example

```csharp
public class CommandCenterTelemetryMiddleware : IMiddleware
{
    private readonly ITelemetryClient _telemetry;

    public CommandCenterTelemetryMiddleware(ITelemetryClient telemetry)
    {
        _telemetry = telemetry;
    }

    public async Task OnTurnAsync(
        ITurnContext turnContext,
        NextDelegate next,
        CancellationToken cancellationToken)
    {
        var startTime = DateTime.UtcNow;

        // Track request
        _telemetry.TrackEvent("AgentTurnStarted", new Dictionary<string, string>
        {
            ["ActivityType"] = turnContext.Activity.Type,
            ["ConversationId"] = turnContext.Activity.Conversation.Id,
            ["UserId"] = turnContext.Activity.From.Id
        });

        try
        {
            // Call next middleware
            await next(cancellationToken);

            // Track success
            _telemetry.TrackMetric(
                "TurnDuration",
                (DateTime.UtcNow - startTime).TotalMilliseconds
            );
        }
        catch (Exception ex)
        {
            // Track failure
            _telemetry.TrackException(ex);
            throw;
        }
    }
}

// Registration
builder.Services.AddSingleton<IMiddleware, CommandCenterTelemetryMiddleware>();
```

---

### 4. Agent Application Layer

**Purpose:** Core agent logic and handler routing.

#### AgentApplication Class Hierarchy

```
┌──────────────────────────┐
│  IAgentApplication       │ (Interface)
└───────────┬──────────────┘
            │
            ↓
┌──────────────────────────┐
│  AgentApplicationBase    │ (Abstract Base)
│  • Middleware pipeline   │
│  • Turn processing       │
└───────────┬──────────────┘
            │
            ↓
┌──────────────────────────┐
│  AgentApplication        │ (Concrete Base)
│  • Handler registration  │
│  • Activity routing      │
│  • Error handling        │
└───────────┬──────────────┘
            │
            ↓
┌──────────────────────────┐
│  YourCustomAgent         │ (Your Implementation)
│  • Business logic        │
│  • Custom handlers       │
└──────────────────────────┘
```

#### Handler Registration Methods

```csharp
public abstract class AgentApplication
{
    // Generic activity handler
    protected void OnActivity(
        string activityType,
        Func<ITurnContext, CancellationToken, Task> handler);

    // Convenience: Message handler
    protected void OnMessage(
        Func<ITurnContext, CancellationToken, Task> handler);

    // Conversation update events
    protected void OnConversationUpdate(
        string eventName,
        Func<ITurnContext, CancellationToken, Task> handler);

    // Invoke activities (for actions)
    protected void OnInvoke(
        Func<ITurnContext, CancellationToken, Task> handler);

    // Named events
    protected void OnEvent(
        string eventName,
        Func<ITurnContext, CancellationToken, Task> handler);

    // Error handling
    protected void OnTurnError(
        Func<ITurnContext, Exception, Task> handler);
}
```

#### Activity Routing Algorithm

```
┌─────────────────────────────────────────────────────┐
│ Incoming Activity                                    │
└────────────┬────────────────────────────────────────┘
             │
             ↓
┌─────────────────────────────────────────────────────┐
│ Is there a handler for this specific activity type?  │
└────────────┬────────────────────────────────────────┘
             │
      ┌──────┴──────┐
      │ YES         │ NO
      ↓             ↓
  Execute      Check for
  Handler      wildcard "*"
               handler
                   │
            ┌──────┴──────┐
            │ YES         │ NO
            ↓             ↓
        Execute      Log unhandled
        Handler      activity
```

---

### 5. TurnContext & State Management

**Purpose:** Provides context for current conversation turn and state access.

#### TurnContext Interface

```csharp
public interface ITurnContext
{
    // Current Activity
    Activity Activity { get; }

    // Adapter for sending responses
    IAdapterIntegration Adapter { get; }

    // Services
    ITurnContextStateCollection TurnState { get; }

    // Response Methods
    Task<ResourceResponse> SendActivityAsync(
        IActivity activity,
        CancellationToken cancellationToken);

    Task<ResourceResponse> UpdateActivityAsync(
        IActivity activity,
        CancellationToken cancellationToken);

    Task DeleteActivityAsync(
        string activityId,
        CancellationToken cancellationToken);

    // Streaming
    IStreamingResponse StreamingResponse { get; }
}
```

#### State Management Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    TurnState                                 │
│  ┌────────────────┐  ┌────────────────┐  ┌──────────────┐  │
│  │ Conversation   │  │     User       │  │  Temporary   │  │
│  │    State       │  │    State       │  │    State     │  │
│  │                │  │                │  │              │  │
│  │ Scope: Conv    │  │ Scope: User    │  │ Scope: Turn  │  │
│  │ Lifetime: ∞    │  │ Lifetime: ∞    │  │ Lifetime: 1  │  │
│  └────────┬───────┘  └────────┬───────┘  └──────┬───────┘  │
│           │                   │                  │           │
│           └───────────────────┴──────────────────┘           │
│                              │                               │
└──────────────────────────────┼───────────────────────────────┘
                               │
                               ↓
┌─────────────────────────────────────────────────────────────┐
│                    IStorage                                  │
│  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐   │
│  │ MemoryStorage │  │  BlobStorage  │  │ CosmosDbStorage│   │
│  │  (Dev/Test)   │  │  (Production) │  │  (Production) │   │
│  └───────────────┘  └───────────────┘  └───────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

#### State Access Pattern

```csharp
// In your agent handler
private async Task HandleMessageAsync(
    ITurnContext turnContext,
    CancellationToken cancellationToken)
{
    // Access conversation state
    var conversationState = turnContext.TurnState
        .Get<ConversationState>("ConversationState");
    var conversationData = await conversationState
        .CreateProperty<ConversationData>("ConversationData")
        .GetAsync(turnContext, () => new ConversationData());

    // Access user state
    var userState = turnContext.TurnState
        .Get<UserState>("UserState");
    var userData = await userState
        .CreateProperty<UserData>("UserData")
        .GetAsync(turnContext, () => new UserData());

    // Modify state
    conversationData.MessageCount++;
    userData.LastMessageTime = DateTime.UtcNow;

    // State is automatically saved by AutoSaveStateMiddleware
}
```

#### Storage Key Patterns

| State Type | Key Pattern | Example |
|------------|-------------|---------|
| Conversation | `{channelId}/conversations/{conversationId}` | `msteams/conversations/19:abc123...` |
| User | `{channelId}/users/{userId}` | `msteams/users/29:1abc...` |
| Custom | User-defined | `command-center/session/{id}` |

---

### 6. Authentication & Authorization

**Purpose:** Secure agent access and validate identities.

#### Authentication Flow

```
┌─────────────────────────────────────────────────────────────┐
│ 1. Channel sends Activity with Authorization header          │
└────────────┬────────────────────────────────────────────────┘
             │
             ↓
┌─────────────────────────────────────────────────────────────┐
│ 2. Adapter extracts JWT token                                │
└────────────┬────────────────────────────────────────────────┘
             │
             ↓
┌─────────────────────────────────────────────────────────────┐
│ 3. TokenValidationMiddleware validates token                 │
│    • Check signature (Azure AD public keys)                  │
│    • Verify audience (your app ID)                           │
│    • Verify issuer (Azure AD)                                │
│    • Check expiration                                        │
└────────────┬────────────────────────────────────────────────┘
             │
      ┌──────┴──────┐
      │ Valid?      │
      ↓             ↓
     YES            NO
      │             │
      │             └─→ HTTP 401 Unauthorized
      ↓
┌─────────────────────────────────────────────────────────────┐
│ 4. Claims extracted and added to TurnContext                 │
└────────────┬────────────────────────────────────────────────┘
             │
             ↓
┌─────────────────────────────────────────────────────────────┐
│ 5. AuthorizationMiddleware checks permissions                │
└────────────┬────────────────────────────────────────────────┘
             │
             ↓
┌─────────────────────────────────────────────────────────────┐
│ 6. Activity routed to handler                                │
└─────────────────────────────────────────────────────────────┘
```

#### AuthType Options

```csharp
public enum AuthType
{
    ClientSecret,      // Traditional app secret
    ManagedIdentity,   // Azure Managed Identity
    FederatedIdentity, // Workload Identity Federation
    Certificate        // Certificate-based auth
}
```

**Configuration Examples:**

```json
// ClientSecret
{
  "Connections": {
    "ServiceConnection": {
      "Settings": {
        "AuthType": "ClientSecret",
        "ClientId": "abc-123",
        "ClientSecret": "secret-value",
        "TenantId": "tenant-id",
        "AuthorityEndpoint": "https://login.microsoftonline.com/{TenantId}",
        "Scopes": ["https://api.botframework.com/.default"]
      }
    }
  }
}

// ManagedIdentity
{
  "Connections": {
    "ServiceConnection": {
      "Settings": {
        "AuthType": "ManagedIdentity",
        "ClientId": "abc-123"
      }
    }
  }
}
```

#### Agentic Identity Architecture

**Purpose:** Enable agents to act as autonomous entities in M365.

```
┌─────────────────────────────────────────────────────────────┐
│              Agent ID Blueprint (Parent App)                 │
│  • Azure AD App Registration                                 │
│  • Contains business logic                                   │
│  • Can create agent identities                               │
└────────────┬────────────────────────────────────────────────┘
             │
             ↓
┌─────────────────────────────────────────────────────────────┐
│              Agent Identity (Child Identity)                 │
│  • App-like identity for autonomous agent                    │
│  • Can access M365 resources                                 │
│  • Can be assigned permissions                               │
└────────────┬────────────────────────────────────────────────┘
             │
             ↓
┌─────────────────────────────────────────────────────────────┐
│              Agentic User (Mailbox-enabled)                  │
│  • User-like identity with mailbox                           │
│  • Can send emails, join Teams chats                         │
│  • Can access SharePoint, OneDrive                           │
└────────────┬────────────────────────────────────────────────┘
             │
             ↓
┌─────────────────────────────────────────────────────────────┐
│            Agentic Instance ID + Token                       │
│  • Specific instance identifier                              │
│  • Instance-specific authentication token                    │
│  • Used for runtime operations                               │
└─────────────────────────────────────────────────────────────┘
```

**Reference:** `/M365AgentsAgenticIdentity.md`

---

### 7. Streaming Responses

**Purpose:** Provide real-time, progressive responses.

#### Streaming Architecture

```
┌─────────────────────────────────────────────────────────────┐
│ Agent Handler                                                │
│  ↓                                                           │
│  await turnContext.StreamingResponse                         │
│      .QueueInformativeUpdateAsync("Processing...");         │
│  ↓                                                           │
│  await foreach (var chunk in GenerateResponseAsync())        │
│  {                                                           │
│      turnContext.StreamingResponse.QueueTextChunk(chunk);   │
│  }                                                           │
│  ↓                                                           │
│  await turnContext.StreamingResponse.EndStreamAsync();      │
└────────────┬────────────────────────────────────────────────┘
             │
             ↓
┌─────────────────────────────────────────────────────────────┐
│ StreamingResponse Buffer                                     │
│  • Queues chunks                                             │
│  • Batches for network efficiency                            │
│  • Sends incrementally                                       │
└────────────┬────────────────────────────────────────────────┘
             │
             ↓
┌─────────────────────────────────────────────────────────────┐
│ Adapter                                                      │
│  • Converts to channel-specific format                       │
│  • Sends multiple Activity updates                           │
└────────────┬────────────────────────────────────────────────┘
             │
             ↓
┌─────────────────────────────────────────────────────────────┐
│ Channel (Teams, M365 Copilot)                                │
│  • Displays progressive updates                              │
│  • Shows "typing" indicator                                  │
└─────────────────────────────────────────────────────────────┘
```

#### Streaming API

```csharp
public interface IStreamingResponse
{
    // Queue informative update (shown while processing)
    Task QueueInformativeUpdateAsync(
        string message,
        CancellationToken cancellationToken);

    // Queue text chunk
    void QueueTextChunk(string chunk);

    // End streaming
    Task EndStreamAsync(CancellationToken cancellationToken);

    // Queue adaptive card chunk
    void QueueAdaptiveCardChunk(AdaptiveCard card);
}
```

**Example:** `/samples/dotnet/azure-ai-streaming/`

---

## 📊 Data Flow Diagrams

### Request Processing Flow

```
HTTP POST /api/messages
  │
  ├─→ Adapter.ProcessAsync()
  │     ├─→ Deserialize Activity
  │     ├─→ Validate JWT Token
  │     └─→ Create TurnContext
  │
  ├─→ Middleware Pipeline
  │     ├─→ AuthenticationMiddleware
  │     ├─→ AutoSaveStateMiddleware.Load()
  │     └─→ Custom Middleware
  │
  ├─→ AgentApplication.OnTurnAsync()
  │     ├─→ Route to Handler
  │     ├─→ Execute Handler Logic
  │     └─→ Call SendActivityAsync()
  │
  ├─→ Middleware Pipeline (Reverse)
  │     ├─→ Custom Middleware
  │     └─→ AutoSaveStateMiddleware.Save()
  │
  └─→ HTTP Response
        ├─→ Serialize Activity
        └─→ Return 200 OK
```

### Multi-Turn Conversation Flow

```
Turn 1:
  User: "Show me sales data"
  Agent: "Which region?" [Saves context]

Turn 2:
  User: "West region"
  Agent: [Loads context] → Knows question was about sales
        → Fetches West region data
        → Returns results
```

**State enables context:**
```csharp
// Turn 1
conversationData.PendingQuestion = "region";
conversationData.QueryType = "sales";

// Turn 2
if (conversationData.PendingQuestion == "region")
{
    var region = userMessage;
    var data = await FetchSalesDataAsync(region);
    conversationData.PendingQuestion = null;
}
```

---

## 🔌 Extension Points

### 1. Custom Storage Implementation

```csharp
public class CommandCenterStorage : IStorage
{
    public async Task<IDictionary<string, object>> ReadAsync(
        string[] keys,
        CancellationToken cancellationToken)
    {
        // Read from your custom datastore
    }

    public async Task WriteAsync(
        IDictionary<string, object> changes,
        CancellationToken cancellationToken)
    {
        // Write to your custom datastore
    }

    public async Task DeleteAsync(
        string[] keys,
        CancellationToken cancellationToken)
    {
        // Delete from your custom datastore
    }
}
```

### 2. Custom Adapter

```csharp
public class CustomChannelAdapter : IAdapterIntegration
{
    public async Task ProcessAsync(
        HttpRequest request,
        HttpResponse response,
        IAgentApplication agent,
        CancellationToken cancellationToken)
    {
        // Convert custom protocol to Activity
        var activity = ConvertToActivity(request);

        // Process through agent
        var result = await agent.OnTurnAsync(activity, cancellationToken);

        // Convert response to custom protocol
        await WriteResponseAsync(response, result);
    }
}
```

### 3. Custom AI Orchestration

```csharp
public class CommandCenterOrchestrator
{
    private readonly Kernel _kernel;
    private readonly IAgentFactory _agentFactory;

    public async Task<string> ExecuteAsync(string input)
    {
        // Determine intent
        var intent = await ClassifyIntentAsync(input);

        // Route to specialized agent
        var agent = _agentFactory.GetAgent(intent);

        // Execute with SK
        var result = await _kernel.InvokeAsync(agent, input);

        return result.ToString();
    }
}
```

---

## 📏 Scale & Performance Characteristics

### Scalability

| Component | Scale Strategy | Notes |
|-----------|----------------|-------|
| Agent Application | Stateless, horizontal scale | Multiple instances behind load balancer |
| State Storage | Distributed (Blob/Cosmos) | Supports clustering |
| Middleware | Per-request execution | No shared state |
| Adapter | Connection pooling | Reuse HTTP connections |

### Performance Benchmarks

**Target Metrics for COMMAND CENTER MCE:**

| Metric | Target | Rationale |
|--------|--------|-----------|
| Response Time (p50) | < 200ms | Conversational feel |
| Response Time (p95) | < 500ms | Acceptable latency |
| Response Time (p99) | < 1000ms | Max tolerance |
| Throughput | > 1000 req/sec | Per instance |
| State Read Latency | < 10ms | Cosmos DB global |
| State Write Latency | < 20ms | Async writes preferred |

### Optimization Techniques

1. **State Access**
   - Cache frequently accessed state in TurnState
   - Use lazy loading for large objects
   - Partition keys optimized for access patterns

2. **AI Calls**
   - Stream responses for perceived performance
   - Cache embeddings and common responses
   - Use semantic caching

3. **Middleware**
   - Minimize middleware count
   - Order by frequency (fastest first)
   - Use async throughout

---

## 🏢 Deployment Architectures

### Single-Region Deployment

```
┌─────────────────────────────────────────────────────────────┐
│                  Azure Region: East US                       │
│  ┌────────────────────────────────────────────────────────┐ │
│  │           Azure App Service / Container App            │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌─────────────┐  │ │
│  │  │   Instance 1 │  │  Instance 2  │  │  Instance N │  │ │
│  │  └──────────────┘  └──────────────┘  └─────────────┘  │ │
│  └────────────┬───────────────────────────────────────────┘ │
│               │                                              │
│  ┌────────────┴───────────────────────────────────────────┐ │
│  │              Azure Blob Storage (State)                │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### Multi-Region Deployment

```
┌────────────────────┐              ┌────────────────────┐
│  Azure Region 1    │              │  Azure Region 2    │
│  (Primary)         │              │  (DR/Active)       │
│  ┌──────────────┐  │              │  ┌──────────────┐  │
│  │ App Services │  │◄────────────►│  │ App Services │  │
│  └──────┬───────┘  │              │  └──────┬───────┘  │
│         │          │              │         │          │
│  ┌──────┴───────┐  │              │  ┌──────┴───────┐  │
│  │  Blob Storage│  │              │  │  Blob Storage│  │
│  └──────────────┘  │              │  └──────────────┘  │
└────────────────────┘              └────────────────────┘
          │                                  │
          └──────────┬───────────────────────┘
                     │
          ┌──────────┴───────────┐
          │  Cosmos DB (Global)  │
          │  Multi-region writes │
          └──────────────────────┘
```

---

## 📚 Component File Locations

### SDK Package Structure

**.NET:**
```
Microsoft.Agents.Builder/
  ├── AgentApplication.cs
  ├── TurnContext.cs
  ├── ActivityHandler.cs
  └── Middleware/

Microsoft.Agents.Hosting.AspNetCore/
  ├── CloudAdapter.cs
  ├── AgentMiddleware.cs
  └── Extensions/

Microsoft.Agents.Storage/
  ├── IStorage.cs
  ├── MemoryStorage.cs
  ├── BlobStorage.cs
  └── CosmosDbStorage.cs
```

**Node.js:**
```
@microsoft/agents-hosting/
  ├── agentApplication.ts
  ├── turnContext.ts
  ├── activityHandler.ts
  └── middleware/

@microsoft/agents-activity/
  ├── activity.ts
  ├── activityTypes.ts
  └── schema/
```

**Python:**
```
microsoft_agents.hosting.core/
  ├── agent_application.py
  ├── turn_context.py
  └── middleware/

microsoft_agents.storage/
  ├── storage.py
  ├── memory_storage.py
  └── blob_storage.py
```

---

## 🎓 Related Documentation

- **[Tutorial 01: Building Your First Agent](../tutorials/01-building-first-agent.md)** - Hands-on implementation
- **[Activity Protocol Specification](./activity-protocol.md)** - Detailed protocol spec
- **[State Management API](./state-management-api.md)** - State interfaces
- **[Agent Concepts & Philosophy](../explanation/agent-concepts.md)** - Design rationale

---

## 📝 Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2025-11-27 | Initial comprehensive architecture documentation |

---

**This architecture reference serves as the foundation for building robust, scalable COMMAND CENTER MCE agents.**
