# Deploying ADK Agents to Cloud Run, GKE & Agent Runtime Environments

## Deploy to Cloud Run

<div class="language-support-tag">
  <span class="lst-supported">Supported in ADK</span><span class="lst-python">Python</span><span class="lst-typescript">TypeScript</span><span class="lst-go">Go</span><span class="lst-java">Java</span>
</div>

[Cloud Run](https://cloud.google.com/run)
is a fully managed platform that enables you to run your code directly on top of Google's scalable infrastructure.

To deploy your agent, you can use either the `adk deploy cloud_run` command _(recommended for Python)_, or with `gcloud run deploy` command through Cloud Run.

## Agent sample

For each of the commands, we will reference the `Capital Agent` sample defined on the [LLM agent](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/agents/llm-agents.md) page. We will assume it's in a directory (eg: `capital_agent`).

To proceed, confirm that your agent code is configured as follows:

=== "Python"

    1. Agent code is in a file called `agent.py` within your agent directory.
    2. Your agent variable is named `root_agent`.
    3. `__init__.py` is within your agent directory and contains `from . import agent`.
    4. Your `requirements.txt` file is present in the agent directory.

=== "TypeScript"

    1. Agent code is in a file called `agent.ts` within your project directory.
    2. Your agent variable is named `rootAgent` and is exported.
    3. Your `package.json` file is present in the agent directory with `@google/adk` and other dependencies.

=== "Go"

    1. Your application's entry point (the main package and main() function) is in a
       single Go file. Using main.go is a strong convention.
    2. Your agent instance is passed to a launcher configuration, typically using
       agent.NewSingleLoader(yourAgent). The adkgo tool uses this launcher to start
       your agent with the correct services.
    3. Your go.mod and go.sum files are present in your project directory to manage
       dependencies.

    Refer to the following section for more details. You can also find a [sample app](https://github.com/google/adk-docs/tree/main/examples/go/cloud-run) in the GitHub repo.

=== "Java"

    1. Agent code is in a file called `CapitalAgent.java` within your agent directory.
    2. Your agent variable is global and follows the format `public static final BaseAgent ROOT_AGENT`.
    3. Your agent definition is present in a static class method.

    Refer to the following section for more details. You can also find a [sample app](https://github.com/google/adk-docs/tree/main/examples/java/cloud-run) in the GitHub repo.

## Environment variables

Set your environment variables as described in the [Setup and Installation](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/get-started/installation.md) guide.

```bash
export GOOGLE_CLOUD_PROJECT=your-project-id
export GOOGLE_CLOUD_LOCATION=us-central1 # Or your preferred location
export GOOGLE_GENAI_USE_ENTERPRISE=True
```

For more information on connecting to Google Cloud from ADK agents, see
[Connect to Google Cloud](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/get-started/google-cloud/).

## Prerequisites

You should have a Google Cloud project. You need to know your:

  1. Project name, for example: "my-project"
  2. Project location, for example: "us-central1"
  3. Service account, for example: "1234567890-compute@developer.gserviceaccount.com"
  4. GOOGLE_API_KEY

You must also have the Google Cloud CLI (`gcloud`) installed.

## Secret

Make sure you have created a secret which can be read by your service account.

### Cloud Build permissions

Since the `adk deploy` command uses Google Cloud Build to automate the build process, you must set your default compute service account to have permission to use Cloud Build.
The following command example shows how to grant this permission:

```bash
gcloud projects add-iam-policy-binding [PROJECT_ID] \
    --member="serviceAccount:[PROJECT_NUMBER]-compute@developer.gserviceaccount.com" \
    --role="roles/cloudbuild.builds.builder"
```

### Entry for GOOGLE_API_KEY secret

You can create your secret manually or use CLI:
```bash
echo "<<put your GOOGLE_API_KEY here>>" | gcloud secrets create GOOGLE_API_KEY --project=my-project --data-file=-
```

### Permissions to read
You should give appropriate permission for you service account to read this secret.
```bash
gcloud secrets add-iam-policy-binding GOOGLE_API_KEY --member="serviceAccount:1234567890-compute@developer.gserviceaccount.com" --role="roles/secretmanager.secretAccessor" --project=my-project
```

## Deployment payload {#payload}

When you deploy your ADK agent workflow to Google Cloud Run,
the following content is uploaded to the service:

- Your ADK agent code
- Any dependencies declared in your ADK agent code
- ADK API server code version used by your agent

The default deployment *does not* include the ADK web user interface libraries,
unless you specify it as deployment setting, such as the `--with_ui` option for
`adk deploy cloud_run` command.

## Deployment commands

=== "Python - adk CLI"

    ###  adk CLI

    The `adk deploy cloud_run` command deploys your agent code to Google Cloud Run.

    Ensure you have authenticated with Google Cloud: `gcloud auth login` and `gcloud config set project <your-project-id>`.

    #### Setup environment variables

    Optional but recommended: Setting environment variables can make the deployment commands cleaner.

    ```bash
    # Set your Google Cloud Project ID
    export GOOGLE_CLOUD_PROJECT="your-gcp-project-id"

    # Set your desired Google Cloud Location
    export GOOGLE_CLOUD_LOCATION="us-central1" # Example location

    # Set the path to your agent code directory
    export AGENT_PATH="./capital_agent" # Assuming capital_agent is in the current directory

    # Set a name for your Cloud Run service (optional)
    export SERVICE_NAME="capital-agent-service"

    # Set an application name (optional)
    export APP_NAME="capital_agent_app"
    ```

    #### Command usage

    ##### Minimal command

    ```bash
    adk deploy cloud_run \
    --project=$GOOGLE_CLOUD_PROJECT \
    --region=$GOOGLE_CLOUD_LOCATION \
    $AGENT_PATH
    ```

    ##### Full command with optional flags

    ```bash
    adk deploy cloud_run \
    --project=$GOOGLE_CLOUD_PROJECT \
    --region=$GOOGLE_CLOUD_LOCATION \
    --service_name=$SERVICE_NAME \
    --app_name=$APP_NAME \
    --with_ui \
    $AGENT_PATH
    ```

    ##### Arguments

    * `AGENT_PATH`: (Required) Positional argument specifying the path to the directory containing your agent's source code, for example: `$AGENT_PATH` or `capital_agent/`. This directory must contain at least an `__init__.py` and your main agent file, for example: `agent.py`.

    ##### Options

    * `--project TEXT`: (Required) Your Google Cloud project ID, for example: `$GOOGLE_CLOUD_PROJECT`.
    * `--region TEXT`: (Required) The Google Cloud location for deployment, for example: `$GOOGLE_CLOUD_LOCATION`, `us-central1`.
    * `--allow_origins`: (Optional) A comma-separated list of origins for CORS (Cross-Origin Sharing). To allow a regular expression pattern, prefix the origin with `regex`. For example: `http://localhost:8000,regex:https://.*\.example\.com`.
    * `--service_name TEXT`: (Optional) The name for the Cloud Run service, for example: `$SERVICE_NAME`, defaults to `adk-default-service-name`.
    * `--app_name TEXT`: (Optional) The application name for the ADK API server, for example: `$APP_NAME`. Defaults to the name of the directory specified by `AGENT_PATH`, for example: `capital_agent` if `AGENT_PATH` is `./capital_agent`.
    * `--session_service_uri TEXT`: (Optional) The URI of the session service. If you are using a managed session service via Agent Runtime, pass `agentengine://<agent_engine>`, where `<agent_engine>` is either the resource ID or the full `projects/*/locations/*/reasoningEngines/*` resource name. Other supported forms are `memory://` and any SQLAlchemy database URL, for example: `sqlite://<path>`.
    * `--artifact_service_uri TEXT`: (Optional) The URI of the artifact service, for example: `gs://<bucket_name>` for Cloud Storage, `file://<path>`, or `memory://`.
    * `--memory_service_uri TEXT`: (Optional) The URI of the memory service, for example: `rag://<rag_corpus_id>`, `agentengine://<agent_engine>`, or `memory://`.
    * `--port INTEGER`: (Optional) The port number the ADK API server will listen on within the container. Defaults to 8000.
    * `--with_ui`: (Optional) If included, deploys the ADK dev UI alongside the agent API server. By default, only the API server is deployed.
    * `--with_cloud_run_sandbox`: (Optional) Enables the Cloud Run sandbox for code execution. Disabled by default. When enabled, ADK uses `gcloud beta run deploy` with `--sandbox-launcher`.
    * `--temp_folder TEXT`: (Optional) Specifies a directory for storing intermediate files generated during the deployment process. Defaults to a timestamped folder in the system's temporary directory. *(Note: This option is generally not needed unless troubleshooting issues).*
    * `--help`: Show the help message and exit.

    When `--session_service_uri` and `--artifact_service_uri` are not set, the deployed container falls back to the in-memory session and artifact services, and sessions and artifacts are lost whenever a Cloud Run instance is recycled. Set both options for any deployment that must retain this data.

    ##### Passing gcloud CLI Arguments

    To pass specific gcloud flags through the `adk deploy cloud_run` command, use the double-dash separator (`--`) after the ADK arguments. Any flags (except ADK-managed) following the `--` will be passed directly to the underlying gcloud command.

    ###### Syntax example:

    ```bash
    adk deploy cloud_run [ADK_FLAGS] -- [GCLOUD_FLAGS]
    ```

    ###### Example:

    ```bash
    adk deploy cloud_run --project=[PROJECT_ID] --region=[REGION] path/to/my_agent    -- --no-allow-unauthenticated --min-instances=2
    ```

    ##### Authenticated access
    During the deployment process, you might be prompted: `Allow unauthenticated invocations to [your-service-name] (y/N)?`.

    * Enter `y` to allow public access to your agent's API endpoint without authentication.
    * Enter `N` (or press Enter for the default) to require authentication, for example: using an identity token as shown in the "Testing your agent" section.

    Upon successful execution, the command deploys your agent to Cloud Run and provide the URL of the deployed service.

=== "Python - gcloud CLI"

    ### gcloud CLI for Python

    Alternatively, you can deploy using the standard `gcloud run deploy` command with a `Dockerfile`. This method requires more manual setup compared to the `adk` command but offers flexibility, particularly if you want to embed your agent within a custom [FastAPI](https://fastapi.tiangolo.com/) application.

    Ensure you have authenticated with Google Cloud (`gcloud auth login` and `gcloud config set project <your-project-id>`).

    #### Project structure

    Organize your project files as follows:

    ```txt
    your-project-directory/
    ├── capital_agent/
    │   ├── __init__.py
    │   └── agent.py       # Your agent code (see "Agent sample" tab)
    ├── main.py            # FastAPI application entry point
    ├── requirements.txt   # Python dependencies
    └── Dockerfile         # Container build instructions
    ```

    Create the following files (`main.py`, `requirements.txt`, `Dockerfile`) in the root of `your-project-directory/`.

    #### Code files

    1. This file sets up the FastAPI application using `get_fast_api_app()` from ADK:

        ```python title="main.py"
        import os

        import uvicorn
        from fastapi import FastAPI
        from google.adk.cli.fast_api import get_fast_api_app

        # Get the directory where main.py is located
        AGENT_DIR = os.path.dirname(os.path.abspath(__file__))
        # Example session service URI, for example, SQLite
        # Note: Use 'sqlite+aiosqlite' instead of 'sqlite' because DatabaseSessionService requires an async driver
        SESSION_SERVICE_URI = "sqlite+aiosqlite:///./sessions.db"
        # Example allowed origins for CORS
        ALLOWED_ORIGINS = ["http://localhost", "http://localhost:8080", "*"]
        # Set web=True if you intend to serve a web interface, False otherwise
        SERVE_WEB_INTERFACE = True

        # Call the function to get the FastAPI app instance
        # Ensure the agent directory name ('capital_agent') matches your agent folder
        app: FastAPI = get_fast_api_app(
            agents_dir=AGENT_DIR,
            session_service_uri=SESSION_SERVICE_URI,
            allow_origins=ALLOWED_ORIGINS,
            web=SERVE_WEB_INTERFACE,
        )

        # You can add more FastAPI routes or configurations below if needed
        # Example:
        # @app.get("/hello")
        # async def read_root():
        #     return {"Hello": "World"}

        if __name__ == "__main__":
            # Use the PORT environment variable provided by Cloud Run, defaulting to 8080
            uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
        ```

        *Note: We specify `agent_dir` to the directory `main.py` is in and use `os.environ.get("PORT", 8080)` for Cloud Run compatibility.*

    2. List the necessary Python packages:

        ```txt title="requirements.txt"
        google-adk
        # Add any other dependencies your agent needs
        ```

    3. Define the container image:

        ```dockerfile title="Dockerfile"
        FROM python:3.13-slim
        WORKDIR /app

        COPY requirements.txt .
        RUN pip install --no-cache-dir -r requirements.txt

        RUN adduser --disabled-password --gecos "" myuser && \
            chown -R myuser:myuser /app

        COPY . .

        USER myuser

        ENV PATH="/home/myuser/.local/bin:$PATH"

        CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port $PORT"]
        ```

    #### Define Multiple Agents

    You can define and deploy multiple agents within the same Cloud Run instance by creating separate folders in the root of `your-project-directory/`. Each folder represents one agent and must define a `root_agent` in its configuration.

    Example structure:

    ```txt
    your-project-directory/
    ├── capital_agent/
    │   ├── __init__.py
    │   └── agent.py       # contains `root_agent` definition
    ├── population_agent/
    │   ├── __init__.py
    │   └── agent.py       # contains `root_agent` definition
    └── ...
    ```

    #### Deploy using `gcloud`

    Navigate to `your-project-directory` in your terminal.

    ```bash
    gcloud run deploy capital-agent-service \
    --source . \
    --region $GOOGLE_CLOUD_LOCATION \
    --project $GOOGLE_CLOUD_PROJECT \
    --allow-unauthenticated \
    --set-env-vars="GOOGLE_CLOUD_PROJECT=$GOOGLE_CLOUD_PROJECT,GOOGLE_CLOUD_LOCATION=$GOOGLE_CLOUD_LOCATION,GOOGLE_GENAI_USE_ENTERPRISE=$GOOGLE_GENAI_USE_ENTERPRISE"
    # Add any other necessary environment variables your agent might need
    ```

    * `capital-agent-service`: The name you want to give your Cloud Run service.
    * `--source .`: Tells gcloud to build the container image from the Dockerfile in the current directory.
    * `--region`: Specifies the deployment region.
    * `--project`: Specifies the GCP project.
    * `--allow-unauthenticated`: Allows public access to the service. Remove this flag for private services.
    * `--set-env-vars`: Passes necessary environment variables to the running container. Ensure you include all variables required by ADK and your agent (like API keys if not using Application Default Credentials).

    `gcloud` will build the Docker image, push it to Google Artifact Registry, and deploy it to Cloud Run. Upon completion, it will output the URL of your deployed service.

    For a full list of deployment options, see the [`gcloud run deploy` reference documentation](https://cloud.google.com/sdk/gcloud/reference/run/deploy).

=== "TypeScript - adk CLI"

    ### adk CLI

    The `adk deploy cloud_run` command deploys your agent code to Google Cloud Run.

    Ensure you have authenticated with Google Cloud (`gcloud auth login` and `gcloud config set project <your-project-id>`).

    #### Set up environment variables

    Optional but recommended: Setting environment variables can make the deployment commands cleaner.

    ```bash
    # Set your Google Cloud Project ID
    export GOOGLE_CLOUD_PROJECT="your-gcp-project-id"

    # Set your desired Google Cloud Location
    export GOOGLE_CLOUD_LOCATION="us-central1" # Example location

    # Set a name for your Cloud Run service (optional)
    export SERVICE_NAME="capital-agent-service"
    ```

    #### Command usage

    This deployment command should be run from the directory of your agent code, where your `package.json` file is located.

    ##### Minimal command

    ```bash
    npx adk deploy cloud_run \
    --project=$GOOGLE_CLOUD_PROJECT \
    --region=$GOOGLE_CLOUD_LOCATION
    ```

    ##### Full command with optional flags

    ```bash
    npx adk deploy cloud_run \
    --project=$GOOGLE_CLOUD_PROJECT \
    --region=$GOOGLE_CLOUD_LOCATION \
    --service_name=$SERVICE_NAME \
    --with_ui
    ```

    ##### Options

    * `--project TEXT`: (Required) Your Google Cloud project ID.
    * `--region TEXT`: (Required) The Google Cloud location for deployment, for example: `$GOOGLE_CLOUD_LOCATION`, `us-central1`.
    * `--service_name TEXT`: (Optional) The name for the Cloud Run service, for example: `$SERVICE_NAME`. Defaults to `adk-default-service-name`.
    * `--port INTEGER`: (Optional) The port number the ADK API server will listen on within the container. Defaults to 8000.
    * `--with_ui`: (Optional) If included, deploys the ADK dev UI alongside the agent API server. By default, only the API server is deployed.
    * `--temp_folder TEXT`: (Optional) Specifies a directory for storing intermediate files generated during the deployment process. Defaults to a timestamped folder in the system's temporary directory. *This option is generally not needed unless troubleshooting issues.*
    * `--help`: Show the help message and exit.

    ##### Authenticated access
    During the deployment process, you might be prompted: `Allow unauthenticated invocations to [your-service-name] (y/N)?`.

    * Enter `y` to allow public access to your agent's API endpoint without authentication.
    * Enter `N` (or press Enter for the default) to require authentication, for example, using an identity token as shown in the "Testing your agent" section.

    Upon successful execution, the command deploys your agent to Cloud Run and provides the URL of the deployed service.

=== "Go - adkgo CLI"

    ### adk CLI

    The adkgo command is located in the google/adk-go repository under cmd/adkgo. Before using it, you need to build it from the root of the adk-go repository:

    `go build ./cmd/adkgo`

    The adkgo deploy cloudrun command automates the deployment of your application. You do not need to provide your own Dockerfile.

    #### Agent Code Structure

    When using the adkgo tool, your main.go file must use the launcher framework. This is because the tool compiles your code and then runs the resulting executable with specific command-line arguments (like web, api, a2a) to start the required services. The launcher is designed to parse these arguments correctly.

    Your main.go should look like this:

    ```go title="main.go"
    --8<-- "examples/go/cloud-run/main.go"
    ```

    #### How it Works
    1. The adkgo tool compiles your main.go into a statically linked binary for Linux.
    2. It generates a Dockerfile that copies this binary into a minimal container.
    3. It uses gcloud to build and deploy this container to Cloud Run.
    4. After deployment, it starts a local proxy that securely connects to your new
        service.

    Ensure you have authenticated with Google Cloud (`gcloud auth login` and `gcloud config set project <your-project-id>`).

    #### Setup environment variables

    Optional but recommended: Setting environment variables can make the deployment commands cleaner.

    ```bash
    # Set your Google Cloud Project ID
    export GOOGLE_CLOUD_PROJECT="your-gcp-project-id"

    # Set your desired Google Cloud Location
    export GOOGLE_CLOUD_LOCATION="us-central1"

    # Set the path to your agent's main Go file
    export AGENT_PATH="./examples/go/cloud-run/main.go"

    # Set a name for your Cloud Run service
    export SERVICE_NAME="capital-agent-service"
    ```

    #### Command usage

    ```bash
    ./adkgo deploy cloudrun \
        -p $GOOGLE_CLOUD_PROJECT \
        -r $GOOGLE_CLOUD_LOCATION \
        -s $SERVICE_NAME \
        --proxy_port=8081 \
        --server_port=8080 \
        -e $AGENT_PATH \
        --a2a --api --webui
    ```

    ##### Required

    * `-p, --project_name`: Your Google Cloud project ID.
    * `-r, --region`: The Google Cloud location for deployment, for example: $GOOGLE_CLOUD_LOCATION, us-central1.
    * `-s, --service_name`: The name for the Cloud Run service, for example: $SERVICE_NAME.
    * `-e, --entry_point_path`: Path to the main Go file containing your agent's source code, for example: $AGENT_PATH.

    ##### Optional

    * `--proxy_port`: The local port for the authenticating proxy to listen on. Defaults to 8081.
    * `--server_port`: The port number the server will listen on within the Cloud Run container. Defaults to 8080.
    * `--a2a`: If included, enables Agent2Agent communication. Enabled by default.
    * `--a2a_agent_url`: A2A agent card URL as advertised in the public agent card. This flag is only valid when used with the --a2a flag.
    * `--api`: If included, deploys the ADK API server. Enabled by default.
    * `--webui`: If included, deploys the ADK dev UI alongside the agent API server. Enabled by default.
* `--debug_api`: If included, enables the debug endpoints of the API server, which the ADK web interface needs for its Traces and agent structure panels. The debug endpoints expose trace data, which can include user data such as tool arguments, tool responses, and model requests and responses. Don't enable them on publicly accessible services. Requires `--api`. Disabled by default. Available in ADK Go v2.3.0 and later.
    * `--pubsub`: If included, enables the Pub/Sub [trigger endpoint](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/runtime/ambient-agents/). Disabled by default.
    * `--eventarc`: If included, enables the Eventarc [trigger endpoint](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/runtime/ambient-agents/). Disabled by default.
    * `--temp_dir`: Temp directory for build artifacts. Defaults to os.TempDir().
    * `--help`: Show the help message and exit.

    ##### Authenticated access
    The service is deployed with --no-allow-unauthenticated by default.

    Upon successful execution, the command deploys your agent to Cloud Run and provide a local URL to access the service through the proxy.

=== "Java - gcloud CLI"

    ### gcloud CLI for Java

    You can deploy Java Agents using the standard `gcloud run deploy` command and a `Dockerfile`. This is the current recommended way to deploy Java Agents to Google Cloud Run.

    Ensure you are [authenticated](https://cloud.google.com/docs/authentication/gcloud) with Google Cloud.
    Specifically, run the commands `gcloud auth login` and `gcloud config set project <your-project-id>` from your terminal.

    #### Project Structure

    Organize your project files as follows:

    ```txt
    your-project-directory/
    ├── src/
    │   └── main/
    │       └── java/
    │             └── agents/
    │                 ├── capitalagent/
    │                     └── CapitalAgent.java    # Your agent code
    ├── pom.xml                                    # Java adk and adk-dev dependencies
    └── Dockerfile                                 # Container build instructions
    ```

    Create the `pom.xml` and `Dockerfile` in the root of your project directory. Your Agent code file (`CapitalAgent.java`) inside a directory as shown above.

    #### Code files

    1. This is our Agent definition. This is the same code as present in [LLM agent](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/agents/llm-agents.md) with two caveats:

           * The Agent is now initialized as a **global public static final variable**.

           * The definition of the agent can be exposed in a static method or inlined during declaration.

        See the code for the `CapitalAgent` example in the
        [examples](https://github.com/google/adk-docs/blob/main/examples/java/cloud-run/src/main/java/agents/capitalagent/CapitalAgent.java)
        repository.

    2. Add the following dependencies and plugin to the pom.xml file.

        ```xml title="pom.xml"
        <dependencies>
          <dependency>
             <groupId>com.google.adk</groupId>
             <artifactId>google-adk</artifactId>
             <version>1.14.0</version>
          </dependency>
          <dependency>
             <groupId>com.google.adk</groupId>
             <artifactId>google-adk-dev</artifactId>
             <version>1.14.0</version>
          </dependency>
        </dependencies>

        <plugin>
          <groupId>org.codehaus.mojo</groupId>
          <artifactId>exec-maven-plugin</artifactId>
          <version>3.2.0</version>
          <configuration>
            <mainClass>com.google.adk.web.AdkWebServer</mainClass>
            <classpathScope>compile</classpathScope>
          </configuration>
        </plugin>
        ```

    3.  Define the container image:

        ```dockerfile title="Dockerfile"
        --8<-- "examples/java/cloud-run/Dockerfile"
        ```

    #### Deploy using `gcloud`

    Navigate to `your-project-directory` in your terminal.

    ```bash
    gcloud run deploy capital-agent-service \
    --source . \
    --region $GOOGLE_CLOUD_LOCATION \
    --project $GOOGLE_CLOUD_PROJECT \
    --allow-unauthenticated \
    --set-env-vars="GOOGLE_CLOUD_PROJECT=$GOOGLE_CLOUD_PROJECT,GOOGLE_CLOUD_LOCATION=$GOOGLE_CLOUD_LOCATION,GOOGLE_GENAI_USE_ENTERPRISE=$GOOGLE_GENAI_USE_ENTERPRISE"
    # Add any other necessary environment variables your agent might need
    ```

    * `capital-agent-service`: The name you want to give your Cloud Run service.
    * `--source .`: Tells gcloud to build the container image from the Dockerfile in the current directory.
    * `--region`: Specifies the deployment region.
    * `--project`: Specifies the GCP project.
    * `--allow-unauthenticated`: Allows public access to the service. Remove this flag for private services.
    * `--set-env-vars`: Passes necessary environment variables to the running container. Ensure you include all variables required by ADK and your agent, such as API keys if not using Application Default Credentials.

    `gcloud` will build the Docker image, push it to Google Artifact Registry, and deploy it to Cloud Run. Upon completion, it will output the URL of your deployed service.

    For a full list of deployment options, see the [`gcloud run deploy` reference documentation](https://cloud.google.com/sdk/gcloud/reference/run/deploy).

## Test your agent

Once your agent is deployed to Cloud Run, you can interact with it via the deployed UI, if enabled, or directly with its API endpoints using tools like `curl`. You'll need the service URL provided after deployment.

=== "UI Testing"

    ### UI Testing

    If you deployed your agent with the UI enabled:

    *   **adk CLI:** You included the corresponding flag (`--webui` in Go or `--with_ui` in Python or TypeScript) during deployment.
    *   **gcloud CLI:** You set `SERVE_WEB_INTERFACE = True` in your `main.py`.

    You can test your agent by simply navigating to the Cloud Run service URL provided after deployment in your web browser.

    ```bash
    # Example URL format
    # https://your-service-name-abc123xyz.a.run.app
    ```

    The ADK dev UI allows you to interact with your agent, manage sessions, and view execution details directly in the browser.

    To verify your agent is working as intended, you can:

    1. Select your agent from the dropdown menu.
    2. Type a message and verify that you receive an expected response from your agent.

    If you experience any unexpected behavior, check the [Cloud Run](https://console.cloud.google.com/run) console logs.

=== "API Testing (curl)"

    ### API Testing (curl)

    You can interact with the agent's API endpoints using tools like `curl`. This is useful for programmatic interaction or if you deployed without the UI.

    You'll need the service URL provided after deployment and potentially an identity token for authentication if your service isn't set to allow unauthenticated access.

    #### Set the application URL

    Replace the example URL with the actual URL of your deployed Cloud Run service.

    ```bash
    export APP_URL="YOUR_CLOUD_RUN_SERVICE_URL"
    # Example: export APP_URL="https://adk-default-service-name-abc123xyz.a.run.app"
    ```

    #### Get an identity token (if needed)

    If your service requires authentication, for example, you didn't use `--allow-unauthenticated` with `gcloud` or answered 'N' to the prompt with `adk`, obtain an identity token.

    ```bash
    export TOKEN=$(gcloud auth print-identity-token)
    ```

    *If your service allows unauthenticated access, you can omit the `-H "Authorization: Bearer $TOKEN"` header from the `curl` commands below.*

    #### List available apps

    Verify the deployed application name.

    ```bash
    curl -X GET -H "Authorization: Bearer $TOKEN" $APP_URL/list-apps
    ```

    *Adjust the `app_name` in the following commands based on this output if needed. The default is often the agent directory name, for example: `capital_agent`*.

    #### Create or Update a Session

    Initialize or update the state for a specific user and session. Replace `capital_agent` with your actual app name if different. The values `user_123` and `session_abc` are example identifiers; you can replace them with your desired user and session IDs.

    ```bash
    curl -X POST -H "Authorization: Bearer $TOKEN" \
        $APP_URL/apps/capital_agent/users/user_123/sessions/session_abc \
        -H "Content-Type: application/json" \
        -d '{"preferred_language": "English", "visit_count": 5}'
    ```

    #### Run the Agent

    Send a prompt to your agent. Replace `capital_agent` with your app name and adjust the user/session IDs and prompt as needed.

    ```bash
    curl -X POST -H "Authorization: Bearer $TOKEN" \
        $APP_URL/run_sse \
        -H "Content-Type: application/json" \
        -d '{
        "app_name": "capital_agent",
        "user_id": "user_123",
        "session_id": "session_abc",
        "new_message": {
            "role": "user",
            "parts": [{
            "text": "What is the capital of Canada?"
            }]
        },
        "streaming": false
        }'
    ```

    * Set `"streaming": true` if you want to receive Server-Sent Events (SSE).
    * The response will contain the agent's execution events, including the final answer.

---

## Deploy to Google Kubernetes Engine (GKE)

<div class="language-support-tag">
  <span class="lst-supported">Supported in ADK</span>
  <span class="lst-python">Python</span>
  <span class="lst-go">Go</span>
</div>

[GKE](https://cloud.google.com/gke) is the Google Cloud managed Kubernetes
service. It allows you to deploy and manage containerized applications using
Kubernetes.

To deploy your agent you will need to have a Kubernetes cluster running on
GKE. You can create a cluster using the Google Cloud Console or the `gcloud`
command line tool.

The following example shows you how to deploy a simple agent to GKE. The Python agent is a
FastAPI application that uses `Gemini Flash` as the LLM. The Go agent uses the
ADK launcher and a statically-linked binary in a minimal container. You can
use Google Cloud or AI Studio as the LLM provider with the environment
variable `GOOGLE_GENAI_USE_ENTERPRISE`.

## Set environment variables

Set the variables as described in the
[Setup and Installation](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/get-started/installation.md) guide. You will also
need to install the `kubectl` command line tool. You can find instructions to
do so in the
[Google Kubernetes Engine Documentation](https://cloud.google.com/kubernetes-engine/docs/how-to/cluster-access-for-kubectl).

```bash
export GOOGLE_CLOUD_PROJECT=your-project-id # Your GCP project ID
export GOOGLE_CLOUD_LOCATION=us-central1 # Or your preferred location
export GOOGLE_GENAI_USE_ENTERPRISE=true # Set to true if using Agent Platform
export GOOGLE_CLOUD_PROJECT_NUMBER=$(gcloud projects describe \
  --format json $GOOGLE_CLOUD_PROJECT | jq -r ".projectNumber")
```

If you don't have jq installed, you can use the following command to get the
project number:

```bash
gcloud projects describe $GOOGLE_CLOUD_PROJECT
```

And copy the project number from the output.

```bash
export GOOGLE_CLOUD_PROJECT_NUMBER=YOUR_PROJECT_NUMBER
```

## Enable APIs and permissions

* Ensure you have authenticated with Google Cloud (`gcloud auth login` and `gcloud config set project <your-project-id>`).
* Enable the necessary APIs for your project. You can do this using the `gcloud` command line tool.

```bash
gcloud services enable \
    container.googleapis.com \
    artifactregistry.googleapis.com \
    cloudbuild.googleapis.com \
    aiplatform.googleapis.com
```

Grant necessary roles to the default compute engine service account required by
the `gcloud builds submit` command.

```bash
ROLES_TO_ASSIGN=(
    "roles/artifactregistry.writer"
    "roles/storage.objectViewer"
    "roles/logging.viewer"
    "roles/logging.logWriter"
)

for ROLE in "${ROLES_TO_ASSIGN[@]}"; do
    gcloud projects add-iam-policy-binding "${GOOGLE_CLOUD_PROJECT}" \
        --member="serviceAccount:${GOOGLE_CLOUD_PROJECT_NUMBER}-compute@developer.gserviceaccount.com" \
        --role="${ROLE}"
done
```

## Deployment payload {#payload}

When you deploy your ADK agent workflow to the Google Cloud GKE,
the following content is uploaded to the service:

* Your ADK agent code
* Any dependencies declared in your ADK agent code
* ADK API server code version used by your agent

The default deployment *does not* include the ADK web user interface libraries,
unless you specify it as deployment setting, such as the `--with_ui` option for
`adk deploy gke` command.

## Deployment options

You can deploy your agent to GKE either **manually using Kubernetes
manifests** or **automatically using the `adk deploy gke` command**.
Choose the approach that best suits your workflow.

## Option 1: Manual deployment using gcloud and kubectl

### Create a GKE cluster

You can create a GKE cluster using the `gcloud` command line tool. This example
creates an Autopilot cluster named `adk-cluster` in the `us-central1` region.

> [!NOTE] — **If you're creating a GKE Standard cluster**

    Make sure [Workload Identity](https://cloud.google.com/kubernetes-engine/docs/how-to/workload-identity)
    is enabled. Workload Identity is enabled by default in an AutoPilot cluster.

```bash
gcloud container clusters create-auto adk-cluster \
    --location=$GOOGLE_CLOUD_LOCATION \
    --project=$GOOGLE_CLOUD_PROJECT
```

After creating the cluster, you need to connect to it using `kubectl`. This
command configures `kubectl` to use the credentials for your new cluster.

```bash
gcloud container clusters get-credentials adk-cluster \
    --location=$GOOGLE_CLOUD_LOCATION \
    --project=$GOOGLE_CLOUD_PROJECT
```

### Create your agent

Use the `capital_agent` example defined on the [LLM agents](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/agents/llm-agents.md) page as a reference.

=== "Python"

    Organize your project files as follows:

    ```txt
    your-project-directory/
    ├── capital_agent/
    │   ├── __init__.py
    │   └── agent.py       # Your agent code
    ├── main.py            # FastAPI application entry point
    ├── requirements.txt   # Python dependencies
    └── Dockerfile         # Container build instructions
    ```

=== "Go"

    Organize your project files as follows:

    ```txt
    your-project-directory/
    ├── main.go       # Agent code and launcher entry point
    ├── go.mod        # Go module definition
    ├── go.sum        # Go module checksums
    └── Dockerfile    # Container build instructions
    ```

### Code files

=== "Python"

    Create the following files (`main.py`, `requirements.txt`, `Dockerfile`, `capital_agent/agent.py`, `capital_agent/__init__.py`) in the root of `your-project-directory/`.

    1. This is the Capital Agent example inside the `capital_agent` directory

        ```python title="capital_agent/agent.py"
        from google.adk.agents import LlmAgent

        # Define a tool function
        def get_capital_city(country: str) -> str:
          """Retrieves the capital city for a given country."""
          # Replace with actual logic (e.g., API call, database lookup)
          capitals = {"france": "Paris", "japan": "Tokyo", "canada": "Ottawa"}
          return capitals.get(country.lower(), f"Sorry, I don't know the capital of {country}.")

        # Add the tool to the agent
        capital_agent = LlmAgent(
            model="gemini-flash-latest",
            name="capital_agent", #name of your agent
            description="Answers user questions about the capital city of a given country.",
            instruction="""You are an agent that provides the capital city of a country... (previous instruction text)""",
            tools=[get_capital_city] # Provide the function directly
        )

        # ADK will discover the root_agent instance
        root_agent = capital_agent
        ```

        Mark your directory as a python package

        ```python title="capital_agent/__init__.py"

        from . import agent
        ```

    2. This file sets up the FastAPI application using `get_fast_api_app()` from ADK:

        ```python title="main.py"
        import os

        import uvicorn
        from fastapi import FastAPI
        from google.adk.cli.fast_api import get_fast_api_app

        # Get the directory where main.py is located
        AGENT_DIR = os.path.dirname(os.path.abspath(__file__))
        # Example session service URI (e.g., SQLite)
        # Note: Use 'sqlite+aiosqlite' instead of 'sqlite' because DatabaseSessionService requires an async driver
        SESSION_SERVICE_URI = "sqlite+aiosqlite:///./sessions.db"
        # Example allowed origins for CORS
        ALLOWED_ORIGINS = ["http://localhost", "http://localhost:8080", "*"]
        # Set web=True if you intend to serve a web interface, False otherwise
        SERVE_WEB_INTERFACE = True

        # Call the function to get the FastAPI app instance
        # Ensure the agent directory name ('capital_agent') matches your agent folder
        app: FastAPI = get_fast_api_app(
            agents_dir=AGENT_DIR,
            session_service_uri=SESSION_SERVICE_URI,
            allow_origins=ALLOWED_ORIGINS,
            web=SERVE_WEB_INTERFACE,
        )

        if __name__ == "__main__":
            # Use the PORT environment variable provided by Cloud Run, defaulting to 8080
            uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
        ```

        *Note: We specify `agent_dir` to the directory `main.py` is in and use `os.environ.get("PORT", 8080)` for Cloud Run compatibility.*

    3. List the necessary Python packages:

        ```txt title="requirements.txt"
        google-adk
        # Add any other dependencies your agent needs
        ```

    4. Define the container image:

        ```dockerfile title="Dockerfile"
        FROM python:3.13-slim
        WORKDIR /app

        COPY requirements.txt .
        RUN pip install --no-cache-dir -r requirements.txt

        RUN adduser --disabled-password --gecos "" myuser && \
            chown -R myuser:myuser /app

        COPY . .

        USER myuser

        ENV PATH="/home/myuser/.local/bin:$PATH"

        CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port $PORT"]
        ```

=== "Go"

    Create the following files in the root of `your-project-directory/`.

    1. Define the agent and embed the ADK launcher. The launcher handles the `web`,
       `api`, and `webui` subcommands that start the REST API server and web interface:

        ```go title="main.go"
        package main

        import (
            "context"
            "fmt"
            "log"
            "os"
            "strings"

            "google.golang.org/adk/v2/agent"
            "google.golang.org/adk/v2/agent/llmagent"
            "google.golang.org/adk/v2/cmd/launcher"
            "google.golang.org/adk/v2/cmd/launcher/full"
            "google.golang.org/adk/v2/model/gemini"
            "google.golang.org/adk/v2/tool"
            "google.golang.org/adk/v2/tool/functiontool"
            "google.golang.org/genai"
        )

        type getCapitalCityArgs struct {
            Country string `json:"country" jsonschema:"The country to look up."`
        }

        func getCapitalCity(_ agent.Context, args getCapitalCityArgs) (string, error) {
            capitals := map[string]string{
                "france":  "Paris",
                "japan":   "Tokyo",
                "canada":  "Ottawa",
            }
            capital, ok := capitals[strings.ToLower(args.Country)]
            if !ok {
                return "", fmt.Errorf("capital not found for %s", args.Country)
            }
            return capital, nil
        }

        func main() {
            ctx := context.Background()

            model, err := gemini.NewModel(ctx, "gemini-flash-latest", &genai.ClientConfig{
                APIKey: os.Getenv("GOOGLE_API_KEY"),
            })
            if err != nil {
                log.Fatalf("Failed to create model: %v", err)
            }

            capitalTool, err := functiontool.New(
                functiontool.Config{
                    Name:        "get_capital_city",
                    Description: "Retrieves the capital city for a given country.",
                },
                getCapitalCity,
            )
            if err != nil {
                log.Fatalf("Failed to create tool: %v", err)
            }

            capitalAgent, err := llmagent.New(llmagent.Config{
                Name:        "capital_agent",
                Model:       model,
                Description: "Answers questions about capital cities.",
                Instruction: "You are an agent that provides the capital city of a country.",
                Tools:       []tool.Tool{capitalTool},
            })
            if err != nil {
                log.Fatalf("Failed to create agent: %v", err)
            }

            config := &launcher.Config{
                AgentLoader: agent.NewSingleLoader(capitalAgent),
            }

            l := full.NewLauncher()
            if err = l.Execute(ctx, config, os.Args[1:]); err != nil {
                log.Fatalf("Run failed: %v\n\n%s", err, l.CommandLineSyntax())
            }
        }
        ```

        To use Google Cloud instead of AI Studio, set `genai.ClientConfig` to use
        the Google Cloud backend:

        ```go
        model, err := gemini.NewModel(ctx, "gemini-flash-latest", &genai.ClientConfig{
            Backend:  genai.BackendVertexAI,
            Project:  os.Getenv("GOOGLE_CLOUD_PROJECT"),
            Location: os.Getenv("GOOGLE_CLOUD_LOCATION"),
        })
        ```

    2. Define the container image. Go compiles to a self-contained static binary,
       so the container uses a minimal distroless base image — no runtime
       dependencies or package manager required:

        ```dockerfile title="Dockerfile"
        # Stage 1: Build the Go binary
        FROM golang:1.26 AS builder
        WORKDIR /app

        COPY go.mod go.sum ./
        RUN go mod download

        COPY . .
        # Compile a statically linked Linux/amd64 binary
        RUN CGO_ENABLED=0 GOOS=linux GOARCH=amd64 \
            go build -ldflags="-s -w" -o capital_agent .

        # Stage 2: Copy the binary into a minimal runtime image
        FROM gcr.io/distroless/static-debian12
        COPY --from=builder /app/capital_agent /app/capital_agent
        EXPOSE 8080

        # Start the API server and web UI
        CMD ["/app/capital_agent", "web", "-host", "0.0.0.0", "-port", "8080", "api", "webui"]
        ```

> [!NOTE]
    The `-host 0.0.0.0` flag makes the server listen on all network
    interfaces so that the Kubernetes Service can reach it. In ADK Go
    v2.5.0 and higher, the web launcher listens only on `127.0.0.1` by
    default. ADK Go v2.0.0 through v2.4.0 listen on all interfaces and don't
    accept the `-host` flag, so remove it if you use one of those versions.

    **Security:** The ADK web interface served by the `webui` sublauncher
    is intended for development, not for public production endpoints.

### Build the container image

You need to create a Google Artifact Registry repository to store your
container images. You can do this using the `gcloud` command line tool.

```bash
gcloud artifacts repositories create adk-repo \
    --repository-format=docker \
    --location=$GOOGLE_CLOUD_LOCATION \
    --description="ADK repository"
```

Build the container image and push it to Artifact Registry:

=== "Python"

    Use Cloud Build to build and push the image directly from your source directory:

    ```bash
    gcloud builds submit \
        --tag $GOOGLE_CLOUD_LOCATION-docker.pkg.dev/$GOOGLE_CLOUD_PROJECT/adk-repo/adk-agent:latest \
        --project=$GOOGLE_CLOUD_PROJECT \
        .
    ```

=== "Go"

    The multi-stage Dockerfile handles compilation inside the builder stage, so you
    can use Cloud Build without needing a local Go toolchain:

    ```bash
    gcloud builds submit \
        --tag $GOOGLE_CLOUD_LOCATION-docker.pkg.dev/$GOOGLE_CLOUD_PROJECT/adk-repo/adk-agent:latest \
        --project=$GOOGLE_CLOUD_PROJECT \
        .
    ```

    Alternatively, compile the binary locally and build a smaller image without
    the multi-stage Dockerfile — useful if you already have Go installed:

    ```bash
    # Cross-compile for linux/amd64
    CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -ldflags="-s -w" -o capital_agent .

    # Build and push the image
    docker build -t $GOOGLE_CLOUD_LOCATION-docker.pkg.dev/$GOOGLE_CLOUD_PROJECT/adk-repo/adk-agent:latest .
    docker push $GOOGLE_CLOUD_LOCATION-docker.pkg.dev/$GOOGLE_CLOUD_PROJECT/adk-repo/adk-agent:latest
    ```

Verify the image is built and pushed to the Artifact Registry:

```bash
gcloud artifacts docker images list \
  $GOOGLE_CLOUD_LOCATION-docker.pkg.dev/$GOOGLE_CLOUD_PROJECT/adk-repo \
  --project=$GOOGLE_CLOUD_PROJECT
```

### Configure Kubernetes service account for Google Cloud

If your agent uses Google Cloud, you need to create a Kubernetes service
account with the necessary permissions. This example creates a service account
named `adk-agent-sa` and binds it to the `Agent Platform User` role.

> [!NOTE] — **Skip if using AI Studio**

    If you are using AI Studio and accessing the model with an API key you can skip this step.

```bash
kubectl create serviceaccount adk-agent-sa
```

```bash
PROJECT_ID=${GOOGLE_CLOUD_PROJECT}
PROJECT_NUM=${GOOGLE_CLOUD_PROJECT_NUMBER}
IAM_URL="principal://[iam.googleapis.com/projects/$](https://iam.googleapis.com/projects/$){PROJECT_NUM}"
WIP="locations/global/workloadIdentityPools/${PROJECT_ID}.svc.id.goog"
SA="subject/ns/default/sa/adk-agent-sa"

gcloud projects add-iam-policy-binding projects/${PROJECT_ID} \
    --role=roles/aiplatform.user \
    --member="${IAM_URL}/${WIP}/${SA}" \
    --condition=None
```

### Create the Kubernetes manifest files

Create a Kubernetes deployment manifest file named `deployment.yaml` in your
project directory. This file defines how to deploy your application on GKE.

```yaml title="deployment.yaml"
cat <<  EOF > deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: adk-agent
spec:
  replicas: 1
  selector:
    matchLabels:
      app: adk-agent
  template:
    metadata:
      labels:
        app: adk-agent
    spec:
      serviceAccount: adk-agent-sa
      containers:
      - name: adk-agent
        imagePullPolicy: Always
        image: $GOOGLE_CLOUD_LOCATION-docker.pkg.dev/$GOOGLE_CLOUD_PROJECT/adk-repo/adk-agent:latest
        resources:
          limits:
            memory: "128Mi"
            cpu: "500m"
            ephemeral-storage: "128Mi"
          requests:
            memory: "128Mi"
            cpu: "500m"
            ephemeral-storage: "128Mi"
        ports:
        - containerPort: 8080
        env:
          - name: PORT
            value: "8080"
          - name: GOOGLE_CLOUD_PROJECT
            value: $GOOGLE_CLOUD_PROJECT
          - name: GOOGLE_CLOUD_LOCATION
            value: $GOOGLE_CLOUD_LOCATION
          - name: GOOGLE_GENAI_USE_ENTERPRISE
            value: "$GOOGLE_GENAI_USE_ENTERPRISE"
          # If using AI Studio, set GOOGLE_GENAI_USE_ENTERPRISE to false and set the following:
          # - name: GOOGLE_API_KEY
          #   value: $GOOGLE_API_KEY
          # Add any other necessary environment variables your agent might need
---
apiVersion: v1
kind: Service
metadata:
  name: adk-agent
spec:
  type: LoadBalancer
  ports:
    - port: 80
      targetPort: 8080
  selector:
    app: adk-agent
EOF
```

### Deploy the Application

Deploy the application using the `kubectl` command line tool. This command
applies the deployment and service manifest files to your GKE cluster.

```bash
kubectl apply -f deployment.yaml
```

After a few moments, you can check the status of your deployment using:

```bash
kubectl get pods -l=app=adk-agent
```

This command lists the pods associated with your deployment. You should see a
pod with a status of `Running`.

Once the pod is running, you can check the status of the service using:

```bash
kubectl get service adk-agent
```

If the output shows a `External IP`, it means your service is accessible from
the internet. It may take a few minutes for the external IP to be assigned.
You can get the external IP address of your service using:

```bash
kubectl get svc adk-agent -o=jsonpath='{.status.loadBalancer.ingress[0].ip}'
```

## Option 2: Automated Deployment using `adk deploy gke`

> [!NOTE] — **Python only**

    The `adk deploy gke` command is available for Python only. Go does not have
    an equivalent CLI command. Go agents must be deployed using the manual
    approach described in [Option 1](#option-1-manual-deployment-using-gcloud-and-kubectl).

ADK provides a CLI command to streamline GKE deployment. This avoids the need
to manually build images, write Kubernetes manifests, or push to Artifact
Registry.

#### Prerequisites

Before you begin, ensure you have the following set up:

1. **A running GKE cluster:** You need an active Kubernetes cluster on Google Cloud.

2. **Required CLIs:**
    * **`gcloud` CLI:** The Google Cloud CLI must be installed, authenticated, and configured to use your target project. Run `gcloud auth login` and `gcloud config set project [YOUR_PROJECT_ID]`.
    * **kubectl:** The Kubernetes CLI must be installed to deploy the application to your cluster.

3. **Enabled Google Cloud APIs:** Make sure the following APIs are enabled in your Google Cloud project:
    * Kubernetes Engine API (`container.googleapis.com`)
    * Cloud Build API (`cloudbuild.googleapis.com`)
    * Container Registry API (`containerregistry.googleapis.com`)

4. **Required IAM Permissions:** The user or Compute Engine default service account running the command needs, at a minimum, the following roles:

   * **Kubernetes Engine Developer** (`roles/container.developer`): To interact with the GKE cluster.

   * **Storage Object Viewer** (`roles/storage.objectViewer`): To allow Cloud Build to download the source code from the Cloud Storage bucket where gcloud builds submit uploads it.

   * **Artifact Registry Create on Push Writer** (`roles/artifactregistry.createOnPushWriter`): To allow Cloud Build to push the built container image to Artifact Registry. This role also permits the on-the-fly creation of the special gcr.io repository within Artifact Registry if needed on the first push.

   * **Logs Writer**  (`roles/logging.logWriter`): To allow Cloud Build to write build logs to Cloud Logging.

### Configure Workload Identity for Google Cloud

If your agent uses Google Cloud, the workload running in your cluster needs permission to call the Gemini platform API. Unlike the manual path, `adk deploy gke` generates a manifest that uses the `default` Kubernetes service account in the `default` namespace. Grant the `Agent Platform User` role to that service account through Workload Identity so the agent can access models such as Gemini.

> [!TIP] — **Skip if using AI Studio**

    If you are using AI Studio and accessing the model with an API key you can skip this step.

```bash
gcloud projects add-iam-policy-binding projects/${GOOGLE_CLOUD_PROJECT} \
    --role=roles/aiplatform.user \
    --member=principal://iam.googleapis.com/projects/${GOOGLE_CLOUD_PROJECT_NUMBER}/locations/global/workloadIdentityPools/${GOOGLE_CLOUD_PROJECT}.svc.id.goog/subject/ns/default/sa/default \
    --condition=None
```

If you are using a Google Cloud project and skip this step, the agent's pods
start successfully, but requests to the model fail with a
`403 PERMISSION_DENIED` error when verifying your deployment.

### The `deploy gke` Command

The command takes the path to your agent and parameters specifying the target GKE cluster.

#### Syntax

```bash
adk deploy gke [OPTIONS] AGENT_PATH
```

### Arguments & options

| Argument    | Description | Required |
| -------- | ------- | ------  |
| AGENT_PATH  | The local file path to your agent's root directory.    |Yes |
| --project | The Google Cloud Project ID where your GKE cluster is located.     | Yes |
| --cluster_name   | The name of your GKE cluster.    | Yes |
| --region    | The Google Cloud region of your cluster (e.g., us-central1).    | Yes |
| --service_type | The type of Kubernetes service to create. Accepts `ClusterIP` (default) or `LoadBalancer`. | No |
| --with_ui   | Deploys both the agent's back-end API and a companion front-end user interface.    | No |
| --log_level   | Sets the logging level for the deployment process. Options: debug, info, warning, error, critical.     | No |

### How it works
When you run the `adk deploy gke` command, the ADK performs the following steps automatically:

* **Containerization:** It builds a Docker container image from your agent's source code.
* **Image Push:** It tags the container image and pushes it to your project's Artifact Registry.
* **Manifest Generation:** It dynamically generates the necessary Kubernetes manifest files (a `Deployment` and a `Service`).
* **Cluster Deployment:** It applies these manifests to your specified GKE cluster, which triggers the following:

The `Deployment` instructs GKE to pull the container image from Artifact Registry and run it in one or more Pods.

The `Service` creates a stable network endpoint for your agent. It defaults to
a `ClusterIP` service, which is only accessible within the cluster. To expose
your agent to the internet with a public IP address, you must specify
`--service_type=LoadBalancer`.

### Example of use
Here is a practical example of deploying an agent located at `~/agents/multi_tool_agent/` to a GKE cluster named test.

```bash
adk deploy gke \
    --project myproject \
    --cluster_name test \
    --region us-central1 \
    --with_ui \
    --log_level info \
    ~/agents/multi_tool_agent/
```

### Verify your deployment
If you used `adk deploy gke`, verify the deployment using `kubectl`:

* **Check the Pods:** Ensure your agent's pods are in the Running state.

```bash
kubectl get pods
```

You should see output like `adk-default-service-name-xxxx-xxxx ... 1/1 Running` in the default namespace.

* **Find the External IP:** Get the public IP address for your agent's service.

```bash
kubectl get service
```

By default, the service type is `ClusterIP`, and `EXTERNAL-IP` is `<none>`.

```bash
NAME                       TYPE        CLUSTER-IP      EXTERNAL-IP   PORT(S)   AGE
adk-default-service-name   ClusterIP   10.12.1.2       <none>        80/TCP    2m
```

To test your agent, you can use port-forwarding:

```bash
kubectl port-forward svc/adk-default-service-name 8080:80
```

You can then access your agent at `http://localhost:8080`.

If you deployed with `--service_type=LoadBalancer`, it may take a few minutes for an external IP to be assigned.
Once the `EXTERNAL-IP` is available, you can navigate to it to interact with your agent.
*[Upstream diagram reference: alt text]*

## Test your agent

Once your agent is deployed to GKE, you can interact with it via the deployed
UI (if enabled) or directly with its API endpoints using tools like `curl`.
You'll need the service URL provided after deployment.

=== "UI Testing"

    ### UI Testing

    If you deployed your agent with the UI enabled:

    You can test your agent by simply navigating to the Kubernetes service URL in your web browser.

    The ADK dev UI allows you to interact with your agent, manage sessions, and view execution details directly in the browser.

    To verify your agent is working as intended, you can:

    1. Select your agent from the dropdown menu.
    2. Type a message and verify that you receive an expected response from your agent.

    If you experience any unexpected behavior, check the pod logs for your agent using:

    ```bash
    kubectl logs -l app=adk-agent
    ```

=== "API Testing (curl)"

    ### API Testing (curl)

    You can interact with the agent's API endpoints using tools like `curl`. This is useful for programmatic interaction or if you deployed without the UI.

    #### Set the application URL

    ```bash
    export APP_URL=$(kubectl get service adk-agent -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
    ```

> [!NOTE] — **Go: API path prefix**
        The Go ADK server serves all REST endpoints under the `/api` path prefix
        by default. Prepend `/api` to every path in the examples below when
        testing a Go deployment. For example:

        | Python | Go |
        |---|---|
        | `$APP_URL/list-apps` | `$APP_URL/api/list-apps` |
        | `$APP_URL/apps/…` | `$APP_URL/api/apps/…` |
        | `$APP_URL/run_sse` | `$APP_URL/api/run_sse` |

        The prefix can be changed at startup with `-path_prefix` on the `api`
        subcommand. For example, `CMD ["/app/capital_agent", "web", "-host", "0.0.0.0", "-port", "8080", "api", "-path_prefix", ""]`
        removes the prefix entirely.

    #### List available apps

    Verify the deployed application name.

    ```bash
    curl -X GET $APP_URL/list-apps
    ```

    *(Adjust the `app_name` in the following commands based on this output if needed. The default is often the agent directory name, e.g., `capital_agent`)*.

    #### Create or Update a Session

    Initialize or update the state for a specific user and session. Replace `capital_agent` with your actual app name if different.

    ```bash
    curl -X POST \
        $APP_URL/apps/capital_agent/users/user_123/sessions/session_abc \
        -H "Content-Type: application/json" \
        -d '{"preferred_language": "English", "visit_count": 5}'
    ```

    #### Run the Agent

    Send a prompt to your agent. Replace `capital_agent` with your app name and adjust the user/session IDs and prompt as needed.

> [!NOTE] — **Go: JSON field names are camelCase**
        The Python ADK REST API uses `snake_case` field names in the JSON request
        body (e.g. `app_name`, `user_id`, `new_message`). The Go ADK REST API
        uses `camelCase` (e.g. `appName`, `userId`, `newMessage`). Use the
        correct format for your deployment language.

    === "Python"

        ```bash
        curl -X POST $APP_URL/run_sse \
            -H "Content-Type: application/json" \
            -d '{
            "app_name": "capital_agent",
            "user_id": "user_123",
            "session_id": "session_abc",
            "new_message": {
                "role": "user",
                "parts": [{
                "text": "What is the capital of Canada?"
                }]
            },
            "streaming": false
            }'
        ```

    === "Go"

        ```bash
        curl -X POST $APP_URL/api/run_sse \
            -H "Content-Type: application/json" \
            -d '{
            "appName": "capital_agent",
            "userId": "user_123",
            "sessionId": "session_abc",
            "newMessage": {
                "role": "user",
                "parts": [{
                "text": "What is the capital of Canada?"
                }]
            },
            "streaming": false
            }'
        ```

    * Set `"streaming": true` if you want to receive Server-Sent Events (SSE).
    * The response will contain the agent's execution events, including the final answer.

## Troubleshooting

These are some common issues you might encounter when deploying your agent to GKE:

### 403 Permission Denied for Gemini's models

This usually means that the Kubernetes service account does not have the
necessary permission to access the Gemini platform API. Ensure that you have
created the service account and bound it to the `Agent Platform User` role as
described in the [Configure Kubernetes Service Account for Google Cloud](#configure-kubernetes-service-account-for-google-cloud) section.
If you deployed with `adk deploy gke`, bind the `default` service account
instead, as described in the [Configure Workload Identity for Google Cloud](#configure-workload-identity-for-google-cloud) section. If you
are using AI Studio, ensure that you have set the `GOOGLE_API_KEY` environment
variable in the deployment manifest and it is valid.

### 404 or Not Found response

This usually means there is an error in your request. Check the application logs to diagnose the problem.

```bash

export POD_NAME=$(kubectl get pod -l app=adk-agent -o jsonpath='{.items[0].metadata.name}')
kubectl logs $POD_NAME
```

### Attempt to write a readonly database

> [!NOTE] — **Python only**
    This error applies to Python deployments that use SQLite for session storage.
    Go deployments use an in-memory session service by default and are not
    affected by this issue.

You might see there is no session id created in the UI and the agent does not
respond to any messages. This is usually caused by the SQLite database being
read-only. This can happen if you run the agent locally and then create the
container image which copies the SQLite database into the container. The
database is then read-only in the container.

```bash
sqlalchemy.exc.OperationalError: (sqlite3.OperationalError) attempt to write a readonly database
[SQL: UPDATE app_states SET state=?, update_time=CURRENT_TIMESTAMP WHERE app_states.app_name = ?]
```

To fix this issue, you can either:

Delete the SQLite database file from your local machine before building the
container image. This will create a new SQLite database when the container is
started.

```bash
rm -f sessions.db
```

or (recommended) you can add a `.dockerignore` file to your project directory
to exclude the SQLite database from being copied into the container image.

```txt title=".dockerignore"
sessions.db
```

Build the container image and deploy the application again.

### Insufficient Permission to Stream Logs `ERROR: (gcloud.builds.submit)`

This error can occur when you don't have sufficient permissions to stream build
logs, or your VPC-SC security policy restricts access to the default logs
bucket. To check the progress of the build, follow the link provided in the error
message or navigate to the Cloud Build page in the Google Cloud Console.

You can also verify the image was built and pushed to the Artifact Registry
using the command under the
[Build the container image](#build-the-container-image) section.

### Gemini models not supported in Live Api

When using the ADK Dev UI for your deployed agent, text-based chat works, but
voice (e.g., clicking the microphone button) fail. You might see a
`websockets.exceptions.ConnectionClosedError` in the pod logs indicating that
your model is "not supported in the live api".

This error occurs because the agent is configured with a model (like
`gemini-flash-latest` in the example) that does not support the Gemini Live
API. The Live API is required for real-time, bidirectional streaming of audio
and video.

## Cleanup

To delete the GKE cluster and all associated resources, run:

```bash
gcloud container clusters delete adk-cluster \
    --location=$GOOGLE_CLOUD_LOCATION \
    --project=$GOOGLE_CLOUD_PROJECT
```

To delete the Artifact Registry repository, run:

```bash
gcloud artifacts repositories delete adk-repo \
    --location=$GOOGLE_CLOUD_LOCATION \
    --project=$GOOGLE_CLOUD_PROJECT
```

You can also delete the project if you no longer need it. This will delete all
resources associated with the project, including the GKE cluster, Artifact
Registry repository, and any other resources you created.

```bash
gcloud projects delete $GOOGLE_CLOUD_PROJECT
```

---

## Agent Runtime Environment for ADK

<div class="language-support-tag">
  <span class="lst-supported">Supported in ADK</span><span class="lst-python">Python v2.13.0</span><span class="lst-preview">Experimental</span>
</div>

The Agent Runtime Environment integration (`google.adk.integrations.vmaas`)
connects your Agent Development Kit (ADK) agent to managed sandboxes hosted in
[Agent Runtime](https://cloud.google.com/vertex-ai/generative-ai/docs/agent-engine/overview)
on Google Cloud.
You can use this integration to give an agent either a persistent remote Linux
shell workspace or a remote Chromium browser without running untrusted code or
browser automation on your local machine. See [Limitations](#limitations) for
per-user isolation guidance.

The module provides two sandbox backends and a low-level client. Choose the
option that matches your agent task:

| Task | Class | Pair with |
| :--- | :--- | :--- |
| Run shell commands and manage files in a persistent Linux container | `AgentEngineEnvironment` | [Environment Toolset](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/integrations/environment-toolset/) (`EnvironmentToolset`) |
| Automate a hosted Chromium browser with clicks, typing, and screenshots | `AgentEngineSandboxComputer` | [Computer Use](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/integrations/computer-use/) (`ComputerUseToolset`) |
| Send raw Chrome DevTools Protocol (CDP) commands to a browser sandbox | `SandboxClient` | Custom client code using the Gemini platform SDK |

If you only need inline execution of model-generated code blocks rather than
shell tools or remote browser automation, use the
[Agent Runtime Code Execution tool](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/integrations/code-exec-agent-runtime/)
(`AgentEngineSandboxCodeExecutor`) instead.

> [!NOTE] — **Experimental and Preview**

    The `AgentEngineEnvironment` class is an experimental release gated by the
    `AGENT_ENGINE_SANDBOX_ENVIRONMENT` feature flag, which is enabled by
    default. The `ComputerUseToolset` and Gemini Computer Use models are also in
    Preview. These features have limitations. Do not use them in production. See
    the Google Cloud [launch stage descriptions](https://cloud.google.com/products#product-launch-stages).

## Use cases

- **Isolated shell and script execution**: Run agent-generated scripts, builds,
  and file operations inside a managed Linux sandbox container in your Google
  Cloud project instead of on your local host.
- **Persistent workspaces across pauses**: Keep files between turns and pause
  the sandbox when idle to stop active compute usage while preserving the
  filesystem for the next run.
- **Hosted browser automation**: Automate multi-step web workflows inside a
  managed remote browser with per-session auto-created sandboxes and automatic
  access token refresh.

## Prerequisites

- Python 3.11 or later with ADK Python `v2.13.0` or later installed for
  `AgentEngineEnvironment`, or `v2.15.0` or later to pickle an environment
  after use.
- A Google Cloud project with the Gemini platform API
  (`aiplatform.googleapis.com`) enabled.
- Authentication configured with
  [Application Default Credentials](https://cloud.google.com/docs/authentication/provide-credentials-adc)
  (`gcloud auth application-default login`) or a service account that has
  permissions to create and manage Agent Runtime resources and sandboxes, such
  as `roles/aiplatform.user`. See
  [Connect to Google Cloud](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/get-started/google-cloud/).
- For `AgentEngineSandboxComputer`: a service account with the
  `roles/iam.serviceAccountTokenCreator` role (scoped to that service account
  rather than the entire project) to generate sandbox access tokens,
  and a Gemini model that supports [Computer Use](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/integrations/computer-use/).

## Installation

Install ADK with the `gcp` extra, which installs the Gemini platform SDK
(`google-cloud-agentplatform[agent_engines]`):

```bash
pip install "google-adk[gcp]"
```

## Use with agent

Choose `AgentEngineEnvironment` with `EnvironmentToolset` for shell and file
workflows, or `AgentEngineSandboxComputer` with `ComputerUseToolset` for remote
browser automation.

### Shell workspace with `AgentEngineEnvironment`

Create an `AgentEngineEnvironment` and pass it to `EnvironmentToolset`. The
toolset initializes the sandbox lazily on the first tool call.

```python
from google.adk.agents import Agent
from google.adk.integrations.vmaas import AgentEngineEnvironment
from google.adk.tools.environment import EnvironmentToolset

environment = AgentEngineEnvironment(
    project_id="my-project",
    location="us-central1",
    agent_engine_name=(
        "projects/my-project/locations/us-central1/reasoningEngines/1234"
    ),
)

root_agent = Agent(
    model="gemini-flash-latest",
    name="sandbox_worker",
    description="An agent that runs code in a remote sandbox.",
    instruction=(
        "You have a Linux sandbox with a persistent filesystem. Use it to "
        "write files, run scripts, and verify outputs."
    ),
    tools=[EnvironmentToolset(environment=environment)],
)
```

Passing `agent_engine_name` is optional, but pass it for any agent that starts
more than once. Sandbox templates belong to an Agent Runtime resource, so
reusing one `agent_engine_name` lets subsequent runs reuse the existing shell
template instead of waiting to create a new template.

For a complete runnable agent, see the
[AgentEngineEnvironment sample](https://github.com/google/adk-python/tree/main/contributing/samples/environment_and_skills/agent_engine_environment).

### Remote browser with `AgentEngineSandboxComputer`

Create an `AgentEngineSandboxComputer` and pass it to `ComputerUseToolset`. Each
agent session gets its own remote browser sandbox, or you can attach to an
existing sandbox with `sandbox_name`.

```python
from google.adk.agents import Agent
from google.adk.integrations.vmaas import AgentEngineSandboxComputer
from google.adk.tools.computer_use.computer_use_toolset import ComputerUseToolset

computer = AgentEngineSandboxComputer(
    project_id="my-project",
    location="us-central1",
    service_account_email="sa@my-project.iam.gserviceaccount.com",
)

root_agent = Agent(
    model="gemini-2.5-computer-use-preview-10-2025",
    name="sandbox_browser_agent",
    description="An agent that operates a remote browser in an Agent Runtime sandbox.",
    instruction="Use the browser tools to navigate web pages and complete user tasks.",
    tools=[ComputerUseToolset(computer=computer)],
)
```

For supported Computer Use models and browser tool details, see
[Computer Use](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/integrations/computer-use/) and the
[AgentEngineSandboxComputer sample](https://github.com/google/adk-python/tree/main/contributing/samples/integrations/sandbox_computer_use).

## Available tools

This integration provides sandbox backends rather than standalone tools:

- Pair `AgentEngineEnvironment` with
  [Environment Toolset](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/integrations/environment-toolset/#file-operations) to
  expose `Execute`, `ReadFile`, `WriteFile`, and `EditFile` in the remote
  sandbox.
- Pair `AgentEngineSandboxComputer` with [Computer Use](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/integrations/computer-use/)
  (`ComputerUseToolset`) to expose hosted Chromium browser automation tools,
  including navigation, clicking, typing, scrolling, waiting, searching, and
  screenshots.

## How it works

Understanding how ADK provisions templates, pauses sandboxes, and scopes
sessions helps you avoid cold-start delays and unexpected state loss.

### Shell sandbox lifecycle (`AgentEngineEnvironment`)

1. **Template reuse**: Agent Runtime creates each shell sandbox from a shell
   sandbox template under an Agent Runtime resource. On first use, ADK searches
   the configured Agent Runtime for an active ADK shell template and creates one
   only if none exists. Creating a new template takes significantly longer,
   often several minutes, than creating a sandbox from an existing template.
2. **Lazy creation**: Calling `initialize()` creates one sandbox for the
   environment instance. The `EnvironmentToolset` calls `initialize()` on the
   first tool call, so an agent that never invokes an environment tool creates
   no sandbox.
3. **Pause and automatic resume**: Calling `close()` pauses the sandbox instead
   of deleting it, keeping its files while stopping active compute usage. When
   `Runner.close()` shuts down the toolset, it closes the environment and pauses
   the sandbox. The next `initialize()` call resumes the paused sandbox. If a
   command arrives while another process or the service has paused the sandbox,
   ADK waits until the sandbox resumes and retries the command automatically.
4. **Timeouts and working directory**: The `EnvironmentToolset` sets a 30-second
   timeout on `Execute` commands. When you call
   `AgentEngineEnvironment.execute()` directly, ADK caps explicit timeouts at
   570 seconds to stay below the sandbox service's upper limit and defers to the
   service default when you do not specify a timeout. Relative file paths
   resolve against `/workspace`, which `working_dir` returns, and in ADK Python
   `v2.16.0` or later, relative or `/workspace`-prefixed paths that escape
   `/workspace` with `..` raise `ValueError` (explicit absolute paths outside
   `/workspace` and shell commands run via `Execute` can still access other
   paths inside the sandbox container).

### Browser sandbox lifecycle (`AgentEngineSandboxComputer`)

The `ComputerUseToolset` calls `prepare(tool_context)` before each browser
action and serializes concurrent calls on the computer instance. Each session,
keyed by app name, user ID, and session ID, receives its own browser sandbox,
unless you pass an explicit `sandbox_name` to attach to a pre-existing sandbox.
Calling `close()` is a no-op and leaves sandbox cleanup to the service's time to
live (TTL), so browser state can survive restarts within the TTL window without
pausing the sandbox.

## Advanced usage

### Continue shell work in a later process

After `initialize()` runs, `environment.sandbox_name` holds the resource name of
the sandbox. Save that name and pass it to a later process with `sandbox_name`
to resume the same sandbox and keep its files.

```python
from google.adk.integrations.vmaas import AgentEngineEnvironment


async def run_and_remember(store: dict[str, str]) -> None:
    environment = AgentEngineEnvironment(
        project_id="my-project",
        sandbox_name=store.get("sandbox_name"),
    )
    await environment.initialize()
    await environment.write_file("notes.txt", "step one done")
    if environment.sandbox_name is not None:
        store["sandbox_name"] = environment.sandbox_name
    await environment.close()
```

An environment never silently replaces a sandbox you explicitly named with
`sandbox_name`. If that sandbox has expired or been deleted, `initialize()`
raises `RuntimeError` so your application can detect the lost state and create a
fresh sandbox if appropriate.

### Direct CDP access with `SandboxClient`

For custom browser automation outside `ComputerUseToolset`, import
`SandboxClient` from `google.adk.integrations.vmaas` and instantiate
`SandboxClient(vertexai_client, sandbox, access_token)` directly to send
browser helper calls or raw Chrome DevTools Protocol (CDP) requests. Pass a
Gemini platform SDK `SandboxEnvironment` object for `sandbox` rather than a
string resource name. See the
[`google.adk.integrations.vmaas` API reference](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/api-reference/python/google-adk.html#module-google.adk.integrations.vmaas)
for available methods.

## Configuration

### `AgentEngineEnvironment` options

Configure `AgentEngineEnvironment` with the following keyword-only parameters:

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `project_id` | `str \| None` | `None` | Google Cloud project ID for the Agent Runtime and sandbox. Defaults to your Application Default Credentials project. |
| `location` | `str` | `"us-central1"` | Google Cloud region where Agent Runtime sandboxes are available. |
| `agent_engine_name` | `str \| None` | `None` | Full Agent Runtime resource name (`projects/{project}/locations/{location}/reasoningEngines/{id}`) to own the template and sandbox. If `None`, ADK creates a new Agent Runtime on first use. |
| `sandbox_name` | `str \| None` | `None` | Existing shell sandbox resource name (`projects/{project}/locations/{location}/reasoningEngines/{id}/sandboxEnvironments/{id}`) to attach to instead of creating one. |
| `sandbox_template_name` | `str \| None` | `None` | Shell sandbox template resource name (`projects/{project}/locations/{location}/reasoningEngines/{id}/sandboxEnvironmentTemplates/{id}`) to create the sandbox from. The template's parent Agent Runtime takes precedence over `agent_engine_name`. |
| `sandbox_ttl_seconds` | `int \| None` | `None` | Time to live in seconds for a created sandbox, including paused time. Uses the service default when `None`. |
| `vertexai_client` | `agentplatform.Client \| None` | `None` | Preconfigured Gemini platform client to reuse across environments. ADK creates a client lazily from `project_id` and `location` when `None`. |

Passing a custom `vertexai_client` prevents `AgentEngineEnvironment` from being
pickled, such as when deploying an agent. Pass `project_id` and `location`
instead if you need a serializable environment.

### `AgentEngineSandboxComputer` options

Configure `AgentEngineSandboxComputer` with the following keyword-only
parameters:

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `project_id` | `str \| None` | `None` | Google Cloud project ID. Defaults to your Application Default Credentials project. |
| `location` | `str` | `"us-central1"` | Google Cloud region for the Agent Runtime and sandbox. |
| `service_account_email` | `str \| None` | `None` | Service account email with `roles/iam.serviceAccountTokenCreator` (scoped to that service account rather than the entire project) used to generate sandbox access tokens. Falls back to the Application Default Credentials service account when `None`. |
| `sandbox_name` | `str \| None` | `None` | Existing Computer Use sandbox resource name for bring-your-own-sandbox (BYOS) mode. When set, attaches directly and ignores `sandbox_template_name` and `sandbox_snapshot_name`. |
| `sandbox_template_name` | `str \| None` | `None` | Sandbox template resource name (`projects/{project}/locations/{location}/reasoningEngines/{id}/sandboxEnvironmentTemplates/{id}`) for creating new browser sandboxes. Extracts the parent Agent Runtime automatically and takes precedence over `sandbox_snapshot_name`. |
| `sandbox_snapshot_name` | `str \| None` | `None` | Sandbox snapshot resource name (`projects/{project}/locations/{location}/reasoningEngines/{id}/sandboxEnvironmentSnapshots/{id}`) for restoring saved browser sandbox state. Extracts the parent Agent Runtime automatically. |
| `sandbox_ttl_seconds` | `int` | `3600` | Configured TTL value stored on the instance in seconds. As of ADK Python `v2.16.0`, `AgentEngineSandboxComputer` does not forward this parameter during sandbox creation, so the service default TTL applies. |
| `search_engine_url` | `str` | `"https://www.google.com"` | URL opened when the agent invokes the `search` tool. |
| `vertexai_client` | `agentplatform.Client \| None` | `None` | Preconfigured Gemini platform client. ADK creates a client lazily from `project_id` and `location` when `None`. |

## Limitations

- **Shared shell sandbox per environment instance**: Each
  `AgentEngineEnvironment` instance owns a single sandbox, so all sessions using
  that instance share the same filesystem. Create a separate environment
  instance per user or session when files must stay isolated.
- **File size and output limits**: The `write_file()` method rejects files
  larger than 64 MiB with `ValueError`. The sandbox service rejects command
  responses larger than about 2 MB, so redirect large command output to a file.
- **Cold-start latency**: The first command sent to a new or resumed shell
  sandbox incurs additional delay while routing initializes; subsequent
  commands avoid this initialization overhead.
- **TTL applies while paused**: A paused shell sandbox still counts toward its
  time to live. If an environment-owned sandbox expires while paused, the next
  `initialize()` call logs a warning and creates a new empty sandbox.
- **No outbound internet in default shell sandboxes**: The default shell sandbox
  has no internet access, so scripts cannot download external data or install
  packages from public registries at runtime.
- **Computer Use sandbox constraints**: The `AgentEngineSandboxComputer` screen
  size is fixed at `1280x720`, and its in-memory session-to-sandbox mapping
  remembers up to 1,024 sessions per server process. In a multi-instance
  deployment, another server instance creates a separate sandbox for the same
  session. Always drive `AgentEngineSandboxComputer` through
  `ComputerUseToolset` so `prepare()` binds the session before each tool call.
  If you set `sandbox_name` (BYOS mode), all sessions using that instance share
  the same browser state (such as cookies and logged-in sessions), so avoid
  sharing a fixed `sandbox_name` across untrusted or separate users.

## Additional resources

- [Environment Toolsets for ADK](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/integrations/environment-toolset/)
- [Gemini API Computer Use tool for ADK](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/integrations/computer-use/)
- [Agent Runtime Code Execution tool for ADK](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/integrations/code-exec-agent-runtime/)
- [Agent Runtime overview](https://cloud.google.com/vertex-ai/generative-ai/docs/agent-engine/overview)
- [Agent Runtime Code Execution overview](https://cloud.google.com/vertex-ai/generative-ai/docs/agent-engine/code-execution/overview)
- [ADK Python `google.adk.integrations.vmaas` API reference](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/api-reference/python/google-adk.html#module-google.adk.integrations.vmaas)
- [AgentEngineEnvironment sample agent (Python)](https://github.com/google/adk-python/tree/main/contributing/samples/environment_and_skills/agent_engine_environment)
- [AgentEngineSandboxComputer sample agent (Python)](https://github.com/google/adk-python/tree/main/contributing/samples/integrations/sandbox_computer_use)

---

## Attribution & Provenance

- **Upstream Repository**: [`google/adk-docs` @ `3687c0400d06`](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/deploy/cloud-run.md)
- **Copyright**: © Google LLC
- **License**: [`Apache-2.0`](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/LICENSE)
- **Modifications**: Compiled and normalized from docs/deploy/cloud-run.md, docs/deploy/gke.md, docs/integrations/agent-runtime-environment.md into a self-contained Deep Skill reference chapter.
