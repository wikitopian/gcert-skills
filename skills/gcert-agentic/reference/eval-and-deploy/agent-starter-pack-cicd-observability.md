# Agent Starter Pack Production CI/CD, Terraform & Telemetry

## Deployment

This starter pack uses a robust, production-ready deployment strategy that combines **Terraform** for infrastructure as code and a CI/CD pipeline for automated builds, tests, and deployments. You can choose between **Google Cloud Build** and **GitHub Actions** as your CI/CD runner.

The recommended way to deploy your agent is with the `agent-starter-pack setup-cicd` command, which automates the entire process.

## Deployment Workflow

The CI/CD pipeline is designed with best practices for deploying applications safely and reliably.

*[Upstream diagram reference: Deployment Workflow]*

**Description:**

1. **CI Pipeline** (e.g., `.github/workflows/pr_checks.yaml` or `.cloudbuild/pr_checks.yaml`):
   - Triggered on pull request creation/update.
   - Runs unit and integration tests to ensure code quality.

2. **Staging CD Pipeline** (e.g., `.github/workflows/staging.yaml` or `.cloudbuild/staging.yaml`):
   - Triggered on merge to the `main` branch.
   - Builds and pushes the application container to Artifact Registry.
   - Deploys the new version to the **staging environment**.
   - Performs automated load testing against the staging environment.

3. **Production Deployment** (e.g., `.github/workflows/deploy-to-prod.yaml` or `.cloudbuild/deploy-to-prod.yaml`):
   - Triggered after a successful staging deployment.
   - Requires **manual approval** before proceeding to production.
   - Deploys the same container image that was tested in staging to the **production environment**.

## Development Environment Deployment

If you want to deploy a standalone development environment without setting up the full CI/CD pipeline, you can use the `make setup-dev-env` command.

1. **Set your Dev Project:**
   ```bash
   gcloud config set project <your-dev-project-id>
   ```

2. **Deploy Dev Infrastructure:**
   This command runs the Terraform configuration in `deployment/terraform/dev` to provision a development environment.
   ```bash
   make setup-dev-env
   ```

3. **Deploy the Application:**
   Once the infrastructure is ready, deploy your agent to the dev environment.
   ```bash
   make deploy
   ```

## Automated Deployment with `setup-cicd`

For a streamlined, one-command deployment of the entire CI/CD pipeline and infrastructure, use the `setup-cicd` command from the root of your generated project.

```bash
uvx agent-starter-pack setup-cicd
```

This command handles all the necessary steps:
- **Infrastructure Provisioning:** Uses Terraform to create and configure the necessary resources in your staging and production Google Cloud projects.
- **CI/CD Configuration:** Sets up a complete CI/CD pipeline with your chosen runner (Google Cloud Build or GitHub Actions), including triggers for pull requests and merges to the main branch.
- **Repository Connection:** Connects your GitHub repository to the CI/CD provider.

For a complete guide on the command and its options, see the [**`setup-cicd` CLI Reference**](https://github.com/GoogleCloudPlatform/agent-starter-pack/blob/0db0669e17a61c4581075fd0a258b8b8153ac812/docs/cli/setup_cicd.html).

## Required Variables

The deployment uses Terraform variables that need to be configured for your environment. These are defined in `agent-starter-pack/base_template/deployment/terraform/variables.tf`:

### Core Configuration
- **`project_name`**: Base name for resource naming (default: auto-generated from cookiecutter)
- **`prod_project_id`**: Google Cloud Project ID for production deployment
- **`staging_project_id`**: Google Cloud Project ID for staging deployment
- **`cicd_runner_project_id`**: Google Cloud Project ID where CI/CD pipelines execute
- **`region`**: Google Cloud region for resources (default: `us-east1`)

### Repository Connection
- **`repository_name`**: Name of your GitHub repository
- **`repository_owner`**: GitHub username or organization name
- **`host_connection_name`**: Name for Cloud Build connection (default: auto-generated)

### Service Account Permissions
- **`app_sa_roles`**: Roles for the application service account
- **`cicd_roles`**: Roles for CI/CD runner service account
- **`cicd_sa_deployment_required_roles`**: Deployment roles for staging/prod projects

### CI/CD Provider Specific
For **Cloud Build**:
- **`github_app_installation_id`**: GitHub App Installation ID
- **`github_pat_secret_id`**: GitHub Personal Access Token Secret ID
- **`create_cb_connection`**: Whether to create new Cloud Build connection

For **GitHub Actions**:
- **`create_repository`**: Whether the repository already exists

### Data Ingestion (Optional)
If data ingestion is enabled:
- **`pipeline_cron_schedule`**: Cron schedule for automated ingestion (default: weekly)
- **`pipelines_roles`**: Roles for Vertex AI Pipelines service account

### Vector Search Configuration (Optional)
If using Vertex AI Vector Search:
- **`vector_search_embedding_size`**: Embedding dimensions (default: 768)
- **`vector_search_approximate_neighbors_count`**: Neighbors to return (default: 150)
- **`vector_search_min/max_replica_count`**: Scaling configuration
- **`vector_search_shard_size`**: Shard size (default: SHARD_SIZE_SMALL)
- **`vector_search_machine_type`**: Instance type (default: e2-standard-2)

### Logging Configuration
- **`telemetry_logs_filter`**: Log filter for telemetry data
- **`feedback_logs_filter`**: Log filter for feedback data

### End-to-end Demo video

<a href="https://storage.googleapis.com/github-repo/generative-ai/sample-apps/e2e-gen-ai-app-starter-pack/template_deployment_demo.mp4">

</a>

---

## `setup-cicd`

The `setup-cicd` command is a powerful utility that automates the deployment of your complete CI/CD infrastructure, configuring your Google Cloud projects and GitHub repository in a single operation. It intelligently adapts to your project's configuration, supporting both **Google Cloud Build** and **GitHub Actions** as CI/CD runners.

**⚡️ Quick Start Example:**

Getting started is straightforward. From the root of your generated agent project, run the following command. The tool will guide you through the process.

You can use the `pip` workflow for a traditional setup, or `uvx` to create a project in a single command without a permanent install.

```bash [uvx]
uvx agent-starter-pack setup-cicd
```

```bash [pip]
agent-starter-pack setup-cicd
```

*(You will be prompted for Staging and Production project IDs)*

Alternatively, you can provide the project IDs and other details directly as flags:

```bash
uvx agent-starter-pack setup-cicd \
  --staging-project your-staging-project-id \
  --prod-project your-prod-project-id \
  --repository-name my-awesome-agent
```

**⚠️ Important Considerations:**

*   **Run from Project Root:** This command must be executed from the root directory of your generated agent project (the directory containing `pyproject.toml`).
*   **Production Use:** This command is designed to set up a production-ready CI/CD pipeline. However, for highly customized or complex production environments, you may want to review the generated Terraform configuration in `deployment/terraform` before applying.

## Prerequisites

1.  **Required Tools:**
    *   **`uvx` or `agent-starter-pack`:** The command is part of the starter pack CLI.
    *   **Terraform:** Required for infrastructure provisioning.
    *   **`gh` CLI (GitHub CLI):** The tool uses the GitHub CLI to interact with your repository.
        *   **Authentication:** You must be authenticated. Run `gh auth login`.
        *   **Required Scopes:** Your GitHub token needs the **`repo`** and **`workflow`** scopes to create repositories and set up CI/CD. The tool will check for these scopes and guide you if they are missing.
    *   **`gcloud` CLI (Google Cloud SDK):** Required for interacting with Google Cloud.
        *   **Authentication:** You must be authenticated. Run `gcloud auth application-default login`.

2.  **Google Cloud Projects:** You need at least two Google Cloud projects: one for `staging` and one for `production`. You also need a project to host the CI/CD resources (e.g., Cloud Build, Artifact Registry, Terraform state). You can specify this using `--cicd-project`. If omitted, the production project will be used for CI/CD resources.

3.  **Permissions:** The user or service account running this command must have the `Owner` role on the specified Google Cloud projects. This is necessary for creating resources and assigning IAM roles.

## How it Works

The `setup-cicd` command performs the following steps automatically:

1.  **CI/CD Runner Detection:** It inspects your project's structure to automatically detect whether you are using **Google Cloud Build** or **GitHub Actions**.
2.  **GitHub Integration:** It prompts you to create a new private GitHub repository or connect to an existing one.
3.  **Project ID Confirmation:** It prompts for Staging and Production project IDs if they are not provided as flags.
4.  **Infrastructure Setup (Terraform):**
    *   It configures and applies the Terraform scripts located in `deployment/terraform`.
    *   **For Google Cloud Build:** It sets up a Cloud Build connection to your GitHub repository, either interactively or programmatically (if a GitHub PAT is provided).
    *   **For GitHub Actions:** It configures Workload Identity Federation (WIF) to allow GitHub Actions to securely authenticate with Google Cloud without service account keys. It also creates the necessary secrets and variables in your GitHub repository.
    *   By default, it sets up remote Terraform state management using a Google Cloud Storage (GCS) bucket. Use `--local-state` to opt-out.
5.  **Resource Deployment:** It runs `terraform apply` to create all the necessary resources in your Google Cloud projects.
6.  **Local Git Setup:** It initializes a Git repository locally (if needed) and adds your GitHub repository as the `origin` remote.

## Running the Command

```bash
uvx agent-starter-pack setup-cicd \
    [--staging-project <YOUR_STAGING_PROJECT_ID>] \
    [--prod-project <YOUR_PROD_PROJECT_ID>] \
    [--cicd-project <YOUR_CICD_PROJECT_ID>] \
    [--dev-project <YOUR_DEV_PROJECT_ID>] \
    [--region <GCP_REGION>] \
    [--repository-name <GITHUB_REPO_NAME>] \
    [--repository-owner <GITHUB_USERNAME_OR_ORG>] \
    [--local-state] \
    [--auto-approve] \
    [--debug]
```

**Key Options:**

*   `--staging-project`, `--prod-project`: **Required Information.** Your Google Cloud project IDs for staging and production environments. The command will prompt for these if the flags are omitted.
*   `--cicd-project`: (Optional) Project ID for hosting CI/CD resources. If omitted, defaults to the production project ID.
*   `--dev-project`: (Optional) Project ID for a dedicated development environment.
*   `--region`: (Optional) GCP region for resources (default: `us-east1`).
*   `--repository-name`, `--repository-owner`: (Optional) Details for your GitHub repository. If omitted, you'll be prompted.
*   `--local-state`: (Optional) Use local files for Terraform state instead of the default GCS backend.
*   `--auto-approve`: (Optional) Skip all interactive prompts.
*   `--debug`: (Optional) Enable verbose logging for troubleshooting.

*(For advanced programmatic use with Google Cloud Build, see options like `--github-pat`, `--github-app-installation-id`, and `--host-connection-name` by running `uvx agent-starter-pack setup-cicd --help`)*

## After Running the Command

To trigger your new CI/CD pipeline, you need to commit and push your code:

```bash
git add .
git commit -m "Initial commit of agent starter pack"
git push -u origin main
```

After pushing, you can verify the created resources and running pipelines in your GitHub repository and Google Cloud projects.

---

## Agent Telemetry Events (Cloud Trace)

*[Upstream diagram reference: monitoring_flow]*

## Overview

All agent templates generated by the Agent Starter Pack are automatically instrumented with OpenTelemetry. This provides two levels of observability:

1. **Agent Telemetry Events** (Enabled by Default): OpenTelemetry traces and spans for agent operations, exported to **Cloud Trace**. This tracks agent execution, latency, and system metrics.

2. **Prompt-Response Logging** (Configurable): GenAI instrumentation that captures LLM interactions (prompts, responses, tokens) and exports them to **Google Cloud Storage** (JSONL), **BigQuery** (external tables), and **Cloud Logging** (dedicated bucket). This is **disabled by default in local development** and **enabled by default in deployed environments**.

**Note for LangGraph users**: The LangGraph template only supports agent telemetry events (Cloud Trace). Prompt-response logging is not available due to SDK limitations with streaming responses.

## How It Works

### Agent Telemetry Events (Enabled by Default)

All agent templates automatically export OpenTelemetry traces and spans to **Cloud Trace** for distributed tracing, request flows, and latency analysis.

**Key Features:**

*   **Enabled by Default:** This telemetry is active by default in all environments, including local development (`make playground`) and all Terraform-deployed environments (dev, staging, prod).
*   **Distributed Tracing:** Track requests and operations as they flow through different parts of your agent, including LLM calls and tool executions.
*   **Latency Analysis:** Identify performance bottlenecks by analyzing the duration of individual spans.
*   **Error Visibility:** Traces capture errors, helping to pinpoint where failures occur.
*   **No Configuration Required:** Works out-of-the-box.

You can view traces in the Google Cloud Console by navigating to **Trace > Trace explorer**.

### Prompt-Response Logging (Configurable)

For **ADK-based agents only**, the telemetry setup (`app/app_utils/telemetry.py`) can be configured to capture:

- **GenAI Event Capture**: Records model interactions, token usage, and performance metrics
- **GCS Upload**: Automatically uploads telemetry data to a dedicated GCS bucket in JSONL format
- **BigQuery Integration**: External tables provide SQL access to telemetry data
- **Cloud Logging**: Dedicated logging bucket with 10-year retention for GenAI operation logs
- **Resource Attribution**: Tags events with service namespace and version for filtering

Prompt-response logging is **privacy-preserving by default** - only metadata (tokens, model name, timing) is logged. Prompts and responses are NOT included (`NO_CONTENT` mode).

### Prompt-Response Logging Behavior by Environment

| Environment | Default State | How It's Configured |
|-------------|---------------|---------------------|
| **Local Development** (`make playground`) | ❌ **Disabled** | No `LOGS_BUCKET_NAME` set - see [Enabling in Local Dev](#enabling-prompt-response-logging-in-local-development) to enable |
| **Dev (Terraform deployed)** | ✅ **Enabled** | Terraform sets `LOGS_BUCKET_NAME` and `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=NO_CONTENT` |
| **Staging (Terraform deployed)** | ✅ **Enabled** | Terraform sets `LOGS_BUCKET_NAME` and `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=NO_CONTENT` |
| **Production (Terraform deployed)** | ✅ **Enabled** | Terraform sets `LOGS_BUCKET_NAME` and `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=NO_CONTENT` |

**Key Points:**
- Telemetry is **automatically enabled** in all Terraform-deployed environments (dev, staging, prod)
- Local development with `make playground` has telemetry **disabled by default**
- All environments use privacy-preserving `NO_CONTENT` mode - only metadata is captured
- For Agent Engine deployments, the platform requires `true` during deployment, but the app overrides to `NO_CONTENT` at runtime for privacy

## Testing Prompt-Response Logging in Development

After deploying to your development environment, verify that prompt-response logging is working correctly:

### 1. Deploy and Generate Test Traffic

```bash
## Deploy to dev project
gcloud config set project YOUR_DEV_PROJECT_ID
make deploy

## Make a few test requests to your agent
## (use your agent's endpoint - Cloud Run URL or Agent Engine)
```

### 2. Verify GCS Upload

Check that telemetry data is being written to GCS:

```bash
## Set your project variables
PROJECT_ID="your-dev-project-id"
PROJECT_NAME="your-project-name"

## List telemetry files in GCS
gsutil ls gs://${PROJECT_ID}-${PROJECT_NAME}-logs/completions/

## View a sample telemetry file
gsutil cat gs://${PROJECT_ID}-${PROJECT_NAME}-logs/completions/$(gsutil ls gs://${PROJECT_ID}-${PROJECT_NAME}-logs/completions/ | head -1)
```

### 3. Verify Cloud Logging Bucket

Check that the dedicated Cloud Logging bucket was created:

```bash
## Describe the telemetry logging bucket
gcloud logging buckets describe ${PROJECT_NAME}-genai-telemetry \
  --location=us-east1 \
  --project=${PROJECT_ID}
```

### 4. Query Telemetry in BigQuery

Verify that BigQuery can read the telemetry data:

```bash
## Query recent completions
bq query --use_legacy_sql=false \
  "SELECT * FROM \`${PROJECT_ID}.${PROJECT_NAME}_telemetry.completions\` LIMIT 10"

## Query GenAI operation logs from Cloud Logging
bq query --use_legacy_sql=false \
  "SELECT timestamp, jsonPayload FROM \`${PROJECT_ID}.${PROJECT_NAME}_genai_telemetry_logs._AllLogs\` LIMIT 10"
```

### Troubleshooting

If prompt-response logging data is not appearing:

1. **Check bucket permissions**: Ensure the service account has `storage.objectCreator` role on the logs bucket
2. **Verify environment variables**: Check that `LOGS_BUCKET_NAME` is set in your deployment
3. **Check application logs**: Look for telemetry setup warnings in Cloud Logging
4. **Confirm BigQuery tables exist**: Run `bq ls ${PROJECT_NAME}_telemetry` to list tables

### Storage Architecture

Telemetry data is stored in the existing logs bucket:
- **Bucket**: `{project_id}-{project_name}-logs`
- **Path**: `gs://{bucket}/genai-telemetry/`
- **Format**: Newline-delimited JSON (JSONL) for efficient querying

The telemetry setup gracefully handles permission errors - if bucket creation fails, the application continues without blocking, logging a warning instead.

### Querying Telemetry Data

Telemetry data is accessible through BigQuery, configured via Terraform in `deployment/terraform/bigquery_external.tf`:

1. **Telemetry View**: `{project_name}_telemetry.genai_telemetry`
   - Flattened view with extracted JSON fields for easier querying
   - Built on top of external table that reads GCS directly
   - No data duplication - queries GCS in real-time
   - Pre-extracted fields: `service_namespace`, `model`, `input_tokens`, `output_tokens`, etc.

2. **Raw External Table**: `{project_name}_telemetry.genai_telemetry_raw`
   - Direct access to raw JSONL data
   - Use this for custom queries or schema exploration

3. **Feedback Data**: Feedback logs can be queried from `_AllLogs` in Cloud Logging
   - Filter: `jsonPayload.log_type="feedback"`

### Example Queries

**Query recent telemetry events:**
```sql
SELECT
  timestamp,
  service_namespace,
  service_version,
  model,
  operation_name,
  input_tokens,
  output_tokens
FROM `{project_id}.{project_name}_telemetry.genai_telemetry`
WHERE timestamp > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 HOUR)
ORDER BY timestamp DESC
LIMIT 100;
```

**Analyze token usage by model:**
```sql
SELECT
  model,
  service_namespace,
  COUNT(*) as request_count,
  SUM(input_tokens) as total_input_tokens,
  SUM(output_tokens) as total_output_tokens,
  AVG(input_tokens) as avg_input_tokens,
  AVG(output_tokens) as avg_output_tokens
FROM `{project_id}.{project_name}_telemetry.genai_telemetry`
WHERE timestamp > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)
  AND input_tokens IS NOT NULL
GROUP BY model, service_namespace
ORDER BY total_input_tokens DESC;
```

**Track requests by version:**
```sql
SELECT
  service_version,
  DATE(timestamp) as date,
  COUNT(*) as request_count,
  SUM(input_tokens + output_tokens) as total_tokens
FROM `{project_id}.{project_name}_telemetry.genai_telemetry`
WHERE timestamp > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
GROUP BY service_version, date
ORDER BY date DESC, service_version;
```

## Configuration

Prompt-response logging behavior is controlled via environment variables. The sections below explain how to enable prompt-response logging locally and how to disable it in deployed environments.

**Note**: Agent telemetry events (Cloud Trace, Cloud Logging) are always enabled and do not require configuration.

### Enabling Prompt-Response Logging in Local Development

By default, `make playground` runs **without prompt-response logging** since no GCS bucket is configured. To enable it during local development (ADK agents only):

**Option 1: Set Environment Variables Manually**

```bash
## Set the GCS bucket (must exist and be accessible)
export LOGS_BUCKET_NAME="gs://your-dev-project-id-your-project-name-logs"

## Enable telemetry with NO_CONTENT mode (metadata only)
export OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT="NO_CONTENT"

## Run playground
make playground
```

**Option 2: Deploy Dev Infrastructure with Terraform**

Deploy the dev environment infrastructure, which automatically creates the logs bucket and sets up all required resources:

```bash
cd deployment/terraform
terraform init
terraform apply -var-file=vars/dev.tfvars
```

Then run `make deploy` to deploy to your dev project with telemetry enabled.

**Note:** Prompt-response logging requires:
1. ADK-based agent template (not available for LangGraph)
2. A valid GCS bucket (`LOGS_BUCKET_NAME`)
3. Proper permissions for the service account to write to the bucket
4. `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT` set to `NO_CONTENT` or `true`

### Disabling Prompt-Response Logging in Deployed Environments

Prompt-response logging is **enabled by default** when deployed via Terraform (dev, staging, prod). To disable it:

**For Cloud Run Deployments**

Update the Terraform configuration to set the environment variable to `false`:

1. Edit your deployment's `deployment/terraform/[dev/]service.tf`:
   ```hcl
   env {
     name  = "OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT"
     value = "false"  # Changed from "NO_CONTENT"
   }
   ```

2. Apply the change:
   ```bash
   cd deployment/terraform
   terraform apply -var-file=vars/[dev/staging/prod].tfvars
   ```

**Alternatively**, update directly via gcloud (temporary change, reverted on next Terraform apply):
```bash
gcloud run services update YOUR_SERVICE_NAME \
  --update-env-vars OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=false \
  --region=YOUR_REGION \
  --project=YOUR_PROJECT_ID
```

**For Agent Engine Deployments**

Modify the deployment script or environment variables:

1. Edit `app_utils/deploy.py` to remove or modify the telemetry environment variable:
   ```python
   # Remove or set to "false"
   env_vars["OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT"] = "false"
   ```

2. Redeploy:
   ```bash
   make deploy
   ```

### Environment Variable Reference

These variables control **prompt-response logging only** (ADK agents). Agent telemetry events are always enabled.

| Variable | Values | Purpose |
|----------|--------|---------|
| `LOGS_BUCKET_NAME` | GCS bucket path (e.g., `gs://project-logs`) | Required for prompt-response logging. If not set, logging is disabled. Automatically set by Terraform. |
| `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT` | `false`, `NO_CONTENT`, `true` | Controls prompt-response logging state and content capture:<br>• `false`: Logging disabled<br>• `NO_CONTENT`: Enabled, metadata only (default)<br>• `true`: Enabled with full content (not recommended) |
| `GENAI_TELEMETRY_PATH` | Path within bucket (default: `completions`) | Optional: Override upload path for prompt-response logs |

## Disclaimer

**Note:** The templated agents are designed to enable *your* use-case observability in your Google Cloud Project. Google Cloud does not log, monitor, or otherwise access any data generated from the deployed resources. See the [Google Cloud Service Terms](https://cloud.google.com/terms/service-terms) for more details.

---

## BigQuery Agent Analytics Plugin

## Overview

The BigQuery Agent Analytics Plugin offers enhanced observability by logging detailed agent events directly to BigQuery. This enables rich, SQL-based analysis of agent behavior, interactions, and performance over time. This plugin replaces the legacy GCS/Cloud Logging-based prompt-response logging when enabled.

This is an **opt-in** feature, available for **ADK-based agents** only.

## When to Use

Enable this plugin when you need to:

*   **Use BigQuery's advanced LLM capabilities** for semantic analysis of your agents. For example, you could semantically group agent conversations, rank conversations, identify errors, or evaluate using an LLM as a judge. You can use BigQuery's functionalities like `AI.Search`, `AI.Score` and `AI.Generate_text` to achieve this.
*   **Utilize BigQuery's conversational analytics** to analyze your agents using another conversational agent, eliminating the need to write complex SQL queries manually.
*   **Create custom dashboards and reports** on agent performance, tool usage, and token consumption.
*   **Retain a structured, queryable history** of agent events for auditing, fine-tuning, or joining with other business data.
*   **Utilize GCS offloading** for large multimodal content within event logs.

Compared to the always-on [Cloud Trace telemetry](https://github.com/GoogleCloudPlatform/agent-starter-pack/blob/0db0669e17a61c4581075fd0a258b8b8153ac812/docs/guide/observability/cloud-trace.md), this plugin provides more granular data in a structured table format, designed for offline analysis.

## Prerequisites

*   Agent Starter Pack project generated with an **ADK-based** agent template (e.g., `adk`, `adk_a2a`, `agentic_rag`).
*   `google-adk` version `>=1.21.0`. This is added automatically when you enable the plugin.
*   A Google Cloud project with the following APIs enabled (typically handled by Terraform):
    *   BigQuery API
    *   BigQuery Storage API

**Optional Prerequisites (required only if you have multimodal data to offload to GCS):**
*   Cloud Storage API
*   BigQuery Connection API

## Enabling the Plugin

To enable the BigQuery Agent Analytics Plugin, use the `--bq-analytics` flag during project creation:

```bash
uv run agent-starter-pack create your-agent-name \
  -a adk \
  -d cloud_run \
  --bq-analytics \
  --cicd-runner google_cloud_build
  # ... other options
```

This flag does two main things:

1.  Adjusts the Jinja templates to include the plugin initialization code in `app/agent.py` and configure environment variables in Terraform.
2.  Adds the `google-adk[bigquery-analytics]>=1.21.0` dependency to your project.

## Configuration

The plugin is configured within your `app/agent.py` file:

```python
## Example from template
from google.adk.plugins.bigquery_agent_analytics_plugin import (
    BigQueryAgentAnalyticsPlugin,
    BigQueryLoggerConfig,
)

## Configuration for the plugin
bq_config = BigQueryLoggerConfig(
    enabled=True, # Plugin is active
    gcs_bucket_name=os.environ.get("BQ_ANALYTICS_GCS_BUCKET"), # (Optional) For multimodal offloading
    connection_id=os.environ.get("BQ_ANALYTICS_CONNECTION_ID"), # (Optional) For GCS access from BQ
    log_multi_modal_content=True,
    max_content_length=500 * 1024, # Max inline text size before GCS offload
    table_id="agent_events" # Default table name
)

## Plugin instance
bq_analytics_plugin = BigQueryAgentAnalyticsPlugin(
    project_id=os.environ.get("GOOGLE_CLOUD_PROJECT"),
    dataset_id=os.environ.get("BQ_ANALYTICS_DATASET_ID", "adk_agent_analytics"), # Terraform sets this
    table_id=bq_config.table_id,
    config=bq_config,
    location=os.environ.get("GOOGLE_CLOUD_LOCATION", "US"),
)

## Register the plugin with the App
app = App(
    name="{{ cookiecutter.project_name }}",
    root_agent=root_agent,
    plugins=[bq_analytics_plugin],
)
```

**Key `BigQueryLoggerConfig` Options:**

*   `enabled`: Toggles the plugin.
*   `gcs_bucket_name` **(Optional)**: GCS bucket for offloading large/binary content. Set by `BQ_ANALYTICS_GCS_BUCKET` env var from Terraform. Required only if you have multimodal data to offload.
*   `connection_id` **(Optional)**: Fully qualified BigQuery Connection ID (e.g., `us-east1.conn-id`) for GCS access. Set by `BQ_ANALYTICS_CONNECTION_ID` env var from Terraform. Required only if you have multimodal data to offload.
*   `log_multi_modal_content`: Whether to handle content parts and offload to GCS.
*   `max_content_length`: Threshold for offloading text parts to GCS.
*   `table_id`: Name of the BigQuery table to write to (defaults to `agent_events`).
*   `event_allowlist` / `event_denylist`: Filter which event types are logged.
*   `batch_size`: Number of rows to batch before writing to BigQuery.

## Infrastructure

When deployed with Terraform (`make setup-dev-env`):

*   **Dataset:** A BigQuery dataset named `{project_name}_telemetry` is created. The `BQ_ANALYTICS_DATASET_ID` environment variable is set to this ID.
*   **GCS Bucket (Optional):** A bucket named `{project_id}-{project_name}-logs` is created for GCS offloading. The `BQ_ANALYTICS_GCS_BUCKET` env var is set to this name.
*   **BigQuery Connection (Optional):** A connection named `{project_name}-genai-telemetry` is created to allow BigQuery to read from the GCS bucket. The `BQ_ANALYTICS_CONNECTION_ID` env var is set to its fully qualified ID.
*   **Table:** The `agent_events` table is **auto-created** by the plugin within the telemetry dataset on the first event.

## Schema Reference

The schema for the `agent_events` table is maintained by the Agent Development Kit (ADK). To ensure you have the most up-to-date information and maintain a single source of truth, please refer to the [ADK Documentation](https://google.github.io/adk-docs/) for the official schema reference, or view it directly using the BigQuery schema viewer in the Google Cloud Console.

## Example Queries

Replace `YOUR_PROJECT_ID` and `YOUR_AGENT_NAME` accordingly.

**Recent Events:**
```sql
SELECT *
FROM `YOUR_PROJECT_ID.YOUR_AGENT_NAME_telemetry.agent_events`
ORDER BY timestamp DESC
LIMIT 100;
```

**Tool Calls & Errors:**
```sql
SELECT
  timestamp,
  JSON_VALUE(content, '$.tool') AS tool_name,
  JSON_VALUE(content, '$.args') AS tool_args,
  status,
  error_message
FROM `YOUR_PROJECT_ID.YOUR_AGENT_NAME_telemetry.agent_events`
WHERE event_type IN ('TOOL_COMPLETED', 'TOOL_ERROR')
ORDER BY timestamp DESC;
```

**LLM Token Usage:**
```sql
SELECT
  agent,
  JSON_VALUE(attributes, '$.model') AS model,
  SUM(CAST(JSON_VALUE(attributes, '$.usage_metadata.prompt') AS INT64)) AS total_prompt_tokens,
  SUM(CAST(JSON_VALUE(attributes, '$.usage_metadata.completion') AS INT64)) AS total_completion_tokens
FROM `YOUR_PROJECT_ID.YOUR_AGENT_NAME_telemetry.agent_events`
WHERE event_type = 'LLM_RESPONSE'
  AND JSON_VALUE(attributes, '$.usage_metadata.prompt') IS NOT NULL
GROUP BY agent, model;
```

---

## Attribution & Provenance

- **Upstream Repository**: [`GoogleCloudPlatform/agent-starter-pack` @ `0db0669e17a6`](https://github.com/GoogleCloudPlatform/agent-starter-pack/blob/0db0669e17a61c4581075fd0a258b8b8153ac812/docs/guide/deployment.md)
- **Copyright**: © Google LLC
- **License**: [`Apache-2.0`](https://github.com/GoogleCloudPlatform/agent-starter-pack/blob/0db0669e17a61c4581075fd0a258b8b8153ac812/LICENSE)
- **Modifications**: Compiled and normalized from docs/guide/deployment.md, docs/cli/setup_cicd.md, docs/guide/observability/cloud-trace.md, docs/guide/observability/bq-agent-analytics.md into a self-contained Deep Skill reference chapter.
