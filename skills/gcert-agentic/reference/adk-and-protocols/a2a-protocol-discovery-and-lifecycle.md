# Agent2Agent (A2A) Protocol Specification: Agent Cards, Tasks & Streaming

![Agent2Agent (A2A) protocol peer collaboration across heterogeneous agent runtimes via Agent Cards, stateful Tasks, streaming SSE/gRPC updates, and opaque encapsulates — Labels: Client Agent Domain (ADK on Agent Engine), Remote Peer Agent Domain (GKE / Cross-Org), 1. Agent Card Discovery, 2. Client Orchestrator, A2A Server Endpoint, Task State Machine, Messages, Parts & Artifacts, Opaque Internal Execution, Discovery, A2A Client, Transport, Lifecycle, Payloads, Encapsulated, Fetch Card, SendMessage, Transition, Execute](../../images/a2a-protocol-interoperability.webp "Agent2Agent (A2A) Cross-Agent Interoperability: Agent2Agent (A2A) protocol peer collaboration across heterogeneous agent runtimes via Agent Cards, stateful Tasks, streaming SSE/gRPC updates, and opaque encapsulates")
<!-- image-meta: {"file":"../../images/a2a-protocol-interoperability.webp","skill":"gcert-agentic","section":"Agent2Agent (A2A) Cross-Agent Interoperability","width":1920,"height":1120,"caption":"Agent2Agent (A2A) protocol peer collaboration across heterogeneous agent runtimes via Agent Cards, stateful Tasks, streaming SSE/gRPC updates, and opaque encapsulates","labels":["Client Agent Domain (ADK on Agent Engine)","Remote Peer Agent Domain (GKE / Cross-Org)","1. Agent Card Discovery","2. Client Orchestrator","A2A Server Endpoint","Task State Machine","Messages, Parts & Artifacts","Opaque Internal Execution","Discovery","A2A Client","Transport","Lifecycle","Payloads","Encapsulated","Fetch Card","SendMessage","Transition","Execute","Emit Artifact","SSE / Push"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

## What is A2A?

The A2A protocol is an open standard for communication between AI agents. It
gives agents a common language, whatever framework or vendor built them. This
makes them interoperable and breaks down silos. Agents are autonomous
problem-solvers that act on their own within their environment. With A2A, agents
from different developers, frameworks, and organizations can work together.

## Why Use the A2A Protocol

A2A addresses key challenges in AI agent collaboration. It provides
a standardized approach for agents to interact. This section explains the
problems A2A solves and the benefits it offers.

### Problems that A2A Solves

Consider a user request for an AI assistant to plan an international trip. This
task involves orchestrating multiple specialized agents, such as:

- A flight booking agent
- A hotel reservation agent
- An agent for local tour recommendations
- A currency conversion agent

Without A2A, integrating these diverse agents presents several challenges:

- **Agent Exposure**: To expose agents to each other, developers often wrap
    them as tools, much like the Model Context Protocol (MCP) exposes tools. But
    this is inefficient: agents are built to negotiate directly, and wrapping
    them as tools limits what they can do. A2A exposes agents as they are, with
    no wrapping.
- **Custom Integrations**: Each interaction requires custom, point-to-point
    solutions, creating significant engineering overhead.
- **Slow Innovation**: Bespoke development for each new integration slows
    innovation.
- **Scalability Issues**: Systems become difficult to scale and maintain as
    the number of agents and interactions grows.
- **Interoperability**: This approach limits interoperability,
    preventing the organic formation of complex AI ecosystems.
- **Security Gaps**: Ad hoc communication often lacks consistent security
    measures.

A2A solves these challenges. It lets AI agents interoperate, so they can
interact reliably and securely.

### A2A Example Scenario

This example shows how the A2A (Agent2Agent) protocol helps AI agents handle complex interactions.

#### A User's Complex Request

A user interacts with an AI assistant, giving it a complex prompt like "Plan an international trip."

```mermaid
graph LR
    User --> Prompt --> AI_Assistant[AI Assistant]
```

#### The Need for Collaboration

The AI assistant receives the prompt and realizes it needs to call upon multiple specialized agents to fulfill the request. These agents include a Flight Booking Agent, a Hotel Reservation Agent, a Currency Conversion Agent, and a Local Tours Agent.

```mermaid
graph LR
    subgraph "Specialized Agents"
        FBA[✈️ Flight Booking Agent]
        HRA[🏨 Hotel Reservation Agent]
        CCA[💱 Currency Conversion Agent]
        LTA[🚌 Local Tours Agent]
    end

    AI_Assistant[🤖 AI Assistant] --> FBA
    AI_Assistant --> HRA
    AI_Assistant --> CCA
    AI_Assistant --> LTA
```

#### The Interoperability Challenge

The core problem: The agents are unable to work together because each has its own bespoke development and deployment.

The consequence of a lack of a standardized protocol is that these agents cannot collaborate with each other let alone discover what they can do. The individual agents (Flight, Hotel, Currency, and Tours) are isolated.

#### The "With A2A" Solution

The A2A Protocol gives agents standard methods and data structures to talk to one another. This holds whatever their underlying implementation. The same agents now form an interconnected system, communicating through the shared protocol.

The AI assistant now acts as an orchestrator. It gathers the results from every A2A-enabled agent and presents a single, complete travel plan in response to the user's prompt.

*[Upstream diagram reference: A2A Actors showing a User, A2A Client (Client Agent), and A2A Server (Remote Agent)]*{ width="70%" style="margin:20px auto;display:block;" }

### Core Benefits of A2A

Implementing the A2A protocol offers significant advantages across the AI ecosystem:

- **Secure collaboration**: Without a standard, secure communication between
    agents is hard to guarantee. A2A uses HTTPS and keeps operations opaque, so
    agents can't see the inner workings of the agents they collaborate with.
- **Interoperability**: A2A breaks down silos between AI agent ecosystems. Agents
    from different vendors and frameworks work together.
- **Agent autonomy**: With A2A, agents keep their own capabilities and stay
    autonomous while they collaborate.
- **No custom integrations**: You don't build bespoke plugins or point-to-point
    code to connect agents. The same protocol reaches them wherever they run: on
    your machine, in the cloud, or hosted by a vendor. It connects agents across
    teams, projects, and companies. Teams focus on the value their agents provide.
- **Support for LRO**: The protocol supports long-running operations (LRO). It
    handles streaming with Server-Sent Events (SSE) and asynchronous execution.

### Key Design Principles of A2A

A2A development follows principles that prioritize broad adoption,
enterprise-grade capabilities, and future-proofing.

- **Simplicity**: A2A leverages existing standards like HTTP, JSON-RPC, and
    Server-Sent Events (SSE). This avoids reinventing core technologies and
    accelerates developer adoption.
- **Enterprise Readiness**: A2A meets critical enterprise needs. It follows
    standard web practices for authentication, authorization, security, privacy,
    tracing, and monitoring.
- **Asynchronous**: A2A natively supports long-running tasks. It handles
    scenarios where agents or users might not remain continuously connected. It
    uses mechanisms like streaming and push notifications.
- **Modality Independent**: Agents can communicate using many content types.
    This supports rich, flexible interactions beyond plain text.
- **Opaque Execution**: Agents collaborate without exposing their internal
    logic, memory, or proprietary tools. Interactions rely on declared
    capabilities and shared context. This protects intellectual property and
    improves security.

### Understanding the Agent Stack: A2A, MCP, Agent Frameworks and Models

A2A is situated within a broader agent stack, which includes:

- **A2A:** Standardizes communication among agents, across organizations and frameworks.
- **MCP:** Connects models to data and external resources.
- **Agent frameworks (e.g., LangGraph, CrewAI, ADK):** Provide toolkits for constructing agents.
- **Models:** Fundamental to an agent's reasoning, these can be any Large Language Model (LLM).

*[Upstream diagram reference: The agentic stack as four layers: the Agent Development Kit (ADK), an open-source toolkit for building, evaluating, and deploying agents; the Model Context Protocol (MCP), an open protocol for how applications provide context to LLMs; Vertex AI Agent Engine, a managed platform for running agents in production; and the Agent2Agent (A2A) Protocol, an open standard for communication between agents]*{ width="70%" style="margin:20px auto;display:block;" }

_Each layer answers a different question: a framework builds the agent, MCP gives
it context, a runtime hosts it, and A2A connects it to other agents._

#### A2A and MCP

You may already know protocols that support interactions between agents, models, and tools. The Model Context Protocol (MCP) is one emerging standard. It focuses on connecting Large Language Models (LLMs) with data and external resources.

The Agent2Agent (A2A) protocol is a shared language for AI agents, especially agents in other systems. A2A complements MCP: it covers a distinct but related part of agent interaction.

- **MCP's Focus:** Reducing the complexity involved in connecting agents with tools and data. Tools are typically stateless and perform specific, predefined functions (e.g., a calculator, a database query).
- **A2A's Focus:** Letting agents collaborate in their native modalities. They communicate as agents (or as users), not through tool-like interactions. This supports complex, multi-turn interactions where agents reason, plan, and delegate tasks. For example, they can negotiate or ask for clarification when placing an order.

*[Upstream diagram reference: Two agents on either side of an organizational or technological boundary. Each one contains its own local agents, a model layer (Vertex AI with the Gemini API on the left, an LLM on the right), and a framework layer (ADK on the left, any agent framework on the right). The two agents talk to each other across the boundary using A2A, while each separately reaches down to APIs and enterprise applications using MCP]*{ width="70%" style="margin:20px auto;display:block;" }

_A2A crosses the boundary between agents; MCP stays within one agent, connecting
it to APIs and enterprise applications._

Wrapping an agent as a simple tool is limiting: it can't capture the agent's full capabilities. The post [Why Agents Are Not Tools](https://discuss.google.dev/t/agents-are-not-tools/192812) explores this distinction.

For a more in-depth comparison, refer to the [A2A and MCP Comparison](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/docs/topics/a2a-and-mcp.md) document.

#### A2A and Agent Frameworks

A2A is a communication protocol for agents. It enables inter-agent communication
regardless of the framework used to build each agent. Teams build agents with a
range of agent development kits and frameworks — such as LangGraph, CrewAI, ADK,
and others — and A2A lets agents built with any of them work together. The
protocol does not depend on, or favor, any single framework.

### A2A Request Lifecycle

A request follows four main steps across three stages: agent discovery, authentication, and the messaging APIs (`SendMessage` and `SendStreamingMessage`). The diagrams below break the flow into these three stages and show how the client, A2A server, and auth server interact.

#### 1. Agent discovery

The client fetches the server's Agent Card to learn its capabilities and endpoint.

```mermaid
sequenceDiagram
    participant Client
    participant A2A Server

    rect rgb(240, 240, 240)
    Note over Client, A2A Server: 1. Agent Discovery
    Client->>A2A Server: GET agent card eg: (/.well-known/agent-card.json)
    A2A Server-->>Client: Returns Agent Card
    end
```

#### 2. Authentication

The client reads the Agent Card's security schemes and obtains a token when one is required.

```mermaid
sequenceDiagram
    participant Client
    participant Auth Server

    rect rgb(240, 240, 240)
    Note over Client, Auth Server: 2. Authentication
    Client->>Client: Parse Agent Card for securitySchemes
    alt securityScheme is "openIdConnect"
        Client->>Auth Server: Request token based on "authorizationUrl" and "tokenUrl".
        Auth Server-->>Client: Returns JWT
    end
    end
```

#### 3. The SendMessage and SendStreamingMessage APIs

The client sends messages to the server's endpoint — either a single request/response with `SendMessage`, or a stream of task updates with `SendStreamingMessage`.

```mermaid
sequenceDiagram
    participant Client
    participant A2A Server

    rect rgb(240, 240, 240)
    Note over Client, A2A Server: 3. SendMessage API
    Client->>Client: Select an interface from supportedInterfaces.
    Client->>A2A Server: POST /message:send (with JWT)
    A2A Server->>A2A Server: Process message and create task
    A2A Server-->>Client: Returns Task Response
    end

    rect rgb(240, 240, 240)
    Note over Client, A2A Server: 4. SendStreamingMessage API
    Client->>A2A Server: POST /message:stream (with JWT)
    A2A Server-->>Client: Stream: Task (Submitted)
    A2A Server-->>Client: Stream: TaskStatusUpdateEvent (Working)
    A2A Server-->>Client: Stream: TaskArtifactUpdateEvent (artifact A)
    A2A Server-->>Client: Stream: TaskArtifactUpdateEvent (artifact B)
    A2A Server-->>Client: Stream: TaskStatusUpdateEvent (Completed)
    end
```

## What's Next

Pick the path that fits you:

- **Prefer a hands-on approach?** Build your first agent with the [Python tutorial](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/docs/tutorials/python/1-introduction.md).
- **Want the foundations?** Read the [Key Concepts](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/docs/topics/key-concepts.md) that underpin the A2A protocol.
- **Want to deep dive in the A2A Protocol?** The [A2A specification](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/docs/specification.md) is the source of truth for every capability, method, and data structure.

---

## A2A and MCP: Detailed Comparison

In AI agent development, two key protocol types emerge to facilitate
interoperability. One connects agents to tools and resources. The other enables
agent-to-agent collaboration. The Agent2Agent (A2A) Protocol and the
[Model Context Protocol](https://modelcontextprotocol.io/) (MCP) address these distinct but highly complementary needs.

## Horizontal and Vertical Layers

One way to picture the two protocols is by the direction they connect in.

**MCP is vertical.** It deepens a single agent. You can build an agentic system
under one roof — one or more agents in a single application. Every MCP connection
you add hands an agent another tool, resource, or skill. The more you connect,
the more that agent can do on its own.

**A2A is horizontal.** It connects agents across that boundary. The other agent
may belong to another team, another department, or a partner organization. Your
agent reaches out to those agents to discover them, negotiate, and exchange
information.

That horizontal reach goes beyond asking another agent for a status update. It is
closer to how one person reaches out to another for help: _"Are you working on
this project? Do you know about it? Can you share what you have — and if not,
which agent can?"_ Agents break the ice, exchange context, and — depending on how
the exchange goes — either go deeper or get pointed to a better place to get the
job done.

Used together, MCP gives each agent depth, and A2A gives your system reach.

## Model Context Protocol

The Model Context Protocol (MCP) defines how an AI agent uses individual tools and resources, such as a database or an API.

This protocol offers the following capabilities:

- Standardizes how AI models and agents connect to and interact with tools,
  APIs, and other external resources.
- Defines a structured way to describe tool capabilities, similar to function
  calling in Large Language Models.
- Passes inputs to tools and receives structured outputs.
- Supports common use cases, such as an LLM calling an external API, an agent
  querying a database, or an agent connecting to predefined functions.

## Agent2Agent Protocol

The Agent2Agent Protocol lets different agents collaborate to reach a common goal.

This protocol offers the following capabilities:

- Standardizes how independent, often opaque, AI agents communicate and
  collaborate as peers.
- Gives agents an application-level protocol. With it, agents discover each
  other and negotiate interactions. They also manage shared tasks and exchange
  conversational context and complex data.
- Supports common use cases. For example, a customer service agent might delegate
  an inquiry to a billing agent. A travel agent might coordinate with flight,
  hotel, and activity agents.

## Why Different Protocols?

Both protocols are essential for building complex AI systems. The distinction between A2A and MCP depends on what an agent interacts with.

- **Tools and Resources (MCP Domain)**:
      - **Characteristics:** These are typically primitives with well-defined,
        structured inputs and outputs. They perform specific, often stateless,
        functions. Examples include a calculator, a database query API, or a
        weather lookup service.
      - **Purpose:** Agents use tools to gather information and perform discrete
        functions.
- **Agents (A2A domain)**:
      - **Characteristics:** These are more autonomous systems. They reason,
        plan, and use multiple tools. They keep state over longer interactions
        and hold complex, often multi-turn dialogues to handle novel or evolving
        tasks.
      - **Purpose:** Agents collaborate with other agents to tackle broader, more
        complex goals.

## A2A ❤️ MCP: Complementary Protocols for Agentic Systems

An agentic application might use A2A to communicate with other agents. Inside,
each agent uses MCP to work with its own tools and resources.

<div style="text-align: center; margin: 20px;" markdown>

*[Upstream diagram reference: Diagram showing A2A and MCP working together. A User interacts with Agent A using A2A. Agent A interacts with Agent B using A2A. Agent B uses MCP to interact with Tool 1 and Tool 2.]*{width="80%"}

_A2A connects the agents to each other; MCP connects each agent to its own tools._

</div>

### Example Scenario: The Auto Repair Shop

Consider an auto repair shop staffed by autonomous AI agent "mechanics".
These mechanics diagnose and repair problems with special-purpose tools. Their
tools include vehicle diagnostic scanners, repair manuals, and platform lifts.
The repair process can involve long conversations, research, and work with part
suppliers.

- **Customer interaction — user-to-agent via A2A.** A customer, or their
    assistant agent, talks to the "Shop Manager" agent.

    For example, the customer might say, "My car is making a rattling noise".

- **Diagnostic conversation — agent-to-agent via A2A.** The Shop Manager agent
    holds a back-and-forth diagnostic conversation.

    For example, the Manager might ask, "Can you send a video of the noise?" or "I see some fluid leaking. How long has this been happening?".

- **Internal tool use — agent-to-tool via MCP.** The Mechanic agent, assigned
    the task by the Shop Manager, needs to diagnose the issue. It uses MCP to
    reach its specialized tools.

    For example:

    - MCP call to a "Vehicle Diagnostic Scanner" tool:
        `scan_vehicle_for_error_codes(vehicle_id='XYZ123')`
    - MCP call to a "Repair Manual Database" tool:
        `get_repair_procedure(error_code='P0300', vehicle_make='Toyota',
        vehicle_model='Camry')`
    - MCP call to a "Platform Lift" tool: `raise_platform(height_meters=2)`

- **Supplier interaction — agent-to-agent via A2A.** The Mechanic agent finds
    that a specific part is needed. It uses A2A to talk to a "Parts Supplier"
    agent and order the part.
    For example, the
    Mechanic agent might ask, "Do you have part #12345 in stock for a Toyota Camry 2018?"

- **Order processing — agent-to-agent via A2A.** The Parts Supplier agent is
    also an A2A-compliant system. It responds, which can lead to an order.

In this example:

- A2A handles the higher-level, conversational, task-oriented interactions. It
    links the customer with the shop, and the shop's agents with outside supplier
    agents.
- MCP enables the mechanic agent to use its specific, structured tools to
    perform its diagnostic and repair functions.

## Representing A2A Agents as MCP Resources

An A2A Server (a remote agent) can expose some skills as MCP-compatible resources. This works best when the skills are well-defined and can be called in a tool-like, stateless way. Another agent might then "discover" the skill through an MCP-style tool description, perhaps derived from the Agent Card.

Still, A2A's main strength is its support for flexible, stateful, collaborative interactions that go beyond a typical tool call. A2A is about agents _partnering_ on tasks; MCP is more about agents _using_ capabilities.

Use both together. A2A handles inter-agent collaboration and MCP handles tool integration. This lets you build more powerful, flexible, and interoperable AI systems.

---

## Agent Discovery in A2A

To collaborate using the Agent2Agent (A2A) protocol, AI agents need to first find each other and understand their capabilities. A2A standardizes agent self-descriptions through the **[Agent Card](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/docs/specification.md#8-agent-discovery-the-agent-card)**. However, discovery methods for these Agent Cards vary by environment and requirements. The Agent Card defines what an agent offers. Various strategies exist for a client agent to discover these cards. The choice of strategy depends on the deployment environment and security requirements.

## The Role of the Agent Card

The Agent Card is a JSON document that serves as a digital "business card" for an A2A Server (the remote agent). It is crucial for agent discovery and interaction. The key information included in an Agent Card is as follows:

- **Identity:** Includes `name`, `description`, and `provider` information.
- **Service Endpoint:** Specifies the `url` for the A2A service.
- **A2A Capabilities:** Lists supported features such as `streaming` or `pushNotifications`.
- **Authentication:** Details the required `schemes` (e.g., "Bearer", "OAuth2").
- **Skills:** Describes the agent's tasks using `AgentSkill` objects, including `id`, `name`, `description`, `inputModes`, `outputModes`, and `examples`.

Client agents use the Agent Card to determine an agent's suitability, structure requests, and ensure secure communication.

## Discovery Strategies

The following sections detail common strategies used by client agents to discover remote Agent Cards:

### 1. Well-Known URI

This approach is recommended for public agents or agents intended for broad discovery within a specific domain.

- **Mechanism:** A2A Servers make their Agent Card discoverable by hosting it at a standardized, `well-known` URI on their domain. The standard path is `https://{agent-server-domain}/.well-known/agent-card.json`, following the principles of [RFC 8615](https://datatracker.ietf.org/doc/html/rfc8615).

- **Process:**
    1. A client agent knows or programmatically discovers the domain of a potential A2A Server (e.g., `smart-thermostat.example.com`).
    2. The client performs an HTTP GET request to `https://smart-thermostat.example.com/.well-known/agent-card.json`.
    3. If the Agent Card exists and is accessible, the server returns it as a JSON response.

- **Advantages:**
    - Ease of implementation
    - Adheres to standards
    - Facilitates automated discovery

- **Considerations:**
    - Best suited for open or domain-controlled discovery scenarios.
    - Authentication is necessary at the endpoint serving the Agent Card if it contains sensitive details.

### 2. Curated Registries (Catalog-Based Discovery)

This approach is employed in enterprise environments or public marketplaces, where Agent Cards are often managed by a central registry. The curated registry acts as a central repository, allowing clients to query and discover agents based on criteria like "skills" or "tags".

- **Mechanism:** An intermediary service (the registry) maintains a collection of Agent Cards. Clients query this registry to find agents based on various criteria (e.g., skills offered, tags, provider name, capabilities).

- **Process:**
    1. A2A Servers publish their Agent Cards to the registry.
    2. Client agents query the registry's API, and search by criteria such as "specific skills".
    3. The registry returns matching Agent Cards or references.

- **Advantages:**
    - Centralized management and governance.
    - Capability-based discovery (e.g., by skill).
    - Support for access controls and trust frameworks.
    - Applicable in both private and public marketplaces.
- **Considerations:**
    - Requires deployment and maintenance of a registry service.
    - The current A2A specification does not prescribe a standard API for curated registries.

### 3. Direct Configuration / Private Discovery

This approach is used for tightly coupled systems, private agents, or development purposes, where clients are directly configured with Agent Card information or URLs.

- **Mechanism:** Client applications utilize hardcoded details, configuration files, environment variables, or proprietary APIs for discovery.
- **Process:** The process is specific to the application's deployment and configuration strategy.
- **Advantages:** This method is straightforward for establishing connections within known, static relationships.
- **Considerations:**
    - Inflexible for dynamic discovery scenarios.
    - Changes to Agent Card information necessitate client reconfiguration.
    - Proprietary API-based discovery also lacks standardization.

## Securing Agent Cards

Agent Cards include sensitive information, such as:

- URLs for internal or restricted agents.
- Descriptions of sensitive skills.

### Protection Mechanisms

To mitigate risks, the following protection mechanisms should be considered:

- **Authenticated Agent Cards:** We recommend the use of [authenticated extended agent cards](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/docs/specification.md#3111-get-extended-agent-card) for sensitive information or for serving a more detailed version of the card.
- **Secure Endpoints:** Implement access controls on the HTTP endpoint serving the Agent Card (e.g., `/.well-known/agent-card.json` or registry API). The methods include:
    - Mutual TLS (mTLS)
    - Network restrictions (e.g., IP ranges)
    - HTTP Authentication (e.g., OAuth 2.0)

- **Registry Selective Disclosure:** Registries return different Agent Cards based on the client's identity and permissions.

Any Agent Card containing sensitive data must be protected with authentication and authorization mechanisms. The A2A specification strongly recommends the use of out-of-band dynamic credentials rather than embedding static secrets within the Agent Card.

## Caching Considerations

Agent Cards describe an agent's capabilities and typically change infrequently — for example, when skills are added or authentication requirements are updated. Applying standard HTTP caching practices to Agent Card endpoints reduces unnecessary network requests while ensuring clients eventually receive updated information.

### Server Guidance

Servers hosting Agent Card endpoints should include HTTP caching headers in their responses. The `Cache-Control` header with an appropriate `max-age` directive allows clients and intermediaries to cache the card for a specified duration. Including an `ETag` header — derived from the card's `version` field or a content hash — enables clients to make conditional requests and avoid re-downloading unchanged cards.

### Client Guidance

Clients fetching Agent Cards should honor standard HTTP caching semantics. When a cached card expires, clients should use conditional requests (for example, `If-None-Match` with the stored `ETag` or `If-Modified-Since`) rather than unconditionally re-fetching the full card. When the server does not provide caching headers, clients may apply a reasonable default cache duration.

For Extended Agent Cards, clients should also follow the session-scoped caching guidance described in the [specification](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/docs/specification.md#133-extended-agent-card-access-control).

For normative requirements, see [Section 8.6](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/docs/specification.md#86-caching) of the specification.

## Future Considerations

The A2A community explores standardizing registry interactions or advanced discovery protocols.

---

## Life of a Task

In the Agent2Agent (A2A) Protocol, interactions vary widely. They range from
simple, stateless exchanges to complex, long-running processes. When an agent
receives a message from a client, it can respond in one of two ways:

- **Respond with a Stateless `Message`**: Use this for immediate, self-contained
    interactions. They finish without any further state to manage.
- **Initiate a Stateful `Task`**: The agent runs a `Task` through a defined
    lifecycle. It reports progress and asks for input as needed, until it
    reaches an interrupted state (such as `input-required` or `auth-required`) or
    a terminal state (such as `completed`, `canceled`, `rejected`, or `failed`).

## Group Related Interactions

A `contextId` is a key identifier. It groups multiple `Task` objects and
independent `Message` objects. This gives continuity across a series of
interactions.

- When a client sends a message for the first time, the agent responds
    with a new `contextId`. If a task is initiated, it will also have a `taskId`.
- To continue a previous interaction, clients send later messages with the same
    `contextId`.
- Clients optionally attach the `taskId` to a subsequent message to
    indicate that it continues that specific task.

The `contextId` enables collaboration toward a common goal, or a shared session
across several tasks that may run at once. Internally, an A2A agent (especially
one using an LLM) uses the `contextId` to manage its conversational state or its
LLM context.

## Agent Response: Message or Task

The choice between responding with a `Message` or a `Task` depends on the
nature of the interaction and the agent's capabilities:

- **Messages for Trivial Interactions**: Use `Message` objects for transactional
    interactions. These need no long-running processing or complex state. An agent
    might use messages to agree on the scope of a task before it commits to a
    `Task` object.
- **Tasks for Stateful Interactions**: An agent maps an incoming message to a
    supported capability. When that capability needs substantial, trackable work
    over a longer period, the agent responds with a `Task` object.

Conceptually, agents operate at different levels of complexity:

- **Message-only Agents**: Always respond with `Message` objects. They
    typically don't manage complex state or long-running executions, and use
    `contextId` to tie messages together. These agents might directly wrap LLM
    invocations and simple tools.
- **Task-generating Agents**: Always respond with `Task` objects. Even plain
    responses are modeled as completed tasks. Once a task is created, the agent
    returns only `Task` objects; once a task is complete, no more messages can be
    sent. This avoids the `Task`-versus-`Message` decision, but it creates
    completed task objects even for simple interactions.
- **Hybrid Agents**: Generate both `Message` and `Task` objects. These agents
    use messages to negotiate agent capability and the scope of work, then send a
    `Task` object to track execution and manage states like `input-required` or
    error handling. In other words, `Message` objects carry the lightweight
    back-and-forth that establishes what should be done, and a `Task` is created
    once there is committed work to execute and observe. As with task-generating
    agents, once a task is created the agent returns only `Task` objects in
    response to subsequent messages, and once a task is complete no more messages
    can be sent to it.

    For a deeper discussion of when to use messages versus tasks, see [A2A protocol: Demystifying Tasks vs Messages](https://discuss.google.dev/t/a2a-protocol-demystifying-tasks-vs-messages/255879).

## Task Refinements

Clients often need to send new requests based on task results or refine the
outputs of previous tasks. This is modeled by starting another interaction using
the same `contextId` as the original task. Clients further hint the agent by
providing references to the original task using `referenceTaskIds` in the
`Message` object. The agent then responds with either a new `Task` or a
`Message`.

## Task Immutability

Once a task reaches a terminal state (completed, canceled, rejected, or failed),
it cannot restart. Any subsequent interaction related to that task, such as a
refinement, must initiate a new task within the same `contextId`. This principle
offers several benefits:

- **Task Immutability.** Clients reliably reference a task and its state,
    artifacts, and messages. This gives a clean mapping of inputs to outputs,
    which helps orchestration and traceability.
- **Clear Unit of Work.** Every new request, refinement, or follow-up becomes
    a distinct task. This simplifies bookkeeping, allows for granular tracking
    of an agent's work, and enables tracing each artifact to a specific unit of
    work.
- **Easier Implementation.** This removes ambiguity for agent developers
    regarding whether to create a new task or restart an existing one.

## Parallel Follow-ups

A2A supports parallel work by enabling agents to create distinct, parallel
tasks for each follow-up message sent within the same `contextId`. This allows
clients to track individual tasks and create new dependent tasks as soon as a
prerequisite task is complete.

For example:

- Task 1: Book a flight to Helsinki.
- Task 2: Based on Task 1, book a hotel.
- Task 3: Based on Task 1, book a snowmobile activity.
- Task 4: Based on Task 2, add a spa reservation to the hotel booking.

## Referencing Previous Artifacts

The serving agent infers the relevant artifact from a referenced task or from the
`contextId`. As the domain expert, it is best placed to resolve ambiguity or spot
missing information. When something is ambiguous, the agent returns an
`input-required` state to ask the client for clarification. The client then names
the artifact in its response, and can add artifact references (`artifactId`,
`taskId`) in `Part` metadata.

## Tracking Artifact Mutation

Follow-up or refinement tasks often create new artifacts based on older ones. Track these mutations so that later interactions use only the most recent version. Think of it as a version history, where each new artifact links to the one before it.

The client is best placed to manage this artifact linkage. The client decides what counts as an acceptable result and can accept or reject new versions. So the serving agent shouldn't track artifact mutations, and this linkage is not part of the A2A protocol specification. Clients should keep the version history on their end and show the user the latest acceptable version.

To help client-side tracking, serving agents should reuse a consistent `artifact-name` when they generate a refined version of an existing artifact.

For follow-up or refinement tasks, the client should name the exact artifact it wants to refine — ideally the "latest" version from its perspective. If the client provides no artifact reference, the serving agent can:

- Attempt to infer the intended artifact based on the current `contextId`.
- If there is ambiguity or insufficient context, the agent should respond with an `input-required` task state to request clarification from the client.

## Example Follow-up Scenario

The following example illustrates a typical task flow with a follow-up:

1. Client sends a message to the agent:

    ```json
    {
      "jsonrpc": "2.0",
      "id": "req-001",
      "method": "SendMessage",
      "params": {
        "message": {
          "role": "user",
          "parts": [
            {
              "text": "Generate an image of a sailboat on the ocean."
            }
          ],
          "messageId": "msg-user-001"
        }
      }
    }
    ```

2. Agent responds with a boat image (completed task):

    ```json
    {
      "jsonrpc": "2.0",
      "id": "req-001",
      "result": {
        "task": {
          "id": "task-boat-gen-123",
          "contextId": "ctx-conversation-abc",
          "status": {
            "state": "TASK_STATE_COMPLETED"
          },
          "artifacts": [
            {
              "artifactId": "artifact-boat-v1-xyz",
              "name": "sailboat_image.png",
              "description": "A generated image of a sailboat on the ocean.",
              "parts": [
                {
                  "filename": "sailboat_image.png",
                  "mediaType": "image/png",
                  "raw": "base64_encoded_png_data_of_a_sailboat"
                }
              ]
            }
          ]
        }
      }
    }
    ```

3. Client asks to color the boat red. This refinement request refers to the
    previous `taskId` and uses the same `contextId`.

    ```json
    {
      "jsonrpc": "2.0",
      "id": "req-002",
      "method": "SendMessage",
      "params": {
        "message": {
          "role": "user",
          "messageId": "msg-user-002",
          "contextId": "ctx-conversation-abc",
          "referenceTaskIds": [
            "task-boat-gen-123"
          ],
          "parts": [
            {
              "text": "Please modify the sailboat to be red."
            }
          ]
        }
      }
    }
    ```

4. Agent responds with a new image artifact (new task, same context, same
    artifact name): The agent creates a new task within the same `contextId`. The
    new boat image artifact keeps the same name but has a new `artifactId`.

    ```json
    {
      "jsonrpc": "2.0",
      "id": "req-002",
      "result": {
        "task": {
          "id": "task-boat-color-456",
          "contextId": "ctx-conversation-abc",
          "status": {
            "state": "TASK_STATE_COMPLETED"
          },
          "artifacts": [
            {
              "artifactId": "artifact-boat-v2-red-pqr",
              "name": "sailboat_image.png",
              "description": "A generated image of a red sailboat on the ocean.",
              "parts": [
                {
                  "filename": "sailboat_image.png",
                  "mediaType": "image/png",
                  "raw": "base64_encoded_png_data_of_a_RED_sailboat"
                }
              ]
            }
          ]
        }
      }
    }
    ```

---

## Streaming and Asynchronous Operations for Long-Running Tasks

The Agent2Agent (A2A) protocol is explicitly designed to handle tasks that might not complete immediately. Many AI-driven operations are often long-running, involve multiple steps, produce incremental results, or require human intervention. A2A provides mechanisms for managing such asynchronous interactions, ensuring that clients receive updates effectively, whether they remain continuously connected or operate in a more disconnected fashion.

## Streaming with Server-Sent Events (SSE)

For tasks that produce incremental results (like generating a long document or streaming media) or provide ongoing status updates, A2A supports real-time communication using Server-Sent Events (SSE). This approach is ideal when the client is able to maintain an active HTTP connection with the A2A Server.

The following key features detail how SSE streaming is implemented and managed within the A2A protocol:

- **Server Capability:** The A2A Server must indicate its support for streaming by setting `capabilities.streaming: true` in its Agent Card.

- **Initiating a Stream:** The client uses the `SendStreamingMessage` RPC method to send an initial message (for example, a prompt or command) and simultaneously subscribe to updates for that task.

- **Server Response and Connection:** If the subscription is successful, the server responds with an HTTP 200 OK status and a `Content-Type: text/event-stream`. This HTTP connection remains open for the server to push events to the client.

- **Event Structure and Types:** The server sends events over this stream. Each event's `data` field contains a JSON-RPC 2.0 Response object, typically a `SendStreamingMessageResponse`. The `result` field of the `SendStreamingMessageResponse` contains:

    - [`Task`](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/docs/specification.md#411-task): Represents the current state of the work.
    - [`TaskStatusUpdateEvent`](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/docs/specification.md#421-taskstatusupdateevent): Communicates changes in the task's lifecycle state (for example, from `working` to `input-required` or `completed`). It also provides intermediate messages from the agent.
    - [`TaskArtifactUpdateEvent`](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/docs/specification.md#422-taskartifactupdateevent): Delivers new or updated Artifacts generated by the task. This is used to stream large files or data structures in chunks, with fields like `append` and `lastChunk` to help reassemble.

- **Stream Termination:** When a task reaches a terminal or interrupted state (e.g., `COMPLETED`, `FAILED`, `CANCELED`, `REJECTED`, or `INPUT_REQUIRED`), the server closes the stream and sends no further updates.

- **Resubscription:** If a client's SSE connection breaks prematurely while a task is still active, the client is able to attempt to reconnect to the stream using the `SubscribeToTask` RPC method.

### When to Use Streaming

Streaming with SSE is best suited for:

- Real-time progress monitoring of long-running tasks.
- Receiving large results (artifacts) incrementally.
- Interactive, conversational exchanges where immediate feedback or partial responses are beneficial.
- Applications requiring low-latency updates from the agent.

### Protocol Specification References

Refer to the Protocol Specification for detailed structures:

- [`SendStreamingMessage`](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/docs/specification.md#312-send-streaming-message)
- [`SubscribeToTask`](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/docs/specification.md#316-subscribe-to-task)

## Push Notifications for Disconnected Scenarios

For very long-running tasks (for example, lasting minutes, hours, or even days) or when clients are unable to or prefer not to maintain persistent connections (like mobile clients or serverless functions), A2A supports asynchronous updates using push notifications. This allows the A2A Server to actively notify a client-provided webhook when a significant task update occurs.

The following key features detail how push notifications are implemented and managed within the A2A protocol:

- **Server Capability:** The A2A Server must indicate its support for this feature by setting `capabilities.pushNotifications: true` in its Agent Card.
- **Configuration:** The client provides a [`TaskPushNotificationConfig`](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/docs/specification.md#431-taskpushnotificationconfig) to the server. This configuration is supplied:
    - Within the initial `SendMessage` or `SendStreamingMessage` request, or
    - Separately, using the `CreateTaskPushNotificationConfig` RPC method for an existing task.
    The `TaskPushNotificationConfig` includes a `url` (the HTTPS webhook URL), an optional `token` (for client-side validation), and optional `authentication` details (for the A2A Server to authenticate to the webhook).
- **Notification Trigger:** The A2A Server decides when to send a push notification, typically when a task reaches a significant state change (for example, terminal state, `input-required`, or `auth-required`).
- **Notification Payload:** The A2A protocol defines the HTTP body payload as a [`StreamResponse`](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/docs/specification.md#323-stream-response) object, matching the format used in streaming operations. The payload contains one of: `task`, `message`, `statusUpdate`, or `artifactUpdate`. See [Push Notification Payload](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/docs/specification.md#433-push-notification-payload) for detailed structure.
- **Client Action:** Upon receiving a push notification (and successfully verifying its authenticity), the client typically uses the `GetTask` RPC method with the `taskId` from the notification to retrieve the complete, updated `Task` object, including any new artifacts.

### When to Use Push Notifications

Push notifications are ideal for:

- Very long-running tasks that can take minutes, hours, or days to complete.
- Clients that cannot or prefer not to maintain persistent connections, such as mobile applications or serverless functions.
- Scenarios where clients only need to be notified of significant state changes rather than continuous updates.

### Protocol Specification References

Refer to the Protocol Specification for detailed structures:

- [`CreateTaskPushNotificationConfig`](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/docs/specification.md#317-create-push-notification-config)
- [`GetTask`](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/docs/specification.md#313-get-task)

### Client-Side Push Notification Service

The `url` specified in `TaskPushNotificationConfig.url` points to a client-side Push Notification Service. This service is responsible for receiving the HTTP POST notification from the A2A Server. Its responsibilities include authenticating the incoming notification, validating its relevance, and relaying the notification or its content to the appropriate client application logic or system.

### Security Considerations for Push Notifications

Security is paramount for push notifications due to their asynchronous and server-initiated outbound nature. Both the A2A Server (sending the notification) and the client's webhook receiver have critical responsibilities.

#### A2A Server Security (when sending notifications to client webhook)

- **Webhook URL Validation:** Servers SHOULD NOT blindly trust and send POST requests to any URL provided by a client. Malicious clients could provide URLs pointing to internal services or unrelated third-party systems, leading to Server-Side Request Forgery (SSRF) attacks or acting as Distributed Denial of Service (DDoS) amplifiers.
    - **Mitigation strategies:** Allowlisting of trusted domains, ownership verification (for example, challenge-response mechanisms), and network controls (e.g., egress firewalls).
- **Authenticating to the Client's Webhook:** The A2A Server MUST authenticate itself to the client's webhook URL according to the scheme specified in `TaskPushNotificationConfig.authentication`. Common schemes include Bearer Tokens (OAuth 2.0), API keys, HMAC signatures, or mutual TLS (mTLS).

#### Client Webhook Receiver Security (when receiving notifications from A2A server)

- **Authenticating the A2A Server:** The webhook endpoint MUST rigorously verify the authenticity of incoming notification requests to ensure they originate from the legitimate A2A Server and not an imposter.
    - **Verification methods:** Verify signatures/tokens (for example, JWT signatures against the A2A Server's trusted public keys, HMAC signatures, or API key validation). Also, validate the `TaskPushNotificationConfig.token` if provided.
- **Preventing Replay Attacks:**
    - **Timestamps:** Notifications SHOULD include a timestamp. The webhook SHOULD reject notifications that are too old.
    - **Nonces/unique IDs:** For critical notifications, consider using unique, single-use identifiers (for example, JWT's `jti` claim or event IDs) to prevent processing duplicate notifications.
- **Secure Key Management and Rotation:** Implement secure key management practices, including regular key rotation, especially for cryptographic keys. Protocols like JWKS (JSON Web Key Set) facilitate key rotation for asymmetric keys.

#### Example Asymmetric Key Flow (JWT + JWKS)

1. Client creates a `TaskPushNotificationConfig` specifying `authentication.scheme: "Bearer"` and possibly an expected `issuer` or `audience` for the JWT.
2. A2A Server, when sending a notification:
    - Generates a JWT, signing it with its private key. The JWT includes claims like `iss` (issuer), `aud` (audience), `iat` (issued at), `exp` (expires), `jti` (JWT ID), and `taskId`.
    - The JWT header indicates the signing algorithm and key ID (`kid`).
    - The A2A Server makes its public keys available through a JWKS endpoint.
3. Client Webhook, upon receiving the notification:
    - Extracts the JWT from the Authorization header.
    - Inspects the `kid` (key ID) in the JWT header.
    - Fetches the corresponding public key from the A2A Server's JWKS endpoint (caching keys is recommended).
    - Verifies the JWT signature using the public key.
    - Validates claims (`iss`, `aud`, `iat`, `exp`, `jti`).
    - Checks the `TaskPushNotificationConfig.token` if provided.

This comprehensive, layered approach to security for push notifications helps ensure that messages are authentic, integral, and timely, protecting both the sending A2A Server and the receiving client webhook infrastructure.

---

## Attribution & Provenance

- **Upstream Repository**: [`a2aproject/A2A` @ `bdd9c9edfaeb`](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/docs/topics/what-is-a2a.md)
- **Copyright**: © The A2A Project Authors
- **License**: [`Apache-2.0`](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/LICENSE)
- **Modifications**: Compiled and normalized from docs/topics/what-is-a2a.md, docs/topics/a2a-and-mcp.md, docs/topics/agent-discovery.md, docs/topics/life-of-a-task.md, docs/topics/streaming-and-async.md into a self-contained Deep Skill reference chapter.
