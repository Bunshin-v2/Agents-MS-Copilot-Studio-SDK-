# How to Deploy Your Agent to Azure

## 🎯 Goal

Deploy your MS Copilot Studio SDK agent to Azure for production use in COMMAND CENTER MCE environment.

**Task Type:** Deployment & Operations
**Estimated Time:** 60-90 minutes
**Difficulty:** Intermediate
**Prerequisites:**
- Working agent (completed Tutorial 01 or 02)
- Azure subscription
- Azure CLI installed
- Basic understanding of Azure services

---

## 📋 Overview

This guide covers deploying your agent to Azure using multiple methods:

1. **Azure App Service** - Traditional web hosting (recommended for most scenarios)
2. **Azure Container Apps** - Container-based hosting with autoscaling
3. **Azure Functions** - Serverless deployment for intermittent workloads

We'll focus on **Azure App Service** as the primary method.

---

## 🏗️ Deployment Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Internet/M365 Cloud                       │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐            │
│  │   Teams    │  │  M365      │  │  WebChat   │            │
│  └─────┬──────┘  └──────┬─────┘  └──────┬─────┘            │
│        │                │               │                   │
└────────┼────────────────┼───────────────┼───────────────────┘
         │                │               │
         └────────────────┼───────────────┘
                          │
                          ↓
┌─────────────────────────────────────────────────────────────┐
│               Azure Bot Service (Channel Registration)       │
│  • Bot ID: command-center-agent                              │
│  • Messaging Endpoint: https://your-app.azurewebsites.net   │
│  • Authentication: Azure AD App Registration                 │
└────────────┬────────────────────────────────────────────────┘
             │
             ↓
┌─────────────────────────────────────────────────────────────┐
│                    Azure App Service                         │
│  ┌────────────────────────────────────────────────────────┐ │
│  │         Your Agent Application (ASP.NET/Node/Python)   │ │
│  │  • /api/messages endpoint                              │ │
│  │  • Handles activities                                  │ │
│  │  • Business logic                                      │ │
│  └────────────┬───────────────────────────────────────────┘ │
└───────────────┼─────────────────────────────────────────────┘
                │
       ┌────────┴────────┐
       │                 │
       ↓                 ↓
┌──────────────┐  ┌──────────────┐
│ Azure Blob   │  │ Azure Key    │
│ Storage      │  │ Vault        │
│ (State)      │  │ (Secrets)    │
└──────────────┘  └──────────────┘
```

---

## 📝 Step 1: Prerequisites Setup

### 1.1 Install Azure CLI

**Windows:**
```powershell
# Using MSI installer
Invoke-WebRequest -Uri https://aka.ms/installazurecliwindows -OutFile .\AzureCLI.msi
Start-Process msiexec.exe -Wait -ArgumentList '/I AzureCLI.msi /quiet'
```

**macOS:**
```bash
brew install azure-cli
```

**Linux:**
```bash
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash
```

**Verify:**
```bash
az --version
```

### 1.2 Login to Azure

```bash
az login
```

This opens a browser for authentication.

### 1.3 Set Active Subscription

```bash
# List subscriptions
az account list --output table

# Set active subscription
az account set --subscription "Your Subscription Name or ID"
```

### 1.4 Install .NET Hosting Bundle (if using .NET)

Your local machine already has .NET, but verify version:
```bash
dotnet --version
# Should be 8.0 or higher
```

---

## 🔧 Step 2: Prepare Your Agent for Deployment

### 2.1 Update Configuration for Production

**appsettings.Production.json** (.NET):

```json
{
  "Logging": {
    "LogLevel": {
      "Default": "Warning",
      "Microsoft.AspNetCore": "Warning",
      "Microsoft.Agents": "Information"
    },
    "ApplicationInsights": {
      "LogLevel": {
        "Default": "Information"
      }
    }
  },
  "TokenValidation": {
    "Enabled": true,
    "Audiences": ["@Microsoft.KeyVault(SecretUri=https://your-keyvault.vault.azure.net/secrets/BotAppId/)"],
    "TenantId": "@Microsoft.KeyVault(SecretUri=https://your-keyvault.vault.azure.net/secrets/TenantId/)",
    "ValidateLifetime": true
  },
  "Connections": {
    "ServiceConnection": {
      "Settings": {
        "AuthType": "ManagedIdentity",
        "ClientId": "@Microsoft.KeyVault(SecretUri=https://your-keyvault.vault.azure.net/secrets/BotAppId/)"
      }
    }
  },
  "Storage": {
    "Type": "AzureBlob",
    "ConnectionString": "@Microsoft.KeyVault(SecretUri=https://your-keyvault.vault.azure.net/secrets/StorageConnectionString/)"
  }
}
```

**Key Changes:**
- Enable token validation
- Use Key Vault references for secrets
- Configure production storage (Blob/Cosmos)
- Reduce logging verbosity

### 2.2 Update Storage to Azure Blob

**.NET:**

```csharp
// Program.cs
var builder = WebApplication.CreateBuilder(args);

// Determine storage based on environment
IStorage storage;
if (builder.Environment.IsProduction())
{
    var connectionString = builder.Configuration["Storage:ConnectionString"];
    storage = new BlobsStorage(connectionString, "command-center-state");
}
else
{
    storage = new MemoryStorage();
}

builder.Services.AddSingleton(storage);
```

**Node.js:**

```typescript
import { BlobsStorage } from '@microsoft/agents-storage';

const storage = process.env.NODE_ENV === 'production'
  ? new BlobsStorage(
      process.env.STORAGE_CONNECTION_STRING,
      'command-center-state'
    )
  : new MemoryStorage();
```

### 2.3 Add Health Check Endpoint

**.NET:**

```csharp
// Program.cs
var app = builder.Build();

app.MapGet("/health", () => Results.Ok(new
{
    Status = "Healthy",
    Timestamp = DateTime.UtcNow,
    Version = "1.0.0"
}));

app.MapAgent<CommandCenterAgent>();
app.Run();
```

---

## 🔐 Step 3: Create Azure AD App Registration

### 3.1 Create App Registration

```bash
# Create app registration
az ad app create \
  --display-name "Command Center MCE Agent" \
  --sign-in-audience AzureADMultiTenant

# Capture the appId from output
APP_ID="<your-app-id>"
```

### 3.2 Create Client Secret

```bash
# Create secret (valid for 2 years)
az ad app credential reset \
  --id $APP_ID \
  --append \
  --years 2

# Capture the 'password' field - this is your CLIENT_SECRET
CLIENT_SECRET="<your-client-secret>"
```

**⚠️ Important:** Save this secret immediately. You cannot retrieve it later.

### 3.3 Configure API Permissions

**Via Portal (Recommended):**

1. Go to [Azure Portal](https://portal.azure.com)
2. Navigate to **Azure Active Directory** → **App registrations**
3. Find "Command Center MCE Agent"
4. Go to **API permissions**
5. Click **Add a permission**
6. Select **Microsoft Graph**
7. Add these permissions:
   - `User.Read` (Delegated)
   - `offline_access` (Delegated) - For token refresh

8. Click **Grant admin consent**

**Via CLI:**

```bash
# Add Microsoft Graph permissions
az ad app permission add \
  --id $APP_ID \
  --api 00000003-0000-0000-c000-000000000000 \
  --api-permissions \
    e1fe6dd8-ba31-4d61-89e7-88639da4683d=Scope \
    7427e0e9-2fba-42fe-b0c0-848c9e6a8182=Scope

# Grant admin consent
az ad app permission admin-consent --id $APP_ID
```

---

## 🏭 Step 4: Create Azure Resources

### 4.1 Define Variables

```bash
# Configuration
RESOURCE_GROUP="rg-command-center-mce"
LOCATION="eastus"
APP_NAME="command-center-agent-$(date +%s)"  # Unique name
APP_SERVICE_PLAN="asp-command-center"
STORAGE_ACCOUNT="stcommandcenter$(date +%s | cut -c 6-10)"
KEY_VAULT_NAME="kv-commandcenter-$(date +%s | cut -c 6-10)"
APPLICATION_INSIGHTS="ai-command-center"

# From Step 3
APP_ID="<your-app-id>"
CLIENT_SECRET="<your-client-secret>"
TENANT_ID=$(az account show --query tenantId -o tsv)
```

### 4.2 Create Resource Group

```bash
az group create \
  --name $RESOURCE_GROUP \
  --location $LOCATION
```

### 4.3 Create Storage Account

```bash
# Create storage account
az storage account create \
  --name $STORAGE_ACCOUNT \
  --resource-group $RESOURCE_GROUP \
  --location $LOCATION \
  --sku Standard_LRS \
  --kind StorageV2

# Get connection string
STORAGE_CONNECTION_STRING=$(az storage account show-connection-string \
  --name $STORAGE_ACCOUNT \
  --resource-group $RESOURCE_GROUP \
  --query connectionString -o tsv)

# Create blob container for state
az storage container create \
  --name command-center-state \
  --account-name $STORAGE_ACCOUNT \
  --connection-string "$STORAGE_CONNECTION_STRING"
```

### 4.4 Create Key Vault

```bash
# Create Key Vault
az keyvault create \
  --name $KEY_VAULT_NAME \
  --resource-group $RESOURCE_GROUP \
  --location $LOCATION \
  --enable-rbac-authorization false

# Store secrets
az keyvault secret set \
  --vault-name $KEY_VAULT_NAME \
  --name "BotAppId" \
  --value "$APP_ID"

az keyvault secret set \
  --vault-name $KEY_VAULT_NAME \
  --name "BotAppSecret" \
  --value "$CLIENT_SECRET"

az keyvault secret set \
  --vault-name $KEY_VAULT_NAME \
  --name "TenantId" \
  --value "$TENANT_ID"

az keyvault secret set \
  --vault-name $KEY_VAULT_NAME \
  --name "StorageConnectionString" \
  --value "$STORAGE_CONNECTION_STRING"
```

### 4.5 Create Application Insights

```bash
az monitor app-insights component create \
  --app $APPLICATION_INSIGHTS \
  --location $LOCATION \
  --resource-group $RESOURCE_GROUP \
  --kind web

# Get instrumentation key
APPINSIGHTS_KEY=$(az monitor app-insights component show \
  --app $APPLICATION_INSIGHTS \
  --resource-group $RESOURCE_GROUP \
  --query instrumentationKey -o tsv)
```

### 4.6 Create App Service Plan

```bash
az appservice plan create \
  --name $APP_SERVICE_PLAN \
  --resource-group $RESOURCE_GROUP \
  --location $LOCATION \
  --sku B1 \
  --is-linux
```

**SKU Options:**
- `F1` - Free (development only, no SLA)
- `B1` - Basic (production-ready, $13/month)
- `S1` - Standard (autoscaling, $70/month)
- `P1V2` - Premium (high performance, $100/month)

### 4.7 Create Web App

**.NET:**
```bash
az webapp create \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --plan $APP_SERVICE_PLAN \
  --runtime "DOTNET|8.0"
```

**Node.js:**
```bash
az webapp create \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --plan $APP_SERVICE_PLAN \
  --runtime "NODE|20-lts"
```

**Python:**
```bash
az webapp create \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --plan $APP_SERVICE_PLAN \
  --runtime "PYTHON|3.11"
```

---

## ⚙️ Step 5: Configure App Service

### 5.1 Enable Managed Identity

```bash
az webapp identity assign \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP

# Capture the principalId
PRINCIPAL_ID=$(az webapp identity show \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --query principalId -o tsv)
```

### 5.2 Grant Key Vault Access

```bash
az keyvault set-policy \
  --name $KEY_VAULT_NAME \
  --object-id $PRINCIPAL_ID \
  --secret-permissions get list
```

### 5.3 Configure App Settings

```bash
az webapp config appsettings set \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --settings \
    APPINSIGHTS_INSTRUMENTATIONKEY="$APPINSIGHTS_KEY" \
    ApplicationInsightsAgent_EXTENSION_VERSION="~3" \
    APPLICATIONINSIGHTS_CONNECTION_STRING="InstrumentationKey=$APPINSIGHTS_KEY" \
    TokenValidation__Enabled="true" \
    TokenValidation__Audiences__0="@Microsoft.KeyVault(SecretUri=https://$KEY_VAULT_NAME.vault.azure.net/secrets/BotAppId/)" \
    TokenValidation__TenantId="@Microsoft.KeyVault(SecretUri=https://$KEY_VAULT_NAME.vault.azure.net/secrets/TenantId/)" \
    Connections__ServiceConnection__Settings__AuthType="ManagedIdentity" \
    Connections__ServiceConnection__Settings__ClientId="@Microsoft.KeyVault(SecretUri=https://$KEY_VAULT_NAME.vault.azure.net/secrets/BotAppId/)" \
    Storage__ConnectionString="@Microsoft.KeyVault(SecretUri=https://$KEY_VAULT_NAME.vault.azure.net/secrets/StorageConnectionString/)"
```

### 5.4 Enable HTTPS Only

```bash
az webapp update \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --https-only true
```

### 5.5 Configure Logging

```bash
az webapp log config \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --application-logging filesystem \
  --detailed-error-messages true \
  --failed-request-tracing true \
  --web-server-logging filesystem
```

---

## 📦 Step 6: Deploy Your Agent

### Method 1: Deploy from Local (Recommended for Testing)

**.NET:**

```bash
# Publish application
dotnet publish -c Release -o ./publish

# Create deployment package
cd publish
zip -r ../deploy.zip .
cd ..

# Deploy to Azure
az webapp deployment source config-zip \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --src deploy.zip
```

**Node.js:**

```bash
# Install production dependencies
npm ci --production

# Create deployment package
zip -r deploy.zip . -x "node_modules/*" ".git/*"

# Deploy to Azure
az webapp deployment source config-zip \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --src deploy.zip
```

**Python:**

```bash
# Create deployment package
zip -r deploy.zip . -x "venv/*" ".git/*" "__pycache__/*"

# Deploy to Azure
az webapp deployment source config-zip \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --src deploy.zip
```

### Method 2: Deploy from GitHub (Recommended for Production)

**6.1 Initialize Git Repository (if not already)**

```bash
git init
git add .
git commit -m "Initial commit for COMMAND CENTER agent"
```

**6.2 Create GitHub Repository**

```bash
# Create repo on GitHub (requires gh CLI)
gh repo create command-center-agent --private --source=. --remote=origin

# Push code
git push -u origin main
```

**6.3 Configure GitHub Deployment**

```bash
az webapp deployment source config \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --repo-url https://github.com/YOUR_ORG/command-center-agent \
  --branch main \
  --manual-integration
```

**6.4 Set Up GitHub Actions (Recommended)**

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy Command Center Agent

on:
  push:
    branches: [ main ]
  workflow_dispatch:

env:
  AZURE_WEBAPP_NAME: command-center-agent-XXXXX
  DOTNET_VERSION: '8.0.x'

jobs:
  build-and-deploy:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v3

    - name: Set up .NET
      uses: actions/setup-dotnet@v3
      with:
        dotnet-version: ${{ env.DOTNET_VERSION }}

    - name: Restore dependencies
      run: dotnet restore

    - name: Build
      run: dotnet build --configuration Release --no-restore

    - name: Publish
      run: dotnet publish -c Release -o ./publish

    - name: Deploy to Azure Web App
      uses: azure/webapps-deploy@v2
      with:
        app-name: ${{ env.AZURE_WEBAPP_NAME }}
        publish-profile: ${{ secrets.AZURE_WEBAPP_PUBLISH_PROFILE }}
        package: ./publish
```

**Get Publish Profile:**

```bash
az webapp deployment list-publishing-profiles \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --xml
```

Copy the XML output and add as `AZURE_WEBAPP_PUBLISH_PROFILE` secret in GitHub.

---

## 🤖 Step 7: Register Bot with Azure Bot Service

### 7.1 Create Bot Registration

```bash
az bot create \
  --resource-group $RESOURCE_GROUP \
  --name $APP_NAME \
  --kind webapp \
  --appid $APP_ID \
  --password "$CLIENT_SECRET" \
  --endpoint "https://${APP_NAME}.azurewebsites.net/api/messages"
```

### 7.2 Configure Channels

**Enable Teams Channel:**

```bash
az bot teams create \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP
```

**Enable WebChat Channel (automatically enabled)**

**Enable M365 Copilot:**

This requires Copilot Studio configuration:
1. Go to [Copilot Studio](https://copilotstudio.microsoft.com)
2. Create new copilot → "Custom Engine Agent"
3. Provide bot endpoint: `https://${APP_NAME}.azurewebsites.net/api/messages`
4. Configure authentication

---

## ✅ Step 8: Verify Deployment

### 8.1 Check Health Endpoint

```bash
APP_URL="https://${APP_NAME}.azurewebsites.net"
curl $APP_URL/health
```

Expected response:
```json
{
  "Status": "Healthy",
  "Timestamp": "2025-11-27T10:00:00Z",
  "Version": "1.0.0"
}
```

### 8.2 View Application Logs

```bash
az webapp log tail \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP
```

### 8.3 Test via WebChat

1. Go to [Azure Portal](https://portal.azure.com)
2. Navigate to your Bot resource
3. Click **Test in Web Chat**
4. Send message: "Hello"
5. Verify response

### 8.4 Test via Teams

1. Go to [Teams](https://teams.microsoft.com)
2. Click **Apps** → **Manage your apps** → **Upload an app**
3. Upload Teams manifest (from your bot registration)
4. Open 1:1 chat with bot
5. Send message: "Hello"

---

## 📊 Step 9: Monitor Your Agent

### 9.1 Application Insights Overview

Access at: `https://portal.azure.com` → Application Insights → `ai-command-center`

**Key Metrics:**
- **Performance**: Response times, dependencies
- **Failures**: Exception rates, failed requests
- **Usage**: User counts, sessions
- **Availability**: Uptime monitoring

### 9.2 Create Availability Test

```bash
# Via Portal:
# 1. Application Insights → Availability
# 2. Add Standard test
# 3. URL: https://${APP_NAME}.azurewebsites.net/health
# 4. Frequency: 5 minutes
# 5. Locations: 5 global locations
```

### 9.3 Set Up Alerts

**Create Alert for High Error Rate:**

```bash
az monitor metrics alert create \
  --name "High Error Rate - Command Center Agent" \
  --resource-group $RESOURCE_GROUP \
  --scopes "/subscriptions/$(az account show --query id -o tsv)/resourceGroups/$RESOURCE_GROUP/providers/Microsoft.Web/sites/$APP_NAME" \
  --condition "avg Http5xx > 10" \
  --window-size 5m \
  --evaluation-frequency 1m \
  --action-groups "<your-action-group-id>"
```

### 9.4 Custom Telemetry

**.NET:**

```csharp
public class CommandCenterAgent : AgentApplication
{
    private readonly TelemetryClient _telemetry;

    public CommandCenterAgent(
        AgentApplicationOptions options,
        TelemetryClient telemetry) : base(options)
    {
        _telemetry = telemetry;
        OnActivity(ActivityTypes.Message, HandleMessageAsync);
    }

    private async Task HandleMessageAsync(
        ITurnContext turnContext,
        CancellationToken cancellationToken)
    {
        _telemetry.TrackEvent("MessageReceived", new Dictionary<string, string>
        {
            ["UserId"] = turnContext.Activity.From.Id,
            ["ConversationId"] = turnContext.Activity.Conversation.Id
        });

        // Handle message...

        _telemetry.TrackMetric("MessageHandled", 1);
    }
}
```

---

## 🔄 Step 10: Enable Autoscaling (Optional)

### 10.1 Configure Autoscale Rules

```bash
# Create autoscale setting
az monitor autoscale create \
  --resource-group $RESOURCE_GROUP \
  --resource $APP_NAME \
  --resource-type Microsoft.Web/serverfarms \
  --name "CommandCenterAutoscale" \
  --min-count 1 \
  --max-count 10 \
  --count 2

# Add scale-out rule (CPU > 70%)
az monitor autoscale rule create \
  --resource-group $RESOURCE_GROUP \
  --autoscale-name "CommandCenterAutoscale" \
  --condition "Percentage CPU > 70 avg 5m" \
  --scale out 1

# Add scale-in rule (CPU < 30%)
az monitor autoscale rule create \
  --resource-group $RESOURCE_GROUP \
  --autoscale-name "CommandCenterAutoscale" \
  --condition "Percentage CPU < 30 avg 5m" \
  --scale in 1
```

---

## 🔐 Step 11: Security Hardening

### 11.1 Enable Diagnostic Logs

```bash
az webapp log config \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --application-logging azureblobstorage \
  --level information \
  --docker-container-logging filesystem
```

### 11.2 Configure IP Restrictions (Optional)

```bash
# Allow only from Microsoft datacenter IPs
# (Note: This is complex, typically managed via Portal or ARM template)
```

### 11.3 Enable Defender for Cloud

```bash
az security pricing create \
  --name AppServices \
  --tier standard
```

### 11.4 Rotate Secrets

**Create Rotation Reminder:**
- Set calendar reminder for 6 months
- Rotate client secret before expiration
- Update Key Vault secret
- App Service automatically picks up new value (no restart needed with Key Vault references)

---

## 🎓 Troubleshooting

### Issue: Deployment Package Too Large

**Solution:**
```bash
# Exclude unnecessary files
zip -r deploy.zip . \
  -x "*.git/*" \
  -x "*/tests/*" \
  -x "*/docs/*" \
  -x "*.md"
```

### Issue: App Service Returns 500 Error

**Diagnosis:**
```bash
# View logs
az webapp log tail --name $APP_NAME --resource-group $RESOURCE_GROUP

# Check for startup errors
az webapp log download --name $APP_NAME --resource-group $RESOURCE_GROUP --log-file app.zip
```

**Common Causes:**
- Missing environment variables
- Invalid Key Vault references
- Incorrect runtime version

### Issue: Bot Not Responding in Teams

**Diagnosis:**
1. Check bot endpoint is accessible
2. Verify App ID and secret are correct
3. Check token validation is not blocking requests
4. Review App Insights for failed requests

**Solution:**
```bash
# Test endpoint
curl -X POST "https://${APP_NAME}.azurewebsites.net/api/messages" \
  -H "Content-Type: application/json" \
  -d '{"type": "message", "text": "test"}'
```

### Issue: Key Vault Access Denied

**Solution:**
```bash
# Verify managed identity has access
az keyvault set-policy \
  --name $KEY_VAULT_NAME \
  --object-id $PRINCIPAL_ID \
  --secret-permissions get list
```

---

## ✅ Success Checklist

- ✅ Azure resources created (App Service, Storage, Key Vault)
- ✅ App deployed successfully
- ✅ Health endpoint returns 200 OK
- ✅ Bot registered in Azure Bot Service
- ✅ Bot responds in WebChat
- ✅ Bot responds in Teams/M365 Copilot
- ✅ Application Insights collecting telemetry
- ✅ Logs available in Application Insights
- ✅ Secrets stored in Key Vault
- ✅ Managed Identity enabled
- ✅ HTTPS enforced
- ✅ Monitoring and alerts configured

---

## 💰 Cost Estimation

**Monthly Costs (USD):**

| Service | SKU | Est. Cost |
|---------|-----|-----------|
| App Service | B1 (Basic) | $13 |
| Storage Account | Standard LRS | $2 |
| Application Insights | Pay-as-you-go | $5 |
| Key Vault | Standard | $0.03 (per 10k ops) |
| **Total** | | **~$20/month** |

**Cost Optimization Tips:**
- Use Free tier App Service for development
- Delete non-production resources when not in use
- Use autoscaling to match demand
- Monitor Application Insights ingestion

---

## 🚀 Next Steps

After successful deployment:

1. **[How to Implement Security Best Practices](./security-best-practices.md)** - Harden your deployment
2. **[How to Optimize Performance](./optimize-performance.md)** - Improve response times
3. **[How to Test Your Agent](./test-your-agent.md)** - Comprehensive testing strategies
4. **[Scaling & Performance Guide](../explanation/scaling-performance.md)** - Prepare for production scale

---

## 📚 Additional Resources

- [Azure App Service Documentation](https://learn.microsoft.com/azure/app-service/)
- [Azure Bot Service Documentation](https://learn.microsoft.com/azure/bot-service/)
- [Application Insights Documentation](https://learn.microsoft.com/azure/azure-monitor/app/app-insights-overview)

---

**Your COMMAND CENTER MCE agent is now live in Azure!** 🎉
