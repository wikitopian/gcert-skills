# ADK Lifecycle Callbacks, Context Compaction & Prompt Caching

![ADK turn execution lifecycle showing before/after Agent, Model, and Tool callback interception hooks plus SessionService, MemoryService, and ArtifactService persistence — Labels: Deterministic Interception Hooks (Return Override to Short-Circuit), Persistence & Context Services, before_agent_callback, before_model_callback, Gemini Model + after_model, before_tool_callback, Tool Exec + after_tool / agent, SessionService (State), MemoryService (MemoryBank), ArtifactService (GCS), Hook 1, Hook 2, Hook 3, Hook 4, Hook 5-6, Short-Term, Long-Term, Blobs](../../images/adk-callbacks-state-memory.webp "ADK Callbacks, State & Memory Lifecycle: ADK turn execution lifecycle showing before/after Agent, Model, and Tool callback interception hooks plus SessionService, MemoryService, and ArtifactService persistence")
<!-- image-meta: {"file":"../../images/adk-callbacks-state-memory.webp","skill":"gcert-agentic","section":"ADK Callbacks, State & Memory Lifecycle","width":1920,"height":1120,"caption":"ADK turn execution lifecycle showing before/after Agent, Model, and Tool callback interception hooks plus SessionService, MemoryService, and ArtifactService persistence","labels":["Deterministic Interception Hooks (Return Override to Short-Circuit)","Persistence & Context Services","before_agent_callback","before_model_callback","Gemini Model + after_model","before_tool_callback","Tool Exec + after_tool / agent","SessionService (State)","MemoryService (MemoryBank)","ArtifactService (GCS)","Hook 1","Hook 2","Hook 3","Hook 4","Hook 5-6","Short-Term","Long-Term","Blobs","Continue","LlmRequest","ToolCall","Approved","state_delta","Ingest","save_artifact"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

## Types of Callbacks

<div class="language-support-tag">
  <span class="lst-supported">Supported in ADK</span><span class="lst-python">Python v0.1.0</span><span class="lst-typescript">TypeScript v0.2.0</span><span class="lst-go">Go v0.1.0</span><span class="lst-java">Java v0.1.0</span>
</div>

The framework provides different types of callbacks that trigger at various stages of an agent's execution. Understanding when each callback fires and what context it receives is key to using them effectively.

## Agent Lifecycle Callbacks

These callbacks are available on *any* agent that inherits from `BaseAgent` (including `LlmAgent`, `SequentialAgent`, `ParallelAgent`, `LoopAgent`, etc).

> [!NOTE]
    The specific method names or return types may vary slightly by SDK language (e.g., return `None` in Python, return `Optional.empty()` or `Maybe.empty()` in Java). Refer to the language-specific API documentation for details.

> [!WARNING] — **Python: Use the documented callback parameter names**

    In Python, callback function parameter names must match the documented
    names exactly because ADK passes callback arguments by keyword. For example,
    use `callback_context` for agent and model callbacks, and `tool_context` for
    tool callbacks. Renaming these parameters to aliases such as `ctx` will cause
    runtime `TypeError` failures.

    ```python
    # Correct
    def before_agent_callback(callback_context):
        ...

    # Incorrect
    def before_agent_callback(ctx):
        ...
    ```

    | Callback | Required parameter names |
    |---|---|
    | `before_agent_callback` | `callback_context` |
    | `after_agent_callback` | `callback_context` |
    | `before_model_callback` | `callback_context`, `llm_request` |
    | `after_model_callback` | `callback_context`, `llm_response` |
    | `on_model_error_callback` | `callback_context`, `llm_request`, `error` |
    | `before_tool_callback` | `tool`, `args`, `tool_context` |
    | `after_tool_callback` | `tool`, `args`, `tool_context`, `tool_response` |
    | `on_tool_error_callback` | `tool`, `args`, `tool_context`, `error` |

    Only `before_agent_callback` and `after_agent_callback` are fields on every
    `BaseAgent`. The six model and tool callbacks in this table are fields on
    `LlmAgent` only.

> [!NOTE] — **Python: `async` callbacks and lists of callbacks**

    In Python, a callback may be a plain `def` or an `async def`. ADK awaits
    the result either way.

    Every callback field also accepts a list of functions instead of a single
    function. ADK invokes them in the order listed and stops at the first one
    that returns a result: that value becomes the callback result, and the
    remaining callbacks are skipped. What counts as a result differs by family.
    The six `before_`/`after_` agent, model and tool hooks stop only on a
    *truthy* value, so a callback returning `None`, or another falsy value such
    as an empty `dict`, lets the next one run. `on_model_error_callback` and
    `on_tool_error_callback` stop on any value that is not `None`, so an empty
    `dict` from an `on_tool_error_callback` ends the chain, suppresses the
    exception, and becomes the tool result.

    Assign the list to the callback field on the agent:

    ```python
    root_agent = LlmAgent(
        name="my_agent",
        model="gemini-flash-latest",
        before_model_callback=[check_policy, log_request],
    )
    ```

### Before Agent Callback

**When:** Called *immediately before* the agent's `_run_async_impl` (or `_run_live_impl`) method is executed. It runs after the agent's `InvocationContext` is created but *before* its core logic begins.

**Purpose:** Validate the session state through the callback context,
log the start of the agent's run, or return content to skip the agent's core
logic. In ADK Python, changes made through `callback_context.state` are tracked in
`callback_context.actions.state_delta`.

??? "Code"
    === "Python"

        ```python
        --8<-- "examples/python/snippets/callbacks/before_agent_callback.py"
        ```

    === "TypeScript"
        ```typescript
        --8<-- "examples/typescript/snippets/callbacks/before_agent_callback.ts"
        ```

    === "Go"

        ```go
        --8<-- "examples/go/snippets/callbacks/types_of_callbacks/main.go:imports"


        --8<-- "examples/go/snippets/callbacks/types_of_callbacks/main.go:before_agent_example"
        ```

    === "Java"

        ```java
        --8<-- "examples/java/snippets/src/main/java/callbacks/BeforeAgentCallbackExample.java:init"
        ```

**Note on the `before_agent_callback` Example:**

* **What it Shows:** This example demonstrates the `before_agent_callback`. This callback runs *right before* the agent's main processing logic starts for a given request.
* **How it Works:** The callback function (`check_if_agent_should_run`) looks at a flag (`skip_llm_agent`) in the session's state.
    * If the flag is `True`, the callback returns a `types.Content` object. This tells the ADK framework to **skip** the agent's main execution entirely and use the callback's returned content as the final response.
    * If the flag is `False` (or not set), the callback returns `None` or an empty object. This tells the ADK framework to **proceed** with the agent's normal execution (calling the LLM in this case).
* **Expected Outcome:** You'll see two scenarios:
    1. In the session *with* the `skip_llm_agent: True` state, the agent's LLM call is bypassed, and the output comes directly from the callback ("Agent... skipped...").
    2. In the session *without* that state flag, the callback allows the agent to run, and you see the actual response from the LLM (e.g., "Hello!").
* **Understanding Callbacks:** This highlights how `before_` callbacks act as **gatekeepers**, allowing you to intercept execution *before* a major step and potentially prevent it based on checks (like state, input validation, permissions).

### After Agent Callback

**When:** Called *immediately after* the agent's `_run_async_impl` (or `_run_live_impl`) method successfully completes. It does *not* run if the agent was skipped due to `before_agent_callback` returning content. In Python, setting `end_invocation` during the agent's run also skips it, but only on the `run_async` path; `run_live` does not re-check `end_invocation` after `_run_live_impl` finishes, so the callback still runs there.

**Purpose:** Useful for cleanup tasks, post-execution validation, logging the completion of an agent's activity, or modifying final state.

> [!NOTE] — **After Agent Callback output modification limitations**

    The `after_agent_callback` can not fully alter the response output because the agent may have called AI models multiple times and omitted multiple events. So modifying the output is not allowed, although you can *append* additional content. If you want to change an AI model response, consider `after_model_callback`.

??? "Code"
    === "Python"

        ```python
        --8<-- "examples/python/snippets/callbacks/after_agent_callback.py"
        ```

    === "TypeScript"
        ```typescript
        --8<-- "examples/typescript/snippets/callbacks/after_agent_callback.ts"
        ```

    === "Go"

        ```go
        --8<-- "examples/go/snippets/callbacks/types_of_callbacks/main.go:imports"


        --8<-- "examples/go/snippets/callbacks/types_of_callbacks/main.go:after_agent_example"
        ```

    === "Java"

        ```java
        --8<-- "examples/java/snippets/src/main/java/callbacks/AfterAgentCallbackExample.java:init"
        ```

**Note on the `after_agent_callback` Example:**

* **What it Shows:** This example demonstrates the `after_agent_callback`. This callback runs *right after* the agent's main processing logic has finished and produced its result, but *before* that result is finalized and returned.
* **How it Works:** The callback function (`modify_output_after_agent`) checks a flag (`add_concluding_note`) in the session's state.
    * If the flag is `True`, the callback returns a *new* `types.Content` object. This tells the ADK framework to **append** the agent's original output with the content returned by the callback.
    * If the flag is `False` (or not set), the callback returns `None` or an empty object. This tells the ADK framework to **use** the original output generated by the agent.
*   **Expected Outcome:** You'll see two scenarios:
    1. In the session *without* the `add_concluding_note: True` state, the callback allows the agent's original output ("Processing complete!") to be used.
    2. In the session *with* that state flag, the callback intercepts the agent's original output and appends it with its own message ("Concluding note added...").
* **Understanding Callbacks:** This example highlights how `after_` callbacks allow **post-processing**. You can inspect the result of a step and decide whether to let it pass through or add to it. An `after_agent_callback` cannot replace the agent's output: the content it returns is emitted as an *additional* event after the agent's own events.

## LLM Interaction Callbacks

These callbacks are specific to `LlmAgent` and provide hooks around the interaction with the Large Language Model. In Python, `LlmAgent` also accepts an `on_model_error_callback`, which runs when the model call raises an exception. If it returns an `LlmResponse`, the exception is suppressed and that response is used instead. In Go, set `OnModelErrorCallbacks` on `llmagent.Config`. These callbacks run when the model call returns an error. If a callback returns a non-nil `*model.LLMResponse` and a nil error, that response is used instead. If it returns an error, that error replaces the original one.

The model callbacks also run in a live bidirectional session, where the callbacks fire at different points in the turn and blocking has different effects than in a request-response flow. See [Guardrails for live agents](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/live/guardrails.md). In Go, model callbacks, including `OnModelErrorCallbacks`, don't run in a live session.

### Before Model Callback

**When:** Called just before the `generate_content_async` (or equivalent) request is sent to the LLM within an `LlmAgent`'s flow.

**Purpose:** Allows inspection and modification of the request going to the LLM. Use cases include adding dynamic instructions, injecting few-shot examples based on state, modifying model config, implementing guardrails (like profanity filters), or implementing request-level caching.

**Return Value Effect:**
If the callback returns `None` (or a `Maybe.empty()` object in Java), the LLM continues its normal workflow. If the callback returns an `LlmResponse` object, then the call to the LLM is **skipped**. The returned `LlmResponse` is used directly as if it came from the model. This is powerful for implementing guardrails or caching.

??? "Code"
    === "Python"

        ```python
        --8<-- "examples/python/snippets/callbacks/before_model_callback.py"
        ```

    === "TypeScript"
        ```typescript
        --8<-- "examples/typescript/snippets/callbacks/before_model_callback.ts"
        ```

    === "Go"

        ```go
        --8<-- "examples/go/snippets/callbacks/types_of_callbacks/main.go:imports"


        --8<-- "examples/go/snippets/callbacks/types_of_callbacks/main.go:before_model_example"
        ```

    === "Java"

        ```java
        --8<-- "examples/java/snippets/src/main/java/callbacks/BeforeModelCallbackExample.java:init"
        ```

### After Model Callback

**When:** Called just after a response (`LlmResponse`) is received from the LLM, before it's processed further by the invoking agent.

**Purpose:** Allows inspection or modification of the raw LLM response. Use cases include

* logging model outputs,
* reformatting responses,
* censoring sensitive information generated by the model,
* parsing structured data from the LLM response and storing it in `callback_context.state`
* or handling specific error codes.

??? "Code"
    === "Python"

        ```python
        --8<-- "examples/python/snippets/callbacks/after_model_callback.py"
        ```

    === "TypeScript"
        ```typescript
        --8<-- "examples/typescript/snippets/callbacks/after_model_callback.ts"
        ```

    === "Go"

        ```go
        --8<-- "examples/go/snippets/callbacks/types_of_callbacks/main.go:imports"


        --8<-- "examples/go/snippets/callbacks/types_of_callbacks/main.go:after_model_example"
        ```

    === "Java"

        ```java
        --8<-- "examples/java/snippets/src/main/java/callbacks/AfterModelCallbackExample.java:init"
        ```

## Tool Execution Callbacks

These callbacks are also specific to `LlmAgent` and trigger around the execution of tools that the LLM might request, including `FunctionTool` and `AgentTool`. In Python, `LlmAgent` also accepts an `on_tool_error_callback`, which runs when the tool raises an exception. If it returns a `dict`, the exception is suppressed and that `dict` value is used as the tool result. In Go, set `OnToolErrorCallbacks` on `llmagent.Config`. These callbacks run when a tool call fails, except for errors from streaming tools. If a callback returns a non-nil `map[string]any` and a nil error, that map is used as the tool result. If it returns an error, that error replaces the original one.

### Before Tool Callback

**When:** Called just before a specific tool's `run_async` method is invoked, after the LLM has generated a function call for it.

**Purpose:** Allows inspection and modification of tool arguments, performing authorization checks before execution, logging tool usage attempts, or implementing tool-level caching.

**Return Value Effect:**

1. If the callback returns `None` (or a `Maybe.empty()` object in Java), the tool's `run_async` method is executed with the (potentially modified) `args`.
2. If a dictionary (or `Map` in Java) is returned, the tool's `run_async` method is **skipped**. The returned dictionary is used directly as the result of the tool call. This is useful for caching or overriding tool behavior.

> [!NOTE] — **Python: only `None` lets the tool run**

    ADK compares the returned value against `None`, so an empty `dict` counts
    as an override: the tool is skipped and `{}` becomes the tool result.
    Return `None`, not `{}`, when you want the tool to execute. With a list of
    callbacks this applies to the last value produced, because an empty `dict`
    does not stop the chain and is discarded if a later callback returns
    something else.

??? "Code"
    === "Python"

        ```python
        --8<-- "examples/python/snippets/callbacks/before_tool_callback.py"
        ```

    === "TypeScript"
        ```typescript
        --8<-- "examples/typescript/snippets/callbacks/before_tool_callback.ts"
        ```

    === "Go"

        ```go
        --8<-- "examples/go/snippets/callbacks/types_of_callbacks/main.go:imports"
        --8<-- "examples/go/snippets/callbacks/types_of_callbacks/main.go:tool_defs"
        --8<-- "examples/go/snippets/callbacks/types_of_callbacks/main.go:before_tool_example"
        ```

    === "Java"

        ```java
        --8<-- "examples/java/snippets/src/main/java/callbacks/BeforeToolCallbackExample.java:init"
        ```

### After Tool Callback

**When:** Called just after the tool's `run_async` method completes successfully.

**Purpose:** Allows inspection and modification of the tool's result before it's sent back to the LLM (potentially after summarization). Useful for logging tool results, post-processing or formatting results, or saving specific parts of the result to the session state.

**Return Value Effect:**

1. If the callback returns `None` (or a `Maybe.empty()` object in Java), the original `tool_response` is used.
2. If a new dictionary is returned, it **replaces** the original `tool_response`. This allows modifying or filtering the result seen by the LLM.

> [!NOTE] — **Python: `tool_response` types and return values**

    ADK wraps a non-`dict` result into `{"result": <value>}` only *after* the
    callback has run, so a tool annotated `-> str` hands your
    `after_tool_callback` a `str`, not a `dict`. Check the type before calling
    dictionary methods on it.

    ADK also compares the returned value against `None`, so returning `{}`
    replaces the tool response with `{}`. Return `None` to keep the original.

??? "Code"
    === "Python"

        ```python
        --8<-- "examples/python/snippets/callbacks/after_tool_callback.py"
        ```

    === "TypeScript"
        ```typescript
        --8<-- "examples/typescript/snippets/callbacks/after_tool_callback.ts"
        ```

    === "Go"

        ```go
        --8<-- "examples/go/snippets/callbacks/types_of_callbacks/main.go:imports"
        --8<-- "examples/go/snippets/callbacks/types_of_callbacks/main.go:tool_defs"
        --8<-- "examples/go/snippets/callbacks/types_of_callbacks/main.go:after_tool_example"
        ```

    === "Java"

        ```java
        --8<-- "examples/java/snippets/src/main/java/callbacks/AfterToolCallbackExample.java:init"
        ```

---

## Design Patterns and Best Practices for Callbacks

Callbacks offer powerful hooks into the agent lifecycle. Here are common design patterns illustrating how to leverage them effectively in ADK, followed by best practices for implementation.

## Design Patterns

These patterns demonstrate typical ways to enhance or control agent behavior using callbacks:

### 1. Guardrails & Policy Enforcement { #guardrails-policy-enforcement }

**Pattern Overview:**
Intercept requests before they reach the LLM or tools to enforce rules.

**Implementation:**
- Use `before_model_callback` to inspect the `LlmRequest` prompt
- Use `before_tool_callback` to inspect tool arguments
- If a policy violation is detected (e.g., forbidden topics, profanity):
  - Return a predefined response (`LlmResponse` or `dict`/`Map`) to block the operation
  - Optionally update `context.state` to log the violation

**Example Use Case:**
A `before_model_callback` checks `llm_request.contents` for sensitive keywords and returns a standard "Cannot process this request" `LlmResponse` if found, preventing the LLM call.

### 2. Dynamic State Management { #dynamic-state-management }

**Pattern Overview:**
Read from and write to session state within callbacks to make agent behavior context-aware and pass data between steps.

**Implementation:**
- Access `callback_context.state` or `tool_context.state`
- Modifications (`state['key'] = value`) are automatically tracked in the subsequent `Event.actions.state_delta`
- Changes are persisted by the `SessionService`

**Example Use Case:**
An `after_tool_callback` saves a `transaction_id` from the tool's result to `tool_context.state['last_transaction_id']`. A later `before_agent_callback` might read `state['user_tier']` to customize the agent's greeting.

### 3. Logging and Monitoring { #logging-and-monitoring }

**Pattern Overview:**
Add detailed logging at specific lifecycle points for observability and debugging.

**Implementation:**
- Implement callbacks (e.g., `before_agent_callback`, `after_tool_callback`, `after_model_callback`)
- Print or send structured logs containing:
  - Agent name
  - Tool name
  - Invocation ID
  - Relevant data from the context or arguments

**Example Use Case:**
Log messages like `INFO: [Invocation: e-123] Before Tool: search_api - Args: {'query': 'ADK'}`.

### 4. Caching { #caching }

**Pattern Overview:**
Avoid redundant LLM calls or tool executions by caching results.

**Implementation Steps:**
1. **Before Operation:** In `before_model_callback` or `before_tool_callback`:
   - Generate a cache key based on the request/arguments
   - Check `context.state` (or an external cache) for this key
   - If found, return the cached `LlmResponse` or result directly

2. **After Operation:** If cache miss occurred:
   - Use the corresponding `after_` callback to store the new result in the cache using the key

**Example Use Case:**
`before_tool_callback` for `get_stock_price(symbol)` checks `state[f"cache:stock:{symbol}"]`. If present, returns the cached price; otherwise, allows the API call and `after_tool_callback` saves the result to the state key.

### 5. Request/Response Modification { #request-response-modification }

**Pattern Overview:**
Alter data just before it's sent to the LLM/tool or just after it's received.

**Implementation Options:**
- **`before_model_callback`:** Modify `llm_request` (e.g., add system instructions based on `state`)
- **`after_model_callback`:** Modify the returned `LlmResponse` (e.g., format text, filter content)
- **`before_tool_callback`:** Modify the tool `args` dictionary (or Map in Java)
- **`after_tool_callback`:** Modify the `tool_response`, the tool's raw return value (or Map in Java)

**Example Use Case:**
`before_model_callback` appends "User language preference: Spanish" to `llm_request.config.system_instruction` if `context.state['lang'] == 'es'`.

### 6. Conditional Skipping of Steps { #conditional-skipping-of-steps }

**Pattern Overview:**
Prevent standard operations (agent run, LLM call, tool execution) based on certain conditions.

**Implementation:**
- Return a value from a `before_` callback to skip the normal execution:
  - `Content` from `before_agent_callback`
  - `LlmResponse` from `before_model_callback`
  - `dict` from `before_tool_callback`
- The framework interprets this returned value as the result for that step

**Example Use Case:**
`before_tool_callback` checks `tool_context.state['api_quota_exceeded']`. If `True`, it returns `{'error': 'API quota exceeded'}`, preventing the actual tool function from running.

### 7. Tool-Specific Actions (Authentication & Summarization Control) { #tool-specific-actions-authentication-summarization-control }

**Pattern Overview:**
Handle actions specific to the tool lifecycle, primarily authentication and controlling LLM summarization of tool results.

**Implementation:**
Use `ToolContext` within tool callbacks (`before_tool_callback`, `after_tool_callback`):

- **Authentication:** Call `tool_context.request_credential(auth_config)` in `before_tool_callback` if credentials are required but not found (e.g., via `tool_context.get_auth_response` or state check). This initiates the auth flow.
- **Summarization:** Set `tool_context.actions.skip_summarization = True` if the raw dictionary output of the tool should be passed back to the LLM or potentially displayed directly, bypassing the default LLM summarization step.

**Example Use Case:**
A `before_tool_callback` for a secure API checks for an auth token in state; if missing, it calls `request_credential`. An `after_tool_callback` for a tool returning structured JSON might set `skip_summarization = True`.

### 8. Artifact Handling { #artifact-handling }

**Pattern Overview:**
Save or load session-related files or large data blobs during the agent lifecycle.

**Implementation:**
- **Saving:** Use `await callback_context.save_artifact` / `await tool_context.save_artifact` to store data:
  - Generated reports
  - Logs
  - Intermediate data
- **Loading:** Use `await callback_context.load_artifact` / `await tool_context.load_artifact` to retrieve previously stored artifacts
- **Tracking:** Changes are tracked via `Event.actions.artifact_delta`

**Example Use Case:**
An `after_tool_callback` for a "generate_report" tool saves the output file using `await tool_context.save_artifact("report.pdf", report_part)`. A `before_agent_callback` might load a configuration artifact using `await callback_context.load_artifact("agent_config.json")`.

## Best Practices for Callbacks

### Design Principles

**Keep Focused:**
Design each callback for a single, well-defined purpose (e.g., just logging, just validation). Avoid monolithic callbacks.

**Mind Performance:**
Callbacks execute inline within the agent's processing loop, and the loop waits for each one to finish. In Python, declare a callback `async def` when it must `await` something itself, such as `save_artifact`; ADK awaits it. Either way, avoid long-running or blocking operations, such as network calls or heavy computation. Offload if necessary, but be aware this adds complexity.

### Error Handling

**Handle Errors Gracefully:**
- Use `try...except/catch` blocks within your callback functions
- Log errors appropriately
- Decide if the agent invocation should halt or attempt recovery
- Don't let callback errors crash the entire process

### State Management

**Manage State Carefully:**
- Be deliberate about reading from and writing to `context.state`
- Changes are immediately visible within the _current_ invocation and persisted at the end of the event processing
- Use specific state keys rather than modifying broad structures to avoid unintended side effects
- Consider using state prefixes (`State.APP_PREFIX`, `State.USER_PREFIX`, `State.TEMP_PREFIX`) for clarity, especially with persistent `SessionService` implementations

### Reliability

**Consider Idempotency:**
If a callback performs actions with external side effects (e.g., incrementing an external counter), design it to be idempotent (safe to run multiple times with the same input) if possible, to handle potential retries in the framework or your application.

### Testing & Documentation

**Test Thoroughly:**
- Unit test your callback functions using mock context objects
- Perform integration tests to ensure callbacks function correctly within the full agent flow

**Ensure Clarity:**
- Use descriptive names for your callback functions
- Add clear docstrings explaining their purpose, when they run, and any side effects (especially state modifications)

**Use Correct Context Type:**
Use the context type your SDK documents for the hook you are implementing. In Python, a unified `Context` type supersedes `CallbackContext` and `ToolContext`, so prefer `Context` for new code; the older names remain for backward compatibility and you may still encounter them in existing code. See [Context objects](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/context/index.md) for the full set of context types.

By applying these patterns and best practices, you can effectively use callbacks to create more robust, observable, and customized agent behaviors in ADK.

---

## Context caching with Gemini

<div class="language-support-tag">
  <span class="lst-supported">Supported in ADK</span><span class="lst-python">Python v1.15.0</span><span class="lst-java">Java v0.1.0</span><span class="lst-kotlin">Kotlin v0.7.0</span>
</div>

When working with agents to complete tasks, you may want to reuse extended
instructions or large sets of data across multiple agent requests to a
generative AI model. Resending this data for each agent request is slow,
inefficient, and can be expensive. Using context caching features in generative
AI models can significantly speed up responses and lower the number of tokens
sent to the model for each request.

The ADK Context Caching feature allows you to cache request data with generative
AI models that support it, including Gemini 2.0 and higher models. This document
explains how to configure and use this feature.

> [!NOTE] — **Experimental**
    The `ContextCacheConfig` class is experimental and its API or behavior may
    change in future releases. In Python, constructing one emits a warning; in
    Kotlin, it requires `@OptIn(ExperimentalContextCachingFeature::class)`.

## Configure context caching

You configure the context caching feature at the ADK `App` object level,
which wraps your agent. Use the `ContextCacheConfig` class to configure
these settings, as shown in the following code sample:

=== "Python"

    ```python
    from google.adk import Agent
    from google.adk.apps.app import App
    from google.adk.agents.context_cache_config import ContextCacheConfig

    root_agent = Agent(
      name='my_caching_agent',
      # configure an agent using Gemini 2.0 or higher
    )

    # Create the app with context caching configuration
    app = App(
        name='my-caching-agent-app',
        root_agent=root_agent,
        context_cache_config=ContextCacheConfig(
            min_tokens=2048,    # Minimum tokens to trigger caching
            ttl_seconds=600,    # Store for up to 10 minutes
            cache_intervals=5,  # Refresh after 5 uses
        ),
    )
    ```

=== "Java"

    ```java
    import com.google.adk.agents.BaseAgent;
    import com.google.adk.agents.ContextCacheConfig;
    import com.google.adk.apps.App;
    import java.time.Duration;

    // Create the app with context caching configuration
    App app = App.builder()
                 .name("my-caching-agent-app")
                 .rootAgent(rootAgent)
                 .contextCacheConfig(
                     new ContextCacheConfig(
                         5, /* cache_intervals (max invocations) */
                         Duration.ofMinutes(10), /* ttl */
                         2048 /* min_tokens */))
                 .build();
    ```

=== "Kotlin"

    ```kotlin
    import com.google.adk.kt.agents.ContextCacheConfig
    import com.google.adk.kt.agents.LlmAgent
    import com.google.adk.kt.annotations.ExperimentalContextCachingFeature
    import com.google.adk.kt.apps.App
    import com.google.adk.kt.models.Gemini
    import com.google.adk.kt.types.HttpOptions
    import kotlin.time.Duration.Companion.minutes
    import kotlin.time.Duration.Companion.seconds

    val rootAgent =
        LlmAgent(
            name = "my_caching_agent",
            // configure an agent using Gemini 2.0 or higher
            model = Gemini(name = "gemini-flash-latest"),
        )

    // Create the app with context caching configuration
    @OptIn(ExperimentalContextCachingFeature::class)
    val app =
        App(
            appName = "my-caching-agent-app",
            rootAgent = rootAgent,
            contextCacheConfig =
                ContextCacheConfig(
                    // Gemini applies its own minimum cacheable size, which varies by model
                    minTokens = 8192,
                    ttl = 10.minutes, // Store for up to 10 minutes
                    cacheIntervals = 5, // Refresh after 5 uses
                    // On timeout the create fails and the request proceeds uncached.
                    createHttpOptions = HttpOptions(timeout = 10.seconds),
                ),
        )
    ```

## Configuration settings

The `ContextCacheConfig` class has the following settings that control how
caching works for your agent. When you configure these settings, they apply to
all agents within your app.

-   **`min_tokens`** (int): The minimum number of tokens required to enable
    caching. This setting allows you to avoid the overhead of caching for very
    small requests where the performance benefit would be negligible. ADK
    compares the setting against the previous request's prompt token count, so
    the first request in a session is never cached. Defaults to `0`.
-   **`ttl_seconds`** (int): The time-to-live (TTL) for the cache in seconds.
    This setting determines how long the cached content is stored before it is
    refreshed. Must be greater than `0`. Defaults to `1800` (30 minutes).
-   **`cache_intervals`** (int): The maximum number of times the same cached
    content can be used before it expires. This setting allows you to
    control how frequently the cache is updated, even if the TTL has not
    expired. Must be between `1` and `100`. Defaults to `10`.
-   **`create_http_options`** (HttpOptions): The HTTP options for the cache
    creation call, which lets you set a timeout on it. If the call times out,
    it fails and the request proceeds without caching. Available in Python and
    Kotlin; defaults to none.

## Check whether the cache is being used

<div class="language-support-tag">
   <span class="lst-supported">Supported in ADK</span><span class="lst-kotlin">Kotlin v0.6.0</span>
</div>

When caching is enabled, an event backed by an LLM response can carry a
`CacheMetadata` reporting what the cache did for that call. It is null when
caching is disabled, and also when the call produced no cache information, so
check for it before reading it. When present it has two states: an **active
cache**, where `cacheName`, `expireTime` and `invocationsUsed` are all set, and
a **fingerprint-only** state, where all three are null.

```kotlin
--8<-- "examples/kotlin/snippets/context/CacheMetadataExample.kt:cache_metadata"
```

`expireSoon` means the cache expires within about two minutes, or has already
expired. It is a signal for your own code, not something ADK acts on: ADK keeps
reusing a cache until it is actually past `expireTime`, has run past
`cacheIntervals`, or its cached prefix changes.

Token counts are not on `CacheMetadata`; read them from `LlmResponse.usageMetadata`.

## Next steps

For a full implementation of how to use and test the context caching feature,
see the following sample:

-   [`cache_analysis`](https://github.com/google/adk-python/tree/main/contributing/samples/context_management/cache_analysis):
    A code sample that demonstrates how to analyze the performance of context
    caching.

If your use case requires that you provide instructions that are used throughout
a session, consider using the `static_instruction` parameter for an agent, which
allows you to amend the system instructions for a generative model. For more
details, see this sample code:

-   [`static_instruction`](https://github.com/google/adk-python/tree/main/contributing/samples/context_management/static_instruction):
    An implementation of a digital pet agent using static instructions.

---

## Compress agent context for performance

<div class="language-support-tag">
  <span class="lst-supported">Supported in ADK</span><span class="lst-python">Python v1.16.0</span><span class="lst-go">Go v2.3.0</span><span class="lst-java">Java v0.2.0</span><span class="lst-typescript">TypeScript v0.6.0</span><span class="lst-kotlin">Kotlin v0.7.0</span>

</div>

As an ADK agent runs it collects *context* information, including user
instructions, retrieved data, tool responses, and generated content. As the size
of this context data grows, agent processing times typically also increase.
More and more data is sent to the generative AI model used by the agent,
increasing processing time and slowing down responses. ADK Context
Compaction feature is designed to reduce the size of context as an agent
is running by summarizing older session history—including instructions, inputs, and model responses. By maintaining a compact context window, this process **optimizes latency and reduces costs** while ensuring the agent retains access to essential recent interactions.

Compaction runs automatically based on the rules you set in the
`EventsCompactionConfig`. Token-based compaction is checked before a model call
in SingleFlow via the `CompactionRequestProcessor`, and again in the `Runner`
after each invocation. Sliding-window compaction runs in the `Runner` after each
invocation completes.

## Choose your strategy

You can manage your session's data using the following strategies within `EventsCompactionConfig`:

- **Token-Based (Primary)**: Triggers cleanup based on the actual volume of tokens consumed. This acts as an absolute safety net and is ideal for unpredictable workloads, like when users paste massive code blocks or upload large files.
- **Sliding Window (Turn-Based)**: Triggers cleanup after a fixed number of conversational turns. This is useful for regular, predictable text chats.

If you configure both compaction strategies, the system prioritizes token-based compaction. When the session length exceeds your defined token threshold, the system triggers token-based compaction and skips sliding-window compaction for that turn.

## Token-based compaction

Token-based compaction triggers context management based on the volume of tokens or data, rather than the number of events or turns.

### Configuration settings

Add token-based compaction to your agent workflow by adding an `EventsCompactionConfig` setting to the App object. You must specify the following:

- **`token_threshold`**: The safety limit of tokens that automatically triggers tail-retention compaction once reached.
- **`event_retention_size`**: The number of recent events/interactions kept in "raw" un-compacted format when compaction is triggered. This maintains immediate conversational context and pronoun resolution.

To implement token-based compaction in your project, use the following configuration:

=== "Python"

    ```python
    # 1. Correct the import path to use the google.adk namespace
    from google.adk.apps.app import App, EventsCompactionConfig
    from google.adk.agents import Agent

    # 2. Initialize your root agent (required for App setup)
    root_agent = Agent(
        name="my_root_agent",
        description="Main coordinating agent for the workflow."
    )

    # 3. Token-based configuration: Activates the priority/pre-call layer
    compaction_config = EventsCompactionConfig(
        token_threshold=4000,     # Triggers compaction when actual token count exceeds this
        event_retention_size=5    # Number of recent raw events to keep intact when token limit is hit
    )

    # 4. Register with required name and root_agent fields, and the config object
    app = App(
        name="my_compacting_agent_app",
        root_agent=root_agent,
        events_compaction_config=compaction_config
    )
    ```

=== "Go"

    ```go
    import (
        "google.golang.org/adk/v2/runner"
        "google.golang.org/adk/v2/session/compaction"
    )

    // Set both fields, or runner.New returns an error.
    r, err := runner.New(runner.Config{
        AppName:        "my_compacting_agent_app",
        Agent:          rootAgent,
        SessionService: sessionService,
        Compaction: &compaction.Config{
            TokenThreshold:     4000, // Compact once the prompt reaches this many tokens.
            EventRetentionSize: 5,    // Number of recent raw events to keep intact.
        },
    })
    ```

## Sliding window compaction

The Context Compaction feature uses a *sliding window* approach for collecting
and summarizing agent workflow event data within a
[Session](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/sessions/session/). When you configure this feature in your
agent, it summarizes data from older events once it reaches a threshold of a
specific number of new invocations within the current Session.

```python
## (Optional) Invocation-based, sliding window as supplementary setting
compaction_config = EventsCompactionConfig(
    compaction_interval=10,   # Number of new invocations between standard compactions
    overlap_size=2,           # Number of prior invocations to retain as overlapping context
)
```

## Configure context compaction

Add context compaction to your agent workflow by adding an Events Compaction
Configuration setting to the App object (Python/Java/Kotlin), by configuring `contextCompactors`
on the `LlmAgent` (TypeScript), or by setting `Compaction` on the runner
configuration (Go). As part of the
configuration, you must specify a compaction interval and overlap size (Python/Java),
a compaction interval and optionally an overlap size (Go),
or a token threshold and event retention size (TypeScript/Kotlin/Go), as shown
in the following sample code:

=== "Python"

    ```python
    from google.adk.apps.app import App
    from google.adk.apps.app import EventsCompactionConfig

    app = App(
        name='my-agent',
        root_agent=root_agent,
        events_compaction_config=EventsCompactionConfig(
            compaction_interval=3,  # Trigger compaction every 3 new invocations.
            overlap_size=1          # Include last invocation from the previous window.
        ),
    )
    ```

=== "Java"

    ```java
    import com.google.adk.apps.App;
    import com.google.adk.summarizer.EventsCompactionConfig;

    App app = App.builder()
        .name("my-agent")
        .rootAgent(rootAgent)
        .eventsCompactionConfig(EventsCompactionConfig.builder()
            .compactionInterval(3)  // Trigger compaction every 3 new invocations.
            .overlapSize(1)         // Include last invocation from the previous window.
            .build())
        .build();
    ```

=== "TypeScript"

    ```typescript
    import {Gemini, LlmAgent, LlmSummarizer, TokenBasedContextCompactor} from '@google/adk';

    const agent = new LlmAgent({
      name: 'my-agent',
      model: 'gemini-flash-latest',
      contextCompactors: [
        new TokenBasedContextCompactor({
          tokenThreshold: 1000, // Trigger compaction when session exceeds 1000 tokens.
          eventRetentionSize: 1, // Keep at least 1 raw event (overlap).
          summarizer: new LlmSummarizer({
            llm: new Gemini({model: 'gemini-flash-latest'}),
          }),
        }),
      ],
    });
    ```

=== "Kotlin"

    ```kotlin
    import com.google.adk.kt.apps.App
    import com.google.adk.kt.summarizer.EventsCompactionConfig

    // tokenThreshold and eventRetentionSize must be set together; either alone throws.
    // Kotlin also accepts the compactionInterval/overlapSize pair used in the other tabs.
    val app =
        App(
            appName = "my-agent",
            rootAgent = rootAgent,
            eventsCompactionConfig =
                EventsCompactionConfig(
                    tokenThreshold = 1000, // Compact when the last prompt exceeds 1000 tokens.
                    eventRetentionSize = 1, // Keep at least 1 raw event.
                ),
        )
    ```

=== "Go"

    ```go
    import (
    	"google.golang.org/adk/v2/runner"
    	"google.golang.org/adk/v2/session/compaction"
    )

    // Compaction is set on the runner rather than on an App object.
    r, err := runner.New(runner.Config{
    	AppName:        "my-agent",
    	Agent:          rootAgent,
    	SessionService: sessionService,
    	Compaction: &compaction.Config{
    		CompactionInterval: 3, // Trigger compaction every 3 new invocations.
    		OverlapSize:        1, // Include last invocation from the previous window.
    	},
    })
    ```

Once configured, the ADK `Runner` handles the compaction process each time the
session reaches the configured interval or token threshold.

## Example of context compaction

If you set `compaction_interval` to 3 and `overlap_size` to 1, the event data is
compressed upon completion of invocations 3, 6, 9, and so on. The overlap setting
increases size of the second summary compression, and each summary afterwards,
as shown in Figure 1.

*[Upstream diagram reference: Context compaction example illustration]*
**Figure 1.** Illustration of event compaction configuration with an interval of 3
and overlap of 1.

With this example configuration, the context compression tasks happen as follows:

1.  **Invocation 3 completes**: All 3 invocations are compressed into a summary
1.  **Invocation 6 completes**: Invocations 3 to 6 are compressed, including the
    overlap of 1 prior invocation
1.  **Invocation 9 completes**: Invocations 6 to 9 are compressed, including the
    overlap of 1 prior invocation

## Configuration settings

The configuration settings for this feature control how frequently event data is compressed
and how much data is retained as the agent workflow runs. Optionally, you can configure
a compactor object.

*   **`compaction_interval`**: Set the number of completed new user-initiated
    invocations that triggers compaction of the prior event data. Must be greater
    than `0`, and must be set together with `overlap_size`.
*   **`overlap_size`**: Set how many of the previously compacted invocations are
    included in a newly compacted context set.
*   **`summarizer`**: (Optional) Define a summarizer object including a specific AI model
    to use for summarization. For more information, see
    [Define a Summarizer](#define-summarizer).

### Define a Summarizer {#define-summarizer}
You can customize the process of context compression by defining a summarizer.
The `LlmEventSummarizer` (Python, Java and Kotlin), `LlmSummarizer` (TypeScript)
or `LLMSummarizer` (Go)
class allows you to specify a particular model for summarization.
The following code example demonstrates how to define and configure a custom summarizer:

=== "Python"

    ```python
    from google.adk.apps.app import App, EventsCompactionConfig
    from google.adk.apps.llm_event_summarizer import LlmEventSummarizer
    from google.adk.models import Gemini

    # Define the AI model to be used for summarization:
    summarization_llm = Gemini(model="gemini-flash-latest")

    # Create the summarizer with the custom model:
    my_summarizer = LlmEventSummarizer(llm=summarization_llm)

    # Configure the App with the custom summarizer and compaction settings:
    app = App(
        name='my-agent',
        root_agent=root_agent,
        events_compaction_config=EventsCompactionConfig(
            compaction_interval=3,
            overlap_size=1,
            summarizer=my_summarizer,
        ),
    )
    ```

=== "Java"

    ```java
    import com.google.adk.apps.App;
    import com.google.adk.models.Gemini;
    import com.google.adk.summarizer.EventsCompactionConfig;
    import com.google.adk.summarizer.LlmEventSummarizer;

    // Define the AI model to be used for summarization:
    Gemini summarizationLlm = Gemini.builder()
        .model("gemini-flash-latest")
        .build();

    // Create the summarizer with the custom model:
    LlmEventSummarizer mySummarizer = new LlmEventSummarizer(summarizationLlm);

    // Configure the App with the custom summarizer and compaction settings:
    App app = App.builder()
        .name("my-agent")
        .rootAgent(rootAgent)
        .eventsCompactionConfig(EventsCompactionConfig.builder()
            .compactionInterval(3)
            .overlapSize(1)
            .summarizer(mySummarizer)
            .build())
        .build();
    ```

=== "TypeScript"

    ```typescript
    import {Gemini, LlmAgent, LlmSummarizer, TokenBasedContextCompactor} from '@google/adk';

    // Define the AI model to be used for summarization:
    const summarizationLlm = new Gemini({model: 'gemini-flash-latest'});

    // Create the summarizer with the custom model:
    const mySummarizer = new LlmSummarizer({llm: summarizationLlm});

    // Configure the agent with the custom summarizer and compaction settings:
    const agent = new LlmAgent({
      name: 'my-agent',
      model: 'gemini-flash-latest',
      contextCompactors: [
        new TokenBasedContextCompactor({
          tokenThreshold: 1000,
          eventRetentionSize: 1,
          summarizer: mySummarizer,
        }),
      ],
    });
    ```

=== "Kotlin"

    ```kotlin
    import com.google.adk.kt.apps.App
    import com.google.adk.kt.models.Gemini
    import com.google.adk.kt.summarizer.EventsCompactionConfig
    import com.google.adk.kt.summarizer.LlmEventSummarizer

    // Define the AI model to be used for summarization:
    val summarizationLlm = Gemini(name = "gemini-flash-latest")

    // Create the summarizer with the custom model:
    val mySummarizer = LlmEventSummarizer(model = summarizationLlm)

    // Configure the App with the custom summarizer and compaction settings:
    val app =
        App(
            appName = "my-agent",
            rootAgent = rootAgent,
            eventsCompactionConfig =
                EventsCompactionConfig(
                    compactionInterval = 3,
                    overlapSize = 1,
                    summarizer = mySummarizer,
                ),
        )
    ```

=== "Go"

    ```go
    import (
    	"google.golang.org/adk/v2/model/gemini"
    	"google.golang.org/adk/v2/runner"
    	"google.golang.org/adk/v2/session/compaction"
    )

    // Define the AI model to be used for summarization:
    summarizationLLM, err := gemini.NewModel(ctx, "gemini-flash-latest", nil)

    // Create the summarizer with the custom model:
    mySummarizer, err := compaction.NewLLMSummarizer(compaction.LLMSummarizerConfig{
    	Model: summarizationLLM,
    })

    // Configure the runner with the custom summarizer and compaction settings:
    r, err := runner.New(runner.Config{
    	AppName:        "my-agent",
    	Agent:          rootAgent,
    	SessionService: sessionService,
    	Compaction: &compaction.Config{
    		CompactionInterval: 3,
    		OverlapSize:        1,
    		Summarizer:         mySummarizer,
    	},
    })
    ```

You can further refine the compactor by modifying its summarizer. In Python, Java
and Kotlin, customize the prompt template on `LlmEventSummarizer` — the property is
`prompt_template` in Python, and `promptTemplate` in Java and Kotlin. In TypeScript,
customize the `prompt` on `LlmSummarizer`. In Go, set `PromptTemplate` on
`LLMSummarizerConfig`; it must contain the `{conversation_history}` placeholder.
For more details, see the
[`LlmEventSummarizer` code](https://github.com/google/adk-python/blob/main/src/google/adk/apps/llm_event_summarizer.py#L60) or
[`LlmSummarizer` code](https://github.com/google/adk-js/blob/main/core/src/context/summarizers/llm_summarizer.ts).

---

## Attribution & Provenance

- **Upstream Repository**: [`google/adk-docs` @ `3687c0400d06`](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/callbacks/types-of-callbacks.md)
- **Copyright**: © Google LLC
- **License**: [`Apache-2.0`](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/LICENSE)
- **Modifications**: Compiled and normalized from docs/callbacks/types-of-callbacks.md, docs/callbacks/design-patterns-and-best-practices.md, docs/context/caching.md, docs/context/compaction.md into a self-contained Deep Skill reference chapter.
