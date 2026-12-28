# ADK Integrations: Agent Identity, Agent Registry & Model Armor

![Zero-trust identity and catalog governance preventing confused-deputy privilege escalation and shadow MCP bindings via Agent Identity, PAB, OAuth 2.0, and Agent Registry — Labels: 1. Cryptographic Identity & Access Ceiling, 2. Governed Discovery & Backend Enforcement, Agent Identity, Principal Access Boundary, OAuth 2.0 User Delegation, Agent Registry, Unregistered Shadow MCP, Enterprise API + VPC-SC, Principal, PAB Ceiling, Confused-Deputy Fix, Vetted Catalog, Denied!, Zero Trust, Bound By, Discover, Reject, Dual AuthZ](../../images/agent-identity-pab-registry.webp "Agent Identity, Principal Access Boundaries & Registry: Zero-trust identity and catalog governance preventing confused-deputy privilege escalation and shadow MCP bindings via Agent Identity, PAB, OAuth 2.0, and Agent Registry")
<!-- image-meta: {"file":"../../images/agent-identity-pab-registry.webp","skill":"gcert-agentic","section":"Agent Identity, Principal Access Boundaries & Registry","width":1920,"height":1120,"caption":"Zero-trust identity and catalog governance preventing confused-deputy privilege escalation and shadow MCP bindings via Agent Identity, PAB, OAuth 2.0, and Agent Registry","labels":["1. Cryptographic Identity & Access Ceiling","2. Governed Discovery & Backend Enforcement","Agent Identity","Principal Access Boundary","OAuth 2.0 User Delegation","Agent Registry","Unregistered Shadow MCP","Enterprise API + VPC-SC","Principal","PAB Ceiling","Confused-Deputy Fix","Vetted Catalog","Denied!","Zero Trust","Bound By","Discover","Reject","Dual AuthZ","Enforce Ceiling"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

## Agent Identity Auth Manager for ADK

<div class="language-support-tag">
  <span class="lst-supported">Supported in ADK</span><span class="lst-python">Python v1.30.0</span><span class="lst-preview">Preview</span>
</div>

The [Google Cloud Agent
Identity](https://docs.cloud.google.com/iam/docs/agent-identity-overview)
service provides a streamlined, Google-managed solution for managing the
complete lifecycle of auth credentials, including storing credential
configurations, generating and storing tokens, and auditing access. This
approach allows for a secure and simplified agent development experience.

> [!NOTE] — **Preview release**

    The Agent Identity Auth Manager feature is a Preview release. For more
    information, see the [launch stage
    descriptions](https://cloud.google.com/products#product-launch-stages).

## Use cases

- **Simplified OAuth Flow**: Manage the complete lifecycle of auth credentials
  without building custom infrastructure.
- **Secure Exchange and Storage of Tokens**: Securely store credential
  configurations and exchange tokens.
- **Audit Logging**: View and audit access to stored credentials.

## Prerequisites

- A [Google Cloud
  project](https://cloud.google.com/resource-manager/docs/creating-managing-projects)
- One or more Agent Identity [auth
  providers](https://cloud.google.com/iam/docs/manage-auth-providers-v2) created
  in your project
- The caller identity must have the
  [`agentidentity.user`](https://docs.cloud.google.com/iam/docs/roles-permissions/agentidentity#agentidentity.user)
  role or equivalent permissions
- Authentication configured via [Application Default
  Credentials](https://docs.cloud.google.com/docs/authentication/application-default-credentials)
  (`gcloud auth application-default login`)

## Installation

Install the `agent-identity` extra package group to download the necessary
client libraries.

```bash
pip install "google-adk[agent-identity]"
```

## Use with agent

Follow these steps to use the Agent Identity Auth Manager within ADK:

### Register auth provider

To enable ADK to determine which `BaseAuthProvider` to use for a given
`CustomAuthScheme`, register the `GcpAuthProvider` instance with the
`CredentialManager`. This needs to be done only once in the agent code.

```python
from google.adk.auth.credential_manager import CredentialManager
from google.adk.integrations.agent_identity import GcpAuthProvider

CredentialManager.register_auth_provider(GcpAuthProvider())
```

### Configure tools

Configure the Agent Identity auth provider using a `GcpAuthProviderScheme`
object, then pass it to the `auth_scheme` parameter of any supported `Tool` or
`Toolset`. The following example shows usage with `McpToolset`, but
`GcpAuthProviderScheme` also works with other tools like
`AuthenticatedFunctionTool`. See the [GCP Auth
sample](https://github.com/google/adk-python/tree/main/src/google/adk/integrations/agent_identity)
for a complete example.

```python
from google.adk.integrations.agent_identity import GcpAuthProviderScheme
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool import StreamableHTTPConnectionParams

auth_scheme = GcpAuthProviderScheme(
    # If using the legacy V1 API, the resource name uses 'connectors'
    # instead of 'authProviders': projects/.../connectors/...
    name="projects/PROJECT_ID/locations/LOCATION/authProviders/AUTH_PROVIDER_NAME",
    # continue_uri is only needed for 3-legged OAuth flows. This URI receives
    # the redirect after user consent and must be hosted by your application.
    continue_uri=CONTINUE_URI
)

toolset = McpToolset(
    connection_params=StreamableHTTPConnectionParams(url="https://YOUR_MCP_SERVER_URL"),
    auth_scheme=auth_scheme,
)
```

### Handle OAuth consent

- **Detecting the Auth Request**: Similar to the existing flow, whenever user
  consent is required, a `FunctionCall` event named `adk-request-credential`
  is generated containing the `auth_uri` field. The user app should open
  the `auth_uri` in a popup window to continue the user consent flow.
- **Continue URI Handler**:
    - Once the user completes the OAuth consent flow on the third-party
      provider's website, the system redirects to the `continue_uri`
      callback defined earlier in the `GcpAuthProviderScheme`. The agent
      application service must implement this redirect. To finalize issuance,
      your handler must submit a POST request to the credentials endpoint:
      `https://agentidentitycredentials.googleapis.com/v1/{auth_provider_name}/credentials:finalize`.
    - After credentials are successfully finalized, the web application should
      resume the agent by sending a FunctionResponse. For a sample
      implementation, refer to the [sample
      code](https://docs.cloud.google.com/iam/docs/auth-with-3lo-v2#resume-conversation).
      Unlike the native user consent flow, no authorization code is required to
      resume the agent.
    - For more details, refer to the [sample handler
      implementation](https://docs.cloud.google.com/iam/docs/auth-with-3lo-v2#validation-endpoint).
- **Resume the conversation**: Irrespective of the status of the consent flow
  (successful or unsuccessful), the agent app should resume the agent to
  complete the conversation turn. The ADK automatically determines whether
  consent was successfully completed and raise an error if it was not.

## Resources

- [Google Cloud Agent Identity Overview](https://docs.cloud.google.com/iam/docs/agent-identity-overview)
- [2-legged OAuth using Google Cloud Agent Identity](https://docs.cloud.google.com/iam/docs/auth-with-2lo-v2)
- [3-legged OAuth using Google Cloud Agent Identity](https://docs.cloud.google.com/iam/docs/auth-with-3lo-v2)
- [API key auth using Google Cloud Agent Identity](https://docs.cloud.google.com/iam/docs/auth-with-api-key-v2)
- [Sample agent code](https://github.com/google/adk-python/tree/main/src/google/adk/integrations/agent_identity)

---

## Google Cloud Agent Registry

<div class="language-support-tag">
  <span class="lst-supported">Supported in ADK</span><span class="lst-python">Python v1.26.0</span><span class="lst-go">Go v2.1.0</span><span class="lst-preview">Preview</span>
</div>

The Agent Registry client library within Agent Development Kit (ADK) allows
developers to discover, look up, and connect to AI Agents and MCP Servers
cataloged within the [Google Cloud Agent
Registry](https://docs.cloud.google.com/agent-registry/overview). This enables
dynamic composition of agent-based applications using governed components.

## Use cases

- **Accelerated Development**: Easily find and reuse existing agents and tools
  (MCP Servers) from the central catalog instead of rebuilding them.
- **Dynamic Integration**: Discover agent and MCP Server endpoints at runtime,
  making applications more robust to changes in the environment.
- **Enhanced Governance**: Utilize governed and verified components from the
  registry within your ADK applications.

## Prerequisites

- A [Google Cloud
  project](https://docs.cloud.google.com/resource-manager/docs/creating-managing-projects).
- The [Agent Registry API](https://docs.cloud.google.com/agent-registry/setup)
  enabled in your Google Cloud project.
- Authentication configured for your environment. You should log in using
  [Application Default
  Credentials](https://docs.cloud.google.com/docs/authentication/application-default-credentials)
  (`gcloud auth application-default login`).
- Environment variables `GOOGLE_CLOUD_PROJECT` set to your project ID and
  `GOOGLE_CLOUD_LOCATION` set to the appropriate region (e.g., `global`,
  `us-central1`).
- ADK installed for your language, as described in
  [Installation](#installation).

For more information on connecting to Google Cloud from ADK agents, see
[Connect to Google Cloud](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/get-started/google-cloud/).

## Installation

The [Agent Registry](https://docs.cloud.google.com/agent-registry/overview)
integration is part of the core ADK library.

=== "Python"

    ```bash
    pip install google-adk
    ```

    ### Required dependencies

    The `google.adk.integrations.agent_registry` module imports both the A2A SDK
    and the Agent Identity auth provider at module scope, so importing
    `AgentRegistry` raises `ImportError` on a core-only install. Install both the
    `a2a` and `agent-identity` extras:

    ```bash
    pip install "google-adk[a2a,agent-identity]"
    ```

=== "Go"

    ```bash
    go get google.golang.org/adk/v2
    ```

    The client lives in the `google.golang.org/adk/v2/agentregistry` package of
    the core module, so there is nothing extra to install.

## Use with Agent

The primary way to use the Agent Registry integration within an ADK agent is to
dynamically fetch remote agents or toolsets using the Agent Registry client.

=== "Python"

    ```py
    from google.adk.agents.llm_agent import LlmAgent
    from google.adk.integrations.agent_registry import AgentRegistry
    import os

    # 1. Initialization
    project_id = os.environ.get("GOOGLE_CLOUD_PROJECT")
    location = os.environ.get("GOOGLE_CLOUD_LOCATION", "global")

    if not project_id:
        raise ValueError("GOOGLE_CLOUD_PROJECT environment variable not set.")

    registry = AgentRegistry(
        project_id=project_id,
        location=location,
    )

    # 2. Listing Resources
    print("Listing Agents...")
    agents_response = registry.list_agents()
    for agent in agents_response.get("agents", []):
        print(f"  - {agent.get('name')} ({agent.get('displayName')})")

    print("Listing MCP Servers...")
    mcp_servers_response = registry.list_mcp_servers()
    for server in mcp_servers_response.get("mcpServers", []):
        print(f"  - {server.get('name')} ({server.get('displayName')})")

    # 3. Using a Remote A2A Agent
    # Replace with the full resource name of your registered agent
    agent_name = f"projects/{project_id}/locations/{location}/agents/YOUR_AGENT_ID"
    my_remote_agent = registry.get_remote_a2a_agent(agent_name=agent_name)

    # 4. Using an MCP Toolset
    # Replace with the full resource name of your registered MCP server
    mcp_server_name = f"projects/{project_id}/locations/{location}/mcpServers/YOUR_MCP_SERVER_ID"
    my_mcp_toolset = registry.get_mcp_toolset(mcp_server_name=mcp_server_name)

    # 5. Example Agent Composition
    main_agent = LlmAgent(
        model="gemini-flash-latest", # Or your preferred model
        name="demo_agent",
        instruction="You can leverage registered tools and sub-agents.",
        tools=[my_mcp_toolset],
        sub_agents=[my_remote_agent],
    )
    ```

=== "Go"

    ```go
    package main

    import (
    	"cmp"
    	"context"
    	"fmt"
    	"log"
    	"os"

    	"google.golang.org/genai"

    	"google.golang.org/adk/v2/agent"
    	"google.golang.org/adk/v2/agent/llmagent"
    	"google.golang.org/adk/v2/agentregistry"
    	"google.golang.org/adk/v2/cmd/launcher"
    	"google.golang.org/adk/v2/cmd/launcher/full"
    	"google.golang.org/adk/v2/model/gemini"
    	"google.golang.org/adk/v2/tool"
    )

    func main() {
    	ctx := context.Background()

    	// 1. Initialization
    	projectID := os.Getenv("GOOGLE_CLOUD_PROJECT")
    	if projectID == "" {
    		log.Fatal("GOOGLE_CLOUD_PROJECT environment variable not set.")
    	}
    	location := cmp.Or(os.Getenv("GOOGLE_CLOUD_LOCATION"), "global")

    	registry, err := agentregistry.New(ctx, agentregistry.Config{
    		ProjectID: projectID,
    		Location:  location,
    	})
    	if err != nil {
    		log.Fatalf("Failed to create the registry client: %v", err)
    	}

    	// 2. Listing Resources. The All* iterators fetch pages on demand and
    	// report a failed page fetch as a single (nil, error).
    	fmt.Println("Listing Agents...")
    	for a, err := range registry.AllAgents(ctx) {
    		if err != nil {
    			log.Fatalf("Failed to list agents: %v", err)
    		}
    		fmt.Printf("  - %s (%s)\n", a.Name, a.DisplayName)
    	}

    	fmt.Println("Listing MCP Servers...")
    	for s, err := range registry.AllMCPServers(ctx) {
    		if err != nil {
    			log.Fatalf("Failed to list MCP servers: %v", err)
    		}
    		fmt.Printf("  - %s (%s)\n", s.Name, s.DisplayName)
    	}

    	// 3. Using a Remote A2A Agent
    	// Replace with the full resource name of your registered agent
    	agentName := fmt.Sprintf("projects/%s/locations/%s/agents/YOUR_AGENT_ID", projectID, location)
    	myRemoteAgent, err := registry.RemoteAgent(ctx, agentName)
    	if err != nil {
    		log.Fatalf("Failed to resolve the remote agent: %v", err)
    	}

    	// 4. Using an MCP Toolset
    	// Replace with the full resource name of your registered MCP server
    	mcpServerName := fmt.Sprintf("projects/%s/locations/%s/mcpServers/YOUR_MCP_SERVER_ID", projectID, location)
    	myMCPToolset, err := registry.MCPToolset(ctx, mcpServerName)
    	if err != nil {
    		log.Fatalf("Failed to connect to the MCP server: %v", err)
    	}

    	// 5. Example Agent Composition
    	model, err := gemini.NewModel(ctx, "gemini-flash-latest", &genai.ClientConfig{})
    	if err != nil {
    		log.Fatalf("Failed to create the model: %v", err)
    	}

    	rootAgent, err := llmagent.New(llmagent.Config{
    		Name:        "demo_agent",
    		Model:       model,
    		Instruction: "You can leverage registered tools and sub-agents.",
    		Toolsets:    []tool.Toolset{myMCPToolset},
    		SubAgents:   []agent.Agent{myRemoteAgent},
    	})
    	if err != nil {
    		log.Fatalf("Failed to create the agent: %v", err)
    	}

    	config := &launcher.Config{AgentLoader: agent.NewSingleLoader(rootAgent)}
    	l := full.NewLauncher()
    	if err := l.Execute(ctx, config, os.Args[1:]); err != nil {
    		log.Fatalf("Run failed: %v\n\n%s", err, l.CommandLineSyntax())
    	}
    }
    ```

## Authentication for Google MCP Servers and Remote A2A Agents

### Remote A2A Agents

Calls to a remote A2A agent are not authenticated for you. If you are connecting
to a Google A2A agent, supply an authenticated HTTP client when you create the
remote agent.

=== "Python"

    Pass an `httpx.AsyncClient` configured with Google authentication headers to
    the `get_remote_a2a_agent` method.

    ```python
    import httpx
    import google.auth
    from google.auth.transport.requests import Request

    class GoogleAuth(httpx.Auth):
        def __init__(self):
            self.creds, _ = google.auth.default()
        def auth_flow(self, request):
            if not self.creds.valid:
                self.creds.refresh(Request())
            request.headers["Authorization"] = f"Bearer {self.creds.token}"
            yield request

    httpx_client = httpx.AsyncClient(auth=GoogleAuth(), timeout=httpx.Timeout(60.0))
    remote_agent = registry.get_remote_a2a_agent(
        f"projects/{project_id}/locations/{location}/agents/YOUR_AGENT_ID",
        httpx_client=httpx_client,
    )
    ```

=== "Go"

    Pass an authenticated `*http.Client` with `WithA2AHTTPClient`, or static
    headers with `WithA2AHeaders`.

    ```go
    import (
    	"golang.org/x/oauth2/google"

    	"google.golang.org/adk/v2/agentregistry"
    )

    httpClient, err := google.DefaultClient(ctx, "https://www.googleapis.com/auth/cloud-platform")
    if err != nil {
    	log.Fatalf("Failed to load Application Default Credentials: %v", err)
    }

    remoteAgent, err := registry.RemoteAgent(ctx, agentName,
    	agentregistry.WithA2AHTTPClient(httpClient),
    )
    ```

    Set any timeout on the client's `Transport` rather than with
    `http.Client.Timeout`, which applies to the whole request and would truncate
    a streaming response.

### Google MCP Servers

For Google MCP servers, authentication headers are automatically passed in.

=== "Python"

    If automatic authentication is not working as expected, you can manually
    provide headers using the `header_provider` argument in the `AgentRegistry`
    constructor.

    ```python
    import google.auth
    from google.auth.transport.requests import Request
    from google.adk.integrations.agent_registry import AgentRegistry

    def google_auth_header_provider(context):
        creds, _ = google.auth.default()
        if not creds.valid:
            creds.refresh(Request())
        return {"Authorization": f"Bearer {creds.token}"}

    registry = AgentRegistry(
        project_id=project_id,
        location=location,
        header_provider=google_auth_header_provider
    )
    ```

=== "Go"

    Requests to a `*.googleapis.com` endpoint reuse the credentials of the
    registry client itself. For any other endpoint, or to override that default,
    pass `WithMCPHTTPClient` and `WithMCPHeaders`.

    ```go
    toolset, err := registry.MCPToolset(ctx, mcpServerName,
    	agentregistry.WithMCPHTTPClient(httpClient),
    	agentregistry.WithMCPHeaders(map[string]string{"X-Tenant-Id": "acme"}),
    )
    ```

    Headers set this way are applied to every request the toolset sends to the
    MCP server. They do not affect calls to the Agent Registry API itself.

## API Reference

=== "Python"

    The AgentRegistry class provides the following core methods:

    - `list_mcp_servers(self, filter_str, page_size, page_token)`: Fetches a list
      of registered MCP Servers.
    - `get_mcp_server(self, name)`: Retrieves detailed metadata of a specific MCP
      Server.
    - `get_mcp_toolset(self, mcp_server_name)`: Constructs an ADK McpToolset
      instance from a registered MCP Server.
    - `list_agents(self, filter_str, page_size, page_token)`: Fetches a list of
      registered A2A Agents.
    - `get_agent_info(self, name)`: Retrieves detailed metadata of a specific A2A
      Agent.
    - `get_remote_a2a_agent(self, agent_name)`: Creates an ADK RemoteA2aAgent
      instance for a registered A2A Agent.

=== "Go"

    The `agentregistry.Client` type exposes three discovery methods per resource
    kind: `List*` returns a single page, `Get*` returns one resource by its full
    resource name, and `All*` returns an `iter.Seq2` that fetches pages on demand.

    - `ListAgents(ctx, opts ...ListOption)`, `GetAgent(ctx, name)`,
      `AllAgents(ctx, opts ...ListOption)`: registered A2A agents.
    - `ListMCPServers(ctx, opts ...ListOption)`, `GetMCPServer(ctx, name)`,
      `AllMCPServers(ctx, opts ...ListOption)`: registered MCP servers.
    - `ListEndpoints(ctx, opts ...ListOption)`, `GetEndpoint(ctx, name)`,
      `AllEndpoints(ctx, opts ...ListOption)`: registered model endpoints.
    - `RemoteAgent(ctx, name, opts ...RemoteAgentOption)`: resolves a registered
      A2A agent into an `agent.Agent` usable as a sub-agent.
    - `MCPToolset(ctx, name, opts ...MCPToolsetOption)`: resolves a registered MCP
      server into a `tool.Toolset`.

    The list options are `WithFilter`, `WithPageSize`, and `WithPageToken`. The
    `All*` iterators manage the page token themselves. A non-2xx response from the
    Agent Registry API is returned as an `*agentregistry.APIError` carrying the
    `StatusCode` and the response `Body`.

## Configuration Options

=== "Python"

    The AgentRegistry constructor accepts the following arguments:

    - `project_id` (str, required): The Google Cloud project ID.
    - `location` (str, required): The Google Cloud location/region, such as
      "global", "us-central1".
    - `header_provider` (Callable, optional): A callable that takes a
      ReadonlyContext and returns a dictionary of custom headers to be included in
      requests made by the [McpToolset](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/tools-custom/mcp-tools/#direct-mcp-tool-integration-mcptoolset)
      that `get_mcp_toolset` returns, to the target MCP server. These headers do
      not affect calls to the Agent Registry API itself, and they do not affect
      requests made by
      [RemoteA2aAgent](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/a2a/quickstart-consuming/#quickstart-consuming-a-remote-agent-via-a2a).
      For those requests, pass an authenticated `httpx.AsyncClient` to
      `get_remote_a2a_agent`, as shown in
      [Remote A2A Agents](#remote-a2a-agents).

=== "Go"

    The `agentregistry.New` constructor takes a `Config` struct:

    - `ProjectID` (string, required): The Google Cloud project ID.
    - `Location` (string, required): The Google Cloud location/region, such as
      "global", "us-central1".
    - `HTTPClient` (`*http.Client`, optional): The client used for Agent Registry
      API calls. When it is nil, ADK builds one from Application Default
      Credentials and resolves the endpoint, including mTLS, from
      `GOOGLE_API_USE_MTLS_ENDPOINT` and `GOOGLE_API_USE_CLIENT_CERTIFICATE`. This
      client is also reused for [McpToolset](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/tools-custom/mcp-tools/) traffic to
      `*.googleapis.com` endpoints, but never for
      [A2A](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/a2a/quickstart-consuming-go/) traffic.

    Egress to the resolved endpoints is configured per call instead:
    `WithA2AHTTPClient` and `WithA2AHeaders` on `RemoteAgent`,
    `WithMCPHTTPClient` and `WithMCPHeaders` on `MCPToolset`.

## Additional resources
- [Sample Agent Code (Python)](https://github.com/google/adk-python/tree/main/contributing/samples/integrations/agent_registry_agent)
- [Sample Agent Code (Go)](https://github.com/google/adk-go/tree/main/examples/agentregistry)
- [Agent Registry Client (Python)](https://github.com/google/adk-python/blob/main/src/google/adk/integrations/agent_registry/agent_registry.py)
- [Agent Registry Client (Go)](https://pkg.go.dev/google.golang.org/adk/v2/agentregistry)
- [Google Auth Library](https://google-auth.readthedocs.io/en/latest/)

---

## Model Armor plugin for ADK

<div class="language-support-tag">
  <span class="lst-supported">Supported in ADK</span><span class="lst-python">Python v2.8.0</span>
</div>

[Model Armor](https://cloud.google.com/security-command-center/docs/model-armor-overview)
is a Google Cloud service that inspects text for prompt injection and jailbreak attempts,
harmful content, and sensitive data. You define what to look for in a server-side policy
called a template, and the service returns a verdict for each piece of text you send it. The
`ModelArmorPlugin` class ships with ADK and calls that service from the model callbacks.
It screens user input before the model sees it and model output before or during delivery,
replacing matched content with a safe message.

## Use cases

- **Prompt injection and jailbreak defense**: Screen every user turn against a prompt
  template before the model acts on it, so a detected attempt is blocked instead of the agent
  obeying it.
- **Sensitive data and harmful content filtering**: Screen model output against a response
  template to catch answers that leak data or breach content policy before delivery.
- **Uniform policy across agents**: Register one plugin on the `App` and every agent it
  runs inherits the same screening, including
  [live voice agents](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/live/guardrails.md).

## Prerequisites

- A Google Cloud project with the Model Armor API enabled, and at least one template
  created. See the [Model Armor documentation](https://cloud.google.com/security-command-center/docs/manage-model-armor-templates).
- Application Default Credentials with access to Model Armor, set up with
  `gcloud auth application-default login`.
- [ADK](https://adk.dev) >= 2.8.0

## Installation

```bash
pip install 'google-adk[gcp]'
```

There is no separate `model-armor` extra. The plugin ships with ADK, and the `gcp` extra
supplies the `google-cloud-modelarmor` client it needs.

## Use with agent

Register the plugin on an `App` with the templates it should screen against:

```python
from google.adk.agents import LlmAgent
from google.adk.apps import App
from google.adk.integrations.model_armor import ModelArmorConfig
from google.adk.integrations.model_armor import ModelArmorPlugin

agent = LlmAgent(
    model="gemini-flash-latest",
    name="screened_agent",
    instruction="You are a helpful assistant.",
)

app = App(
    name="model_armor_demo",
    root_agent=agent,
    plugins=[
        ModelArmorPlugin(
            config=ModelArmorConfig(
                prompt_template_name=(
                    "projects/my-project/locations/us-central1/templates/my-prompt-template"
                ),
                response_template_name=(
                    "projects/my-project/locations/us-central1/templates/my-response-template"
                ),
            )
        )
    ],
)
```

Template names must be full resource paths in the form
`projects/{project}/locations/{location}/templates/{template}`. The plugin reads the
location out of the path to pick a regional endpoint, so both templates must live in the
same region. A short name or a mismatched pair raises `ValueError` when you construct the
plugin.

Each template is optional, and setting only one screens only that direction:

```python
config = ModelArmorConfig(
    prompt_template_name=(
        "projects/my-project/locations/us-central1/templates/my-prompt-template"
    ),
)
```

Screening covers the most recent user content and the model's reply. Tool results reach the
request as a `function_response` part, which the plugin skips.

## Configuration

| Option | Default | Description |
| :--- | :--- | :--- |
| `prompt_template_name` | `None` | Template used to screen user input. Unset means input is not screened. |
| `response_template_name` | `None` | Template used to screen model output. Unset means output is not screened. |
| `input_blocked_message` | See below | Replacement text shown when user input is blocked. |
| `output_blocked_message` | See below | Replacement text shown when model output is blocked. |
| `block_on_screening_failure` | `True` | Whether to block content that could not be screened. |

Both messages default to `"I'm sorry, but I can't help with that request."`, and you must set
at least one template name or the config raises a validation error.

Screening fails when the Model Armor call raises, or when the service returns anything other
than a `SUCCESS` verdict. The default blocks unscreened content. Set
`block_on_screening_failure=False` to keep the agent answering while Model Armor is
unavailable.

A blocked turn carries `custom_metadata['model_armor_blocked']`, so an application can tell a
policy block from a real answer.

## Additional resources

- [Model Armor overview](https://cloud.google.com/security-command-center/docs/model-armor-overview)
- [Create and manage templates](https://cloud.google.com/security-command-center/docs/manage-model-armor-templates)
- [Plugins](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/plugins/index.md)
- [Safety and security](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/safety/index.md)
- [Guardrails for live agents](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/live/guardrails.md)

---

## Attribution & Provenance

- **Upstream Repository**: [`google/adk-docs` @ `3687c0400d06`](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/integrations/agent-identity.md)
- **Copyright**: © Google LLC
- **License**: [`Apache-2.0`](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/LICENSE)
- **Modifications**: Compiled and normalized from docs/integrations/agent-identity.md, docs/integrations/agent-registry.md, docs/integrations/model-armor.md into a self-contained Deep Skill reference chapter.
