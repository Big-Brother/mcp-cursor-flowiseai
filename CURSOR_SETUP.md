# 🎯 Cursor IDE Setup Guide for MCP-Cursor-FlowiseAI

## 📋 **Quick Setup**

### **1. Install via uvx (Recommended)**

Add this to your Cursor MCP configuration:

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

### **2. Install via Smithery (Easiest)**

```bash
npx -y @smithery/cli install @matthewhand/mcp-cursor-flowiseai --client claude
```

## 🔧 **Configuration Options**

### **Environment Variables**

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `FLOWISE_API_KEY` | ✅ Yes | - | Your Flowise API Bearer token |
| `FLOWISE_API_ENDPOINT` | ❌ No | `http://localhost:3000` | Base URL for Flowise |
| `FLOWISE_SIMPLE_MODE` | ❌ No | `true` | Enable FastMCP mode (recommended) |

### **Modes of Operation**

#### **FastMCP Mode (Recommended)**
- **22 comprehensive tools** for complete Flowise management
- **Static configuration** - no dynamic tool registration
- **Perfect for Cursor IDE** - predictable tool names
- **Enable with**: `FLOWISE_SIMPLE_MODE=true`

#### **LowLevel Mode (Advanced)**
- **Dynamic tool registration** for each chatflow
- **More complex** but more flexible
- **Enable with**: `FLOWISE_SIMPLE_MODE=false`

## 🚀 **Available Tools (22 Total)**

### **Chatflow Management (6 tools)**
- `list_chatflows` - List all available chatflows
- `create_chatflow` - Create new chatflows
- `update_chatflow` - Update existing chatflows
- `delete_chatflow` - Delete chatflows
- `get_chatflow_details` - Get detailed chatflow info
- `create_prediction` - Send questions to chatflows

### **Document Store Management (6 tools)**
- `list_document_stores` - List all document stores
- `create_document_store` - Create new document stores
- `get_document_store` - Get document store details
- `upsert_document` - Upload and process documents
- `query_document_store` - Search documents
- `delete_document_store` - Remove document stores

### **Variable Management (4 tools)**
- `list_variables` - List all variables
- `create_variable` - Create new variables
- `update_variable` - Update variable values
- `delete_variable` - Remove variables

### **Tool & Assistant Management (4 tools)**
- `list_tools` - List available tools
- `create_tool` - Create custom tools
- `list_assistants` - List available assistants
- `create_assistant` - Create new assistants

### **Chat Message Management (2 tools)**
- `list_chat_messages` - Get conversation history
- `delete_chat_messages` - Clear conversation history

## 💡 **Usage Examples in Cursor**

### **Create a Knowledge Base for Your Project**

```python
# Create a document store for project documentation
create_document_store(
    name="Project Knowledge Base",
    description="Code documentation, APIs, and best practices"
)

# Upload your project documentation
upsert_document(
    store_id="your-store-id",
    files='[{"name": "README.md", "content": "..."}]',
    loader_config='{"name": "textLoader", "config": {}}'
)
```

### **Set Up Development Environment Variables**

```python
# Create variables for your development environment
create_variable(name="debug_mode", value="true", var_type="boolean")
create_variable(name="api_version", value="v2", var_type="string")
create_variable(name="database_url", value="postgresql://...", var_type="string")
```

### **Query Your Knowledge Base While Coding**

```python
# Ask questions about your project while developing
query_document_store(
    store_id="your-store-id",
    query="How do I implement authentication in this framework?"
)
```

### **Create AI Assistants for Development**

```python
# Create a code review assistant
create_assistant(
    name="Code Review Assistant",
    description="AI assistant for code review and suggestions",
    instructions="Review code for best practices, security issues, and performance"
)

# Create a documentation assistant
create_assistant(
    name="Documentation Assistant",
    description="AI assistant for generating and updating documentation",
    instructions="Generate clear, comprehensive documentation for code and APIs"
)
```

## 🔍 **Troubleshooting**

### **Common Issues**

1. **"Tool not found" errors**
   - Ensure `FLOWISE_SIMPLE_MODE=true`
   - Restart Cursor after configuration changes
   - Check that Flowise is running on the correct endpoint

2. **Authentication errors**
   - Verify your `FLOWISE_API_KEY` is correct
   - Check that the API key has proper permissions
   - Ensure Flowise is accessible at the specified endpoint

3. **Connection errors**
   - Verify `FLOWISE_API_ENDPOINT` is correct
   - Check that Flowise is running
   - Test the endpoint in your browser

### **Debug Mode**

Enable debug logging by adding:
```json
"env": {
  "LOGLEVEL": "DEBUG"
}
```

## 🎯 **Best Practices for Cursor IDE**

1. **Use FastMCP Mode**: More predictable and stable for IDE integration
2. **Create Project-Specific Knowledge Bases**: Organize documentation by project
3. **Use Variables for Configuration**: Dynamic settings without restarts
4. **Monitor Conversations**: Track AI decisions and performance
5. **Create Specialized Assistants**: Different AI roles for different tasks

## 📚 **Advanced Features**

### **RAG System Integration**
- Build knowledge bases from your codebase
- Query documentation while coding
- Get context-aware AI assistance

### **Multi-Agent Workflows**
- Create supervisor-worker patterns
- Specialized agents for different tasks
- Coordinated AI development workflows

### **Dynamic Configuration**
- Runtime variable updates
- Environment-specific settings
- A/B testing AI configurations

---

## 🎉 **Ready to Code with AI!**

With MCP-Cursor-FlowiseAI, you now have 22 powerful tools to integrate Flowise AI capabilities directly into your Cursor IDE workflow. Build knowledge bases, create AI assistants, and enhance your development process with intelligent automation!

**Happy coding!** 🚀

