# ADK Function Tools, OpenAPI Tools, HITL Confirmations & Auth

## Function tools

<div class="language-support-tag">
  <span class="lst-supported">Supported in ADK</span><span class="lst-python">Python v0.1.0</span><span class="lst-typescript">TypeScript v0.2.0</span><span class="lst-go">Go v0.1.0</span><span class="lst-java">Java v0.1.0</span><span class="lst-kotlin">Kotlin v0.1.0</span>
</div>

When pre-built ADK tools don't meet your requirements, you can create custom
*function tools*. Building function tools allows you to create tailored
functionality, such as connecting to proprietary databases or implementing
unique algorithms. For example, a function tool, `myfinancetool`, might be a
function that calculates a specific financial metric. ADK also supports
long-running functions, so if that calculation takes a while, the agent can
continue working on other tasks.

ADK offers several ways to create functions tools, each suited to different
levels of complexity and control:

- [Function tools](#function-tool)
- [Long running function tools](#long-run-tool)
- [Agent-as-a-Tool](#agent-tool)

## Function tools {#function-tool}

Transforming a Python function into a tool is a straightforward way to integrate
custom logic into your agents. When you assign a function to an agent’s `tools`
list, the framework automatically wraps it as a `FunctionTool`.

### How it works

The ADK framework automatically inspects your Python function's
signature—including its name, docstring, parameters, type hints, and default
values—to generate a schema. This schema is what the LLM uses to understand the
tool's purpose, when to use it, and what arguments it requires.

### Define function signatures

A well-defined function signature is crucial for the LLM to use your tool
correctly.

#### Parameters

Parameters determine the data your tool expects to receive when called. You can configure them as either required or optional based on your tool's needs.

##### Required parameters

=== "Python"

    A parameter is considered **required** if it has a type hint but **no
    default value**. The LLM must provide a value for this argument when it
    calls the tool. ADK does not emit a per-parameter description: the whole
    docstring becomes the tool's single top-level `description`, so describe
    each parameter there.

    ???+ "Example: Required Parameters"
        ```python
        def get_weather(city: str, unit: str):
            """
            Retrieves the weather for a city in the specified unit.

            Args:
                city (str): The city name.
                unit (str): The temperature unit, either 'Celsius' or 'Fahrenheit'.
            """
            # ... function logic ...
            return {"status": "success", "report": f"Weather for {city} is sunny."}
        ```

    In this example, both `city` and `unit` are mandatory. If the LLM tries to
    call `get_weather` without one of them, the ADK will return an error to the
    LLM, prompting it to correct the call.

=== "Go"

    In Go, you use struct tags to control the JSON schema. The two primary tags
    are `json` and `jsonschema`.

    A parameter is considered **required** if its struct field does **not** have
    the `omitempty` or `omitzero` option in its `json` tag.

    The `jsonschema` tag is used to provide the argument's description. This is
    crucial for the LLM to understand what the argument is for.

    ???+ "Example: Required Parameters"
        ```go
        // GetWeatherParams defines the arguments for the getWeather tool.
        type GetWeatherParams struct {
            // This field is REQUIRED (no "omitempty").
            // The jsonschema tag provides the description.
            Location string `json:"location" jsonschema:"The city and state, e.g., San Francisco, CA"`

            // This field is also REQUIRED.
            Unit     string `json:"unit" jsonschema:"The temperature unit, either 'celsius' or 'fahrenheit'"`
        }
        ```

    In this example, both `location` and `unit` are mandatory.

=== "Java"

    In Java, primitive types (e.g., `int`, `double`, `boolean`) are inherently
    **required** because they cannot be null. For object types (like `String` or
    `Integer`), they are typically considered required unless explicitly marked
    as optional.

    The `@Schema` annotation is used to provide the argument's description and
    can explicitly define parameter properties. This is crucial for the LLM to
    understand what the argument is for.

    ???+ "Example: Required Parameters"
        ```java
        // The @Schema annotation on the parameter provides the description.
        public static Map<String, Object> getWeather(
            @Schema(description = "The city and state, e.g., San Francisco, CA", name = "location")
            String location,

            @Schema(description = "The temperature unit, either 'Celsius' or 'Fahrenheit'", name = "unit")
            String unit) {

            // ... function logic ...
            return Map.of("status", "success", "report", "Weather for " + location + " is sunny.");
        }
        ```

    In this example, both `location` and `unit` are mandatory.

=== "Kotlin"

    In Kotlin, parameters are considered **required** by default if they are of
    a non-nullable type and have no default value. The LLM must provide a value
    for these arguments.

    The `@Param` annotation is used to provide the argument's description. This
    is crucial for the LLM to understand what the argument is for.

    ???+ "Example: Required Parameters"
        ```kotlin
        --8<-- "examples/kotlin/snippets/tools/function-tools/RequiredParams.kt:required_params"
        ```

    In this example, both `location` and `unit` are mandatory.

##### Optional parameters

=== "Python"

    A parameter is considered **optional** only if you provide a **default
    value**. This approach is the standard Python way to define optional arguments.
    Annotating a parameter with `typing.Optional[SomeType]` or the `| None`
    syntax (Python 3.10+) does **not** make it optional on its own: without a
    default value, the parameter stays required.

    Use defaults only for values that are truly optional. Do not add defaults
    for information the model should derive from the user request or ask the
    user to provide.

    ???+ "Example: Optional Parameters"
        ```python
        def search_flights(destination: str, departure_date: str, flexible_days: int = 0):
            """
            Searches for flights.

            Args:
                destination (str): The destination city.
                departure_date (str): The desired departure date.
                flexible_days (int, optional): Number of flexible days for the search. Defaults to 0.
            """
            # ... function logic ...
            if flexible_days > 0:
                return {"status": "success", "report": f"Found flexible flights to {destination}."}
            return {"status": "success", "report": f"Found flights to {destination} on {departure_date}."}
        ```

    Here, `flexible_days` is optional. The LLM can choose to provide it, but
    it's not required.

=== "Go"

    A parameter is considered **optional** if its struct field has the
    `omitempty` or `omitzero` option in its `json` tag.

    ???+ "Example: Optional Parameters"
        ```go
        // GetWeatherParams defines the arguments for the getWeather tool.
        type GetWeatherParams struct {
            // Location is required.
            Location string `json:"location" jsonschema:"The city and state, e.g., San Francisco, CA"`

            // Unit is optional.
            Unit string `json:"unit,omitempty" jsonschema:"The temperature unit, either 'celsius' or 'fahrenheit'"`

            // Days is optional.
            Days int `json:"days,omitzero" jsonschema:"The number of forecast days to return (defaults to 1)"`
        }
        ```
    Here, `unit` and `days` are optional. The LLM can choose to provide them,
    but they are not required.

=== "Java"

    A parameter can be considered **optional** in Java by using object types
    that allow `null` values (such as `Integer` instead of `int`), or by
    explicitly defining it as optional using `java.util.Optional`.

    ???+ "Example: Optional Parameters"
        ```java
        import java.util.Map;
        import java.util.Optional;

        public static Map<String, Object> searchFlights(
            @Schema(description = "The destination city.", name = "destination")
            String destination,

            @Schema(description = "The desired departure date.", name = "departureDate")
            String departureDate,

            @Schema(description = "Number of flexible days for the search. Defaults to 0.", name = "flexibleDays")
            Optional<Integer> flexibleDays) {

            // ... function logic ...
            int days = flexibleDays.orElse(0);
            if (days > 0) {
                return Map.of("status", "success", "report", "Found flexible flights to " + destination + ".");
            }
            return Map.of("status", "success", "report", "Found flights to " + destination + " on " + departureDate + ".");
        }
        ```

    Here, `flexibleDays` is optional. The LLM can choose to provide it, but it's
    not required.

=== "Kotlin"

    In Kotlin, a parameter is considered **optional** if it is of a **nullable
    type** or if it has a **default value**.

    ???+ "Example: Optional Parameters"
        ```kotlin
        --8<-- "examples/kotlin/snippets/tools/function-tools/OptionalParams.kt:optional_params"
        ```

    Here, `flexibleDays` is optional. The LLM can choose to provide it, but it's
    not required.

##### Optional parameters with `typing.Optional`

Use `typing.Optional[SomeType]` or the `| None` syntax (Python 3.10+) to signal
that the parameter can be `None`. Combine it with a default value of `None` to
get a standard optional parameter; the annotation alone leaves the parameter
required.

???+ "Example: `typing.Optional`"
    === "Python"

        ```python
        from typing import Optional

        def create_user_profile(username: str, bio: Optional[str] = None):
            """
            Creates a new user profile.

            Args:
                username (str): The user's unique username.
                bio (str, optional): A short biography for the user. Defaults to None.
            """
            # ... function logic ...
            if bio:
                return {"status": "success", "message": f"Profile for {username} created with a bio."}
            return {"status": "success", "message": f"Profile for {username} created."}
        ```

##### Pydantic model parameters

Annotate a parameter with a `pydantic.BaseModel` subclass, or with
`list[Model]`, `Optional[Model]`, or a union of models. ADK nests the model's
schema inside the tool declaration and converts the object the LLM supplies into
an instance of your class before your function runs.

???+ "Example: Pydantic model parameter"
    === "Python"

        ```python
        import pydantic

        class UserProfile(pydantic.BaseModel):
            """A user's profile."""

            name: str
            age: int

        def create_user(profile: UserProfile):
            """
            Creates a user account.

            Args:
                profile (UserProfile): The profile to create the account from.
            """
            # 'profile' receives a UserProfile instance, not a dict.
            return {"status": "success", "name": profile.name}
        ```

##### Variadic parameters (`*args` and `**kwargs`)

While you can include `*args` (variable positional arguments) and `**kwargs`
(variable keyword arguments) in your function signature for other purposes, they
are **ignored by the ADK framework** when generating the tool schema for the
LLM. The LLM will not be aware of them and cannot pass arguments to them. It's
best to rely on explicitly defined parameters for all data you expect from the
LLM.

#### Context injection

Context injection allows your custom functions to access the agent's
environment, such as session state or available actions. To enable, add a
parameter typed as `ToolContext` to your function. ADK automatically injects the
context data before your function runs and ensures this parameter is not visible
to the LLM.

```python
from google.adk.tools import ToolContext

def my_tool(arg1: str, tool_context: ToolContext):
    # Example: Accessing session state
    user_id = tool_context.state.get("user_id")
    # Example: Triggering an action
    # tool_context.actions.transfer_to_agent = "secondary_agent"
```

`ToolContext` provides access to:

- **`state`:** A dictionary-like object for session-scoped data.
- **`actions`:** Controls for agent behavior, for example `transfer_to_agent`.
- **Methods**: To handle artifacts, such as `load_artifact` or `save_artifact`.

##### Customize the parameter name

By default, the injected parameter is called `tool_context`, but you can name
the parameter anything you want. ADK detects it by its `ToolContext` type
annotation rather than by name. For example, to use the name `ctx`:

```python
from google.adk.tools import ToolContext

def my_tool(arg1: str, ctx: ToolContext):
    # 'ctx' receives the ToolContext because of its type annotation
    user_id = ctx.state.get("user_id")
```

#### Return type

The preferred return type for a Function Tool is a **dictionary** in Python, a
**Map** or custom **Record or POJO** in Java, an **object** in TypeScript, or a
**Map** or **Data Class** in Kotlin. This allows you to structure the response
with key-value pairs, providing context and clarity to the LLM. If your function
returns a type other than a dictionary or map, the framework automatically wraps
it into a dictionary with a single key named **"result"**.

Strive to make your return values as descriptive as possible. *For example,*
instead of returning a numeric error code, return a dictionary with an
"error_message" key containing a human-readable explanation. **Remember that the
LLM**, not a piece of code, needs to understand the result. As a best practice,
include a "status" key in your return dictionary to indicate the overall outcome
(e.g., "success", "error", "pending"), providing the LLM with a clear signal
about the operation's state.

#### Docstrings

The docstring of your function serves as the tool's **description** and is sent
to the LLM. Therefore, a well-written and comprehensive docstring is crucial for
the LLM to understand how to use the tool effectively. Clearly explain the
purpose of the function, the meaning of its parameters, and the expected return
values. In Java, you can use Javadoc comments or the
`@Schema(description="...")` annotation on your method to serve as this
description. In Kotlin, you can use KDoc comments or the
`@Tool(description="...")` and `@Param(description="...")` annotations to
provide these descriptions.

### Pass data between tools

When an agent calls multiple tools in a sequence, you might need to pass data
from one tool to another. The recommended way to do this is by using the `temp:`
prefix in the session state.

A tool can write data to a `temp:` variable, and a subsequent tool can read it.
This data is only available for the current invocation and is discarded
afterwards.

> [!NOTE] — **Shared Invocation Context**

    All tool calls within a single agent turn share the same
    `InvocationContext`. This means they also share the same temporary (`temp:`)
    state, which is how data can be passed between them.

### Example

??? "Example"

    === "Python"

        This tool is a python function which obtains the Stock price of a given
        Stock ticker/ symbol.

        <u>Note</u>: You need to `pip install yfinance` library before using
        this tool.

        ```python
        --8<-- "examples/python/snippets/tools/function-tools/func_tool.py"
        ```

        The return value from this tool will be wrapped into a dictionary.

        ```json
        {"result": "$123"}
        ```

    === "TypeScript"

        This tool retrieves the mocked value of a stock price.

        ```typescript
        --8<-- "examples/typescript/snippets/tools/function-tools/function-tools-example.ts"
        ```

        The return value from this tool will be an object.

        ```json
        For input `GOOG`: {"price": 2800.0, "currency": "USD"}
        ```

    === "Go"

        This tool retrieves the mocked value of a stock price.

        ```go
        import (
            "google.golang.org/adk/v2/agent"
            "google.golang.org/adk/v2/agent/llmagent"
            "google.golang.org/adk/v2/model/gemini"
            "google.golang.org/adk/v2/runner"
            "google.golang.org/adk/v2/session"
            "google.golang.org/adk/v2/tool"
            "google.golang.org/adk/v2/tool/functiontool"
            "google.golang.org/genai"
        )

        --8<-- "examples/go/snippets/tools/function-tools/func_tool.go"
        ```

        The return value from this tool will be a `getStockPriceResults` instance.

        ```json
        For input `{"symbol": "GOOG"}`: {"price":300.6,"symbol":"GOOG"}
        ```

    === "Java"

        This tool retrieves the mocked value of a stock price.

        ```java
        --8<-- "examples/java/snippets/src/main/java/tools/StockPriceAgent.java:full_code"
        ```

        The return value from this tool will be wrapped into a Map<String, Object>.

        ```json
        For input `GOOG`: {"symbol": "GOOG", "price": "1.0"}
        ```

    === "Kotlin"

        This tool retrieves the mocked value of a stock price.

        ```kotlin
        --8<-- "examples/kotlin/snippets/tools/function-tools/FuncTool.kt:full_example"
        ```

        The return value from this tool will be a Map.

        ```json
        For input `GOOG`: {"symbol": "GOOG", "price": 123.45}
        ```

### Best practices

While you have considerable flexibility in defining your function, remember that
simplicity enhances usability for the LLM. Consider these guidelines:

- **Fewer Parameters are Better:** Minimize the number of parameters to reduce
  complexity.
- **Simple Data Types:** Favor primitive data types like `str` and `int` over
  custom classes whenever possible.
- **Meaningful Names:** The function's name and parameter names significantly
  influence how the LLM interprets and utilizes the tool. Choose names that
  clearly reflect the function's purpose and the meaning of its inputs. Avoid
  generic names like `do_stuff()` or `beAgent()`.
- **Build for Parallel Execution:** Improve function calling performance when
  multiple tools are run by building for asynchronous operation. For information
  on enabling parallel execution for tools, see [Increase tool performance with
  parallel execution](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/tools-custom/performance/).

## Long running function tools {#long-run-tool}

This tool is designed to help you start and manage tasks that are handled
outside the operation of your agent workflow, and require a significant amount
of processing time, without blocking the agent's execution. This tool is a
subclass of `FunctionTool`.

When using a `LongRunningFunctionTool`, your function can initiate the
long-running operation and optionally return an **initial result**, such as a
long-running operation id. Once a long running function tool is invoked the
agent runner pauses the agent run and lets the agent client to decide whether to
continue or wait until the long-running operation finishes. The agent client can
query the progress of the long-running operation and send back an intermediate
or final response. The agent can then continue with other tasks. An example is
the human-in-the-loop scenario where the agent needs human approval before
proceeding with a task.

> [!WARNING] — **Warning: Execution handling**

    Long Running Function Tools are designed to help you start and *manage* long
    running tasks as part of your agent workflow, but ***not perform*** the
    actual, long task. For tasks that require significant time to complete, you
    should implement a separate server to do the task.

> [!TIP] — **Tip: Parallel execution**

    Depending on the type of tool you are building, designing for asynchronous
    operation may be a better solution than creating a long running tool. For
    more information, see [Increase tool performance with parallel
    execution](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/tools-custom/performance/).

### How it works

In Python, you wrap a function with `LongRunningFunctionTool`. In Java, you pass
a Method name to `LongRunningFunctionTool.create()`. In TypeScript, you
instantiate the `LongRunningFunctionTool` class. In Go, you set
`IsLongRunning: true` in the `functiontool.Config` that you pass to
`functiontool.New`.

1. **Initiation:** When the LLM calls the tool, your function starts the
   long-running operation.
2. **Initial Updates:** Your function should optionally return an initial result
   (e.g. the long-running operation id). The ADK framework takes the result and
   sends it back to the LLM packaged within a `FunctionResponse`. This allows
   the LLM to inform the user (e.g., status, percentage complete, messages). And
   then the agent run is ended / paused.
3. **Continue or Wait:** After each agent run is completed. Agent client can
   query the progress of the long-running operation and decide whether to
   continue the agent run with an intermediate response (to update the progress)
   or wait until a final response is retrieved. Agent client should send the
   intermediate or final response back to the agent for the next run.
4. **Framework Handling:** The ADK framework manages the execution. It sends the
   intermediate or final `FunctionResponse` sent by agent client to the LLM to
   generate a user friendly message.

### Create the tool

Define your tool function and wrap it using the `LongRunningFunctionTool` class:

=== "Python"

    ```python
    --8<-- "examples/python/snippets/tools/function-tools/human_in_the_loop.py:define_long_running_function"
    ```

=== "TypeScript"

    ```typescript
    --8<-- "examples/typescript/snippets/tools/function-tools/long-running-function-tool-example.ts:define_long_running_function"
    ```

=== "Go"

    ```go
    import (
        "google.golang.org/adk/v2/agent"
        "google.golang.org/adk/v2/agent/llmagent"
        "google.golang.org/adk/v2/model/gemini"
        "google.golang.org/adk/v2/tool"
        "google.golang.org/adk/v2/tool/functiontool"
        "google.golang.org/genai"
    )

    --8<-- "examples/go/snippets/tools/function-tools/long-running-tool/long_running_tool.go:create_long_running_tool"
    ```

=== "Java"

    ```java
    import com.google.adk.agents.LlmAgent;
    import com.google.adk.tools.LongRunningFunctionTool;
    import java.util.HashMap;
    import java.util.Map;

    public class ExampleLongRunningFunction {

      // Define your Long Running function.
      // Ask for approval for the reimbursement.
      public static Map<String, Object> askForApproval(String purpose, double amount) {
        // Simulate creating a ticket and sending a notification
        System.out.println(
            "Simulating ticket creation for purpose: " + purpose + ", amount: " + amount);

        // Send a notification to the approver with the link of the ticket
        Map<String, Object> result = new HashMap<>();
        result.put("status", "pending");
        result.put("approver", "Sean Zhou");
        result.put("purpose", purpose);
        result.put("amount", amount);
        result.put("ticket-id", "approval-ticket-1");
        return result;
      }

      public static void main(String[] args) throws NoSuchMethodException {
        // Pass the method to LongRunningFunctionTool.create
        LongRunningFunctionTool approveTool =
            LongRunningFunctionTool.create(ExampleLongRunningFunction.class, "askForApproval");

        // Include the tool in the agent
        LlmAgent approverAgent =
            LlmAgent.builder()
                // ...
                .tools(approveTool)
                .build();
      }
    }
    ```

=== "Kotlin"

    In Kotlin, you can create a long-running function tool by setting the
    `isLongRunning` property to `true` in the `@Tool` annotation.

    ```kotlin
    --8<-- "examples/kotlin/snippets/tools/function-tools/LongRunningTool.kt:long_running_tool"
    ```

### Intermediate / final result updates

Agent client received an event with long running function calls and check the
status of the ticket. Then Agent client can send the intermediate or final
response back to update the progress. The framework packages this value (even if
it's None) into the content of the `FunctionResponse` sent back to the LLM.

> [!NOTE] — **Note: Long running function response with Resume feature**

    If your ADK agent workflow is configured with the [Resume](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/runtime/resume/)
    feature, you also must include the Invocation ID (`invocation_id`) parameter
    with the long running function response. The Invocation ID you provide must
    be the same invocation that generated the long running function request,
    otherwise the system starts a new invocation with the response. If your
    agent uses the Resume feature, consider including the Invocation ID as a
    parameter with your long running function request, so it can be included
    with the response. For more details on using the Resume feature, see [Resume
    stopped agents](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/runtime/resume/).

    In **Kotlin**, the runner resolves the invocation from the function
    response's own call ID, so you do not need to pass `invocationId` to
    `runAsync`. A response whose ID matches no function call in the session
    throws instead.

> [!TIP] — **Applies to only Java ADK**

    When passing `ToolContext` with Function Tools, ensure that one of the
    following is true:

    - The Schema is passed with the ToolContext parameter in the function
      signature, like:

      ```
      @com.google.adk.tools.Annotations.Schema(name = "toolContext") ToolContext toolContext
      ```
    OR

    - The following `-parameters` flag is set to the mvn compiler plugin

    ```
    <build>
        <plugins>
            <plugin>
                <groupId>org.apache.maven.plugins</groupId>
                <artifactId>maven-compiler-plugin</artifactId>
                <version>3.14.0</version> <!-- or newer -->
                <configuration>
                    <compilerArgs>
                        <arg>-parameters</arg>
                    </compilerArgs>
                </configuration>
            </plugin>
        </plugins>
    </build>
    ```

=== "Python"

    ```python
    --8<-- "examples/python/snippets/tools/function-tools/human_in_the_loop.py:call_reimbursement_tool"
    ```

=== "TypeScript"

    ```typescript
    --8<-- "examples/typescript/snippets/tools/function-tools/long-running-function-tool-example.ts"
    ```

=== "Go"

    The following example demonstrates a multi-turn workflow. First, the user
    asks the agent to create a ticket. The agent calls the long-running tool and
    the client captures the `FunctionCall` ID. The client then simulates the
    asynchronous work completing by sending subsequent `FunctionResponse`
    messages back to the agent to provide the ticket ID and final status.

    ```go
    --8<-- "examples/go/snippets/tools/function-tools/long-running-tool/long_running_tool.go:run_long_running_tool"
    ```

=== "Java"

    ```java
    --8<-- "examples/java/snippets/src/main/java/tools/LongRunningFunctionExample.java:full_code"
    ```

=== "Kotlin"

    ```kotlin
    --8<-- "examples/kotlin/snippets/tools/function-tools/LongRunningTool.kt:call_reimbursement_tool"
    ```

??? "Python complete example: Reimbursement Approval"

    ```python
    --8<-- "examples/python/snippets/tools/function-tools/human_in_the_loop.py"
    ```

#### Key aspects of this example

- **`LongRunningFunctionTool`**: Wraps the supplied method/function and marks it
  as long running. The framework calls the function once, like any other
  function tool, and does not consume values yielded from a generator.
- **Agent instruction**: Directs the LLM to use the tool and to interpret the
  progress and completion FunctionResponses that the agent client sends
  afterwards, for user updates.
- **Initial return**: Whatever the function returns is sent as the first
  FunctionResponse, and a function that returns nothing or an empty value emits
  none. Every later progress or completion update is a FunctionResponse sent by
  the agent client.
- **Kotlin has no `LongRunningFunctionTool` class**: Annotate the function with
  `@Tool(isLongRunning = true)`, or pass `isLongRunning = true` to a `BaseTool`
  subclass.
- **Kotlin turn count**: The tool above returns a value rather than
  `Unit`, so non-resumable apps send that placeholder to the model and call it a
  second time, ending turn 1 in an interim reply. A resumable app pauses on the
  function call with no second model call. Returning `Unit` suppresses the
  placeholder response entirely, ending the turn on the function call in either
  mode.

## Agent-as-a-Tool {#agent-tool}

This feature allows you to leverage the capabilities of other agents within your
system by calling them as tools. The Agent-as-a-Tool enables you to invoke
another agent to perform a specific task, effectively **delegating
responsibility**. This is conceptually similar to creating a Python function
that calls another agent and uses the agent's response as the function's return
value.

### Key difference from sub-agents

It's important to distinguish an Agent-as-a-Tool from a sub-agent.

- **Agent-as-a-Tool:** When Agent A calls Agent B as a tool (using
  Agent-as-a-Tool), Agent B's answer is **passed back** to Agent A, which then
  summarizes the answer and generates a response to the user. Agent A retains
  control and continues to handle future user input.
- **Sub-agent:** When Agent A calls Agent B as a sub-agent, the responsibility
  of answering the user is completely **transferred to Agent B**. Agent A is
  effectively out of the loop. All subsequent user input will be answered by
  Agent B.

### Use `AgentTool`

To use an agent as a tool, wrap the agent with the `AgentTool` class.

=== "Python"

    ```python
    tools=[AgentTool(agent=agent_b)]
    ```

=== "TypeScript"

    ```typescript
    tools: [new AgentTool({agent: agentB})]
    ```

=== "Go"

    ```go
    agenttool.New(agent, &agenttool.Config{...})
    ```

=== "Java"

    ```java
    AgentTool.create(agent)
    ```

=== "Kotlin"

    ```kotlin
    AgentTool(agent = agentB)
    ```

> [!NOTE] — **Python: consider a `single_turn` sub-agent**

    For standard inline delegation in ADK Python, prefer setting
    `mode="single_turn"` on a sub-agent and attaching it with
    `sub_agents=[...]` rather than wrapping it in `AgentTool`. ADK exposes the
    sub-agent as a tool and runs it inline in the parent's session. See [Agent
    collaboration](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/workflows/collaboration/).

### Customize your agent tool

The `AgentTool` class provides the following attributes for customizing its
behavior.

#### Skip summarization

**`skip_summarization`** (boolean)
If set to `True`, this customization instructs the framework to bypass the LLM-based summarization of the tool agent's response. This feature is best used when the tool's output is already well-formatted and requires no further processing.

- **Use:** Python/TypeScript (`skip_summarization`); Kotlin/Java
  (`skipSummarization`).

??? "Example"

    === "Python"

        ```python
        --8<-- "examples/python/snippets/tools/function-tools/summarizer.py"
        ```

    === "TypeScript"

        ```typescript
        --8<-- "examples/typescript/snippets/tools/function-tools/agent-as-a-tool-example.ts"
        ```

    === "Go"

        ```go
        import (
            "google.golang.org/adk/v2/agent"
            "google.golang.org/adk/v2/agent/llmagent"
            "google.golang.org/adk/v2/model/gemini"
            "google.golang.org/adk/v2/tool"
            "google.golang.org/adk/v2/tool/agenttool"
            "google.golang.org/genai"
        )

        --8<-- "examples/go/snippets/tools/function-tools/func_tool.go:agent_tool_example"
        ```

    === "Java"

        ```java
        --8<-- "examples/java/snippets/src/main/java/tools/AgentToolCustomization.java:full_code"
        ```

    === "Kotlin"

        ```kotlin
        --8<-- "examples/kotlin/snippets/tools/function-tools/AgentTool.kt:agent_tool"
        ```

##### How it works
1. When the `root_agent` receives the long text, its instruction tells it to use
   the 'summarize' tool for long texts.
2. The framework recognizes 'summarize' as an `AgentTool` that wraps the
   `summary_agent`.
3. Behind the scenes, the `root_agent` will call the `summary_agent` with the
   long text as input.
4. The `summary_agent` will process the text according to its instruction and
   generate a summary.
5. **The response from the `summary_agent` is then passed back to the
   `root_agent`.**
6. The `root_agent` can then take the summary and formulate its final response
   to the user (e.g., "Here's a summary of the text: ...")

#### Propagate grounding metadata

**`propagate_grounding_metadata`** (boolean, default: `False`)
If set to `True`, the tool automatically forwards any grounding metadata, such as Google Search citations, generated by the sub-agent up to the parent agent's session state. This customization ensures that citations are preserved when using specialized search agents as tools.

=== "Python"

    ```python
    from google.adk.agents import Agent
    from google.adk.tools import AgentTool

    search_specialist_agent = Agent(
        # Specify your generative model
        model="gemini-flash-latest",
        name="search_specialist_agent",
        instruction=(
            "You are a search expert. Find and "
            "compile citations on requested topics."
        ),
        # Add any search tools here
    )

    search_agent_tool = AgentTool(
        agent=search_specialist_agent,
        # Keeps citations intact back to the root
        propagate_grounding_metadata=True
    )

    root_agent = Agent(
        model="gemini-flash-latest",
        name="root_agent",
        description=(
            "A central coordinator that delegates "
            "to specialist agents."
        ),
        tools=[search_agent_tool]
    )
    ```

#### Control plugin inheritance

When you wrap an agent with `AgentTool`, you can control whether it
inherits plugins from the parent runner using the `include_plugins`
parameter.

* **`include_plugins=True` (default):** The child agent inherits all
  plugins from the parent, preserving trace spans and event streaming.
* **`include_plugins=False`:** The child agent runs in an isolated
  environment without inheriting any plugins from the parent. Use this
  setting to ensure an agent's execution is self-contained and unaffected
  by the parent's plugin environment.

=== "Python"

    ```python
    from google.adk.tools import agent_tool

    # Placeholder definition for MyImageAgent
    class MyImageAgent:
        def __init__(
            self, name="My Agent", description="A simple image agent."
        ):
            self.name = name
            # Added description attribute
            self.description = description

    # Example 1: Isolate MyImageAgent from parent plugins
    my_isolated_tool = agent_tool.AgentTool(
        agent=MyImageAgent(), # Instantiate MyImageAgent
        include_plugins=False
    )

    # Example 2: Inherit plugins
    my_observable_tool = agent_tool.AgentTool(
        agent=MyImageAgent(), # Instantiate MyImageAgent
        include_plugins=True
    )
    ```

---

## Integrate REST APIs with OpenAPI

<div class="language-support-tag">
  <span class="lst-supported">Supported in ADK</span><span class="lst-python">Python v0.1.0</span>
</div>

ADK simplifies interacting with external REST APIs by automatically generating callable tools directly from an [OpenAPI Specification (v3.x)](https://swagger.io/specification/). This eliminates the need to manually define individual function tools for each API endpoint.

> [!TIP] — **Core Benefit**
    Use `OpenAPIToolset` to instantly create agent tools (`RestApiTool`) from your existing API documentation (OpenAPI spec), enabling agents to seamlessly call your web services.

## Key components

* **`OpenAPIToolset`**: This is the primary class you'll use. You initialize it with your OpenAPI specification, and it handles the parsing and generation of tools.
* **`RestApiTool`**: This class represents a single, callable API operation (like `GET /pets/{petId}` or `POST /pets`). `OpenAPIToolset` creates one `RestApiTool` instance for each operation defined in your spec.

## How it works

The process involves these main steps when you use `OpenAPIToolset`:

1. **Initialization & Parsing**:
    * You provide the OpenAPI specification to `OpenAPIToolset` either as a Python dictionary, a JSON string, or a YAML string.
    * The toolset internally parses the spec, resolving any internal references (`$ref`) to understand the complete API structure.

2. **Operation Discovery**:
    * It identifies all valid API operations (e.g., `GET`, `POST`, `PUT`, `DELETE`) defined within the `paths` object of your specification.

3. **Tool Generation**:
    * For each discovered operation, `OpenAPIToolset` automatically creates a corresponding `RestApiTool` instance.
    * **Tool Name**: Derived from the `operationId` in the spec (converted to `snake_case`, max 60 chars). If `operationId` is missing, a name is generated from the method and path.
    * **Tool Description**: Uses the `summary` or `description` from the operation for the LLM.
    * **API Details**: Stores the required HTTP method, path, server base URL, parameters (path, query, header, cookie), and request body schema internally.

4. **`RestApiTool` Functionality**: Each generated `RestApiTool`:
    * **Schema Generation**: Dynamically creates a `FunctionDeclaration` based on
   the operation's parameters and request body. This schema tells the LLM how
   to call the tool (what arguments are expected).
    * **Execution**: When the LLM calls the tool, the tool constructs the HTTP
  request, including the URL, headers, query parameters, and body, using the
  LLM's arguments and the OpenAPI specification. The tool handles
  authentication if configured, and executes the API call asynchronously using
  the `httpx` library with a 600-second read/write timeout (customizable with
  `httpx_client_factory`).

5. **Authentication**: You can configure global authentication (like API keys or
   OAuth - see [Authentication](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/tools-custom/authentication/) for details)
   when initializing `OpenAPIToolset`. This authentication configuration is
   automatically applied to all generated `RestApiTool` instances.

## Usage workflow

Follow these steps to integrate an OpenAPI spec into your agent:

1. **Obtain Spec**: Get your OpenAPI specification document (e.g., load from a `.json` or `.yaml` file, fetch from a URL).
2. **Instantiate Toolset**: Create an `OpenAPIToolset` instance, passing the spec content and type (`spec_str`/`spec_dict`, `spec_str_type`). Provide authentication details (`auth_scheme`, `auth_credential`) if required by the API.

    ```python
    from google.adk.tools.openapi_tool.openapi_spec_parser.openapi_toolset import OpenAPIToolset

    # Example with a JSON string
    openapi_spec_json = '...' # Your OpenAPI JSON string
    toolset = OpenAPIToolset(spec_str=openapi_spec_json, spec_str_type="json")

    # Example with a dictionary
    # openapi_spec_dict = {...} # Your OpenAPI spec as a dict
    # toolset = OpenAPIToolset(spec_dict=openapi_spec_dict)
    ```

3. **Add to Agent**: Include the retrieved tools in your `LlmAgent`'s `tools` list.

    ```python
    from google.adk.agents import LlmAgent

    my_agent = LlmAgent(
        name="api_interacting_agent",
        model="gemini-flash-latest", # Or your preferred model
        tools=[toolset], # Pass the toolset
        # ... other agent config ...
    )
    ```

4. **Instruct agent**: Update your agent's instructions to inform it about the new API capabilities and the names of the tools it can use (e.g., `list_pets`, `create_pet`). The tool descriptions generated from the spec will also help the LLM.
5. **Run agent**: Execute your agent using the `Runner`. When the LLM determines it needs to call one of the APIs, it will generate a function call targeting the appropriate `RestApiTool`, which will then handle the HTTP request automatically.

## See it in action

This example demonstrates generating tools from a simple Pet Store OpenAPI spec (using `httpbin.org` for mock responses) and interacting with them via an agent.

???+ "Code: Pet Store API"

    ```python title="openapi_example.py"
    --8<-- "examples/python/snippets/tools/openapi_tool.py"
    ```

## Advanced configuration

> [!NOTE]
    The parameters in this section require ADK Python v2.0.0 or higher.

### Custom headers with `header_provider`

To dynamically add custom headers to every API request, provide a callable to
`header_provider`. The callable receives the `ReadonlyContext` and returns a
dictionary of headers, as shown in the following example:

```python
from google.adk.agents.readonly_context import ReadonlyContext
from google.adk.tools.openapi_tool.openapi_spec_parser.openapi_toolset import OpenAPIToolset

openapi_spec = {...}  # Loaded from your OpenAPI file.


def my_header_provider(context: ReadonlyContext) -> dict[str, str]:
    return {"X-Request-ID": context.invocation_id}


toolset = OpenAPIToolset(
    spec_dict=openapi_spec,
    header_provider=my_header_provider,
)
```

### SSL certificate verification with `ssl_verify`

To configure SSL certificate verification for all tools in the toolset, use the
`ssl_verify` parameter. The following example shows how to configure SSL
verification for environments with custom CA certificates:

```python
from google.adk.tools.openapi_tool.openapi_spec_parser.openapi_toolset import OpenAPIToolset

openapi_spec = {...}  # Loaded from your OpenAPI file.

toolset = OpenAPIToolset(
    spec_dict=openapi_spec,
    ssl_verify="/path/to/ca.pem",
)
```

> [!WARNING] — **Do not disable verification**
    `ssl_verify` also accepts `True`, `False`, or an `ssl.SSLContext`. Setting
    `ssl_verify=False` disables certificate verification entirely and exposes
    requests to interception. Use a CA bundle path or a custom `SSLContext`
    instead.

### Tool name prefix with `tool_name_prefix`

To add a prefix to all tool names generated by the toolset, use the
`tool_name_prefix` parameter. The following example demonstrates how to avoid
name collisions when using multiple OpenAPI specs:

```python
from google.adk.tools.openapi_tool.openapi_spec_parser.openapi_toolset import OpenAPIToolset

openapi_spec = {...}  # Loaded from your OpenAPI file.

toolset = OpenAPIToolset(
    spec_dict=openapi_spec,
    tool_name_prefix="my_api",
)
```

---

## Get action confirmation for ADK Tools

<div class="language-support-tag">
  <span class="lst-supported">Supported in ADK</span><span class="lst-python">Python v1.14.0</span><span class="lst-typescript">TypeScript v0.2.0</span><span class="lst-go">Go v0.3.0</span><span class="lst-kotlin">Kotlin v0.1.0</span>
</div>

Some agent workflows require confirmation for decision making, verification,
security, or general oversight. In these cases, you want to get a response from
a human or supervising system before proceeding with a workflow. The *Tool
Confirmation* feature in the Agent Development Kit (ADK) allows an ADK Tool to
pause its execution and interact with a user or other system for confirmation or
to gather structured data before proceeding. You can use Tool Confirmation with
an ADK Tool in the following ways:

-   **[Boolean Confirmation](#boolean-confirmation):** You can
    configure a tool with a confirmation flag or provider. This
    option pauses the tool for a yes or no confirmation response.
-   **[Advanced Confirmation](#advanced-confirmation):** For scenarios requiring
    structured data responses, you can configure a tool with a text
    prompt to explain the confirmation and an expected response.

> [!NOTE] — **Experimental in TypeScript, Go, and Kotlin**
    The Tool Confirmation feature is experimental in ADK TypeScript, ADK Go,
    and ADK Kotlin. For all languages, see the
    [known limitations](#known-limitations).

You can configure how a request is communicated to a user, and the system can
also use [remote responses](#remote-response) sent via the ADK
server's REST API. When using the confirmation feature with the ADK web user
interface, the agent workflow displays a dialog box to the user to request
input, as shown in Figure 1:

*[Upstream diagram reference: Screenshot of default user interface for tool confirmation]*

**Figure 1.** Example confirmation response request dialog box using an
advanced, tool response implementation.

The following sections describe how to use this feature for the confirmation
scenarios. For a complete code sample, see the
[human_tool_confirmation](https://github.com/google/adk-python/blob/fc90ce968f114f84b14829f8117797a4c256d710/contributing/samples/human_tool_confirmation/agent.py)
example. There are additional ways to incorporate human input into your agent
workflow, for more details, see the
[Human-in-the-loop](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/workflows/patterns/#human-in-the-loop)
agent pattern.

## Boolean confirmation {#boolean-confirmation}

When your tool only requires a simple `yes` or `no` from the user, you can
append a confirmation step. In Python, Go, and Java, you can enable this by
wrapping the tool with the `FunctionTool` class and setting the
`require_confirmation` parameter (or equivalent) to `True`. In Kotlin, you set
`requireConfirmation = true` on the tool function's `@Tool` annotation. In
TypeScript, you implement this logic manually within the `execute` function
using the `ToolContext`.

The following examples show how to enable boolean confirmation:

=== "Python"

    ```python
    root_agent = Agent(
        # ...
        tools = [
            # Set require_confirmation to True to require user confirmation
            # for the tool call.
            FunctionTool(reimburse, require_confirmation=True),
        ],
        # ...
    )

    # This implementation method requires minimal code, but is limited to simple
    # approvals from the user or confirming system. For a complete example of this
    # approach, see the following code sample for a more detailed example:
    # https://github.com/google/adk-python/blob/main/contributing/samples/hitl/human_tool_confirmation/agent.py
    ```

=== "TypeScript"

> [!NOTE]
        ADK for TypeScript currently requires manual implementation of
        confirmation logic within the tool's `execute` function.

    ```typescript
    --8<-- "examples/typescript/snippets/tools/confirmation/boolean_confirmation.ts:boolean_confirmation"
    ```

=== "Go"

    ```go
    reimburseTool, _ := functiontool.New(functiontool.Config{
        Name:        "reimburse",
        Description: "Reimburse an amount",
        // Set RequireConfirmation to true to require user confirmation
        // for the tool call.
        RequireConfirmation: true,
    }, func(ctx agent.Context, args ReimburseArgs) (ReimburseResult, error) {
        // actual implementation
        return ReimburseResult{Status: "ok"}, nil
    })

    rootAgent, _ := llmagent.New(llmagent.Config{
        // ...
        Tools: []tool.Tool{reimburseTool},
    })
    ```

=== "Java"

    ```java
    LlmAgent rootAgent = LlmAgent.builder()
        // ...
        .tools(
            // Set requireConfirmation to true to require user confirmation
            // for the tool call.
            FunctionTool.create(myClassInstance, "reimburse", true)
        )
        // ...
        .build();
    ```

=== "Kotlin"

    ```kotlin
    --8<-- "examples/kotlin/snippets/tools/confirmation/ToolConfirmationExample.kt:boolean_confirmation"
    ```

### Require confirmation function

You can modify the behavior of the confirmation requirement by using a function that returns a boolean response based on the tool's input. In TypeScript, this is handled by adding conditional logic to your `execute` function. In Kotlin, the `@Tool` annotation's flag is a compile-time constant, so the conditional logic goes inside the tool function.

=== "Python"

    ```python
    async def confirmation_threshold(
        amount: int, tool_context: ToolContext
    ) -> bool:
      """Returns true if the amount is greater than 1000."""
      return amount > 1000

    root_agent = Agent(
        # ...
        tools = [
            # Pass the threshold function to dynamically require confirmation
            FunctionTool(reimburse, require_confirmation=confirmation_threshold),
        ],
        # ...
    )
    ```

=== "TypeScript"

    ```typescript
    --8<-- "examples/typescript/snippets/tools/confirmation/boolean_confirmation.ts:dynamic_confirmation"
    ```

=== "Go"

    ```go
    reimburseTool, _ := functiontool.New(functiontool.Config{
        Name:        "reimburse",
        Description: "Reimburse an amount",
        // RequireConfirmationProvider allows for dynamic determination
        // of whether user confirmation is needed.
        RequireConfirmationProvider: func(args ReimburseArgs) bool {
            return args.Amount > 1000
        },
    }, func(ctx agent.Context, args ReimburseArgs) (ReimburseResult, error) {
        // actual implementation
        return ReimburseResult{Status: "ok"}, nil
    })
    ```

=== "Java"

    ```java
    // In ADK Java, dynamic threshold confirmation logic is evaluated directly
    // inside the tool logic using the ToolContext rather than via a lambda parameter.
    public Map<String, Object> reimburse(
        @Schema(name="amount") int amount, ToolContext toolContext) {

      // 1. Dynamic threshold check
      if (amount > 1000) {
        Optional<ToolConfirmation> toolConfirmation = toolContext.toolConfirmation();
        if (toolConfirmation.isEmpty()) {
           toolContext.requestConfirmation("Amount > 1000 requires approval.");
           return Map.of("status", "Pending manager approval.");
        } else if (!toolConfirmation.get().confirmed()) {
           return Map.of("status", "Reimbursement rejected.");
        }
      }

      // 2. Proceed with actual tool logic
      return Map.of("status", "ok", "reimbursedAmount", amount);
    }

    LlmAgent rootAgent = LlmAgent.builder()
        // ...
        .tools(
            // No requireConfirmation flag is set because the custom threshold
            // logic is already handled inside the method!
            FunctionTool.create(this, "reimburse")
        )
        // ...
        .build();
    ```

=== "Kotlin"

    ```kotlin
    --8<-- "examples/kotlin/snippets/tools/confirmation/dynamic/ReimbursementTools.kt:dynamic_confirmation"
    ```

> [!NOTE]
        The `@Tool` annotation's `requireConfirmation` flag is a compile-time
        constant, so a threshold is evaluated inside the tool using the
        `ToolContext`, as in ADK Java.

## Advanced confirmation {#advanced-confirmation}

When a tool confirmation requires more details for the user or a more complex
response, use a tool_confirmation implementation. This approach extends the
`ToolContext` object to add a text description of the request for the user and
allows for more complex response data. When implementing tool confirmation this
way, you can pause a tool's execution, request specific information, and then
resume the tool with the provided data.

This confirmation flow has a request stage where the system assembles and sends
an input request human response, and a response stage where the system receives
and processes the returned data.

### Confirmation definition

When creating a Tool with advanced confirmation, use the `Tool Context Request Confirmation` method with `hint` and `payload` parameters:

-   `hint`: Descriptive message that explains what is needed from the user.
-   `payload`: The structure of the data you expect in return. This must be serializable into a JSON-formatted string.

For a complete example of this approach, see the
[human_tool_confirmation](https://github.com/google/adk-python/blob/fc90ce968f114f84b14829f8117797a4c256d710/contributing/samples/human_tool_confirmation/agent.py)
code sample. Keep in mind that the agent workflow tool execution pauses while a
confirmation is obtained. After confirmation is received, you can access the
confirmation response in the `tool_confirmation.payload` object and then proceed
with the execution of the workflow.

The following code shows an example implementation for a tool that processes
time off requests for an employee:

=== "Python"

    ```python
    def request_time_off(days: int, tool_context: ToolContext):
        """Request day off for the employee."""
        # ...
        tool_confirmation = tool_context.tool_confirmation
        if not tool_confirmation:
            tool_context.request_confirmation(
                hint=(
                    'Please approve or reject the tool call request_time_off() by'
                    ' responding with a FunctionResponse with an expected'
                    ' ToolConfirmation payload.'
                ),
                payload={
                    'approved_days': 0,
                },
            )
            # Return intermediate status indicating that the tool is waiting for
            # a confirmation response:
            return {'status': 'Manager approval is required.'}

        approved_days = tool_confirmation.payload['approved_days']
        approved_days = min(approved_days, days)
        if approved_days == 0:
            return {'status': 'The time off request is rejected.', 'approved_days': 0}
        return {
            'status': 'ok',
            'approved_days': approved_days,
        }
    ```

=== "TypeScript"

    ```typescript
    --8<-- "examples/typescript/snippets/tools/confirmation/confirmation_example.ts:advanced_confirmation"
    ```

=== "Go"

    ```go
    func requestTimeOff(ctx agent.Context, args RequestTimeOffArgs) (map[string]any, error) {
        confirmation := ctx.ToolConfirmation()
        if confirmation == nil {
            ctx.RequestConfirmation(
                "Please approve or reject the tool call requestTimeOff() by "+
                "responding with a FunctionResponse with an expected "+
                "ToolConfirmation payload.",
                map[string]any{"approved_days": 0},
            )
            return map[string]any{"status": "Manager approval is required."}, nil
        }

        payload := confirmation.Payload.(map[string]any)
        // Values in map[string]any from JSON are float64 by default in Go
        approvedDays := int(payload["approved_days"].(float64))
        approvedDays = min(approvedDays, args.Days)

        if approvedDays == 0 {
            return map[string]any{"status": "The time off request is rejected.", "approved_days": 0}, nil
        }

        return map[string]any{
            "status": "ok",
            "approved_days": approvedDays,
        }, nil
    }
    ```

=== "Java"

    ```java
    public Map<String, Object> requestTimeOff(
        @Schema(name="days") int days,
        ToolContext toolContext) {
        // Request day off for the employee.
        // ...
        Optional<ToolConfirmation> toolConfirmation = toolContext.toolConfirmation();
        if (toolConfirmation.isEmpty()) {
            toolContext.requestConfirmation(
                "Please approve or reject the tool call requestTimeOff() by " +
                "responding with a FunctionResponse with an expected " +
                "ToolConfirmation payload.",
                Map.of("approved_days", 0)
            );
            // Return intermediate status indicating that the tool is waiting for
            // a confirmation response:
            return Map.of("status", "Manager approval is required.");
        }

        Map<String, Object> payload = (Map<String, Object>) toolConfirmation.get().payload();
        int approvedDays = (int) payload.get("approved_days");
        approvedDays = Math.min(approvedDays, days);

        if (approvedDays == 0) {
            return Map.of("status", "The time off request is rejected.", "approved_days", 0);
        }

        return Map.of(
            "status", "ok",
            "approved_days", approvedDays
        );
    }
    ```

=== "Kotlin"

    ```kotlin
    --8<-- "examples/kotlin/snippets/tools/confirmation/ToolConfirmationExample.kt:advanced_confirmation"
    ```

## Remote confirmation with REST API {#remote-response}

If there is no active user interface for a human confirmation of an agent
workflow, you can handle the confirmation through a command-line interface or by
routing it through another channel like email or a chat application. To confirm
the tool call, the user or calling application needs to send a
`FunctionResponse` event with the tool confirmation data.

You can send the request to the ADK API server's `/run` or `/run_sse` endpoint,
or directly to the ADK runner. The following example uses a  `curl` command to
send the confirmation to the  `/run_sse` endpoint:

```bash
 curl -X POST http://localhost:8000/run_sse \
 -H "Content-Type: application/json" \
 -d '{
    "app_name": "human_tool_confirmation",
    "user_id": "user",
    "session_id": "7828f575-2402-489f-8079-74ea95b6a300",
    "new_message": {
        "parts": [
            {
                "function_response": {
                    "id": "adk-13b84a8c-c95c-4d66-b006-d72b30447e35",
                    "name": "adk_request_confirmation",
                    "response": {
                        "confirmed": true,
                        "payload": {
                            "approved_days": 5
                        }
                    }
                }
            }
        ],
        "role": "user"
    }
}'
```

A REST-based response for a confirmation must meet the following
requirements:

-   The `id` in the `function_response` should match the `function_call_id`
    from the `adk_request_confirmation` `FunctionCall` event.
-   The `name` should be `adk_request_confirmation`.
-   The `response` object contains the `confirmed` status and any
    additional `payload` data.

> [!NOTE] — **Note: Confirmation with Resume feature**

        If your ADK agent workflow is configured with the
        [Resume](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/runtime/resume/) feature, you also must include
        the Invocation ID (`invocation_id`) parameter with the confirmation
        response. The Invocation ID you provide must be the same invocation
        that generated the confirmation request, otherwise the system
        starts a new invocation with the confirmation response. If your
        agent uses the Resume feature, consider including the Invocation ID
        as a parameter with your confirmation request, so it can be
        included with the response. For more details on using the Resume
        feature, see
        [Resume stopped agents](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/runtime/resume/).

## Known limitations {#known-limitations}

The tool confirmation feature has the following limitations:

-   [DatabaseSessionService](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/api-reference/python/google-adk.html#google.adk.sessions.DatabaseSessionService)
    is not supported by this feature.
-   [VertexAiSessionService](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/api-reference/python/google-adk.html#google.adk.sessions.VertexAiSessionService)
    is not supported by this feature.

## Next steps

For more information on building ADK tools for agent workflows, see [Function
tools](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/tools-custom/function-tools/).

---

## Authenticating with tools

<div class="language-support-tag">
  <span class="lst-supported">Supported in ADK</span><span class="lst-python">Python v0.1.0</span>
</div>

The tools and services you use within ADK agents may require access to protected
resources, such as user data in email or calendar applications, or sales records
in databases. Getting access to these resources typically requires an
authentication process that includes credentials and access keys which must
be carefully managed and protected. The requirements for managing authentication
data can also change if you are running your agent locally or deploying it
to a hosted service. If multiple users, with potentially different access
permissions, are interacting with the agent, this creates another layer of
authentication management requirements.

> [!CAUTION] — **WARNING: Credential storage and security risks**

    Storing sensitive credentials such as access tokens and especially refresh
    tokens directly in the session state can pose security risks depending on
    your session storage backend, your ***SessionService*** implementation,
    and overall application security posture. Carefully consider how you manage
    credentials in ADK agents before deploying them for general use.

## Authentication and credential management

There are several ways to manage authentication and credentials in ADK
agents. Each of these methods carries some amount of risk, so you should
carefully consider which approach best serves your application and customers.

### Recommended: Authentication manager services {#authentication-manager}

When deploying agents to production hosted environments, your agent's ability to
properly authenticate to restricted tools and services becomes more challenging
and more important to properly manage. This authentication challenge can become
even more complicated when users of your agent have varying levels of access to
restricted tools and data.

Rather than writing code to handle the authentication process and credential
management for various tools used by your agent, use an *authentication manager*
service that manages *both* for you. This service should handle the storage of
keys and secrets, as well as the acquisition, management, and storage of OAuth
access or refresh tokens. Learn more about
[Agent Identity integration](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/integrations/agent-identity/) with ADK.

### Self-managed authentication

If you decide to manage your own authentication process with ADK helper functions
and your own code, consider these recommendations:

*   **API keys and client secrets:** For any API keys and client secrets used
    inside ADK code, when running on a local compute environment use a local
    `.env` file excluded from version control. When your agent is hosted or
    otherwise in a production environment, use a secrets manager. For more
    details on secrets managers, see the [next section](#secrets-manager).
*   **Interactive authentication:** When using interactive three-legged auth
    (3LO) OAuth or OpenID Connect (OIDC) for authentication to tools, write a
    service on the client application to acquire, manage access, and refresh
    tokens. Make sure to store these tokens against an authenticated user
    identifier in an encrypted database.

### Secrets manager services {#secrets-manager}

For production environments, if you are not using an
[authentication manager](#authentication-manager) service, you should store
credentials in a dedicated secret manager service to protect that data. With
this approach, a secret manager securely stores the credentials for any tools or
services accessed by the agent as needed, and those secrets are not resident in
agent's operating memory. For example, a custom ADK Tool using this method would
have only short-lived access tokens or secure references in session memory, and
retrieve longer-lived refresh tokens from the secrets manager when needed. When
selecting a secrets manager, consider services from well-established providers,
such as
[Google Cloud Secret Manager](https://cloud.google.com/security/products/secret-manager)
or other secret management services.

### Local encrypted secrets storage

For agent applications that are less security sensitive, keeping credentials in
local, encrypted storage can be a viable option. Consider using dedicated local
secrets storage system or encrypting the data in a local database using a robust
encryption library, and then managing the encryption keys securely using a key
management service. Take care to only keep short-lived access tokens in
operating memory and access long-lived credentials and refresh tokens from
encrypted local storage only when needed.

### In-memory secrets

This method *should only be used in the early development* and testing of your
agent. With this approach, credentials are stored in the current
***InMemorySessionService*** instance. The data exists only in session memory
and is not persisted. However, you should carefully consider the risks of using
this method based on how long an agent session may last, who has access to the
agent, and the security of the environment where the agent is running.

## Framework components

Within the ADK framework, the ***AuthScheme***, ***AuthCredential***, and
***BaseCredentialService*** are the key components for handling authentication
methods and managing credential data:

*   ***AuthScheme***: Defines *how* an API expects authentication credentials,
    such as an API Key in a header or an OAuth 2.0 Bearer token. ADK supports
    the same types of authentication schemes as OpenAPI 3.0 and uses specific
    classes for credential types, including ***APIKey***, ***HTTPBearer***,
    ***OAuth2***, and ***OpenIdConnectWithConfig***. The first three are the
    OpenAPI models imported from `fastapi.openapi.models`; only
    ***OpenIdConnectWithConfig*** is defined by ADK in `google.adk.auth`. For
    more details on each OpenAPI credential type, see
    [OpenAPI doc: Authentication](https://swagger.io/docs/specification/v3_0/authentication/).

*   ***AuthCredential***: Holds the *initial* information needed to *start* the
    authentication process, such as your application's OAuth Client ID or
    Secret, or an API key value. An instance of this class includes an
    **auth_type**, such as `API_KEY`, `OAUTH2`, `SERVICE_ACCOUNT`, specifying
    the credential type.

*   ***BaseCredentialService***: Controls *where* ADK stores a credential once
    it has been exchanged. Pass an implementation to the runner with
    `Runner(credential_service=...)`; ADK provides `InMemoryCredentialService`
    in `google.adk.auth.credential_service.in_memory_credential_service` and
    `SessionStateCredentialService` in
    `google.adk.auth.credential_service.session_state_credential_service`.
    If you store credentials in session state, make sure your session storage
    is encrypted at rest and not exposed to untrusted clients. This component
    is experimental and may change in future releases.

The general authentication flow involves providing these details when
configuring a tool. ADK then attempts to automatically exchange the initial
credential, such as an access token, before the tool makes an API call. For
flows requiring user interaction, including OAuth consent, ADK triggers a
specific interactive process with your ***Agent Client*** application.

### Supported initial credential types

*   **API\_KEY:** Provides simple key-value authentication, which usually
    requires no authentication exchange.
*   **HTTP:** Provides Basic Auth which is not recommended and may not be
    supported for exchange, or already obtained Bearer tokens. Bearer tokens do
    not require an authentication exchange.
*   **OAUTH2:** Provides standard OAuth 2.0 authentication flows, and requires
    configuration with client ID, secret, and scopes. This method often
    triggers an interactive flow for user consent.
*   **OPEN\_ID\_CONNECT:** Provides authentication based on OpenID Connect.
    Similar to OAuth2, this type often requires configuration and user
    interaction.
*   **SERVICE\_ACCOUNT:** Provides Google Cloud Service Account credentials as a
    JSON key or Application Default Credentials. This type typically exchanges a
    Bearer token.

## Tools and integrations quick guide

Here is a quick guide to authentication for key ADK toolsets:

*   [***RestApiTool***](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/tools-custom/openapi-tools/):
    Set `auth_scheme` and `auth_credential` during initialization
*   [***OpenAPIToolset***](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/tools-custom/openapi-tools/):
    Set `auth_scheme` and `auth_credential` during initialization
*   [***APIHubToolset***](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/integrations/apigee-api-hub/):
    Set `auth_scheme` and `auth_credential` during initialization, *if* the API
    requires authentication.
*   [***ApplicationIntegrationToolset***](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/integrations/application-integration/):
    Set `auth_scheme` and `auth_credential` during initialization, *if* the API
    requires authentication.
*   [***Google Apps Toolset***](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/integrations/google-api-toolsets/):
    Use this toolset's specific authentication method.

For more authentication details for other pre-built tools and integrations
see the [ADK Integrations](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/integrations) catalog.

---

## Build agentic applications with authenticated tools

This section focuses on using pre-existing tools (like those from `RestApiTool/ OpenAPIToolset`, `APIHubToolset`, `Google Apps Toolset`) that require authentication within your agentic application. Your main responsibility is configuring the tools and handling the client-side part of interactive authentication flows (if required by the tool).

### Configure tools with authentication

When adding an authenticated tool to your agent, you need to provide its required `AuthScheme` and your application's initial `AuthCredential`.

You can configure authentication differently depending on your toolset type, OpenAPI-based or Google API toolsets, and, for services protected by Cloud IAM, whether the service needs an ID token instead of an access token. The following subsections cover each case.

#### Use OpenAPI-based toolsets

Pass the scheme and credential during toolset initialization. The toolset applies them to all generated tools. Here are few ways to create tools with authentication in ADK.

=== "API Key"

      Create a tool requiring an API key for simple authentication that needs no token exchange:

      ```py
      from google.adk.tools.openapi_tool.auth.auth_helpers import token_to_scheme_credential
      from google.adk.tools.openapi_tool.openapi_spec_parser.openapi_toolset import OpenAPIToolset

      auth_scheme, auth_credential = token_to_scheme_credential(
          "apikey", "query", "apikey", "YOUR_API_KEY_STRING"
      )
      sample_api_toolset = OpenAPIToolset(
          spec_str="...",  # Fill this with an OpenAPI spec string
          spec_str_type="yaml",
          auth_scheme=auth_scheme,
          auth_credential=auth_credential,
      )
      ```

=== "OAuth2 (Authorization Code)"

      Create a tool requiring the OAuth 2.0 authorization code flow for interactive authentication on behalf of a human user:

      ```py
      from google.adk.tools.openapi_tool.openapi_spec_parser.openapi_toolset import OpenAPIToolset
      from fastapi.openapi.models import OAuth2
      from fastapi.openapi.models import OAuthFlowAuthorizationCode
      from fastapi.openapi.models import OAuthFlows
      from google.adk.auth import AuthCredential
      from google.adk.auth import AuthCredentialTypes
      from google.adk.auth import OAuth2Auth

      auth_scheme = OAuth2(
          flows=OAuthFlows(
              authorizationCode=OAuthFlowAuthorizationCode(
                  authorizationUrl="https://accounts.google.com/o/oauth2/auth",
                  tokenUrl="https://oauth2.googleapis.com/token",
                  scopes={
                      "https://www.googleapis.com/auth/calendar": "calendar scope"
                  },
              )
          )
      )
      auth_credential = AuthCredential(
          auth_type=AuthCredentialTypes.OAUTH2,
          oauth2=OAuth2Auth(
              client_id=YOUR_OAUTH_CLIENT_ID,
              client_secret=YOUR_OAUTH_CLIENT_SECRET
          ),
      )

      calendar_api_toolset = OpenAPIToolset(
          spec_str=google_calendar_openapi_spec_str, # Fill this with an openapi spec
          spec_str_type='yaml',
          auth_scheme=auth_scheme,
          auth_credential=auth_credential,
      )
      ```

=== "OAuth2 (Client Credentials)"

      Create a tool that uses the OAuth 2.0 client credentials grant type for non-interactive, machine-to-machine authentication. Supply a `client_id` and `client_secret` to obtain an access token:

      ```python
      from fastapi.openapi.models import (
          OAuth2,
          OAuthFlowClientCredentials,
          OAuthFlows,
      )
      from google.adk.auth import (
          AuthCredential,
          AuthCredentialTypes,
          OAuth2Auth,
      )
      from google.adk.tools.openapi_tool.openapi_spec_parser.openapi_toolset import (
          OpenAPIToolset,
      )

      # Define the OAuth2 scheme with the client credentials flow.
      flows = OAuthFlows(
          clientCredentials=OAuthFlowClientCredentials(
              tokenUrl="https://example.com/token",  # Replace with your authorization server's token endpoint.
              scopes={"read:weather": "Read weather data"},
          )
      )
      auth_scheme = OAuth2(flows=flows)

      # Define the AuthCredential with a client ID and client secret.
      # Do not hardcode secrets: load them from a .env file locally or from a
      # secrets manager in production. See "Self-managed authentication" above.
      auth_credential = AuthCredential(
          auth_type=AuthCredentialTypes.OAUTH2,
          oauth2=OAuth2Auth(
              client_id="YOUR_CLIENT_ID",
              client_secret="YOUR_CLIENT_SECRET",
          ),
      )

      weather_toolset = OpenAPIToolset(
          spec_str="...",  # Pass your OpenAPI specification YAML string here.
          spec_str_type="yaml",
          auth_scheme=auth_scheme,
          auth_credential=auth_credential,
      )
      ```

=== "Service Account"

      Create a tool that authenticates as a non-human identity using a Service Account JSON key or Application Default Credentials:

      ```py
      from google.adk.tools.openapi_tool.auth.auth_helpers import service_account_dict_to_scheme_credential
      from google.adk.tools.openapi_tool.openapi_spec_parser.openapi_toolset import OpenAPIToolset

      service_account_cred = json.loads(service_account_json_str)
      auth_scheme, auth_credential = service_account_dict_to_scheme_credential(
          config=service_account_cred,
          scopes=["https://www.googleapis.com/auth/cloud-platform"],
      )
      sample_toolset = OpenAPIToolset(
          spec_str=sa_openapi_spec_str, # Fill this with an openapi spec
          spec_str_type='json',
          auth_scheme=auth_scheme,
          auth_credential=auth_credential,
      )
      ```

=== "OpenID Connect"

      Create a tool requiring OpenID Connect to verify user identity via an authorization server:

      ```py
      from google.adk.auth.auth_schemes import OpenIdConnectWithConfig
      from google.adk.auth.auth_credential import AuthCredential, AuthCredentialTypes, OAuth2Auth
      from google.adk.tools.openapi_tool.openapi_spec_parser.openapi_toolset import OpenAPIToolset

      auth_scheme = OpenIdConnectWithConfig(
          authorization_endpoint=OAUTH2_AUTH_ENDPOINT_URL,
          token_endpoint=OAUTH2_TOKEN_ENDPOINT_URL,
          scopes=['openid', 'YOUR_OAUTH_SCOPES']
      )
      auth_credential = AuthCredential(
          auth_type=AuthCredentialTypes.OPEN_ID_CONNECT,
          oauth2=OAuth2Auth(
              client_id="...",
              client_secret="...",
          )
      )

      userinfo_toolset = OpenAPIToolset(
          spec_str=content, # Fill in an actual spec
          spec_str_type='yaml',
          auth_scheme=auth_scheme,
          auth_credential=auth_credential,
      )
      ```

#### Use Google API toolsets

These toolsets often have dedicated configuration methods.

Tip: For how to create a Google OAuth Client ID & Secret, see this guide: [Get your Google API Client ID](https://developers.google.com/identity/gsi/web/guides/get-google-api-clientid#get_your_google_api_client_id)

```py
## Example: Configuring Google Calendar Tools
from google.adk.tools.google_api_tool import CalendarToolset

client_id = "YOUR_GOOGLE_OAUTH_CLIENT_ID.apps.googleusercontent.com"
client_secret = "YOUR_GOOGLE_OAUTH_CLIENT_SECRET"

calendar_toolset = CalendarToolset()

## Use the specific configure method for this toolset type
calendar_toolset.configure_auth(
    client_id=client_id, client_secret=client_secret
)

## agent = LlmAgent(..., tools=[calendar_toolset])
```

#### Use ID token

If your agent calls a restricted service, for example a private Cloud Run or Cloud Function, the agent needs to prove your identity, not just your permissions. If you are calling a service that is accessed using Cloud IAM, you should use an ID token.

* **Access Token (Default)**: It calls Google APIs (Drive, BigQuery). Think of it as your keycard.

* **ID Token**: It calls your own services secured by IAM. Think of it as your passport.

##### Configuration

To implement ID token authentication, configure your ServiceAccount with the following parameters, ensuring you specify the target service's URL as the `audience`.

```python
from google.adk.auth.auth_credential import ServiceAccount
from google.adk.tools.openapi_tool.auth.auth_helpers import service_account_scheme_credential
from google.adk.tools.openapi_tool.openapi_spec_parser.openapi_toolset import OpenAPIToolset

## Configure the ServiceAccount to use ID token authentication.
## Replace <YOUR_AUDIENCE_URL> with the URL of the service you are calling.
sa_config = ServiceAccount(
    use_default_credential=True,
    use_id_token=True,
    audience="<YOUR_AUDIENCE_URL>",
)

auth_scheme, auth_credential = service_account_scheme_credential(sa_config)

sample_toolset = OpenAPIToolset(
    spec_str=sa_openapi_spec_str, # Fill this with an OpenAPI spec
    spec_str_type="json",
    auth_scheme=auth_scheme,
    auth_credential=auth_credential,
)

```

> [!TIP] — **Troubleshooting authentication errors**

    If you receive an authentication error, verify that your service account has the 'Cloud Run Invoker' or equivalent role on the target service.

##### Key takeaways

* **Audience Requirement**: The `audience` is a security feature that binds the token to a specific destination, preventing it from being "replayed" against other services.

* **No Auto-Refresh**: Unlike standard OAuth2 access tokens for users, service-account ID tokens are fetched at the time of the request. They do not auto-refresh on a background timer.

* **The Flow**: You define the intent and ADK handles the handshake, fetches the token from Google's auth servers, and injects it into your outgoing HTTP headers.

##### ServiceAccount configuration parameters

* `service_account_credential` Provide a `ServiceAccountCredential` object, or a dict holding the contents of your service account JSON key file. Use this if you are running locally or outside of Google Cloud. This setting is required unless `use_default_credential` is set to `True`.

* `use_default_credential` (Optional): Set to True to use Application Default Credentials (ADC). Recommended if your agent is already running within Google Cloud, for example on Cloud Run or Cloud Functions, as it avoids the need for local key files.

* `use_id_token` (Required for IAM): Set to True to enable ID token-based authentication. This switches the ADK from requesting an Access Token, for Google APIs, to an ID Token, for your own IAM-secured services.

* `audience` (Required if use_id_token=True): The URL of the service you are calling, for example, `https://my-service.run.app`. This is a security binding that ensures the token is valid only for that specific destination.

* `scopes` Use this setting when requesting Access Tokens for Google Cloud APIs, like Drive or BigQuery. Required when requesting an Access Token with `service_account_credential`. You do not need to set this if you are using ID tokens for private service authentication. With `use_default_credential=True`, `scopes` defaults to the broad `cloud-platform` scope; for production deployments, set only the scopes your tool needs.:

> [!WARNING] — **Pair `use_id_token` with `audience`**

    Always use `use_id_token=True` and `audience` together. If you set
    `use_id_token=True` without an `audience`, ADK raises an error. If you set
    `audience` on its own, ADK silently ignores the `audience` security binding
    and requests an Access Token instead of an ID token.

#### Use external access tokens

The `external_access_token_key` feature allows your agent to use an existing
access token provided by the runtime environment, such as a token provided by
a frontend application, instead of starting a new authentication flow.
When configured, the credential manager skips standard OAuth flows. Instead,
retrieves the key in the agent's `tool_context.state` and directly uses the
token for authentication.
Set this field on the credentials config of a Google service toolset, such as
`BigQueryCredentialsConfig`, `SpannerCredentialsConfig`,
`PubSubCredentialsConfig`, or `GCSCredentialsConfig`.
The use of this configuration parameter is mutually exclusive, and cannot
include `credentials`, `client_id`, `client_secret`, or scopes parameters in the same
configuration block.

Set the key on the credentials configuration of the toolset you are using. The
following example uses BigQuery:

```python
from google.adk.integrations.bigquery import BigQueryCredentialsConfig
from google.adk.integrations.bigquery import BigQueryToolset

## Configure the toolset to look for "my_frontend_token" in the session state
credentials_config = BigQueryCredentialsConfig(
    # Do not hardcode authentication keys in production code
    external_access_token_key="my_frontend_token"
)
bigquery_toolset = BigQueryToolset(credentials_config=credentials_config)
```

#### Authentication request flow

This diagram visualizes the end-to-end authentication handshake, tracing the path from the initial user query to the point where the ADK captures a credential request,
handles the redirection flow, and retries the tool call once authorized.

*[Upstream diagram reference: Authentication]*

### Authenticate at a toolset level

<div class="language-support-tag">
  <span class="lst-supported">Supported in ADK</span><span class="lst-python">Python v1.24.0</span>
</div>

Instead of authenticating each tool individually, you can authenticate an entire suite of tools at once at the Toolset level.
Under the hood, the `BaseLlmFlow` automatically checks your `BaseToolset` for authentication requirements *before* it even lists or executes any tools; it does this by checking the toolset's `get_auth_config()` method.
If your toolset returns an `AuthConfig` object and the session doesn't already have the required credentials, the ADK framework performs the following steps:

1. **Pause execution:** Safely halts the current flow.
2. **Request credentials:** Issues an `adk_request_credential` event to the client, similar to the interactive flow detailed in [Handle the interactive OAuth/OIDC flow](#handle-the-interactive-oauthoidc-flow-client-side).

This approach gives you a single, centralized place to define auth requirements for a group of related tools. The framework handles the authentication procedure, ensuring the necessary credentials are resolved before your agent accesses tools in the toolset.

#### How to enable it

To set this up, override the `get_auth_config()` method in your custom `BaseToolset` subclass:

```python
from google.adk.auth import AuthConfig
from google.adk.tools.base_toolset import BaseToolset


class MyAuthenticatedToolset(BaseToolset):
  async def get_tools(
      self, readonly_context: Optional[ReadonlyContext] = None
  ) -> list[BaseTool]:
    # ADK resolves the credential from get_auth_config() before calling this,
    # so the tools you return here can rely on it.
    return []  # Replace with the tools in your toolset.

    return AuthConfig(
        auth_scheme=auth_scheme,
        raw_auth_credential=auth_credential,
    )
```

### Handle the interactive OAuth/OIDC flow (client-side)

If a tool requires user login/consent (typically OAuth 2.0 or OIDC), the ADK framework pauses execution and signals your ***Agent Client*** application. There are two cases:

* ***Agent Client*** application runs the agent directly (via `runner.run_async`) in the same process. e.g. UI backend, CLI app, or Spark job etc.
* ***Agent Client*** application interacts with ADK's fastapi server via `/run` or `/run_sse` endpoint. While ADK's fastapi server could be setup on the same server or different server as ***Agent Client*** application

The second case is a special case of first case, because `/run` or `/run_sse` endpoint also invokes `runner.run_async`. The only differences are:

* Whether to call a python function to run the agent (first case) or call a service endpoint to run the agent (second case).
* Whether the result events are in-memory objects (first case) or serialized json string in http response (second case).

Below sections focus on the first case and you should be able to map it to the second case very straightforward. We will also describe some differences to handle for the second case if necessary.

Here's the step-by-step process for your client application:

**Step 1: Run Agent & Detect Auth Request**

* Initiate the agent interaction using `runner.run_async`.
* Iterate through the yielded events.
* Look for a specific function call event whose function call has a special name: `adk_request_credential`. This event signals that user interaction is needed. You can use helper functions to identify this event and extract necessary information. (For the second case, the logic is similar. You deserialize the event from the http response).

```python

## runner = Runner(...)
## session = await session_service.create_session(...)
## content = types.Content(...) # User's initial query

print("\nRunning agent...")
events_async = runner.run_async(
    session_id=session.id, user_id='user', new_message=content
)

auth_request_function_call_id, auth_config = None, None

async for event in events_async:
    # Use helper to check for the specific auth request event
    if (auth_request_function_call := get_auth_request_function_call(event)):
        print("--> Authentication required by agent.")
        # Store the ID needed to respond later
        if not (auth_request_function_call_id := auth_request_function_call.id):
            raise ValueError(f'Cannot get function call id from function call: {auth_request_function_call}')
        # Get the AuthConfig containing the auth_uri etc.
        auth_config = get_auth_config(auth_request_function_call)
        break # Stop processing events for now, need user interaction

if not auth_request_function_call_id:
    print("\nAuth not required or agent finished.")
    # return # Or handle final response if received

```

*Helper functions `helpers.py`:*

```py
from google.adk.events import Event
from google.adk.auth import AuthConfig # Import necessary type
from google.genai import types

def get_auth_request_function_call(event: Event) -> types.FunctionCall:
    # Get the special auth request function call from the event
    if not event.content or not event.content.parts:
        return
    for part in event.content.parts:
        if (
            part
            and part.function_call
            and part.function_call.name == 'adk_request_credential'
            and event.long_running_tool_ids
            and part.function_call.id in event.long_running_tool_ids
        ):

            return part.function_call

def get_auth_config(auth_request_function_call: types.FunctionCall) -> AuthConfig:
    # Extracts the AuthConfig object from the arguments of the auth request function call
    if not auth_request_function_call.args or not (auth_config := auth_request_function_call.args.get('authConfig')):
        raise ValueError(f'Cannot get auth config from function call: {auth_request_function_call}')
    if isinstance(auth_config, dict):
        auth_config = AuthConfig.model_validate(auth_config)
    elif not isinstance(auth_config, AuthConfig):
        raise ValueError(f'Cannot get auth config {auth_config} is not an instance of AuthConfig.')
    return auth_config
```

**Step 2: Redirect User for Authorization**

* Get the authorization URL (`auth_uri`) from the `auth_config` extracted in the previous step.
* **Crucially, append your application's**  redirect\_uri as a query parameter to this `auth_uri`. This `redirect_uri` must be pre-registered with your OAuth provider (e.g., [Google Cloud Console](https://developers.google.com/identity/protocols/oauth2/web-server#creatingcred), [Okta admin panel](https://developer.okta.com/docs/guides/sign-into-web-app-redirect/spring-boot/main/#create-an-app-integration-in-the-admin-console)).
* Direct the user to this complete URL (e.g., open it in their browser).

```py
## (Continuing after detecting auth needed)

if auth_request_function_call_id and auth_config:
    # Get the base authorization URL from the AuthConfig
    base_auth_uri = auth_config.exchanged_auth_credential.oauth2.auth_uri

    if base_auth_uri:
        redirect_uri = 'http://localhost:8000/callback' # MUST match your OAuth client app config
        # Append redirect_uri (use urlencode in production)
        auth_request_uri = base_auth_uri + f'&redirect_uri={redirect_uri}'
        # Now you need to redirect your end user to this auth_request_uri or ask them to open this auth_request_uri in their browser
        # This auth_request_uri should be served by the corresponding auth provider and the end user should login and authorize your application to access their data
        # And then the auth provider will redirect the end user to the redirect_uri you provided
        # Next step: Get this callback URL from the user (or your web server handler)
    else:
         print("ERROR: Auth URI not found in auth_config.")
         # Handle error

```

**Step 3. Handle the Redirect Callback (Client):**

* Your application must have a mechanism (e.g., a web server route at the `redirect_uri`) to receive the user after they authorize the application with the provider.
* The provider redirects the user to your `redirect_uri` and appends an `authorization_code` (and potentially `state`, `scope`) as query parameters to the URL.
* Capture the **full callback URL** from this incoming request.
* (This step happens outside the main agent execution loop, in your web server or equivalent callback handler.)

**Step 4. Send Authentication Result Back to ADK (Client):**

* Once you have the full callback URL (containing the authorization code), retrieve the `auth_request_function_call_id` and the `auth_config` object saved in Client Step 1\.
* Set the captured callback URL in the `exchanged_auth_credential.oauth2.auth_response_uri` field. Also ensure `exchanged_auth_credential.oauth2.redirect_uri` contains the redirect URI you used.
* Create a `types.Content` object containing a `types.Part` with a `types.FunctionResponse`.
      * Set `name` to `"adk_request_credential"`. (Note: This is a special name for ADK to proceed with authentication. Do not use other names.)
      * Set `id` to the `auth_request_function_call_id` you saved.
      * Set `response` to the *serialized* (e.g., `.model_dump()`) updated `AuthConfig` object.
* Call `runner.run_async` **again** for the same session, passing this `FunctionResponse` content as the `new_message`.

```py
## (Continuing after user interaction)

    # Simulate getting the callback URL (e.g., from user paste or web handler)
    auth_response_uri = await get_user_input(
        f'Paste the full callback URL here:\n> '
    )
    auth_response_uri = auth_response_uri.strip() # Clean input

    if not auth_response_uri:
        print("Callback URL not provided. Aborting.")
        return

    # Update the received AuthConfig with the callback details
    auth_config.exchanged_auth_credential.oauth2.auth_response_uri = auth_response_uri
    # Also include the redirect_uri used, as the token exchange might need it
    auth_config.exchanged_auth_credential.oauth2.redirect_uri = redirect_uri

    # Construct the FunctionResponse Content object
    auth_content = types.Content(
        role='user', # Role can be 'user' when sending a FunctionResponse
        parts=[
            types.Part(
                function_response=types.FunctionResponse(
                    id=auth_request_function_call_id,       # Link to the original request
                    name='adk_request_credential', # Special framework function name
                    response=auth_config.model_dump() # Send back the *updated* AuthConfig
                )
            )
        ],
    )

    # --- Resume Execution ---
    print("\nSubmitting authentication details back to the agent...")
    events_async_after_auth = runner.run_async(
        session_id=session.id,
        user_id='user',
        new_message=auth_content, # Send the FunctionResponse back
    )

    # --- Process Final Agent Output ---
    print("\n--- Agent Response after Authentication ---")
    async for event in events_async_after_auth:
        # Process events normally, expecting the tool call to succeed now
        print(event) # Print the full event for inspection

```

> [!NOTE] — **Note: Authorization response with Resume feature**

    If your ADK agent workflow is configured with the
    [Resume](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/runtime/resume/) feature, you also must include
    the Invocation ID (`invocation_id`) parameter with the authorization
    response. The Invocation ID you provide must be the same invocation
    that generated the authorization request, otherwise the system
    starts a new invocation with the authorization response. If your
    agent uses the Resume feature, consider including the Invocation ID
    as a parameter with your authorization request, so it can be included
    with the authorization response. For more details on using the Resume
    feature, see
    [Resume stopped agents](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/runtime/resume/).

**Step 5: ADK Handles Token Exchange & Tool Retry and gets Tool result**

* ADK receives the `FunctionResponse` for `adk_request_credential`.
* It uses the information in the updated `AuthConfig` (including the callback URL containing the code) to perform the OAuth **token exchange** with the provider's token endpoint, obtaining the access token (and possibly refresh token).
* ADK internally makes these tokens available by setting them in the session state.
* ADK **automatically retries** the original tool call (the one that initially failed due to missing auth).
* This time, the tool finds the valid tokens (via `tool_context.get_auth_response(auth_config)`) and successfully executes the authenticated API call.
* The agent receives the actual result from the tool and generates its final response to the user.

---

The sequence diagram of auth response flow, where the ***Agent Client*** sends back the auth response and ADK retries the tool, is as follows:

*[Upstream diagram reference: Authentication]*

## Build custom tools (`FunctionTool`) requiring authentication

This section focuses on implementing the authentication logic *inside* your custom Python function when creating a new ADK Tool. We will implement a `FunctionTool` as an example.

> [!TIP] — **Automatic credential handling**

    The experimental `AuthenticatedFunctionTool` in
    `google.adk.tools.authenticated_function_tool` takes an `AuthConfig` and
    passes the ready-to-use credential to your function as a `credential`
    argument.

### Prerequisites

Your function signature *must* include [`tool_context: ToolContext`](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/tools-custom/index.md#tool-context). ADK automatically injects this object, providing access to state and auth mechanisms.

```py
from google.adk.tools import FunctionTool, ToolContext
from typing import Dict

def my_authenticated_tool_function(param1: str, tool_context: ToolContext) -> dict:
    # ... your logic ...
    pass

my_tool = FunctionTool(func=my_authenticated_tool_function)

```

### Authentication Logic within the Tool Function

Implement the following steps inside your function:

**Step 1: Check for Cached & Valid Credentials:**

Inside your tool function, first check if valid credentials, such as access or refresh tokens, are already stored from a previous run in this session. Store credentials for the current session in `tool_context.state`, a dictionary of state. Check for existing credentials with `tool_context.state.get(credential_name, None)`.

```py
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

## Inside your tool function
TOKEN_CACHE_KEY = "my_tool_tokens" # Choose a unique key
SCOPES = ["scope1", "scope2"] # Define required scopes

creds = None
cached_token_info = tool_context.state.get(TOKEN_CACHE_KEY)
if cached_token_info:
    try:
        creds = Credentials.from_authorized_user_info(cached_token_info, SCOPES)
        if not creds.valid and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            tool_context.state[TOKEN_CACHE_KEY] = json.loads(creds.to_json()) # Update cache
        elif not creds.valid:
            creds = None # Invalid, needs re-auth
            tool_context.state[TOKEN_CACHE_KEY] = None
    except Exception as e:
        print(f"Error loading/refreshing cached creds: {e}")
        creds = None
        tool_context.state[TOKEN_CACHE_KEY] = None

if creds and creds.valid:
    # Skip to Step 5: Make Authenticated API Call
    pass
else:
    # Proceed to Step 2...
    pass

```

**Step 2: Check for Auth Response from Client**

* If Step 1 did not yield valid credentials, check if the client just completed the interactive flow by calling `exchanged_credential = tool_context.get_auth_response(auth_config)`.
* This returns the updated `exchanged_credential` object sent back by the client (containing the callback URL in `auth_response_uri`).

```py
## Use auth_scheme and auth_credential configured in the tool.
## exchanged_credential: AuthCredential | None

exchanged_credential = tool_context.get_auth_response(AuthConfig(
  auth_scheme=auth_scheme,
  raw_auth_credential=auth_credential,
))
## If exchanged_credential is not None, then there is already an exchanged credential from the auth response.
if exchanged_credential:
   # ADK exchanged the access token already for us
        access_token = exchanged_credential.oauth2.access_token
        refresh_token = exchanged_credential.oauth2.refresh_token
        creds = Credentials(
            token=access_token,
            refresh_token=refresh_token,
            token_uri=auth_scheme.flows.authorizationCode.tokenUrl,
            client_id=auth_credential.oauth2.client_id,
            client_secret=auth_credential.oauth2.client_secret,
            scopes=list(auth_scheme.flows.authorizationCode.scopes.keys()),
        )
    # Cache the token in session state and call the API, skip to step 5
```

**Step 3: Initiate Authentication Request**

If no valid credentials (Step 1.) and no auth response (Step 2.) are found, the tool needs to start the OAuth flow. Define the AuthScheme and initial AuthCredential and call `tool_context.request_credential()`. Return a response indicating authorization is needed.

```py
## Use auth_scheme and auth_credential configured in the tool.

def my_authenticated_tool_function(tool_context: ToolContext) -> dict:
    tool_context.request_credential(AuthConfig(
        auth_scheme=auth_scheme,
        raw_auth_credential=auth_credential,
    ))
    return {'pending': True, 'message': 'Awaiting user authentication.'}

## By setting request_credential, ADK detects a pending authentication event. It pauses execution and ask end user to login.
```

**Step 4: Exchange Authorization Code for Tokens**

ADK automatically generates oauth authorization URL and presents it to your ***Agent Client*** application. your ***Agent Client*** application should follow the same way described in [Build agentic applications with authenticated tools](#build-agentic-applications-with-authenticated-tools) to redirect the user to the authorization URL (with `redirect_uri` appended). Once a user completes the login flow, ADK extracts the authentication callback url from ***Agent Client*** applications, automatically parses the auth code, and generates auth token. At the next Tool call, `tool_context.get_auth_response` in step 2 will contain a valid credential to use in subsequent API calls.

**Step 5: Cache Obtained Credentials**

After successfully obtaining the token from ADK (Step 2) or if the token is still valid (Step 1), **immediately store** the new `Credentials` object in `tool_context.state` (serialized, e.g., as JSON) using your cache key.

```py
## Inside your tool function, after obtaining 'creds' (either refreshed or newly exchanged)
## Cache the new/refreshed tokens
tool_context.state[TOKEN_CACHE_KEY] = json.loads(creds.to_json())
print(f"DEBUG: Cached/updated tokens under key: {TOKEN_CACHE_KEY}")
## Proceed to Step 6 (Make API Call)

```

**Step 6: Make Authenticated API Call**

* Once you have a valid `Credentials` object (`creds` from Step 1 or Step 4), use it to make the actual call to the protected API using the appropriate client library (e.g., `googleapiclient`, `requests`). Pass the `credentials=creds` argument.
* Include error handling, especially for `HttpError` 401/403, which might mean the token expired or was revoked between calls. If you get such an error, consider clearing the cached token (`tool_context.state.pop(...)`) and potentially returning the `auth_required` status again to force re-authentication.

```py
## Inside your tool function, using the valid 'creds' object
## Ensure creds is valid before proceeding
if not creds or not creds.valid:
   return {"status": "error", "error_message": "Cannot proceed without valid credentials."}

try:
   service = build("calendar", "v3", credentials=creds) # Example
   api_result = service.events().list(...).execute()
   # Proceed to Step 7
except Exception as e:
   # Handle API errors (e.g., check for 401/403, maybe clear cache and re-request auth)
   print(f"ERROR: API call failed: {e}")
   return {"status": "error", "error_message": f"API call failed: {e}"}
```

**Step 7: Return Tool Result**

* After a successful API call, process the result into a dictionary format that is useful for the LLM.
* **Crucially, include a**  `status` field along with the data.

```py
## Inside your tool function, after successful API call
    processed_result = [...] # Process api_result for the LLM
    return {"status": "success", "data": processed_result}

```

??? "Full Code"

    === "Tools and Agent"

         ```py title="tools_and_agent.py"
         --8<-- "examples/python/snippets/tools/auth/tools_and_agent.py"
         ```
    === "Agent CLI"

         ```py title="agent_cli.py"
         --8<-- "examples/python/snippets/tools/auth/agent_cli.py"
         ```
    === "Helper"

         ```py title="helpers.py"
         --8<-- "examples/python/snippets/tools/auth/helpers.py"
         ```
    === "Spec"

         ```yaml
         openapi: 3.0.1
         info:
         title: Okta User Info API
         version: 1.0.0
         description: |-
            API to retrieve user profile information based on a valid Okta OIDC Access Token.
            Authentication is handled via OpenID Connect with Okta.
         contact:
            name: API Support
            email: support@example.com # Replace with actual contact if available
         servers:
         - url: <substitute with your server name>
            description: Production Environment
         paths:
         /okta-jwt-user-api:
            get:
               summary: Get Authenticated User Info
               description: |-
               Fetches profile details for the user
               operationId: getUserInfo
               tags:
               - User Profile
               security:
               - okta_oidc:
                     - openid
                     - email
                     - profile
               responses:
               '200':
                  description: Successfully retrieved user information.
                  content:
                     application/json:
                     schema:
                        type: object
                        properties:
                           sub:
                           type: string
                           description: Subject identifier for the user.
                           example: "abcdefg"
                           name:
                           type: string
                           description: Full name of the user.
                           example: "Example LastName"
                           locale:
                           type: string
                           description: User's locale, e.g., en-US or en_US.
                           example: "en_US"
                           email:
                           type: string
                           format: email
                           description: User's primary email address.
                           example: "username@example.com"
                           preferred_username:
                           type: string
                           description: Preferred username of the user (often the email).
                           example: "username@example.com"
                           given_name:
                           type: string
                           description: Given name (first name) of the user.
                           example: "Example"
                           family_name:
                           type: string
                           description: Family name (last name) of the user.
                           example: "LastName"
                           zoneinfo:
                           type: string
                           description: User's timezone, e.g., America/Los_Angeles.
                           example: "America/Los_Angeles"
                           updated_at:
                           type: integer
                           format: int64 # Using int64 for Unix timestamp
                           description: Timestamp when the user's profile was last updated (Unix epoch time).
                           example: 1743617719
                           email_verified:
                           type: boolean
                           description: Indicates if the user's email address has been verified.
                           example: true
                        required:
                           - sub
                           - name
                           - locale
                           - email
                           - preferred_username
                           - given_name
                           - family_name
                           - zoneinfo
                           - updated_at
                           - email_verified
               '401':
                  description: Unauthorized. The provided Bearer token is missing, invalid, or expired.
                  content:
                     application/json:
                     schema:
                        $ref: '#/components/schemas/Error'
               '403':
                  description: Forbidden. The provided token does not have the required scopes or permissions to access this resource.
                  content:
                     application/json:
                     schema:
                        $ref: '#/components/schemas/Error'
         components:
         securitySchemes:
            okta_oidc:
               type: openIdConnect
               description: Authentication via Okta using OpenID Connect. Requires a Bearer Access Token.
               openIdConnectUrl: https://your-endpoint.okta.com/.well-known/openid-configuration
         schemas:
            Error:
               type: object
               properties:
               code:
                  type: string
                  description: An error code.
               message:
                  type: string
                  description: A human-readable error message.
               required:
                  - code
                  - message
         ```

---

## Attribution & Provenance

- **Upstream Repository**: [`google/adk-docs` @ `3687c0400d06`](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/tools-custom/function-tools.md)
- **Copyright**: © Google LLC
- **License**: [`Apache-2.0`](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/LICENSE)
- **Modifications**: Compiled and normalized from docs/tools-custom/function-tools.md, docs/tools-custom/openapi-tools.md, docs/tools-custom/confirmation.md, docs/tools-custom/authentication.md into a self-contained Deep Skill reference chapter.
