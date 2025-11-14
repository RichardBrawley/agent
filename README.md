# SpaceX Conversational Agent

A conversational AI agent that answers questions about SpaceX using live data from the SpaceX API (v4) and OpenAI's language models. The agent demonstrates agentic patterns including autonomous planning, multi-step reasoning, tool orchestration, and grounded response generation.

---

## How to Run the Project Locally

### Prerequisites
- **Python 3.10 or higher**
- **Internet connection** (for SpaceX API and OpenAI API access)
- **OpenAI API key** (provided for this exercise)

### Setup Instructions

1. **Extract the project files** to a directory of your choice

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv .venv
   ```

3. **Activate the virtual environment**:
   - On Windows:
     ```bash
     .venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     source .venv/bin/activate
     ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Set up environment variables**:
   - Copy `.env.sample` to `.env`:
     ```bash
     cp .env.sample .env
     ```
   - Edit `.env` and add your OpenAI API key:
     ```
     OPENAI_API_KEY=your-api-key-here
     ```
   - **Note**: The API key is already configured in the included `.env` file for this submission

6. **Run the agent**:
   ```bash
   python main.py
   ```

7. **Start chatting**:
   - Type your questions about SpaceX
   - Type `exit` or `quit` to end the session
   - Press Ctrl+C to interrupt

### Example Questions to Try

- "When was the last SpaceX launch?"
- "What's the next SpaceX launch and where is it happening?"
- "How many launches did SpaceX complete in 2024?"
- "Which rocket was used for the Starlink 9-1 mission?"
- "Show me all successful Falcon 9 launches."
- "What was the outcome of the first Falcon Heavy launch?"
- "Tell me about the most recent launch from Vandenberg."
- "Compare the number of launches in 2023 vs 2024"

---

## Dependencies and Environment Setup

### Required Python Packages
All dependencies are listed in `requirements.txt`:

- **openai>=1.51.0** - OpenAI Python SDK for LLM integration
- **python-dotenv>=1.0.1** - Environment variable management
- **requests>=2.32.3** - HTTP client for SpaceX API calls
- **tqdm>=4.66.5** - Progress bars (optional, for future enhancements)

### Environment Variables
Configure these in your `.env` file:

- **OPENAI_API_KEY** (required) - Your OpenAI API key
- **OPENAI_MODEL** (optional) - Defaults to `gpt-4o-mini`
- **SPACEX_BASE_URL** (optional) - Defaults to `https://api.spacexdata.com/v4`

### Security Note
- The API key is read from environment variables only
- It is **never** printed, logged, or exposed in the code
- The `.env` file is excluded from version control (via `.gitignore`)
- For this submission, the key is pre-configured but will expire after evaluation

---

## Design Choices and Trade-offs

### 1. Agentic Architecture: Planner → Tools → Synthesizer

**Choice**: Instead of using OpenAI's function calling feature, this agent uses a three-stage agentic pattern:
1. **Planner**: LLM analyzes the user query and generates a structured JSON plan
2. **Tools**: Execute the planned API calls to fetch live SpaceX data
3. **Synthesizer**: LLM writes a grounded answer using only the tool outputs

**Rationale**:
- More transparent and debuggable than black-box function calling
- Easier to add autonomous reasoning (multi-step plans, iteration)
- Avoids SDK version dependencies and API changes
- Allows explicit control over tool execution order and error handling

**Trade-off**: Requires more careful prompt engineering vs. built-in function calling

### 2. Grounded Responses Only

**Choice**: The final answer prompt explicitly forbids the LLM from inventing facts. Only data from tool outputs can be cited.

**Rationale**:
- Prevents hallucination of launch dates, mission names, or outcomes
- Ensures all factual claims are verifiable against the SpaceX API
- Builds user trust through transparency

**Trade-off**: Cannot answer general SpaceX history questions without API data (e.g., "Who founded SpaceX?")

### 3. Multi-Tool Planning for Complex Queries

**Choice**: The planner can generate multiple tool calls in a single plan, enabling:
- Comparisons (e.g., "2023 vs 2024 launches" → two COUNT_BY_YEAR calls)
- Drill-downs (e.g., "What rocket was used?" → LAUNCH_BY_NAME + GET_ROCKET_DETAILS)
- Aggregations (e.g., "All successful Falcon 9 launches" → FILTER_LAUNCHES)

**Rationale**:
- Demonstrates autonomous reasoning and task decomposition
- Handles complex queries without multiple user interactions
- Shows the agent can plan ahead rather than react step-by-step

**Trade-off**: More complex prompts and potential for over-planning

### 4. Clarification Questions for Ambiguity

**Choice**: When the user query lacks critical information (e.g., year, mission name), the planner sets `needs_clarification: true` and asks a specific question.

**Rationale**:
- Avoids making incorrect assumptions
- Improves answer quality by getting precise intent
- Demonstrates conversational intelligence

**Trade-off**: Adds an extra turn for some queries


### 5. Conversational Memory (10 turns)

**Choice**: The agent maintains a sliding window of the last 10 conversation turns.

**Rationale**:
- Enables follow-up questions ("What about 2023?" after asking about 2024)
- Keeps context manageable for token limits
- No database needed for this prototype

**Trade-off**: Cannot reference very old conversation history

### 6. Console UI Instead of Web UI

**Choice**: Simple command-line interface with a REPL loop.

**Rationale**:
- Fastest to implement within time constraints
- Deterministic and easy to test
- Core agent logic is UI-agnostic (can be wrapped in FastAPI/Flask later)

**Trade-off**: Less polished user experience than a web interface

### 7. Composable Tool Design

**Choice**: 9 focused tools instead of one generic "query SpaceX" tool:
- `NEXT_LAUNCH`, `LATEST_LAUNCH` - Common queries
- `COUNT_BY_YEAR` - Aggregation
- `LAUNCH_BY_NAME` - Search
- `FILTER_LAUNCHES` - Complex filtering
- `MOST_RECENT_FROM_SITE` - Site-specific queries
- `GET_ROCKET_DETAILS`, `GET_LAUNCHPAD_DETAILS` - Drill-down
- `GENERAL_SPACEX` - Fallback for non-data questions

**Rationale**:
- Each tool has a clear, single responsibility
- Easier to test and debug individual tools
- Planner can compose tools for complex queries
- Better error handling per tool type

**Trade-off**: More tools to maintain vs. one flexible tool

### 8. Error Handling and Graceful Degradation

**Choice**: Tools return structured error objects instead of raising exceptions. The synthesizer acknowledges errors and works with available data.

**Rationale**:
- Partial answers are better than complete failure
- User gets feedback on what went wrong
- Agent can suggest alternative queries

**Trade-off**: More complex error handling logic

### 9. No Caching or Database

**Choice**: All data is fetched fresh from the SpaceX API on each query.

**Rationale**:
- Ensures data is always up-to-date
- Simpler architecture for a prototype
- No stale data issues

**Trade-off**: Slower responses and more API calls (could add caching later)

### 10. Model Choice: gpt-4o-mini

**Choice**: Default to `gpt-4o-mini` instead of larger models.

**Rationale**:
- Fast responses for interactive chat
- Lower cost per query
- Sufficient for structured planning and synthesis tasks

**Trade-off**: May miss nuances vs. larger models (can override via env var)

---

## Project Structure

```
.
├── main.py                 # CLI entry point and chat loop
├── agent/
│   └── agent.py           # Core agent: planner, memory, synthesizer
├── tools/
│   └── spacex_client.py   # SpaceX API client and tool implementations
├── tests/
│   └── test_smoke.py      # Basic smoke tests
├── requirements.txt       # Python dependencies
├── .env.sample           # Example environment variables
├── .env                  # Actual environment variables (included for submission)
└── README.md             # This file
```

### Key Components

**`agent/agent.py`**:
- `SpaceXAgent` - Main agent class
- `ConversationMemory` - Sliding window context manager
- `SYSTEM_PLANNER` - Prompt for generating tool plans
- `SYSTEM_WRITER` - Prompt for synthesizing grounded answers

**`tools/spacex_client.py`**:
- HTTP client functions (`_get`, `_post`)
- 9 tool implementations mapping to SpaceX API endpoints
- Error handling and response parsing

**`main.py`**:
- Simple REPL loop
- Exception handling for user interrupts
- Clean exit on `quit`/`exit`

---

## Testing

Run the included smoke test:
```bash
pytest -q
```

Or test manually by running the agent and trying the example questions above.

---

## Submission Package

This `.zip` file contains:
- All source code (`main.py`, `agent/`, `tools/`, `tests/`)
- `requirements.txt` with pinned dependencies
- `.env` file with the provided API key (pre-configured)
- `.env.sample` for reference
- This `README.md` with setup instructions and design notes
- `.gitignore` for version control
- Submission scripts (`create_submission.sh`, `create_submission.bat`)

**To evaluate**: Extract, install dependencies, and run `python main.py`. The API key is already configured.

### Creating the Submission Zip (For Reference)

If you need to recreate the submission package:

**On macOS/Linux:**
```bash
chmod +x create_submission.sh
./create_submission.sh
```

**On Windows:**
```cmd
create_submission.bat
```

**Or manually:**
```bash
zip -r spacex_agent_submission.zip \
    main.py agent/ tools/ tests/ \
    requirements.txt .env .env.sample \
    README.md .gitignore \
    -x "**/__pycache__/*" -x "**/*.pyc"
```

The submission includes the `.env` file with the API key pre-configured for evaluation purposes.

---

## Future Enhancements

If this were a production system, I would add:
- **Web UI**: FastAPI backend + React/HTMX frontend
- **Caching**: Redis for frequently accessed launch data
- **Streaming**: Stream LLM responses for better UX
- **Logging**: Structured logging with correlation IDs
- **Metrics**: Track tool usage, latency, error rates
- **Testing**: Comprehensive unit and integration tests
- **Rate limiting**: Respect SpaceX API limits
- **Retry logic**: Exponential backoff for transient failures
- **User sessions**: Persistent conversation history
- **Tool expansion**: Add more SpaceX endpoints (crew, capsules, etc.)

---

## License

This is a take-home exercise submission. All code is original and written for this assignment.
