# Azure Deployment Guide: Teams Bot Integration

This guide walks you through deploying your Python-based bot to Azure and integrating it with Microsoft Teams (Microsoft 365 agents). To achieve this, you will need to provision an **Azure App Service** (to host your code) and an **Azure Bot** (to bridge your code and MS Teams).

> [!NOTE]
> `gunicorn` has been added to your `requirements.txt` file, which is required by Azure to run your `aiohttp` web server in production. A GitHub Actions workflow and a Teams App manifest have also been set up.

---

## Phase 1: Set up the Azure Bot

1. Log in to the [Azure Portal](https://portal.azure.com/).
2. Click **Create a resource** and search for **Azure Bot**. Click **Create**.
3. Fill in the required details:
   - **Bot handle**
   - **Subscription**
   - **Resource Group**
4. For **Pricing tier**, select `F0` (Free tier).
5. For **Type of App**, choose **Multi Tenant**.
6. Under **Creation type**, choose **Create new Microsoft App ID**. 
7. Click **Review + Create**, then **Create**.
8. Once deployed, navigate to the resource. Under **Configuration**, you will see your **Microsoft App ID**. Copy this down.
9. Next to the App ID, click **Manage Password**. Create a **New client secret** and copy the value. 
   
> [!IMPORTANT]
> The generated client secret is your `MicrosoftAppPassword`. Make sure to copy it immediately, as it will be hidden later.

---

## Phase 2: Deploy your Code to Azure Web App (via GitHub Actions)

A GitHub Actions workflow file has been automatically created at `.github/workflows/azure-deploy.yml` for continuous deployment.

1. In the Azure Portal, create a **Web App** (App Service) with the following specifications:
   - **Publish**: `Code`
   - **Runtime stack**: `Python 3.11`
   - **Operating System**: `Linux`
2. In the App Service, go to **Settings > Configuration** -> **General Settings**. In the **Startup Command** box, paste:
   ```bash
   gunicorn app:app --bind=0.0.0.0 --worker-class aiohttp.GunicornWebWorker
   ```
3. Now, we need to securely add your passwords and API keys. On the left-hand sidebar, under **Settings**, click on **Environment variables**.
4. Make sure you are on the **App settings** tab, then click the **+ Add** button.
5. A panel will slide out on the right. For each of the following variables, enter the Name, paste the Value, and click **Apply** at the bottom of the panel:
   - **Name**: `MicrosoftAppId` | **Value**: *(Paste your Azure Bot App ID from Phase 1)*
   - **Name**: `MicrosoftAppPassword` | **Value**: *(Paste your Azure Bot Client Secret from Phase 1)*
   - **Name**: `SNOWFLAKE_ACCOUNT_URL` | **Value**: *(Your actual Snowflake Account URL)*
   - **Name**: `SNOWFLAKE_PAT` | **Value**: *(Your Snowflake PAT token)*
   - **Name**: `SNOWFLAKE_DATABASE` | **Value**: `DEV_DB`
   - **Name**: `SNOWFLAKE_SCHEMA` | **Value**: `PUBLIC`
   - **Name**: `SNOWFLAKE_AGENT` | **Value**: `MT_SALES_ANALYTICS_AGENT`
   - **Name**: `SNOWFLAKE_ROLE` | **Value**: `AGENTIC_USER`
6. After you have added all eight to the list, click the **Apply** (or **Save**) button at the very top of the main page and confirm to restart the app.
4. Go to **Deployment Center** -> **Manage publish profile** -> Download it.
5. In your GitHub repository, go to **Settings > Secrets and variables > Actions**. Add a new repository secret named `AZURE_WEBAPP_PUBLISH_PROFILE` and paste the exact contents of the publish profile file you just downloaded.
6. Push your code to the `main` branch to trigger the automated deployment.

---

## Phase 3: Connect the Bot to your Code

1. Go back to your **Azure Bot** resource in the Azure Portal.
2. Click **Configuration** on the left menu.
3. In the **Messaging endpoint** box, enter your App Service URL followed by `/api/messages`. For example:
   ```text
   https://my-teams-snowflake-bot.azurewebsites.net/api/messages
   ```
4. Click **Apply** or **Save** at the top.

---

## Phase 4: Deploy as Microsoft 365 Agent (Teams App)

A Microsoft Teams App package definition (`manifest.json`) is located in the `appPackage` directory.

You can use the **Teams Toolkit** extension in VS Code with the provided `teamsapp.yml` to automatically provision and deploy, **OR** you can manually pack the app:

1. Open `appPackage/manifest.json`.
2. Replace `${{BOT_ID}}` with your **Microsoft App ID** from Phase 1.
3. Replace `${{BOT_DOMAIN}}` with your Azure Web App domain (e.g., `my-teams-snowflake-bot.azurewebsites.net`).
4. Select all files in the `appPackage` folder (e.g., `manifest.json`, `color.png`, `outline.png`) and compress them into a `bot.zip` file.
   > [!TIP]
   > Ensure you are zipping the contents directly, not the `appPackage` folder itself. The `manifest.json` should be at the root of the `.zip` file.
5. Go to **Microsoft Teams -> Apps -> Manage your apps -> Upload an app -> Upload a custom app** and select the `.zip` file.
6. The Bot is now installed as an agent in your Teams client.
