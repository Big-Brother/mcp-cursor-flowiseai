# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2024-10-03

### 🚀 **Major Release - MCP-Cursor-FlowiseAI Comprehensive Integration**

This is a major release that transforms the project into **MCP-Cursor-FlowiseAI** - a comprehensive Flowise management system with 22 powerful tools, specifically designed for seamless Cursor IDE integration.

### Added

#### **📚 Document Store Management (RAG System)**
- `list_document_stores` - List all document stores
- `create_document_store` - Create new document stores
- `get_document_store` - Get document store details
- `upsert_document` - Upload and process documents
- `query_document_store` - Search documents with vector search
- `delete_document_store` - Remove document stores

#### **🔧 Variable Management (Dynamic Configuration)**
- `list_variables` - List all variables
- `create_variable` - Create new variables
- `update_variable` - Update variable values
- `delete_variable` - Remove variables

#### **💬 Chat Message Management**
- `list_chat_messages` - Get conversation history with filtering
- `delete_chat_messages` - Clear conversation history

#### **🛠️ Enhanced Tool Management**
- `list_tools` - List available tools
- `create_tool` - Create custom tools

#### **🤖 Assistant Management**
- `list_assistants` - List available assistants
- `create_assistant` - Create new assistants

#### **📋 Enhanced Chatflow Management**
- `update_chatflow` - Update existing chatflows
- `delete_chatflow` - Delete chatflows
- `get_chatflow_details` - Get detailed chatflow info

### Enhanced

- **Tool Count**: Expanded from 10 to 22 tools (120% increase)
- **Documentation**: Comprehensive README with usage examples
- **Error Handling**: Improved error handling and validation
- **Type Safety**: Better type hints and validation
- **API Coverage**: Complete coverage of Flowise API endpoints

### Fixed

- **Authentication**: Improved API key handling
- **JSON Handling**: Better JSON serialization/deserialization
- **Error Messages**: More descriptive error messages
- **Validation**: Enhanced input validation for all tools

### Documentation

- **Usage Examples**: Added comprehensive examples for:
  - Casino AI system building
  - RAG system implementation
  - Dynamic configuration management
  - Conversation management
- **Feature Overview**: Detailed feature breakdown with emojis
- **Installation Guide**: Updated installation instructions
- **API Reference**: Complete tool reference

### Technical Improvements

- **Code Organization**: Better separation of concerns
- **Error Handling**: Comprehensive error handling
- **Logging**: Enhanced logging throughout
- **Testing**: Improved test coverage
- **Performance**: Optimized API calls

## [0.1.0] - 2024-09-XX

### Added

- Initial release with basic chatflow management
- FastMCP and LowLevel modes
- Basic filtering capabilities
- Claude Desktop integration
- Core prediction functionality

---

## Migration Guide

### From 0.1.0 to 1.0.0 (MCP-Cursor-FlowiseAI)

This is a **backward compatible** release with a new name that better reflects its purpose. All existing functionality remains the same, with significant new capabilities added.

#### New Capabilities Available

1. **RAG Systems**: You can now build knowledge bases with document stores
2. **Dynamic Configuration**: Use variables for runtime configuration
3. **Conversation Management**: Track and manage chat history
4. **Enhanced Tool Management**: Create custom tools and assistants

#### No Breaking Changes

- All existing tools continue to work as before
- Configuration remains the same
- API compatibility is maintained

#### Recommended Upgrades

1. **Update your README**: Reference the new 22 tools available
2. **Explore RAG**: Consider implementing document stores for knowledge bases
3. **Use Variables**: Implement dynamic configuration with variables
4. **Monitor Conversations**: Use chat message management for better insights

---

## Future Roadmap

### Planned Features

- [ ] Custom Cursor AI node for direct AI access
- [ ] Advanced flow templates
- [ ] Multi-agent workflow examples
- [ ] Enhanced error recovery
- [ ] Performance monitoring tools
- [ ] Advanced filtering options

### Community Contributions

We welcome contributions! Please see our contributing guidelines for more information.

---

## Support

For support and questions:
- GitHub Issues: [Create an issue](https://github.com/matthewhand/mcp-flowise/issues)
- Documentation: [README.md](README.md)
- Examples: See usage examples in README
