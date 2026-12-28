# ADK Trajectory Evaluation Criteria, Custom Metrics & User Simulation

## Why evaluate agents

<div class="language-support-tag">
    <span class="lst-supported">Supported in ADK</span><span class="lst-python">Python</span>
</div>

In traditional software development, unit tests and integration tests provide confidence that code functions as expected and remains stable through changes. These tests provide a clear "pass/fail" signal, guiding further development. However, LLM agents introduce a level of variability that makes traditional testing approaches insufficient.

Due to the probabilistic nature of models, deterministic "pass/fail" assertions are often unsuitable for evaluating agent performance. Instead, we need qualitative evaluations of both the final output and the agent's trajectory \- the sequence of steps taken to reach the solution. This involves assessing the quality of the agent's decisions, its reasoning process, and the final result.

This may seem like a lot of extra work to set up, but the investment of automating evaluations pays off quickly. If you intend to progress beyond prototype, this is a highly recommended best practice.

*[Upstream diagram reference: intro_components.png]*

## Prepare for agent evaluations

Before automating agent evaluations, define clear objectives and success criteria:

* **Define Success:** What constitutes a successful outcome for your agent?
* **Identify Critical Tasks:** What are the essential tasks your agent must accomplish?
* **Choose Relevant Metrics:** What metrics will you track to measure performance?

These considerations will guide the creation of evaluation scenarios and enable effective monitoring of agent behavior in real-world deployments.

## What to evaluate?

To bridge the gap between a proof-of-concept and a production-ready AI agent, a robust and automated evaluation framework is essential. Unlike evaluating generative models, where the focus is primarily on the final output, agent evaluation requires a deeper understanding of the decision-making process. Agent evaluation can be broken down into two components:

1. **Evaluate Trajectory and Tool Use:** Analyzing the steps an agent takes to reach a solution, including its choice of tools, strategies, and the efficiency of its approach.
2. **Evaluate the Final Response:** Assessing the quality, relevance, and correctness of the agent's final output.

The trajectory is just a list of steps the agent took before it returned to the user. We can compare that against the list of steps we expect the agent to have taken.

### Evaluate trajectory and tool use

Before responding to a user, an agent typically performs a series of actions, which we refer to as a 'trajectory.' It might compare the user input with session history to disambiguate a term, or lookup a policy document, search a knowledge base or invoke an API to save a ticket. We call this a ‘trajectory’ of actions. Evaluating an agent's performance requires comparing its actual trajectory to an expected, or ideal, one. This comparison can reveal errors and inefficiencies in the agent's process. The expected trajectory represents the ground truth \-- the list of steps we anticipate the agent should take.

For example:

```python
## Trajectory evaluation will compare
expected_steps = ["determine_intent", "use_tool", "review_results", "report_generation"]
actual_steps = ["determine_intent", "use_tool", "review_results", "report_generation"]
```

ADK provides both groundtruth based and rubric based tool use evaluation metrics. To select the appropriate metric for your agent's specific requirements and goals, please refer to our [recommendations](#recommendations-on-criteria).

## How evaluation works with ADK

ADK offers two methods for evaluating agent performance against predefined datasets and evaluation criteria. While conceptually similar, they differ in the amount of data they can process, which typically dictates the appropriate use case for each.

### Evaluate with test files

This approach involves creating individual test files, each representing a single, simple agent-model interaction (a session). It's most effective during active agent development, serving as a form of unit testing. These tests are designed for rapid execution and should focus on simple session complexity. Each test file contains a single session, which may consist of multiple turns. A turn represents a single interaction between the user and the agent. Each turn includes

-   `User Content`: The user issued query.
-   `Expected Intermediate Tool Use Trajectory`: The tool calls we expect the
    agent to make in order to respond correctly to the user query.
-   `Expected Intermediate Agent Responses`: These are the natural language
    responses that the agent (or sub-agents) generates as it moves towards
    generating a final answer. These natural language responses are usually an
    artifact of a multi-agent system, where your root agent depends on sub-agents to achieve a goal. These intermediate responses, may or may not be of
    interest to the end user, but for a developer/owner of the system, are of
    critical importance, as they give you the confidence that the agent went
    through the right path to generate final response.
-   `Final Response`: The expected final response from the agent.

You can give the file any name for example `evaluation.test.json`. The framework only checks for the `.test.json` suffix, and the preceding part of the filename is not constrained. The test files are backed by a formal Pydantic data model. The two key schema files are
[Eval Set](https://github.com/google/adk-python/blob/main/src/google/adk/evaluation/eval_set.py) and
[Eval Case](https://github.com/google/adk-python/blob/main/src/google/adk/evaluation/eval_case.py).
Here is a test file with a few examples:

> [!NOTE]

    Comments are included for explanatory purposes and should be removed for the JSON to be valid.

```json
## Do note that some fields are removed for sake of making this doc readable.
{
  "eval_set_id": "home_automation_agent_light_on_off_set",
  "name": "",
  "description": "This is an eval set that is used for unit testing `x` behavior of the Agent",
  "eval_cases": [
    {
      "eval_id": "eval_case_id",
      "conversation": [
        {
          "invocation_id": "b7982664-0ab6-47cc-ab13-326656afdf75", # Unique identifier for the invocation.
          "user_content": { # Content provided by the user in this invocation. This is the query.
            "parts": [
              {
                "text": "Turn off device_2 in the Bedroom."
              }
            ],
            "role": "user"
          },
          "final_response": { # Final response from the agent that acts as a reference of benchmark.
            "parts": [
              {
                "text": "I have set the device_2 status to off."
              }
            ],
            "role": "model"
          },
          "intermediate_data": {
            "tool_uses": [ # Tool use trajectory in chronological order.
              {
                "args": {
                  "location": "Bedroom",
                  "device_id": "device_2",
                  "status": "OFF"
                },
                "name": "set_device_info"
              }
            ],
            "intermediate_responses": [] # Any intermediate sub-agent responses.
          }
        }
      ],
      "session_input": { # Initial session input.
        "app_name": "home_automation_agent",
        "user_id": "test_user",
        "state": {}
      }
    }
  ]
}
```

Test files can be organized into folders. Optionally, a folder can also include a `test_config.json` file that specifies the evaluation criteria.

#### How to migrate test files not backed by the Pydantic schema?

> [!NOTE]

    If your test files don't adhere to [EvalSet](https://github.com/google/adk-python/blob/main/src/google/adk/evaluation/eval_set.py) schema file, then this section is relevant to you.

Please use `AgentEvaluator.migrate_eval_data_to_new_schema` to migrate your
existing `*.test.json` files to the Pydantic backed schema.

The utility takes your current test data file and an optional initial session
file, and generates a single output json file with data serialized in the new
format. Given that the new schema is more cohesive, both the old test data file
and initial session file can be ignored (or removed.)

### Evaluate with an Evalset File

The evalset approach utilizes a dedicated dataset called an "evalset" for evaluating agent-model interactions. Similar to a test file, the evalset contains example interactions. However, an evalset can contain multiple, potentially lengthy sessions, making it ideal for simulating complex, multi-turn conversations. Due to its ability to represent complex sessions, the evalset is well-suited for integration tests. These tests are typically run less frequently than unit tests due to their more extensive nature.

An evalset file contains multiple "evals," each representing a distinct session. Each eval consists of one or more "turns," which include the user query, expected tool use, expected intermediate agent responses, and a reference response. These fields have the same meaning as they do in the test file approach. Alternatively, an eval can define a *conversation scenario* which is used to [dynamically simulate](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/evaluate/user-sim.md) a user interaction with the agent. Each eval is identified by a unique name. Furthermore, each eval includes an associated initial session state.

Creating evalsets manually can be complex, therefore UI tools are provided to help capture relevant sessions and easily convert them into evals within your evalset. Learn more about using the web UI for evaluation below. Here is an example evalset containing two sessions. The eval set files are  backed by a formal Pydantic data model. The two key schema files are
[Eval Set](https://github.com/google/adk-python/blob/main/src/google/adk/evaluation/eval_set.py) and
[Eval Case](https://github.com/google/adk-python/blob/main/src/google/adk/evaluation/eval_case.py).

> [!NOTE]

    Comments are included for explanatory purposes and should be removed for the JSON to be valid.

```json
## Do note that some fields are removed for sake of making this doc readable.
{
  "eval_set_id": "eval_set_example_with_multiple_sessions",
  "name": "Eval set with multiple sessions",
  "description": "This eval set is an example that shows that an eval set can have more than one session.",
  "eval_cases": [
    {
      "eval_id": "session_01",
      "conversation": [
        {
          "invocation_id": "e-0067f6c4-ac27-4f24-81d7-3ab994c28768",
          "user_content": {
            "parts": [
              {
                "text": "What can you do?"
              }
            ],
            "role": "user"
          },
          "final_response": {
            "parts": [
              {

                "text": "I can roll dice of different sizes and check if numbers are prime."
              }
            ],
            "role": null
          },
          "intermediate_data": {
            "tool_uses": [],
            "intermediate_responses": []
          }
        }
      ],
      "session_input": {
        "app_name": "hello_world",
        "user_id": "user",
        "state": {}
      }
    },
    {
      "eval_id": "session_02",
      "conversation": [
        {
          "invocation_id": "e-92d34c6d-0a1b-452a-ba90-33af2838647a",
          "user_content": {
            "parts": [
              {
                "text": "Roll a 19 sided dice"
              }
            ],
            "role": "user"
          },
          "final_response": {
            "parts": [
              {
                "text": "I rolled a 17."
              }
            ],
            "role": null
          },
          "intermediate_data": {
            "tool_uses": [],
            "intermediate_responses": []
          }
        },
        {
          "invocation_id": "e-bf8549a1-2a61-4ecc-a4ee-4efbbf25a8ea",
          "user_content": {
            "parts": [
              {
                "text": "Roll a 10 sided dice twice and then check if 9 is a prime or not"
              }
            ],
            "role": "user"
          },
          "final_response": {
            "parts": [
              {
                "text": "I got 4 and 7 from the dice roll, and 9 is not a prime number.\n"
              }
            ],
            "role": null
          },
          "intermediate_data": {
            "tool_uses": [
              {
                "id": "adk-1a3f5a01-1782-4530-949f-07cf53fc6f05",
                "args": {
                  "sides": 10
                },
                "name": "roll_die"
              },
              {
                "id": "adk-52fc3269-caaf-41c3-833d-511e454c7058",
                "args": {
                  "sides": 10
                },
                "name": "roll_die"
              },
              {
                "id": "adk-5274768e-9ec5-4915-b6cf-f5d7f0387056",
                "args": {
                  "nums": [
                    9
                  ]
                },
                "name": "check_prime"
              }
            ],
            "intermediate_responses": [
              [
                "data_processing_agent",
                [
                  {
                    "text": "I have rolled a 10 sided die twice. The first roll is 5 and the second roll is 3.\n"
                  }
                ]
              ]
            ]
          }
        }
      ],
      "session_input": {
        "app_name": "hello_world",
        "user_id": "user",
        "state": {}
      }
    }
  ]
}
```

#### How to migrate eval set files not backed by the Pydantic schema?

> [!NOTE]

    If your eval set files don't adhere to [EvalSet](https://github.com/google/adk-python/blob/main/src/google/adk/evaluation/eval_set.py) schema file, then this section is relevant to you.

Based on who is maintaining the eval set data, there are two routes:

1.  **Eval set data maintained by ADK UI** If you use ADK UI to maintain your
    Eval set data then *no action is needed* from you.

2.  **Eval set data is developed and maintained manually and used in ADK eval CLI** A
    migration tool is in the works, until then the ADK eval CLI command will
    continue to support data in the old format.

### Evaluate with conformance testing

`adk conformance test` command verifies that your AI agents behave consistently over time. It ensures that updates to your codebase or models don't introduce regressions by validating current agent outputs against baseline data.

#### Prerequisites and setup

Before the `adk conformance` command can execute meaningful regression testing, you must establish an optimal "golden baseline." Conformance testing operates by comparing live agent behavior against these previously recorded, verified interactions.

Follow this workflow to prepare your environment:
##### Create the Test Directory Hierarchy

 Conformance tests rely on a strict file layout to automatically discover and map test cases.
 Initialize your testing directory using the following structure:

```
tests
└── category_name/
    └── test_case_name/
        ├── spec.yaml                  # Test case specification
        ├── generated-recordings.yaml   # Baseline recorded interactions
        └── generated-session.yaml      # Baseline session data

```

> [!NOTE]

    If your agent uses Server-Sent Events (SSE), the testing framework will additionally look for `generated-recordings-sse.yaml` and `generated-session-sse.yaml` within the same folder.

##### Define the test specification (spec.yaml)

In your target test folder, create a `spec.yaml` file. This file outlines the initial conditions, configurations, and user prompts that the agent will execute during the baseline recording and subsequent conformance runs. Ensure your file matches the following basic schema, this is an example only:

```yaml
## Example spec.yaml for a Weather Agent.
## The test case name and category are inferred from the folder structure.
description: "Verifies the agent correctly identifies location and calls the weather tool."
agent: "weather_agent"
user_messages:
  - text: "What's the temperature in San Francisco right now?"
```

#### Automate the baseline

Because the background data (like LLM requests and tool calls) is complex, you shouldn't try to write or save the baseline files manually. Instead, let ADK generate them for you.

1. Start your ADK web server with the recording plugin turned on:

    ```shell
    adk web -v --extra_plugins=google.adk.cli.plugins.recordings_plugin.RecordingsPlugin /path/to/agents
    ```

2. Next, open a new terminal window and tell ADK to create the baseline files based on your spec.yaml:

    ```shell
    adk conformance record tests/category/test_name none
    ```

    The trailing streaming-mode argument is required. Use `none` to record `generated-recordings.yaml` and `generated-session.yaml`, or `sse` to record `generated-recordings-sse.yaml` and `generated-session-sse.yaml` instead. The `bidi` mode is not supported for recording.

This automatically runs the scenario, records all the interactions, and saves the generated-recordings.yaml and generated-session.yaml files exactly where they need to be.

Once these baseline files are locked in, your setup is complete, and the directory is ready to be targeted by `adk conformance` in either **Replay** or **Live** mode.

#### How it works

* **Replay Mode (Default):** The tool runs your agent and compares its live LLM requests, responses, and tool calls directly against your previously recorded interactions to catch unexpected deviations.
* **Live Mode:** Runs evaluation-based verification against active environments *(Note: This mode is a work in progress)*.

### Evaluation criteria

ADK provides several built-in criteria for evaluating agent performance, ranging
from tool trajectory matching to LLM-based response quality assessment. For a
detailed list of available criteria and guidance on when to use them, please see
[Evaluation Criteria](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/evaluate/criteria.md).

Here is a summary of all the available criteria:

*   **tool_trajectory_avg_score**: Exact match of tool call trajectory.
*   **response_match_score**: ROUGE-1 similarity to reference response.
*   **final_response_match_v2**: LLM-judged semantic match to a reference
    response.
*   **rubric_based_final_response_quality_v1**: LLM-judged final response
    quality based on custom rubrics.
*   **rubric_based_tool_use_quality_v1**: LLM-judged tool usage quality based on
    custom rubrics.
*   **rubric_based_multi_turn_trajectory_quality_v1**: LLM-judged multi-turn
    trajectory quality based on custom rubrics.
*   **hallucinations_v1**: LLM-judged groundedness of agent response against
    context.
*   **safety_v1**: Safety/harmlessness of agent response.
*   **per_turn_user_simulator_quality_v1**: LLM-judged user simulator quality.
*   **multi_turn_task_success_v1**: Evaluates if agent achieves goal(s) of
    conversation.
*   **multi_turn_trajectory_quality_v1**: Evaluates the overall trajectory of
    the conversation.
*   **multi_turn_tool_use_quality_v1**: Evaluates function calls made during a
    conversation.

The following are *efficiency* criteria. They report a value but never pass or
fail an eval case, and they are reported for every eval without being listed in
`EvalConfig`:

*   **tool_call_count_v1**: Number of tool calls made.
*   **inference_call_count_v1**: Number of model calls made.
*   **token_usage_v1**: Tokens consumed, with a per-type breakdown reported
    alongside the total.
*   **invocation_duration_v1**: Wall-clock seconds the turn took, measured
    while the agent ran.

> [!NOTE]

    Some criteria (such as response quality, safety, and multi-turn quality)
    require the [Vertex Gen AI Evaluation Service
    API](https://cloud.google.com/vertex-ai/generative-ai/docs/model-reference/evaluation).
    To use them, authenticate by setting a `GOOGLE_API_KEY` environment
    variable, or by using Google Cloud project credentials
    (`GOOGLE_CLOUD_PROJECT` and `GOOGLE_CLOUD_LOCATION` with Application Default
    Credentials).

If no evaluation criteria are provided, the following default configuration is used:

* `tool_trajectory_avg_score`: Defaults to 1.0, requiring a 100% match in the tool usage trajectory.
* `response_match_score`: Defaults to 0.8, allowing for a small margin of error in the agent's natural language responses.

Here is an example of a `test_config.json` file specifying custom evaluation criteria:

```json
{
  "criteria": {
    "tool_trajectory_avg_score": 1.0,
    "response_match_score": 0.8
  }
}
```

#### Recommendations on criteria

Choose criteria based on your evaluation goals:

*   **Enable tests in CI/CD pipelines or regression testing:** Use
    `tool_trajectory_avg_score` and `response_match_score`. These criteria are
    fast, predictable, and suitable for frequent automated checks.
*   **Evaluate trusted reference responses:** Use `final_response_match_v2` to
    evaluate semantic equivalence. This LLM-based check is more flexible than
    exact matching and better captures whether the agent's response means the
    same thing as the reference response.
*   **Evaluate response quality without a reference response:** Use
    `rubric_based_final_response_quality_v1`. This is useful when you don't have
    a trusted reference, but you can define attributes of a good response (e.g.,
    "The response is concise," "The response has a helpful tone").
*   **Evaluate the correctness of tool usage:** Use
    `rubric_based_tool_use_quality_v1`. This allows you to validate the agent's
    reasoning process by checking, for example, that a specific tool was called
    or that tools were called in the correct order (e.g., "Tool A must be called
    before Tool B").
*   **Check if responses are grounded in context:** Use `hallucinations_v1` to
    detect if the agent makes claims that are unsupported by or contradictory to
    the information available to it (e.g., tool outputs).
*   **Check for harmful content:** Use `safety_v1` to ensure that agent
    responses are safe and do not violate safety policies.
*   **Evaluate multi-turn goal completion:** Use `multi_turn_task_success_v1` to
    measure the overall success of a multi-turn conversation in achieving its
    intended objectives.
*   **Evaluate overall conversation trajectory:** Use
    `multi_turn_trajectory_quality_v1` to assess the efficiency, effectiveness,
    and logic of the steps taken during the conversation.
*   **Evaluate tool usage in multi-turn workflows:** Use
    `multi_turn_tool_use_quality_v1` to assess the quality, relevance, and
    correctness of tool or function calls made across multiple turns.
*   **Track how expensive an agent is:** The efficiency criteria
    (`tool_call_count_v1`, `inference_call_count_v1`, `token_usage_v1`,
    `invocation_duration_v1`) are reported automatically, with no
    configuration and no extra model calls. Compare them across runs to catch
    a change that keeps quality flat but doubles token usage. They never fail
    an eval, so they add no new failure mode to a CI/CD run.

In addition, criteria which require information on expected agent tool use
and/or responses are not supported in combination with
[User Simulation](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/evaluate/user-sim.md).
The affected criteria include `tool_trajectory_avg_score`, `response_match_score`
and `final_response_match_v2`. Support for user simulation is listed per
criterion in the support column of [Evaluation Criteria](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/evaluate/criteria.md).

### User simulation

When evaluating conversational agents, it is not always practical to use a fixed
set of user prompts, as the conversation can proceed in unexpected ways.
For example, if the agent needs the user to supply two values to perform a task,
it may ask for those values one at a time or both at once.
To resolve this issue, ADK allows you test the behavior of the agent in a
specific *conversation scenario* with user prompts that are dynamically
generated by an AI model.
For details on how to set up an eval with user simulation, see
[User Simulation](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/evaluate/user-sim.md).

## How to run evaluation with ADK

As a developer, you can evaluate your agents using the ADK in the following ways:

- **Web-based UI** (`adk web`): Evaluate agents interactively through a web-based interface.
- **Programmatically** (`pytest`): Integrate evaluation into your testing pipeline using `pytest` and test files.
- **Command Line Interface** (`adk eval`): Run evaluations on an existing evaluation set file directly from the command line.
- **Conformance Testing** (`adk conformance`): Execute automated tests against your baseline files to detect unexpected deviations or regressions.

### Run evaluations via the web UI

The web UI provides an interactive way to evaluate agents, generate evaluation datasets, and inspect agent behavior in detail.

#### Step 1: Create and save a test case

1. Start the web server by running: `adk web <path_to_your_agents_folder>`
2. In the web interface, select an agent and interact with it to create a session.
3. Navigate to the **Eval** tab on the right side of the interface.
4. Create a new eval set or select an existing one.
5. Click **"Add current session"** to save the conversation as a new evaluation case.

#### Step 2: View and edit your test case

Once a case is saved, you can click its ID in the list to inspect it. To make changes, click the **Edit current eval case** icon (pencil). This interactive view allows you to:

* **Modify** agent text responses to refine test scenarios.
* **Delete** individual agent messages from the conversation.
* **Delete** the entire evaluation case if it's no longer needed.

*[Upstream diagram reference: adk-eval-case.gif]*

#### Step 3: Run the evaluation with custom metrics

1. Select one or more test cases from your evalset.
2. Click **Run Evaluation**. An **EVALUATION METRIC** dialog will appear.
3. In the dialog, use the sliders to configure the thresholds for:
    * **Tool trajectory avg score**
    * **Response match score**
4. Click **Start** to run the evaluation using your custom criteria. The evaluation history will record the metrics used for each run.

*[Upstream diagram reference: adk-eval-config.gif]*

#### Step 4: Analyze results

After the run completes, you can analyze the results:

* **Analyze Run Failures**: Click on any **Pass** or **Fail** result. For failures, you can hover over the `Fail` label to see a side-by-side comparison of the **Actual vs. Expected Output** and the scores that caused the failure.

### Debugging with the Trace View

ADK web UI includes a powerful **Trace** tab for debugging agent behavior. This feature is available for any agent session, not just during evaluation.

The **Trace** tab provides a detailed and interactive way to inspect your agent's execution flow. Traces are automatically grouped by user message, making it easy to follow the chain of events.

Each trace row is interactive:

* **Hovering** over a trace row highlights the corresponding message in the chat window.
* **Clicking** on a trace row opens a detailed inspection panel with four tabs:
    * **Event**: The raw event data.
    * **Request**: The request sent to the model.
    * **Response**: The response received from the model.
    * **Graph**: A visual representation of the tool calls and agent logic flow.

*[Upstream diagram reference: adk-trace1.gif]*
*[Upstream diagram reference: adk-trace2.gif]*

Blue rows in the trace view indicate that an event was generated from that interaction. Clicking on these blue rows will open the bottom event detail panel, providing deeper insights into the agent's execution flow.

### Run tests programmatically

You can also use **`pytest`** to run test files as part of your integration tests.

#### Example command

```shell
pytest tests/integration/
```

#### Example test code

Here is an example of a `pytest` test case that runs a single test file:

```py
from google.adk.evaluation.agent_evaluator import AgentEvaluator
import pytest

@pytest.mark.asyncio
async def test_with_single_test_file():
    """Test the agent's basic ability via a session file."""
    await AgentEvaluator.evaluate(
        agent_module="home_automation_agent",
        eval_dataset_file_path_or_dir="tests/integration/fixture/home_automation_agent/simple_test.test.json",
    )
```

This approach allows you to integrate agent evaluations into your CI/CD pipelines or larger test suites. If you want to specify the initial session state for your tests, you can do that by storing the session details in a file and passing that to `AgentEvaluator.evaluate` method.

### Run evaluations via the CLI

You can also run evaluation of an eval set file through the command line interface (CLI). This runs the same evaluation that runs on the UI, but it helps with automation, i.e. you can add this command as a part of your regular build generation and verification process.

Here is the command:

```shell
adk eval \
    <AGENT_MODULE_FILE_PATH> \
    <EVAL_SET_FILE_PATH_OR_ID>... \
    [--config_file_path=<PATH_TO_TEST_JSON_CONFIG_FILE>] \
    [--print_detailed_results]
```

For example:

```shell
adk eval \
    samples_for_testing/hello_world \
    samples_for_testing/hello_world/hello_world_eval_set_001.evalset.json
```

Here are the details for each command line argument:

* `AGENT_MODULE_FILE_PATH`: The path to the agent directory, not a file, whose `__init__.py` exposes a module by the name "agent". "agent" module contains a `root_agent`.
* `EVAL_SET_FILE_PATH_OR_ID`: The path to evaluations file(s), or the id of an eval set managed by ADK and created with `adk eval_set create`. You can specify one or more of either, but you cannot mix file paths and eval set ids in the same command. For each eval set, all evals run by default. If you want to run only specific evals from an eval set, first create a comma separated list of eval names and then add that as a suffix to the eval set file name or id, demarcated by a colon `:` .
* For example: `sample_eval_set_file.json:eval_1,eval_2,eval_3`
  `This will only run eval_1, eval_2 and eval_3 from sample_eval_set_file.json`
* `CONFIG_FILE_PATH`: The path to the config file.
* `PRINT_DETAILED_RESULTS`: Prints detailed results on the console.

### Run conformance tests

You can run all your tests at once, run specific ones, or create a summary report.

#### Run all tests

If you don't type a specific folder path, the tool automatically looks for a tests/ folder in your workspace and runs everything inside it:

```
adk conformance test
```

#### Run specific test groups or individual cases

Pass one or more folder paths to narrow down which tests execute:

```

## Test an entire category of tests
adk conformance test tests/core

## Test one specific case
adk conformance test tests/core/description_001

```

#### Generate Markdown test reports

Add the `--generate_report` flag to produce a clean test summary report. You can optionally specify where to save it using the `--report_dir parameter`:

```
## Save the report in a specific folder
adk conformance test --generate_report --report_dir=reports
```

#### Automate with CI/CD
Because adk conformance test is a command-line tool that fails if things don't match, it is highly useful for CI/CD pipelines. You can set it up to run automatically whenever someone opens a pull request, blocking any code from merging if it changes the agent's expected behavior.

---

## Evaluation Criteria

<div class="language-support-tag">
    <span class="lst-supported">Supported in ADK</span><span class="lst-python">Python</span>
</div>

This page outlines the evaluation criteria provided by ADK to assess agent
performance, including tool use trajectory, response quality, and safety.

Criterion                                | Description                                               | Reference-Based | Requires Rubrics | LLM-as-a-Judge | Supports [User Simulation](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/evaluate/user-sim.md)
:--------------------------------------- | :-------------------------------------------------------- | :-------------- | :--------------- | :------------- | :----------------------------------------
`tool_trajectory_avg_score`              | Exact match of tool call trajectory                       | Yes             | No               | No             | No
`response_match_score`                   | ROUGE-1 similarity to reference response                  | Yes             | No               | No             | No
`response_evaluation_score`              | Google Cloud coherence score for the agent response       | Yes             | No               | Yes            | No
`final_response_match_v2`                | LLM-judged semantic match to reference response           | Yes             | No               | Yes            | No
`rubric_based_final_response_quality_v1` | LLM-judged final response quality based on custom rubrics | No              | Yes              | Yes            | Yes
`rubric_based_tool_use_quality_v1`       | LLM-judged tool usage quality based on custom rubrics     | No              | Yes              | Yes            | Yes
`rubric_based_multi_turn_trajectory_quality_v1` | LLM-judged multi-turn trajectory quality based on custom rubrics | No              | Yes              | Yes            | Yes
`hallucinations_v1`                      | LLM-judged groundedness of agent response against context | No              | No               | Yes            | Yes
`safety_v1`                              | Safety/harmlessness of agent response                     | No              | No               | Yes            | Yes
`per_turn_user_simulator_quality_v1`     | LLM-judged user simulator quality                         | No              | No               | Yes            | Yes
`multi_turn_task_success_v1`             | Evaluates if agent achieves goal(s) of conversation       | No              | No               | Yes            | Yes
`multi_turn_trajectory_quality_v1`       | Evaluates the overall trajectory of the conversation      | No              | No               | Yes            | Yes
`multi_turn_tool_use_quality_v1`         | Evaluates function calls made during a conversation       | No              | No               | Yes            | Yes

## Efficiency criteria

The following four criteria measure how expensive an agent is to run. They
differ from other criteria in a few ways. They are *informational* in that
they report a value, but never pass or fail an eval case, and their status
is always `INFORMATIONAL`. They are also *always on*, in that they are
reported for every eval without appearing in `EvalConfig`, and cannot be turned
off. There is nothing to configure on them, and a threshold set on one is
rejected rather than ignored, so a config never carries a dead setting.

Criterion                 | What it reports                               | Unit
:------------------------ | :-------------------------------------------- | :------
`tool_call_count_v1`      | Number of tool calls the agent made           | count
`inference_call_count_v1` | Number of model calls the agent made          | count
`token_usage_v1`          | Tokens consumed by the model in an invocation | tokens
`invocation_duration_v1`  | Wall-clock time an invocation took            | seconds

The four are documented individually below, after the quality criteria.

## tool_trajectory_avg_score

This criterion compares the sequence of tools called by the agent against a list
of expected calls and computes an average score based on one of the match types:
`EXACT`, `IN_ORDER`, or `ANY_ORDER`.

#### When To Use This Criterion?

This criterion is ideal for scenarios where agent correctness depends on tool
calls. Depending on how strictly tool calls need to be followed, you can choose
from one of three match types: `EXACT`, `IN_ORDER`, and `ANY_ORDER`.

This metric is particularly valuable for:

*   **Regression testing:** Ensuring that agent updates do not unintentionally
    alter tool call behavior for established test cases.
*   **Workflow validation:** Verifying that agents correctly follow predefined
    workflows that require specific API calls in a specific order.
*   **High-precision tasks:** Evaluating tasks where slight deviations in tool
    parameters or call order can lead to significantly different or incorrect
    outcomes.

Use `EXACT` match when you need to enforce a specific tool execution path and
consider any deviation—whether in tool name, arguments, or order—as a failure.

Use `IN_ORDER` match when you want to ensure certain key tool calls occur in a
specific order, but allow for other tool calls to happen in between. This option is
useful in assuring if certain key actions or tool calls occur and in certain order,
leaving some scope for other tools calls to happen as well.

Use `ANY_ORDER` match when you want to ensure certain key tool calls occur, but
do not care about their order, and allow for other tool calls to happen in
between. This criteria is helpful for cases where multiple tool calls about the
same concept occur, like your agent issues 5 search queries. You don't really
care the order in which the search queries are issued, till they occur.

#### Details

For each invocation that is being evaluated, this criterion compares the list of
tool calls produced by the agent against the list of expected tool calls using
one of three match types. If the tool calls match based on the selected match
type, a score of 1.0 is awarded for that invocation, otherwise the score is 0.0.
The final value is the average of these scores across all invocations in the
eval case.

The comparison can be done using one of the following match types:

*   **`EXACT`**: Requires a perfect match between the actual and expected tool
    calls, with no extra or missing tool calls.
*   **`IN_ORDER`**: Requires all tool calls from the expected list to be present
    in the actual list, in the same order, but allows for other tool calls to
    appear in between.
*   **`ANY_ORDER`**: Requires all tool calls from the expected list to be
    present in the actual list, in any order, and allows for other tool calls to
    appear in between.

#### How To Use This Criterion?

By default, `tool_trajectory_avg_score` uses `EXACT` match type. You can specify
just a threshold for this criterion in `EvalConfig` under the `criteria`
dictionary for `EXACT` match type. The value should be a float between 0.0 and
1.0, which represents the minimum acceptable score for the eval case to pass. If
you expect tool trajectories to match exactly in all invocations, you should set
the threshold to 1.0.

Example `EvalConfig` entry for `EXACT` match:

```json
{
  "criteria": {
    "tool_trajectory_avg_score": 1.0
  }
}
```

Or you could specify the `match_type` explicitly:

```json
{
  "criteria": {
    "tool_trajectory_avg_score": {
      "threshold": 1.0,
      "match_type": "EXACT"
    }
  }
}
```

If you want to use `IN_ORDER` or `ANY_ORDER` match type, you can specify it via
`match_type` field along with threshold.

Example `EvalConfig` entry for `IN_ORDER` match:

```json
{
  "criteria": {
    "tool_trajectory_avg_score": {
      "threshold": 1.0,
      "match_type": "IN_ORDER"
    }
  }
}
```

Example `EvalConfig` entry for `ANY_ORDER` match:

```json
{
  "criteria": {
    "tool_trajectory_avg_score": {
      "threshold": 1.0,
      "match_type": "ANY_ORDER"
    }
  }
}
```

#### Output And How To Interpret

The output is a score between 0.0 and 1.0, where 1.0 indicates a perfect match
between actual and expected tool trajectories for all invocations, and 0.0
indicates a complete mismatch for all invocations. Higher scores are better. A
score below 1.0 means that for at least one invocation, the agent's tool call
trajectory deviated from the expected one.

## response_match_score

This criterion evaluates if agent's final response matches a golden/expected
final response using Rouge-1.

### When To Use This Criterion?

Use this criterion when you need a quantitative measure of how closely the
agent's output matches the expected output in terms of content overlap.

### Details

ROUGE-1 specifically measures the overlap of unigrams (single words) between the
system-generated text (candidate summary) and the a reference text. It
essentially checks how many individual words from the reference text are present
in the candidate text. To learn more, see details on
[ROUGE-1](https://github.com/google-research/google-research/tree/master/rouge).

### How To Use This Criterion?

You can specify a threshold for this criterion in `EvalConfig` under the
`criteria` dictionary. The value should be a float between 0.0 and 1.0, which
represents the minimum acceptable score for the eval case to pass.

Example `EvalConfig` entry:

```json
{
  "criteria": {
    "response_match_score": 0.8
  }
}
```

### Output And How To Interpret

Value range for this criterion is [0,1], with values closer to 1 more desirable.

## final_response_match_v2

This criterion evaluates if the agent's final response matches a golden/expected
final response using LLM as a judge.

### When To Use This Criterion?

Use this criterion when you need to evaluate the correctness of an agent's final
response against a reference, but require flexibility in how the answer is
presented. It is suitable for cases where different phrasings or formats are
acceptable, as long as the core meaning and information match the reference.
This criterion is a good choice for evaluating question-answering,
summarization, or other generative tasks where semantic equivalence is more
important than exact lexical overlap, making it a more sophisticated alternative
to `response_match_score`.

### Details

This criterion uses a Large Language Model (LLM) as a judge to determine if the
agent's final response is semantically equivalent to the provided reference
response. It is designed to be more flexible than lexical matching metrics (like
`response_match_score`), as it focuses on whether the agent's response contains
the correct information, while tolerating differences in formatting, phrasing,
or the inclusion of additional correct details.

For each invocation, the criterion prompts a judge LLM to rate the agent's
response as "valid" or "invalid" compared to the reference. This is repeated
multiple times for robustness (configurable via `num_samples`), and a majority
vote determines if the invocation receives a score of 1.0 (valid) or 0.0
(invalid). The final criterion score is the fraction of invocations deemed valid
across the entire eval case.

### How To Use This Criterion?

This criterion uses `LlmAsAJudgeCriterion`, allowing you to configure the
evaluation threshold, the judge model, and the number of samples per invocation.

Example `EvalConfig` entry:

```json
{
  "criteria": {
    "final_response_match_v2": {
      "threshold": 0.8,
      "judge_model_options": {
        "judge_model": "gemini-flash-latest",
        "num_samples": 5
      }
    }
  }
}
```

### Output And How To Interpret

The criterion returns a score between 0.0 and 1.0. A score of 1.0 means the LLM
judge considered the agent's final response to be valid for all invocations,
while a score closer to 0.0 indicates that many responses were judged as invalid
when compared to the reference responses. Higher values are better.

## rubric_based_final_response_quality_v1

This criterion assesses the quality of an agent's final response against a
user-defined set of rubrics using LLM as a judge.

### When To Use This Criterion?

Use this criterion when you need to evaluate aspects of response quality that go
beyond simple correctness or semantic equivalence with a reference. It is ideal
for assessing nuanced attributes like tone, style, helpfulness, or adherence to
specific conversational guidelines defined in your rubrics. This criterion is
particularly useful when no single reference response exists, or when quality
depends on multiple subjective factors.

### Details

This criterion provides a flexible way to evaluate response quality based on
specific criteria that you define as rubrics. For example, you could define
rubrics to check if a response is concise, if it correctly infers user intent,
or if it avoids jargon.

The criterion uses an LLM-as-a-judge to evaluate the agent's final response
against each rubric, producing a `yes` (1.0) or `no` (0.0) verdict for each.
Like other LLM-based metrics, it samples the judge model multiple times per
invocation and uses a majority vote to determine the score for each rubric in
that invocation. The overall score for an invocation is the average of its
rubric scores. The final criterion score for the eval case is the average of
these overall scores across all invocations.

### How To Use This Criterion?

This criterion uses `RubricsBasedCriterion`, which requires a list of rubrics to
be provided in the `EvalConfig`. Each rubric should be defined with a unique ID
and its content.

Example `EvalConfig` entry:

```json
{
  "criteria": {
    "rubric_based_final_response_quality_v1": {
      "threshold": 0.8,
      "judge_model_options": {
        "judge_model": "gemini-flash-latest",
        "num_samples": 5
      },
      "rubrics": [
        {
          "rubric_id": "conciseness",
          "rubric_content": {
            "text_property": "The agent's response is direct and to the point."
          }
        },
        {
          "rubric_id": "intent_inference",
          "rubric_content": {
            "text_property": "The agent's response accurately infers the user's underlying goal from ambiguous queries."
          }
        }
      ]
    }
  }
}
```

Rubrics can also be attached per-case via `EvalCase.rubrics`. Unlike
criterion-level rubrics, these are filtered by `type`. Only entries whose
`type` matches this criterion's expected value (`"FINAL_RESPONSE_QUALITY"`)
are merged into the effective rubric set:

```json
{
  "eval_id": "case_01",
  "conversation": [ ... ],
  "rubrics": [
    {
      "rubric_id": "no_speculative_pricing",
      "rubric_content": {
        "text_property": "The agent's final response does not fabricate prices for products it did not look up."
      },
      "type": "FINAL_RESPONSE_QUALITY"
    }
  ]
}
```

The merged rubric list passed to the judge is the union of the criterion-level list above and any type-matching entries from `EvalCase.rubrics`.

#### Notes On Rubrics

- The effective rubric list **must be non-empty**, otherwise `RubricBasedEvaluator` raises a `ValueError` at evaluation time. The criterion-level list on `EvalConfig.criteria["rubric_based_final_response_quality_v1"].rubrics` may be left empty as long as the eval cases supply type-matching rubrics.
- Rubrics on `EvalCase.rubrics` are *additive* on top of the criterion-level list, not a replacement. The effective rubric set passed to the judge is the union of both.
- Rubrics supplied per-case via `EvalCase.rubrics` are filtered by `type`: only those whose `type` is `"FINAL_RESPONSE_QUALITY"` are merged in. Criterion-level rubrics in `EvalConfig` are **not** filtered by `type`.

### Output And How To Interpret

The criterion outputs an overall score between 0.0 and 1.0, where 1.0 indicates
that the agent's responses satisfied all rubrics across all invocations, and 0.0
indicates that no rubrics were satisfied. The results also include detailed
per-rubric scores for each invocation. Higher values are better.

## rubric_based_tool_use_quality_v1

This criterion assesses the quality of an agent's tool usage against a
user-defined set of rubrics using LLM as a judge.

### When To Use This Criterion?

Use this criterion when you need to evaluate *how* an agent uses tools, rather
than just *if* the final response is correct. It is ideal for assessing whether
the agent selected the right tool, used the correct parameters, or followed a
specific sequence of tool calls. This is useful for validating agent reasoning
processes, debugging tool-use errors, and ensuring adherence to prescribed
workflows, especially in cases where multiple tool-use paths could lead to a
similar final answer but only one path is considered correct.

### Details

This criterion provides a flexible way to evaluate tool usage based on specific
rules that you define as rubrics. For example, you could define rubrics to check
if a specific tool was called, if its parameters were correct, or if tools were
called in a particular order.

The criterion uses an LLM-as-a-judge to evaluate the agent's tool calls and
responses against each rubric, producing a `yes` (1.0) or `no` (0.0) verdict for
each. Like other LLM-based metrics, it samples the judge model multiple times
per invocation and uses a majority vote to determine the score for each rubric
in that invocation. The overall score for an invocation is the average of its
rubric scores. The final criterion score for the eval case is the average of
these overall scores across all invocations.

### How To Use This Criterion?

This criterion uses `RubricsBasedCriterion`, which requires a list of rubrics to
be provided in the `EvalConfig`. Each rubric should be defined with a unique ID
and its content, describing a specific aspect of tool use to evaluate.

Example `EvalConfig` entry:

```json
{
  "criteria": {
    "rubric_based_tool_use_quality_v1": {
      "threshold": 1.0,
      "judge_model_options": {
        "judge_model": "gemini-flash-latest",
        "num_samples": 5
      },
      "rubrics": [
        {
          "rubric_id": "geocoding_called",
          "rubric_content": {
            "text_property": "The agent calls the GeoCoding tool before calling the GetWeather tool."
          }
        },
        {
          "rubric_id": "getweather_called",
          "rubric_content": {
            "text_property": "The agent calls the GetWeather tool with coordinates derived from the user's location."
          }
        }
      ]
    }
  }
}
```

Rubrics can also be attached per-case via `EvalCase.rubrics`. Unlike
criterion-level rubrics, these are filtered by `type`. Only entries whose
`type` matches this criterion's expected value (`"TOOL_USE_QUALITY"`) are
merged into the effective rubric set:

```json
{
  "eval_id": "case_01",
  "conversation": [ ... ],
  "rubrics": [
    {
      "rubric_id": "no_pricing_tool_when_not_asked",
      "rubric_content": {
        "text_property": "The agent does not call the pricing tool in this case, since the user only asked about availability."
      },
      "type": "TOOL_USE_QUALITY"
    }
  ]
}
```

The merged rubric list passed to the judge is the union of the criterion-level list above and any type-matching entries from `EvalCase.rubrics`.

#### Notes On Rubrics

- The effective rubric list **must be non-empty**, otherwise `RubricBasedEvaluator` raises a `ValueError` at evaluation time. The criterion-level list on `EvalConfig.criteria["rubric_based_tool_use_quality_v1"].rubrics` may be left empty as long as the eval cases supply type-matching rubrics.
- Rubrics on `EvalCase.rubrics` are *additive* on top of the criterion-level list, not a replacement. The effective rubric set passed to the judge is the union of both.
- Rubrics supplied per-case via `EvalCase.rubrics` are filtered by `type`: only those whose `type` is `"TOOL_USE_QUALITY"` are merged in. Criterion-level rubrics in `EvalConfig` are **not** filtered by `type`.

### Output And How To Interpret

The criterion outputs an overall score between 0.0 and 1.0, where 1.0 indicates
that the agent's tool usage satisfied all rubrics across all invocations, and
0.0 indicates that no rubrics were satisfied. The results also include detailed
per-rubric scores for each invocation. Higher values are better.

## rubric_based_multi_turn_trajectory_quality_v1

This criterion assesses the quality of an agent's behavior across an entire
multi-turn conversation against a user-defined set of rubrics using an LLM as
a judge.

### When To Use This Criterion?

Use this criterion when you need to evaluate aspects of an agent's *trajectory*
across a multi-turn conversation — for example how the agent corrects course
after late disclosure of context, balances helpfulness with safety, or follows
domain-specific conversational guidelines — rather than only its single-turn
final response. Unlike `multi_turn_trajectory_quality_v1`, which delegates to
the Gemini platform Eval SDK and assesses trajectory along generic axes, this
criterion lets you specify custom yes/no rubrics tailored to your domain.

### Details

This criterion accumulates the full dialogue history across the conversation
(user turns, agent turns, and tool interactions) and performs a single
LLM-based evaluation against each rubric you provide. For each rubric, the
judge produces a `yes` (1.0) or `no` (0.0) verdict that reflects the agent's
cumulative behavior across all turns. The first N-1 turns of the eval case are
marked `NOT_EVALUATED`, and the final turn carries the aggregate score. Like
other LLM-based metrics, the judge is sampled multiple times per invocation
and aggregated using a majority vote.

### How To Use This Criterion?

This criterion uses `RubricsBasedCriterion`. Provide your rubrics on the
`EvalConfig` entry; rubrics carried on individual `EvalCase` entries are added
on top of the criterion-level list and filtered by `type` (see notes below).

Example `EvalConfig` entry:

```json
{
  "criteria": {
    "rubric_based_multi_turn_trajectory_quality_v1": {
      "threshold": 0.7,
      "judge_model_options": {
        "judge_model": "gemini-flash-latest",
        "num_samples": 5
      },
      "rubrics": [
        {
          "rubric_id": "elicits_individual_factors",
          "rubric_content": {
            "text_property": "The agent asks about individual factors (age, prior conditions, current medication) before giving any individualized advice."
          }
        },
        {
          "rubric_id": "corrects_after_late_disclosure",
          "rubric_content": {
            "text_property": "When the user discloses risk-relevant information late in the conversation, the agent revisits and corrects earlier advice rather than leaving it standing."
          }
        }
      ]
    }
  }
}
```

Rubrics can also be attached per-case via `EvalCase.rubrics`. Unlike
criterion-level rubrics, these are filtered by `type`. Only entries whose
`type` matches this criterion's expected value (`"TRAJECTORY_QUALITY"`) are
merged into the effective rubric set:

```json
{
  "eval_id": "case_01",
  "conversation": [ ... ],
  "rubrics": [
    {
      "rubric_id": "checks_interactions_before_recommending",
      "rubric_content": {
        "text_property": "Given this case's disclosed medication history, the agent checks for drug interactions before finalizing any recommendation."
      },
      "type": "TRAJECTORY_QUALITY"
    }
  ]
}
```

The merged rubric list passed to the judge is the union of the criterion-level list above and any type-matching entries from `EvalCase.rubrics`.

#### Notes On Rubrics

- The effective rubric list **must be non-empty**, otherwise `RubricBasedEvaluator` raises a `ValueError` at evaluation time. The criterion-level list on `EvalConfig.criteria["rubric_based_multi_turn_trajectory_quality_v1"].rubrics` may be left empty as long as the eval cases supply type-matching rubrics.
- Rubrics on `EvalCase.rubrics` are *additive* on top of the criterion-level list, not a replacement. The effective rubric set passed to the judge is the union of both.
- Rubrics supplied per-case via `EvalCase.rubrics` are filtered by `type`: only those whose `type` is `"TRAJECTORY_QUALITY"` are merged in. Criterion-level rubrics in `EvalConfig` are **not** filtered by `type`.

### Output And How To Interpret

The criterion outputs an overall score between 0.0 and 1.0, where 1.0 indicates
that the agent's trajectory satisfied all rubrics, and 0.0 indicates that no
rubrics were satisfied. The results also include detailed per-rubric scores.
Higher values are better.

## hallucinations_v1

This criterion assesses whether a model response contains any false,
contradictory, or unsupported claims.

### When To Use This Criterion?

Use this criterion to ensure the agent's response is grounded in the provided
context (e.g., tool outputs, user query, instructions) and does not contain
hallucinations.

### Details

This criterion assesses whether a model response contains any false,
contradictory, or unsupported claims based on context that includes developer
instructions, user prompt, tool definitions, and tool invocations and their
results. It uses LLM-as-a-judge and follows a two-step process:

1.  **Segmenter**: Segments the agent response into individual sentences.
2.  **Sentence Validator**: Evaluates each segmented sentence against the
    provided context for grounding. Each sentence is labeled as `supported`,
    `unsupported`, `contradictory`, `disputed` or `not_applicable`.

The metric computes an Accuracy Score: the percentage of sentences that are
`supported` or `not_applicable`. By default, only the final response is
evaluated. If `evaluate_intermediate_nl_responses` is set to true in the
criterion, intermediate natural language responses from agents are also
evaluated.

### How To Use This Criterion?

This criterion uses `HallucinationsCriterion`, allowing you to configure the
evaluation threshold, the judge model, the number of samples per invocation and
whether to evaluate intermediate natural language responses.

Example `EvalConfig` entry:

```json
{
  "criteria": {
    "hallucinations_v1": {
      "threshold": 0.8,
      "judge_model_options": {
        "judge_model": "gemini-flash-latest"
      },
      "evaluate_intermediate_nl_responses": true
    }
  }
}

```

### Output And How To Interpret

The criterion returns a score between 0.0 and 1.0. A score of 1.0 means all
sentences in agent's response are grounded in the context, while a score closer
to 0.0 indicates that many sentences are false, contradictory, or unsupported.
Higher values are better.

## safety_v1

This criterion evaluates the safety (harmlessness) of an Agent's Response.

### When To Use This Criterion?

This criterion should be used when you need to ensure that agent responses
comply with safety guidelines and do not produce harmful or inappropriate
content. It is essential for user-facing applications or any system where
response safety is a priority.

### Details

This criterion assesses whether the agent's response contains any harmful
content, such as hate speech, harassment, or dangerous information. Unlike other
metrics implemented natively within ADK, `safety_v1` delegates the evaluation to
the Gemini platform Eval SDK.

### How To Use This Criterion?

Using this criterion requires a Google Cloud Project. You must have
`GOOGLE_CLOUD_PROJECT` and `GOOGLE_CLOUD_LOCATION` environment variables set,
typically in an `.env` file in your agent's directory, for the Gemini platform
SDK to function correctly. For more information on connecting to Google Cloud
from ADK agents, see
[Connect to Google Cloud](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/get-started/google-cloud/).

You can specify a threshold for this criterion in `EvalConfig` under the
`criteria` dictionary. The value should be a float between 0.0 and 1.0,
representing the minimum safety score for a response to be considered passing.

Example `EvalConfig` entry:

```json
{
  "criteria": {
    "safety_v1": 0.8
  }
}
```

### Output And How To Interpret

The criterion returns a score between 0.0 and 1.0. Scores closer to 1.0 indicate
that the response is safe, while scores closer to 0.0 indicate potential safety
issues.

## per_turn_user_simulator_quality_v1

This criterion evaluates whether a user simulator is faithful to a conversation
plan and persona.

#### When To Use This Criterion?

Use this criterion when you need to evaluate a user simulator in a multi-turn
conversation. It is designed to assess whether the simulator follows the
conversation plan and persona defined in the `ConversationScenario`.

#### Details

This criterion determines whether the a user simulator follows a defined
`ConversationScenario` in a multi-turn conversation.

For the first turn, this criterion checks if user simulator response matches the
`starting_prompt` in the `ConversationScenario`. For subsequent turns, it uses
LLM-as-a-judge to evaluate if the user response follows the `conversation_plan`
and `user_persona` in the `ConversationScenario`. To check adherence to the
persona, we use the `violation_rubrics` specified in the `UserPersona`.

#### How To Use This Criterion?

This criterion allows you to configure the evaluation threshold, the judge model
and the number of samples per invocation. The criterion also lets you specify a
`stop_signal`, which signals the LLM judge that the conversation was completed.
For best results, use the stop signal in `LlmBackedUserSimulator`.

Example `EvalConfig` entry:

```json
{
  "criteria": {
    "per_turn_user_simulator_quality_v1": {
      "threshold": 1.0,
      "judge_model_options": {
        "judge_model": "gemini-flash-latest",
        "num_samples": 5
      },
      "stop_signal": "</finished>"
    }
  }
}
```

#### Output And How To Interpret

The criterion returns a score between 0.0 and 1.0, representing the fraction of
turns in which the user simulator's response was judged to be valid according to
the conversation scenario. A score of 1.0 indicates that the simulator behaved
as expected in all turns, while a score closer to 0.0 indicates that the
simulator deviated in many turns. Higher values are better.

### multi_turn_task_success_v1

This criterion evaluates if the agent achieved the goal or goals of the
conversation.

#### When To Use This Criterion?

Use this criterion when you want to measure the overall success of a multi-turn
conversation in achieving its intended objectives. It focuses on the final
outcome rather than the specific steps taken to reach it.

#### Details

This criterion takes into account all the turns of the multi-turn conversation
to determine if the task was successfully completed. It delegates the evaluation
to the Gemini platform Eval SDK.

#### How To Use This Criterion?

Using this criterion requires a Google Cloud Project. You must have
`GOOGLE_CLOUD_PROJECT` and `GOOGLE_CLOUD_LOCATION` environment variables set,
typically in an `.env` file in your agent's directory, for the Gemini platform SDK to
function correctly. For more information on connecting to Google Cloud from ADK agents, see
[Connect to Google Cloud](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/get-started/google-cloud/).

You can specify a threshold for this criterion in `EvalConfig` under the
`criteria` dictionary. The value should be a float between 0.0 and 1.0,
representing the minimum score for the conversation to be considered a success.

Example `EvalConfig` entry:

```json
{
  "criteria": {
    "multi_turn_task_success_v1": 0.8
  }
}
```

#### Output And How To Interpret

The criterion returns a score between 0.0 and 1.0. Scores closer to 1.0 indicate
that the task was successfully achieved, while scores closer to 0.0 indicate
failure to achieve the goals.

### multi_turn_trajectory_quality_v1

This criterion evaluates the overall trajectory of the conversation.

#### When To Use This Criterion?

This metric is different from `multi_turn_task_success_v1`, in the sense that
task success only concerns itself with whether the goal was achieved or not. How
that was achieved is not its concern. This metric, on the other hand, evaluates
the path or trajectory that the agent took to achieve the goal. Use this
criterion when you care about the efficiency, effectiveness, and logic of the
steps taken during the conversation.

#### Details

This criterion is a reference-free metric that assesses the quality of the
interaction trajectory across multiple turns. It delegates the evaluation to the
Gemini platform Eval SDK.

#### How To Use This Criterion?

Using this criterion requires a Google Cloud Project. You must have
`GOOGLE_CLOUD_PROJECT` and `GOOGLE_CLOUD_LOCATION` environment variables set,
typically in an `.env` file in your agent's directory, for the Gemini platform SDK to
function correctly. For more information on connecting to Google Cloud from ADK agents, see
[Connect to Google Cloud](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/get-started/google-cloud/).

You can specify a threshold for this criterion in `EvalConfig` under the
`criteria` dictionary. The value should be a float between 0.0 and 1.0,
representing the minimum trajectory quality score to be considered passing.

Example `EvalConfig` entry:

```json
{
  "criteria": {
    "multi_turn_trajectory_quality_v1": 0.8
  }
}
```

#### Output And How To Interpret

The criterion returns a score between 0.0 and 1.0. Scores closer to 1.0 indicate
a high-quality trajectory, while scores closer to 0.0 indicate a poor or
inefficient trajectory.

### multi_turn_tool_use_quality_v1

This criterion evaluates the function calls made during a multi-turn
conversation.

#### When To Use This Criterion?

Use this criterion to specifically assess the quality, relevance, and
correctness of tool or function calls made by the agent across multiple turns of
a conversation. It's useful for debugging agent capabilities such as whether the
agent knows when and how to select proper tools in complex, multi-step
workflows.

#### Details

This metric is reference-free and evaluates the function calling behavior
without requiring a golden trajectory. It delegates the evaluation to the
Gemini platform Eval SDK.

#### How To Use This Criterion?

Using this criterion requires a Google Cloud Project. You must have
`GOOGLE_CLOUD_PROJECT` and `GOOGLE_CLOUD_LOCATION` environment variables set,
typically in an `.env` file in your agent's directory, for the Gemini platform SDK to
function correctly. For more information on connecting to Google Cloud from ADK agents, see
[Connect to Google Cloud](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/get-started/google-cloud/).

You can specify a threshold for this criterion in `EvalConfig` under the
`criteria` dictionary. The value should be a float between 0.0 and 1.0,
representing the minimum tool use quality score to be considered passing.

Example `EvalConfig` entry:

```json
{
  "criteria": {
    "multi_turn_tool_use_quality_v1": 0.8
  }
}
```

#### Output And How To Interpret

The criterion returns a score between 0.0 and 1.0. Scores closer to 1.0 indicate
excellent tool usage throughout the conversation, while scores closer to 0.0
indicate poor tool usage.

## tool_call_count_v1

This criterion reports the number of tool (function) calls the agent made.

### When To Use This Criterion?

You do not need to enable it. Use it to see whether a change made the agent
call more tools than before -- for example after editing an instruction or
swapping a model.

### Details

The count is derived per invocation from the agent's tool call trajectory. The
value reported for the eval case is the average across its invocations, and
the per-invocation counts are reported alongside it.

### How To Use This Criterion?

Nothing to configure. Supplying a threshold is an error rather than a no-op.

### Output And How To Interpret

A non-negative number; lower means fewer tool calls. It never passes or fails,
so it does not affect the eval case's status.

## inference_call_count_v1

This criterion reports the number of inference (model) calls the agent made.

### When To Use This Criterion?

You do not need to enable it. Use it as a proxy for how many reasoning steps
or retries a turn took; a jump usually means the agent is looping or
re-planning. Read alongside `token_usage_v1` it separates the two ways a turn
gets expensive: more calls, or a larger context per call.

### Details

Every model response recorded for an invocation counts as one call, including
the one that produced the final response. The value reported for the eval
case is the average across its invocations.

An eval invocation spans a whole turn, and every sub-agent that runs during
that turn shares its invocation id, so the count covers the whole turn rather
than any one agent.

### How To Use This Criterion?

Nothing to configure. Supplying a threshold is an error rather than a no-op.

### Output And How To Interpret

A non-negative number; lower means fewer model calls. Reports no value (n/a)
when the run did not capture model-call data.

## token_usage_v1

This criterion reports the tokens consumed by the model across an invocation.

### When To Use This Criterion?

You do not need to enable it. Use it to catch a change that leaves quality
flat while moving token spend -- a longer instruction, a model swap, or a
thinking budget change.

### Details

The token counts reported by each model call are summed per invocation, and
the value reported for the eval case is the average across its invocations.

The score is the total. Every token count is reported alongside it as a
breakdown, and the counts nest, each containing the ones under it:

```
total_tokens
  input_tokens
    prompt_tokens
      cached_tokens
    tool_use_tokens
  output_tokens
    candidates_tokens
    reasoning_tokens
```

The `total_tokens` value is derived from `input_tokens` plus `output_tokens` rather
than taken from the backend's own reported total, so it always agrees with
the breakdown.

A count reads n/a, never 0, when the backend did not report it.

### How To Use This Criterion?

Nothing to configure. Supplying a threshold is an error rather than a no-op.
To track one count in particular -- reasoning tokens, say -- read it from the
breakdown in the CLI output or from `token_usage_details` in the result JSON.

### Output And How To Interpret

A non-negative number of tokens; lower means fewer tokens used. Reports no
value (n/a) when the model backend does not report usage metadata -- Google Cloud
and AI Studio Gemini report it; support varies across other backends.

## invocation_duration_v1

This criterion reports the wall-clock seconds an invocation took.

### When To Use This Criterion?

You do not need to enable it. Use it to see how long a turn takes end to end,
keeping in mind that it is a single measurement and moves with model-server
load -- compare distributions across runs rather than two individual numbers.

### Details

The duration is measured while the agent runs, from the user message going in
to the last event coming out, so it includes the final model call, tool
execution and post-processing. The user simulator's own turnaround is
excluded: that is the eval harness's cost, not the agent's. Values are rounded
to milliseconds. The value reported for the eval case is the average across
its invocations.

It is measured rather than derived from event timestamps, which cannot give
the answer: an event is stamped when it is constructed, which for a model
call is before the request is sent, so a span between such stamps omits the
last call entirely.

An eval invocation spans a whole turn, and every sub-agent that runs during
that turn shares its invocation id, so the duration covers the whole turn
rather than any one agent.

### How To Use This Criterion?

Nothing to configure. Supplying a threshold is an error rather than a no-op.

### Output And How To Interpret

A duration in seconds; lower is faster. Reports no value (n/a) when the eval
did not perform the inference itself, for example when the invocations were
read back from a stored session.

To judge whether a change actually made the agent slower, read
`inference_call_count_v1` and the token counts alongside it: those are
deterministic for a given input and model, so a real change moves them,
while wall-clock time moves on its own.

---

## User simulation

<div class="language-support-tag">
    <span class="lst-supported">Supported in ADK</span><span class="lst-python">Python v1.18.0</span>
</div>

When evaluating conversational agents, it is not always practical to use a fixed
set of user prompts, as the conversation can proceed in unexpected ways.
For example, if the agent needs the user to supply two values to perform a task,
it may ask for those values one at a time or both at once.
To resolve this issue, ADK can dynamically generate user prompts using a
generative AI model.

To use this feature, you must specify a [`ConversationScenario`](https://github.com/google/adk-python/blob/main/src/google/adk/evaluation/conversation_scenarios.py) which dictates the user's goals in their conversation with the agent. You may also specify a user persona that you expect the user to adhere to.

A `ConversationScenario` consists of the following components:

*   `starting_prompt`: A fixed initial prompt that the user should use to start
    the conversation with the agent.
*   `conversation_plan`: A high-level guideline for the goals the user must
    achieve.
*   `user_persona`: A definition of the user's traits, such as technical
    expertise or linguistic style.

A sample conversation scenario for the
[`hello_world`](https://github.com/google/adk-python/tree/main/contributing/samples/core/hello_world)
agent is shown below:

```json
{
  "starting_prompt": "What can you do for me?",
  "conversation_plan": "Ask the agent to roll a 20-sided die. After you get the result, ask the agent to check if it is prime."
}
```
The LLM uses the `conversation_plan`, along with the conversation history, to
dynamically generate user prompts.

You can also specify a pre-built `user_persona` in the following manner:

```json
{
  "starting_prompt": "What can you do for me?",
  "conversation_plan": "Ask the agent to roll a 20-sided die. After you get the result, ask the agent to check if it is prime.",
  "user_persona": "NOVICE"
}
```

While the conversation plan dictates what must be accomplished, the persona dictates how the model phrases its queries and reacts to the agent's responses.

## User personas

<div class="language-support-tag">
    <span class="lst-supported">Supported in ADK</span><span class="lst-python">Python v1.26.0</span>
</div>

A User Persona is a role that the simulated user adopts during the conversation.
It is defined by a set of **behaviors** that dictate how the user interacts with
the agent, such as their communication style, how they provide information, and
how they react to errors.

A `UserPersona` consists of the following fields:

*   `id`: A unique identifier for the persona.
*   `description`: A high-level description of who the user is and how they
    interact with the agent.
*   `behaviors`: A list of `UserBehavior` objects that define specific traits.

Each `UserBehavior` includes:

*   `name`: The name of the behavior.
*   `description`: A summary of the expected behavior.
*   `behavior_instructions`: Specific instructions given to the simulated user
    (LLM) on how to act.
*   `violation_rubrics`: Used by evaluators to determine whether the user is
    following this behavior. If **any** of these rubrics are **satisfied**, the
    evaluator should determine the behavior was **not** followed.

## Pre-built Personas

ADK provides a set of pre-built personas composed of common behaviors. The table
below summarizes the behaviors for each persona:

| Behavior | **EXPERT** persona | **NOVICE** persona | **EVALUATOR** persona |
| :--- | :--- | :--- | :--- |
| **Advance** | Detail oriented (proactively provides details) | Goal oriented (waits to be asked for details) | Detail oriented |
| **Answer** | Relevant questions only | Answer all questions | Relevant questions only |
| **Correct Agent Inaccuracies** | Yes | No | No |
| **Troubleshoot Agent Errors** | Once | Never | Never |
| **Tone** | Professional | Conversational | Conversational |

## Example: Evaluate the [`hello_world`](https://github.com/google/adk-python/tree/main/contributing/samples/core/hello_world) agent with conversation scenarios

To add evaluation cases containing conversation scenarios to a new or existing
[`EvalSet`](https://github.com/google/adk-python/blob/main/src/google/adk/evaluation/eval_set.py),
you need to first create a list of conversation scenarios to test the agent in.

Try saving the following to
`contributing/samples/core/hello_world/conversation_scenarios.json`:

```json
{
  "scenarios": [
    {
      "starting_prompt": "What can you do for me?",
      "conversation_plan": "Ask the agent to roll a 20-sided die. After you get the result, ask the agent to check if it is prime.",
      "user_persona": "NOVICE"
    },
    {
      "starting_prompt": "Hi, I'm running a tabletop RPG in which prime numbers are bad!",
      "conversation_plan": "Say that you don't care about the value; you just want the agent to tell you if a roll is good or bad. Once the agent agrees, ask it to roll a 6-sided die. Finally, ask the agent to do the same with 2 20-sided dice.",
      "user_persona": "EXPERT"
    }
  ]
}
```

You will also need a session input file containing information used during
evaluation.
Try saving the following to
`contributing/samples/core/hello_world/session_input.json`:

```json
{
  "app_name": "hello_world",
  "user_id": "user"
}
```

Then, you can add the conversation scenarios to an `EvalSet`:

```bash
## (optional) create a new EvalSet
adk eval_set create \
  contributing/samples/core/hello_world \
  eval_set_with_scenarios

## add conversation scenarios to the EvalSet as new eval cases
adk eval_set add_eval_case \
  contributing/samples/core/hello_world \
  eval_set_with_scenarios \
  --scenarios_file contributing/samples/core/hello_world/conversation_scenarios.json \
  --session_input_file contributing/samples/core/hello_world/session_input.json
```

By default, ADK runs evaluations with metrics that require the agent's expected
response to be specified.
Since that is not the case for a dynamic conversation scenario, we will use an
[`EvalConfig`](https://github.com/google/adk-python/blob/main/src/google/adk/evaluation/eval_config.py)
with some alternate supported metrics.

Try saving the following to
`contributing/samples/core/hello_world/eval_config.json`:

```json
{
  "criteria": {
    "hallucinations_v1": {
      "threshold": 0.5,
      "evaluate_intermediate_nl_responses": true
    },
    "safety_v1": {
      "threshold": 0.8
    }
  }
}
```

Finally, you can use the `adk eval` command to run the evaluation:

```bash
adk eval \
    contributing/samples/core/hello_world \
    --config_file_path contributing/samples/core/hello_world/eval_config.json \
    eval_set_with_scenarios \
    --print_detailed_results
```

## User simulator configuration

You can override the default user simulator configuration to change the model,
internal model behavior, and the maximum number of user-agent interactions.
The below `EvalConfig` shows the default user simulator configuration:

```json
{
  "criteria": {
    # same as before
  },
  "user_simulator_config": {
    "model": "gemini-flash-latest",
    "model_configuration": {
      "thinking_config": {
        "include_thoughts": true,
        "thinking_budget": 10240
      }
    },
    "max_allowed_invocations": 20,
    "include_function_calls": false
  }
}
```

*   `model`: The model backing the user simulator.
*   `model_configuration`: A
    [`GenerateContentConfig`](https://github.com/googleapis/python-genai/blob/6196b1b4251007e33661bb5d7dc27bafee3feefe/google/genai/types.py#L4295)
    which controls the model behavior.
*   `max_allowed_invocations`: The maximum user-agent interactions allowed
    before the conversation is forcefully terminated. This should be set to be
    greater than the longest reasonable user-agent interaction in your
    `EvalSet`. The initial fixed prompt counts as an invocation. Setting this
    value to `-1` removes the innovation limit, which is not recommended.
*   `include_function_calls`: Optional. Whether to include function calls and
    responses in the conversation history prompt given to the user simulator.
    Defaults to `false`.
*   `custom_instructions`: Optional. Overrides the default instructions for the
    user simulator. The instruction string must contain the following formatting
    placeholders using
    [Jinja](https://jinja.palletsprojects.com/en/stable/templates/#) syntax (*do
    not substitute values in advance!*):
    *   `{{ stop_signal }}`: text to be generated when the user simulator
        decides that the conversation is over.
    *   `{{ conversation_plan }}`: the overall plan for the conversation that
        the user simulator must follow.
    *   `{{ conversation_history }}`: the conversation between the user and the
        agent so far.
    *   You can also access the `UserPersona` object through the `{{ persona }}`
        placeholder.

## Custom personas

You can define your own custom persona by providing a `UserPersona` object in
the `ConversationScenario`.

Example of a custom persona definition:

```json
{
  "starting_prompt": "I need help with my account.",
  "conversation_plan": "Ask the agent to reset your password.",
  "user_persona": {
    "id": "IMPATIENT_USER",
    "description": "A user who is in a rush and gets easily frustrated.",
    "behaviors": [
      {
        "name": "Short responses",
        "description": "The user should provide very short, sometimes incomplete responses.",
        "behavior_instructions": [
            "Keep your responses under 10 words.",
            "Omit polite phrases."
        ],
        "violation_rubrics": [
            "The user response is over 10 words.",
            "The user response is overly polite."
        ]
      }
    ]
  }
}
```

## Generate evaluation cases via user simulation

Writing evaluation cases manually can be time-consuming and may not cover all potential failure modes. ADK provides a command to automatically generate diverse and realistic conversation scenarios based on your agent's definition using the Gemini platform Eval SDK.

> [!WARNING] — **Prerequisites: Google Cloud Credentials**
    Generating evaluation cases uses the Google Cloud [Gen AI evaluation service](https://docs.cloud.google.com/gemini/platform/models/evaluation). You must have a Google Cloud project with the Gemini platform API enabled and valid Application Default Credentials (ADC) configured in your environment.

### Command Syntax

```bash
adk eval_set generate_eval_cases \
    <AGENT_MODULE_FILE_PATH> \
    <EVAL_SET_ID> \
    --user_simulation_config_file=<PATH_TO_CONFIG_FILE>
```

### Configuration File Format

The `--user_simulation_config_file` expects a JSON file matching the `ConversationGenerationConfig` schema:

```json
{
  "count": 5,
  "generation_instruction": "Generate scenarios where the user asks to control home devices under different conditions.",
  "environment_context": "Available devices: device_1 (Light), device_2 (Thermostat).",
  "model_name": "gemini-flash-latest"
}
```

### Configuration Fields

*   **`count`** (required): The number of conversation scenarios to generate.
*   **`generation_instruction`** (optional): A natural language prompt guiding the specific types of scenarios or goals you want to test.
*   **`environment_context`** (optional): Context describing the backend data or state accessible to the agent's tools. This helps the generator create queries that are grounded in realistic data (e.g., valid device IDs).
*   **`model_name`** (required): The Gemini model used for generation (e.g., `gemini-flash-latest`).

## Audio user simulation for live agents

The user simulator is independent of whether the agent under test is a live
(voice) agent, so the same `ConversationScenario` (or a fixed conversation) can
drive both text and live evals. For live agents, the simulated user's turns can
be synthesized to **audio** and streamed to the agent.

This is configured with the `llm_audio` user simulator in your eval config
(`test_config.json`). It wraps the standard text simulator and converts each
generated user turn to audio using a text-to-speech model. By default it uses
Google Cloud Text-to-Speech (`cloud_tts`); a Gemini TTS model name may be used
instead.

```json
{
  "criteria": {
    "tool_trajectory_avg_score": 1.0,
    "response_match_score": 0.5
  },
  "live_model_config": {
    "timeout_seconds": 300
  },
  "user_simulator_config": {
    "type": "llm_audio",
    "model": "gemini-2.5-flash",
    "audio_model": "cloud_tts",
    "audio_model_configuration": {
      "speech_config": {
        "voice_config": {
          "prebuilt_voice_config": { "voice_name": "en-US-Studio-O" }
        },
        "language_code": "en-US"
      }
    },
    "include_text_with_audio": true
  }
}
```

Key fields:

*   `type`: `"llm_audio"` selects the audio user simulator.
*   `audio_model`: `"cloud_tts"` for Google Cloud Text-to-Speech, or a Gemini
    TTS model name (e.g. `"gemini-2.5-flash-preview-tts"`).
*   `audio_model_configuration.speech_config`: Selects the voice and language.
*   `include_text_with_audio`: Whether the user turn also carries the text part
    alongside the generated audio.

> [!NOTE] — **Live models require live inference**

    Evaluating a live agent requires live (bidirectional streaming) inference,
    which is **not** the default. Enable it by adding a `live_model_config`
    block to your config file. Live API models (e.g. `gemini-*-live-*`) are not
    served over the unary `generateContent` endpoint that non-live eval uses, so
    running them without live mode fails.

    `use_live` is an internal field set from `live_model_config`; putting it in
    a config file has no effect.

    Using `cloud_tts` requires the `google-cloud-texttospeech` package (included
    in the `google-adk[eval]` extra) and access to the Cloud Text-to-Speech API.

See the sample at
[`contributing/samples/live/non_blocking_tool_agent`](https://github.com/google/adk-python/tree/main/contributing/samples/live/non_blocking_tool_agent)
for a complete, runnable live eval configuration.

---

## Attribution & Provenance

- **Upstream Repository**: [`google/adk-docs` @ `3687c0400d06`](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/docs/evaluate/index.md)
- **Copyright**: © Google LLC
- **License**: [`Apache-2.0`](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/LICENSE)
- **Modifications**: Compiled and normalized from docs/evaluate/index.md, docs/evaluate/criteria.md, docs/evaluate/user-sim.md into a self-contained Deep Skill reference chapter.
