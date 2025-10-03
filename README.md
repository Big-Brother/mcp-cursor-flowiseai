# MCP-Cursor-FlowiseAI

[![smithery badge](https://smithery.ai/badge/@matthewhand/mcp-cursor-flowiseai)](https://smithery.ai/server/@matthewhand/mcp-cursor-flowiseai)

`MCP-Cursor-FlowiseAI` is a comprehensive Python package implementing a Model Context Protocol (MCP) server that integrates with the Flowise API, specifically designed for seamless Cursor IDE integration. It provides a standardized and flexible way to manage chatflows, create predictions, handle document stores, manage variables, and track chat messages - all from within your Cursor development environment.

It supports two operation modes:

- **LowLevel Mode (Default)**: Dynamically registers tools for all chatflows retrieved from the Flowise API.
- **FastMCP Mode**: Provides comprehensive static tools for complete Flowise management, including RAG systems and dynamic configuration.

<p align="center">
<img src="https://github.com/user-attachments/assets/d27afb05-c5d3-4cc9-9918-f7be8c715304" alt="Claude Desktop Screenshot">
</p>

---

## Features

### 🚀 **Comprehensive Flowise Management (22 Tools)**
- **Chatflow Management**: Create, update, delete, and query chatflows
- **Prediction Engine**: Send questions to chatflows and get AI responses
- **Tool Management**: Create and manage custom tools
- **Assistant Management**: Create and manage AI assistants

### 📚 **RAG System Support**
- **Document Store Management**: Create, manage, and query document stores
- **Document Processing**: Upload and process documents with vector search
- **Knowledge Base Integration**: Perfect for building AI systems with custom knowledge

### 🔧 **Dynamic Configuration**
- **Variable Management**: Create, update, and manage runtime variables
- **Dynamic Settings**: Change configuration without restarting flows
- **Environment Control**: Perfect for multi-environment deployments

### 💬 **Conversation Management**
- **Chat History**: Track and manage conversation history
- **Session Management**: Clean up old conversations and manage sessions
- **Performance Monitoring**: Monitor AI performance and decisions

### 🎯 **Advanced Features**
- **Dynamic Tool Exposure**: LowLevel mode dynamically creates tools for each chatflow or assistant
- **Flexible Filtering**: Support for whitelists and blacklists by IDs or names (regex)
- **MCP Integration**: Integrates seamlessly into MCP workflows
- **Ollama Support**: Full support for local Ollama models

### 🎯 **Cursor IDE Integration**
- **Seamless Development**: Built specifically for Cursor IDE workflows
- **AI-Powered Development**: Integrate Flowise AI agents directly into your coding process
- **Real-time Collaboration**: Use AI agents to assist with code generation, debugging, and testing
- **Knowledge Management**: Build and query knowledge bases while coding
- **Dynamic Configuration**: Adjust AI behavior and settings without leaving your IDE

---

## Installation

### Installing via Smithery

To install MCP-Cursor-FlowiseAI for Claude Desktop automatically via [Smithery](https://smithery.ai/server/@matthewhand/mcp-cursor-flowiseai):

```bash
npx -y @smithery/cli install @matthewhand/mcp-cursor-flowiseai --client claude
```

### Prerequisites

- Python 3.12 or higher
- `uvx` package manager

### Install and Run via `uvx`

Confirm you can run the server directly from the GitHub repository using `uvx`:

```bash
uvx --from git+https://github.com/matthewhand/mcp-cursor-flowiseai mcp-cursor-flowiseai
```

### Adding to Cursor IDE (`mcpServers` Configuration)

You can integrate `MCP-Cursor-FlowiseAI` into your Cursor IDE by adding it to the `mcpServers` configuration. Example:

```json
{
    "mcpServers": {
        "mcp-cursor-flowiseai": {
            "command": "uvx",
            "args": [
                "--from",
                "git+https://github.com/matthewhand/mcp-cursor-flowiseai",
                "mcp-cursor-flowiseai"
            ],
            "env": {
                "FLOWISE_API_KEY": "YOUR_FLOWISE_API_KEY_HERE",
                "FLOWISE_API_ENDPOINT": "http://localhost:3000",
                "FLOWISE_SIMPLE_MODE": "true"
            }
        }
    }
}
```

> **📋 Quick Setup**: See [CURSOR_SETUP.md](CURSOR_SETUP.md) for detailed Cursor IDE integration guide.

---

## Modes of Operation

### 1. FastMCP Mode (Comprehensive Mode)

Enabled by setting `FLOWISE_SIMPLE_MODE=true`. This mode exposes **22 powerful tools**:

#### **Chatflow Management (6 tools):**
- `list_chatflows` - List all available chatflows
- `create_chatflow` - Create new chatflows
- `update_chatflow` - Update existing chatflows
- `delete_chatflow` - Delete chatflows
- `get_chatflow_details` - Get detailed chatflow info
- `create_prediction` - Send questions to chatflows

#### **Tool & Assistant Management (4 tools):**
- `list_tools` - List available tools
- `create_tool` - Create custom tools
- `list_assistants` - List available assistants
- `create_assistant` - Create new assistants

#### **Document Store Management (6 tools):**
- `list_document_stores` - List all document stores
- `create_document_store` - Create new document stores
- `get_document_store` - Get document store details
- `upsert_document` - Upload and process documents
- `query_document_store` - Search documents
- `delete_document_store` - Remove document stores

#### **Variable Management (4 tools):**
- `list_variables` - List all variables
- `create_variable` - Create new variables
- `update_variable` - Update variable values
- `delete_variable` - Remove variables

#### **Chat Message Management (2 tools):**
- `list_chat_messages` - Get conversation history
- `delete_chat_messages` - Clear conversation history

<p align="center">
<img src="https://github.com/user-attachments/assets/0901ef9c-5d56-4f1e-a799-1e5d8e8343bd" alt="FastMCP Mode">
</p>

### 2. LowLevel Mode (FLOWISE_SIMPLE_MODE=False)

**Features**:
- Dynamically registers all chatflows as separate tools.
- Tools are named after chatflow names (normalized).
- Uses descriptions from the `FLOWISE_CHATFLOW_DESCRIPTIONS` variable, falling back to chatflow names if no description is provided.

**Example**:
- `my_tool(question: str) -> str` dynamically created for a chatflow.

---
## Running on Windows with `uvx`

If you're using `uvx` on Windows and encounter issues with `--from git+https`, the recommended solution is to clone the repository locally and configure the `mcpServers` with the full path to `uvx.exe` and the cloned repository. Additionally, include `APPDATA`, `LOGLEVEL`, and other environment variables as required.

### Example Configuration for MCP Ecosystem (`mcpServers` on Windows)

```json
{
  "mcpServers": {
    "mcp-cursor-flowiseai": {
      "command": "C:\\Users\\matth\\.local\\bin\\uvx.exe",
      "args": [
        "--from",
        "C:\\Users\\matth\\downloads\\mcp-cursor-flowiseai",
        "mcp-cursor-flowiseai"
      ],
      "env": {
        "LOGLEVEL": "ERROR",
        "APPDATA": "C:\\Users\\matth\\AppData\\Roaming",
        "FLOWISE_API_KEY": "your-api-key-goes-here",
        "FLOWISE_API_ENDPOINT": "http://localhost:3000/"
      }
    }
  }
}
```

### Notes

- **Full Paths**: Use full paths for both `uvx.exe` and the cloned repository.
- **Environment Variables**: Point `APPDATA` to your Windows user profile (e.g., `C:\\Users\\<username>\\AppData\\Roaming`) if needed.
- **Log Level**: Adjust `LOGLEVEL` as needed (`ERROR`, `INFO`, `DEBUG`, etc.).

---

## Usage Examples

### 🎯 **Cursor IDE Development Workflow**

```python
# Create a knowledge base for your project documentation
create_document_store(
    name="Project Knowledge Base",
    description="Code documentation, APIs, and best practices"
)

# Set up development environment variables
create_variable(name="debug_mode", value="true", var_type="boolean")
create_variable(name="api_version", value="v2", var_type="string")

# Query your knowledge base while coding
query_document_store(
    store_id="your-store-id",
    query="How do I implement authentication in this framework?"
)

# Create an AI assistant for code review
create_assistant(
    name="Code Review Assistant",
    description="AI assistant for code review and suggestions",
    instructions="Review code for best practices, security issues, and performance"
)
```

### 🎰 **Building a Casino AI System**

```python
# Create a knowledge base for casino strategies
create_document_store(
    name="Casino Knowledge Base",
    description="Strategies and rules for casino games"
)

# Create variables for dynamic configuration
create_variable(name="game_type", value="blackjack", var_type="string")
create_variable(name="bankroll", value="1000", var_type="number")

# Query the knowledge base during gameplay
query_document_store(
    store_id="your-store-id",
    query="What is the optimal blackjack strategy for a 6-deck shoe?"
)
```

### 📚 **Building a RAG System**

```python
# Create a document store for your knowledge base
create_document_store(
    name="Company Knowledge Base",
    description="Internal documentation and procedures"
)

# Upload documents to the store
upsert_document(
    store_id="your-store-id",
    files='[{"name": "manual.pdf", "content": "..."}]',
    loader_config='{"name": "pdfLoader", "config": {}}'
)

# Query for relevant information
query_document_store(
    store_id="your-store-id",
    query="How do I reset my password?"
)
```

### 🔧 **Dynamic Configuration Management**

```python
# Create environment-specific variables
create_variable(name="api_endpoint", value="https://prod.api.com", var_type="string")
create_variable(name="debug_mode", value="false", var_type="boolean")

# Update configuration at runtime
update_variable(
    var_id="your-var-id",
    value="https://staging.api.com"
)
```

### 💬 **Conversation Management**

```python
# Track conversation history
list_chat_messages(
    chatflow_id="your-chatflow-id",
    order="DESC",
    session_id="user-session-123"
)

# Clean up old conversations
delete_chat_messages(
    chatflow_id="your-chatflow-id",
    start_date="2024-01-01",
    end_date="2024-01-31"
)
```

---

## Environment Variables

### General

- `FLOWISE_API_KEY`: Your Flowise API Bearer token (**required**).
- `FLOWISE_API_ENDPOINT`: Base URL for Flowise (default: `http://localhost:3000`).

### LowLevel Mode (Default)

- `FLOWISE_CHATFLOW_DESCRIPTIONS`: Comma-separated list of `chatflow_id:description` pairs. Example:
  ```
  FLOWISE_CHATFLOW_DESCRIPTIONS="abc123:Chatflow One,xyz789:Chatflow Two"
  ```

### FastMCP Mode (`FLOWISE_SIMPLE_MODE=true`)

- `FLOWISE_CHATFLOW_ID`: Single Chatflow ID (optional).
- `FLOWISE_ASSISTANT_ID`: Single Assistant ID (optional).
- `FLOWISE_CHATFLOW_DESCRIPTION`: Optional description for the single tool exposed.

---

## Filtering Chatflows

Filters can be applied in both modes using the following environment variables:

- **Whitelist by ID**:  
  `FLOWISE_WHITELIST_ID="id1,id2,id3"`
- **Blacklist by ID**:  
  `FLOWISE_BLACKLIST_ID="id4,id5"`
- **Whitelist by Name (Regex)**:  
  `FLOWISE_WHITELIST_NAME_REGEX=".*important.*"`
- **Blacklist by Name (Regex)**:  
  `FLOWISE_BLACKLIST_NAME_REGEX=".*deprecated.*"`

> **Note**: Whitelists take precedence over blacklists. If both are set, the most restrictive rule is applied.

-
## Security

- **Protect Your API Key**: Ensure the `FLOWISE_API_KEY` is kept secure and not exposed in logs or repositories.
- **Environment Configuration**: Use `.env` files or environment variables for sensitive configurations.

Add `.env` to your `.gitignore`:

```bash
# .gitignore
.env
```

---

## Troubleshooting

- **Missing API Key**: Ensure `FLOWISE_API_KEY` is set correctly.
- **Invalid Configuration**: If both `FLOWISE_CHATFLOW_ID` and `FLOWISE_ASSISTANT_ID` are set, the server will refuse to start.
- **Connection Errors**: Verify `FLOWISE_API_ENDPOINT` is reachable.

---

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

## TODO

- [x] FastMCP mode with comprehensive tool set
- [x] LowLevel mode with dynamic tool registration
- [x] Advanced filtering capabilities
- [x] Claude desktop integration
- [x] Assistant management
- [x] Document store management (RAG system)
- [x] Variable management for dynamic configuration
- [x] Chat message management
- [x] Ollama integration support
- [ ] Custom node development (Cursor AI bridge)
- [ ] Advanced flow templates
- [ ] Multi-agent workflow examples
