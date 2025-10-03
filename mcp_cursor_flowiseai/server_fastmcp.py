"""
Provides the FastMCP server logic for mcp_cursor_flowiseai.

This server exposes a limited set of tools (list_chatflows, create_prediction)
and uses environment variables to determine the chatflow or assistant configuration.
"""

import os
import sys
import json
from mcp.server.fastmcp import FastMCP
from mcp_cursor_flowiseai.utils import flowise_predict, fetch_chatflows, redact_api_key, setup_logging

# Environment variables
FLOWISE_API_KEY = os.getenv("FLOWISE_API_KEY", "")
FLOWISE_API_ENDPOINT = os.getenv("FLOWISE_API_ENDPOINT", "http://localhost:3000")
FLOWISE_CHATFLOW_ID = os.getenv("FLOWISE_CHATFLOW_ID")
FLOWISE_ASSISTANT_ID = os.getenv("FLOWISE_ASSISTANT_ID")
FLOWISE_CHATFLOW_DESCRIPTION = os.getenv("FLOWISE_CHATFLOW_DESCRIPTION")
FLOWISE_CHATFLOW_WHITELIST = os.getenv("FLOWISE_CHATFLOW_WHITELIST")
FLOWISE_CHATFLOW_BLACKLIST = os.getenv("FLOWISE_CHATFLOW_BLACKLIST")

DEBUG = os.getenv("DEBUG", "").lower() in ("true", "1", "yes")

# Configure logging
logger = setup_logging(debug=DEBUG)

# Log key environment variable values
logger.debug(f"Flowise API Key (redacted): {redact_api_key(FLOWISE_API_KEY)}")
logger.debug(f"Flowise API Endpoint: {FLOWISE_API_ENDPOINT}")
logger.debug(f"Flowise Chatflow ID: {FLOWISE_CHATFLOW_ID}")
logger.debug(f"Flowise Assistant ID: {FLOWISE_ASSISTANT_ID}")
logger.debug(f"Flowise Chatflow Description: {FLOWISE_CHATFLOW_DESCRIPTION}")

# Initialize MCP Server
mcp = FastMCP("FlowiseMCP-with-EnvAuth")


@mcp.tool()
def list_chatflows() -> str:
    """
    List all available chatflows from the Flowise API.

    This function respects optional whitelisting or blacklisting if configured
    via FLOWISE_CHATFLOW_WHITELIST or FLOWISE_CHATFLOW_BLACKLIST.

    Returns:
        str: A JSON-encoded string of filtered chatflows.
    """
    logger.debug("Handling list_chatflows tool.")
    chatflows = fetch_chatflows()

    # Apply whitelisting
    if FLOWISE_CHATFLOW_WHITELIST:
        whitelist = set(FLOWISE_CHATFLOW_WHITELIST.split(","))
        chatflows = [cf for cf in chatflows if cf["id"] in whitelist]
        logger.debug(f"Applied whitelist filter: {whitelist}")

    # Apply blacklisting
    if FLOWISE_CHATFLOW_BLACKLIST:
        blacklist = set(FLOWISE_CHATFLOW_BLACKLIST.split(","))
        chatflows = [cf for cf in chatflows if cf["id"] not in blacklist]
        logger.debug(f"Applied blacklist filter: {blacklist}")

    logger.debug(f"Filtered chatflows: {chatflows}")
    return json.dumps(chatflows)


@mcp.tool()
def create_prediction(*, chatflow_id: str = None, question: str) -> str:
    """
    Create a prediction by sending a question to a specific chatflow or assistant.

    Args:
        chatflow_id (str, optional): The ID of the chatflow to use. Defaults to FLOWISE_CHATFLOW_ID.
        question (str): The question or prompt to send to the chatflow.

    Returns:
        str: The raw JSON response from Flowise API or an error message if something goes wrong.
    """
    logger.debug(f"create_prediction called with chatflow_id={chatflow_id}, question={question}")
    chatflow_id = chatflow_id or FLOWISE_CHATFLOW_ID

    if not chatflow_id and not FLOWISE_ASSISTANT_ID:
        logger.error("No chatflow_id or assistant_id provided or pre-configured.")
        return json.dumps({"error": "chatflow_id or assistant_id is required"})

    try:
        # Determine which chatflow ID to use
        target_chatflow_id = chatflow_id or FLOWISE_ASSISTANT_ID

        # Call the prediction function and return the raw JSON result
        result = flowise_predict(target_chatflow_id, question)
        logger.debug(f"Prediction result: {result}")
        return result  # Returning raw JSON as a string
    except Exception as e:
        logger.error(f"Unhandled exception in create_prediction: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


@mcp.tool()
def create_chatflow(*, name: str, description: str = "", flow_data: str = "{}") -> str:
    """
    Create a new chatflow in Flowise.

    Args:
        name (str): The name of the new chatflow.
        description (str): Optional description of the chatflow.
        flow_data (str): JSON string containing the flow configuration. Defaults to empty flow.

    Returns:
        str: JSON response with the created chatflow details or error message.
    """
    logger.debug(f"create_chatflow called with name={name}, description={description}")
    
    try:
        from mcp_cursor_flowiseai.utils import create_flowise_chatflow
        result = create_flowise_chatflow(name, description, flow_data)
        logger.debug(f"Create chatflow result: {result}")
        return result
    except Exception as e:
        logger.error(f"Unhandled exception in create_chatflow: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


@mcp.tool()
def update_chatflow(*, chatflow_id: str, name: str = None, description: str = None, flow_data: str = None) -> str:
    """
    Update an existing chatflow in Flowise.

    Args:
        chatflow_id (str): The ID of the chatflow to update.
        name (str, optional): New name for the chatflow.
        description (str, optional): New description for the chatflow.
        flow_data (str, optional): JSON string containing the updated flow configuration.

    Returns:
        str: JSON response with the updated chatflow details or error message.
    """
    logger.debug(f"update_chatflow called with chatflow_id={chatflow_id}")
    
    try:
        from mcp_cursor_flowiseai.utils import update_flowise_chatflow
        result = update_flowise_chatflow(chatflow_id, name, description, flow_data)
        logger.debug(f"Update chatflow result: {result}")
        return result
    except Exception as e:
        logger.error(f"Unhandled exception in update_chatflow: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


@mcp.tool()
def delete_chatflow(*, chatflow_id: str) -> str:
    """
    Delete a chatflow from Flowise.

    Args:
        chatflow_id (str): The ID of the chatflow to delete.

    Returns:
        str: JSON response confirming deletion or error message.
    """
    logger.debug(f"delete_chatflow called with chatflow_id={chatflow_id}")
    
    try:
        from mcp_cursor_flowiseai.utils import delete_flowise_chatflow
        result = delete_flowise_chatflow(chatflow_id)
        logger.debug(f"Delete chatflow result: {result}")
        return result
    except Exception as e:
        logger.error(f"Unhandled exception in delete_chatflow: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


@mcp.tool()
def get_chatflow_details(*, chatflow_id: str) -> str:
    """
    Get detailed information about a specific chatflow.

    Args:
        chatflow_id (str): The ID of the chatflow to retrieve.

    Returns:
        str: JSON response with detailed chatflow information or error message.
    """
    logger.debug(f"get_chatflow_details called with chatflow_id={chatflow_id}")
    
    try:
        from mcp_cursor_flowiseai.utils import get_flowise_chatflow_details
        result = get_flowise_chatflow_details(chatflow_id)
        logger.debug(f"Get chatflow details result: {result}")
        return result
    except Exception as e:
        logger.error(f"Unhandled exception in get_chatflow_details: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


@mcp.tool()
def list_tools() -> str:
    """
    List all available tools from the Flowise API.

    Returns:
        str: JSON response with list of tools or error message.
    """
    logger.debug("list_tools called")
    
    try:
        from mcp_cursor_flowiseai.utils import list_flowise_tools
        result = list_flowise_tools()
        logger.debug(f"List tools result: {result}")
        return result
    except Exception as e:
        logger.error(f"Unhandled exception in list_tools: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


@mcp.tool()
def create_tool(*, name: str, description: str, schema: str = None, func: str = None) -> str:
    """
    Create a new tool in Flowise.

    Args:
        name (str): The name of the new tool.
        description (str): Description of the tool.
        schema (str, optional): JSON schema for the tool.
        func (str, optional): Function code for the tool.

    Returns:
        str: JSON response with the created tool details or error message.
    """
    logger.debug(f"create_tool called with name={name}")
    
    try:
        from mcp_cursor_flowiseai.utils import create_flowise_tool
        result = create_flowise_tool(name, description, schema, func)
        logger.debug(f"Create tool result: {result}")
        return result
    except Exception as e:
        logger.error(f"Unhandled exception in create_tool: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


@mcp.tool()
def list_assistants() -> str:
    """
    List all available assistants from the Flowise API.

    Returns:
        str: JSON response with list of assistants or error message.
    """
    logger.debug("list_assistants called")
    
    try:
        from mcp_cursor_flowiseai.utils import list_flowise_assistants
        result = list_flowise_assistants()
        logger.debug(f"List assistants result: {result}")
        return result
    except Exception as e:
        logger.error(f"Unhandled exception in list_assistants: {e}", exc_info=True)
        return json.dumps({"error": str(e)})


@mcp.tool()
def create_assistant(*, name: str, description: str, model: str = "gpt-4", instructions: str = "") -> str:
    """
    Create a new assistant in Flowise.

    Args:
        name (str): The name of the new assistant.
        description (str): Description of the assistant.
        model (str): The AI model to use (default: gpt-4).
        instructions (str): Instructions for the assistant.

    Returns:
        str: JSON response with the created assistant details or error message.
    """
    logger.debug(f"create_assistant called with name={name}")
    
    try:
        from mcp_cursor_flowiseai.utils import create_flowise_assistant
        result = create_flowise_assistant(name, description, model, instructions)
        logger.debug(f"Create assistant result: {result}")
        return result
    except Exception as e:
        logger.error(f"Unhandled exception in create_assistant: {e}", exc_info=True)
        return json.dumps({"error": str(e)})

# Document Store Management Tools
@mcp.tool()
def list_document_stores() -> str:
    """
    List all document stores in Flowise.

    Returns:
        str: JSON response with list of document stores or error message.
    """
    logger.debug("list_document_stores called")
    
    try:
        from mcp_cursor_flowiseai.utils import list_flowise_document_stores
        result = list_flowise_document_stores()
        logger.debug(f"List document stores result: {result}")
        return result
    except Exception as e:
        logger.error(f"Unhandled exception in list_document_stores: {e}", exc_info=True)
        return json.dumps({"error": str(e)})

@mcp.tool()
def create_document_store(*, name: str, description: str = "", vector_store_config: str = "{}", embedding_config: str = "{}", record_manager_config: str = "{}") -> str:
    """
    Create a new document store in Flowise.

    Args:
        name (str): The name of the new document store.
        description (str): Description of the document store.
        vector_store_config (str): JSON string containing vector store configuration.
        embedding_config (str): JSON string containing embedding configuration.
        record_manager_config (str): JSON string containing record manager configuration.

    Returns:
        str: JSON response with the created document store details or error message.
    """
    logger.debug(f"create_document_store called with name={name}")
    
    try:
        from mcp_cursor_flowiseai.utils import create_flowise_document_store
        result = create_flowise_document_store(name, description, vector_store_config, embedding_config, record_manager_config)
        logger.debug(f"Create document store result: {result}")
        return result
    except Exception as e:
        logger.error(f"Unhandled exception in create_document_store: {e}", exc_info=True)
        return json.dumps({"error": str(e)})

@mcp.tool()
def get_document_store(*, store_id: str) -> str:
    """
    Get details of a specific document store.

    Args:
        store_id (str): The ID of the document store to retrieve.

    Returns:
        str: JSON response with document store details or error message.
    """
    logger.debug(f"get_document_store called with store_id={store_id}")
    
    try:
        from mcp_cursor_flowiseai.utils import get_flowise_document_store
        result = get_flowise_document_store(store_id)
        logger.debug(f"Get document store result: {result}")
        return result
    except Exception as e:
        logger.error(f"Unhandled exception in get_document_store: {e}", exc_info=True)
        return json.dumps({"error": str(e)})

@mcp.tool()
def upsert_document(*, store_id: str, files: str, loader_config: str = "{}", splitter_config: str = "{}", embedding_config: str = "{}", vector_store_config: str = "{}", record_manager_config: str = "{}", metadata: str = "{}", replace_existing: bool = False) -> str:
    """
    Upsert documents to a document store.

    Args:
        store_id (str): The ID of the document store.
        files (str): JSON string containing file information.
        loader_config (str): JSON string containing loader configuration.
        splitter_config (str): JSON string containing splitter configuration.
        embedding_config (str): JSON string containing embedding configuration.
        vector_store_config (str): JSON string containing vector store configuration.
        record_manager_config (str): JSON string containing record manager configuration.
        metadata (str): JSON string containing metadata.
        replace_existing (bool): Whether to replace existing documents.

    Returns:
        str: JSON response with upsert results or error message.
    """
    logger.debug(f"upsert_document called with store_id={store_id}")
    
    try:
        from mcp_cursor_flowiseai.utils import upsert_flowise_document
        result = upsert_flowise_document(store_id, files, loader_config, splitter_config, embedding_config, vector_store_config, record_manager_config, metadata, replace_existing)
        logger.debug(f"Upsert document result: {result}")
        return result
    except Exception as e:
        logger.error(f"Unhandled exception in upsert_document: {e}", exc_info=True)
        return json.dumps({"error": str(e)})

@mcp.tool()
def query_document_store(*, store_id: str, query: str) -> str:
    """
    Query a document store for relevant documents.

    Args:
        store_id (str): The ID of the document store to query.
        query (str): The search query.

    Returns:
        str: JSON response with query results or error message.
    """
    logger.debug(f"query_document_store called with store_id={store_id}, query={query}")
    
    try:
        from mcp_cursor_flowiseai.utils import query_flowise_document_store
        result = query_flowise_document_store(store_id, query)
        logger.debug(f"Query document store result: {result}")
        return result
    except Exception as e:
        logger.error(f"Unhandled exception in query_document_store: {e}", exc_info=True)
        return json.dumps({"error": str(e)})

@mcp.tool()
def delete_document_store(*, store_id: str) -> str:
    """
    Delete a document store.

    Args:
        store_id (str): The ID of the document store to delete.

    Returns:
        str: JSON response confirming deletion or error message.
    """
    logger.debug(f"delete_document_store called with store_id={store_id}")
    
    try:
        from mcp_cursor_flowiseai.utils import delete_flowise_document_store
        result = delete_flowise_document_store(store_id)
        logger.debug(f"Delete document store result: {result}")
        return result
    except Exception as e:
        logger.error(f"Unhandled exception in delete_document_store: {e}", exc_info=True)
        return json.dumps({"error": str(e)})

# Variable Management Tools
@mcp.tool()
def list_variables() -> str:
    """
    List all variables in Flowise.

    Returns:
        str: JSON response with list of variables or error message.
    """
    logger.debug("list_variables called")
    
    try:
        from mcp_cursor_flowiseai.utils import list_flowise_variables
        result = list_flowise_variables()
        logger.debug(f"List variables result: {result}")
        return result
    except Exception as e:
        logger.error(f"Unhandled exception in list_variables: {e}", exc_info=True)
        return json.dumps({"error": str(e)})

@mcp.tool()
def create_variable(*, name: str, value: str = "", var_type: str = "string") -> str:
    """
    Create a new variable in Flowise.

    Args:
        name (str): The name of the new variable.
        value (str): The value of the variable.
        var_type (str): The type of the variable (default: string).

    Returns:
        str: JSON response with the created variable details or error message.
    """
    logger.debug(f"create_variable called with name={name}")
    
    try:
        from mcp_cursor_flowiseai.utils import create_flowise_variable
        result = create_flowise_variable(name, value, var_type)
        logger.debug(f"Create variable result: {result}")
        return result
    except Exception as e:
        logger.error(f"Unhandled exception in create_variable: {e}", exc_info=True)
        return json.dumps({"error": str(e)})

@mcp.tool()
def update_variable(*, var_id: str, name: str = None, value: str = None, var_type: str = None) -> str:
    """
    Update an existing variable in Flowise.

    Args:
        var_id (str): The ID of the variable to update.
        name (str): New name for the variable (optional).
        value (str): New value for the variable (optional).
        var_type (str): New type for the variable (optional).

    Returns:
        str: JSON response with the updated variable details or error message.
    """
    logger.debug(f"update_variable called with var_id={var_id}")
    
    try:
        from mcp_cursor_flowiseai.utils import update_flowise_variable
        result = update_flowise_variable(var_id, name, value, var_type)
        logger.debug(f"Update variable result: {result}")
        return result
    except Exception as e:
        logger.error(f"Unhandled exception in update_variable: {e}", exc_info=True)
        return json.dumps({"error": str(e)})

@mcp.tool()
def delete_variable(*, var_id: str) -> str:
    """
    Delete a variable in Flowise.

    Args:
        var_id (str): The ID of the variable to delete.

    Returns:
        str: JSON response confirming deletion or error message.
    """
    logger.debug(f"delete_variable called with var_id={var_id}")
    
    try:
        from mcp_cursor_flowiseai.utils import delete_flowise_variable
        result = delete_flowise_variable(var_id)
        logger.debug(f"Delete variable result: {result}")
        return result
    except Exception as e:
        logger.error(f"Unhandled exception in delete_variable: {e}", exc_info=True)
        return json.dumps({"error": str(e)})

# Chat Message Management Tools
@mcp.tool()
def list_chat_messages(*, chatflow_id: str, chat_type: str = "INTERNAL", order: str = "DESC", chat_id: str = None, memory_type: str = None, session_id: str = None, start_date: str = None, end_date: str = None, feedback: bool = None, feedback_type: str = None) -> str:
    """
    List all chat messages for a specific chatflow.

    Args:
        chatflow_id (str): The ID of the chatflow.
        chat_type (str): Filter by chat type (INTERNAL or EXTERNAL).
        order (str): Sort order (ASC or DESC).
        chat_id (str): Filter by chat ID.
        memory_type (str): Filter by memory type.
        session_id (str): Filter by session ID.
        start_date (str): Filter by start date (ISO format).
        end_date (str): Filter by end date (ISO format).
        feedback (bool): Filter by feedback.
        feedback_type (str): Filter by feedback type (THUMBS_UP or THUMBS_DOWN).

    Returns:
        str: JSON response with list of chat messages or error message.
    """
    logger.debug(f"list_chat_messages called with chatflow_id={chatflow_id}")
    
    try:
        from mcp_cursor_flowiseai.utils import list_flowise_chat_messages
        result = list_flowise_chat_messages(chatflow_id, chat_type, order, chat_id, memory_type, session_id, start_date, end_date, feedback, feedback_type)
        logger.debug(f"List chat messages result: {result}")
        return result
    except Exception as e:
        logger.error(f"Unhandled exception in list_chat_messages: {e}", exc_info=True)
        return json.dumps({"error": str(e)})

@mcp.tool()
def delete_chat_messages(*, chatflow_id: str, chat_id: str = None, memory_type: str = None, session_id: str = None, chat_type: str = "INTERNAL", start_date: str = None, end_date: str = None, feedback_type: str = None, hard_delete: bool = False) -> str:
    """
    Delete all chat messages for a specific chatflow.

    Args:
        chatflow_id (str): The ID of the chatflow.
        chat_id (str): Filter by chat ID.
        memory_type (str): Filter by memory type.
        session_id (str): Filter by session ID.
        chat_type (str): Filter by chat type (INTERNAL or EXTERNAL).
        start_date (str): Filter by start date.
        end_date (str): Filter by end date.
        feedback_type (str): Filter by feedback type (THUMBS_UP or THUMBS_DOWN).
        hard_delete (bool): If true, messages will be deleted from third party service as well.

    Returns:
        str: JSON response confirming deletion or error message.
    """
    logger.debug(f"delete_chat_messages called with chatflow_id={chatflow_id}")
    
    try:
        from mcp_cursor_flowiseai.utils import delete_flowise_chat_messages
        result = delete_flowise_chat_messages(chatflow_id, chat_id, memory_type, session_id, chat_type, start_date, end_date, feedback_type, hard_delete)
        logger.debug(f"Delete chat messages result: {result}")
        return result
    except Exception as e:
        logger.error(f"Unhandled exception in delete_chat_messages: {e}", exc_info=True)
        return json.dumps({"error": str(e)})

def run_simple_server():
    """
    Run the FastMCP version of the Flowise server.

    This function ensures proper configuration and handles server initialization.

    Raises:
        SystemExit: If both FLOWISE_CHATFLOW_ID and FLOWISE_ASSISTANT_ID are set simultaneously.
    """
    if FLOWISE_CHATFLOW_ID and FLOWISE_ASSISTANT_ID:
        logger.error("Both FLOWISE_CHATFLOW_ID and FLOWISE_ASSISTANT_ID are set. Set only one.")
        sys.exit(1)

    try:
        logger.debug("Starting MCP server (FastMCP version)...")
        mcp.run(transport="stdio")
    except Exception as e:
        logger.error("Unhandled exception in MCP server.", exc_info=True)
        sys.exit(1)
