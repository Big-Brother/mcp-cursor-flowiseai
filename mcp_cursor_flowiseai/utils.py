"""
Utility functions for mcp_cursor_flowiseai, including logging setup, chatflow filtering, and Flowise API interactions.

This module centralizes shared functionality such as:
1. Logging configuration for consistent log output across the application.
2. Safe redaction of sensitive data like API keys in logs.
3. Low-level interactions with the Flowise API for predictions and chatflow management.
4. Flexible filtering of chatflows based on whitelist/blacklist criteria.
"""

import os
import sys
import logging
import requests
import re
import json
from dotenv import load_dotenv

# Load environment variables from .env if present
load_dotenv()

# Flowise API configuration
FLOWISE_API_KEY = os.getenv("FLOWISE_API_KEY", "")
FLOWISE_API_ENDPOINT = os.getenv("FLOWISE_API_ENDPOINT", "http://localhost:3000")


def setup_logging(debug: bool = False, log_dir: str = None, log_file: str = "debug-mcp-flowise.log") -> logging.Logger:
    """
    Sets up logging for the application, including outputting CRITICAL and ERROR logs to stdout.

    Args:
        debug (bool): If True, set log level to DEBUG; otherwise, INFO.
        log_dir (str): Directory where log files will be stored. Ignored if `FLOWISE_LOGFILE_PATH` is set.
        log_file (str): Name of the log file. Ignored if `FLOWISE_LOGFILE_PATH` is set.

    Returns:
        logging.Logger: Configured logger instance.
    """
    log_path = os.getenv("FLOWISE_LOGFILE_PATH")
    if not log_path:
        if log_dir is None:
            log_dir = os.path.join(os.path.expanduser("~"), "mcp_logs")
        try:
            os.makedirs(log_dir, exist_ok=True)
            log_path = os.path.join(log_dir, log_file)
        except PermissionError as e:
            # Fallback to stdout logging if directory creation fails
            log_path = None
            print(f"[ERROR] Failed to create log directory: {e}", file=sys.stderr)

    logger = logging.getLogger(__name__)
    logger.setLevel(logging.DEBUG if debug else logging.INFO)
    logger.propagate = False  # Prevent log messages from propagating to the root logger

    # Remove all existing handlers to prevent accumulation
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)

    handlers = []

    if log_path:
        try:
            file_handler = logging.FileHandler(log_path, mode="a")
            file_handler.setLevel(logging.DEBUG if debug else logging.INFO)
            formatter = logging.Formatter("[%(levelname)s] %(asctime)s - %(message)s")
            file_handler.setFormatter(formatter)
            handlers.append(file_handler)
        except Exception as e:
            print(f"[ERROR] Failed to create log file handler: {e}", file=sys.stderr)

    # Attempt to create StreamHandler for ERROR level logs
    try:
        stdout_handler = logging.StreamHandler(sys.stdout)
        stdout_handler.setLevel(logging.ERROR)
        formatter = logging.Formatter("[%(levelname)s] %(message)s")
        stdout_handler.setFormatter(formatter)
        handlers.append(stdout_handler)
    except Exception as e:
        print(f"[ERROR] Failed to create stdout log handler: {e}", file=sys.stderr)

    # Add all handlers to the logger
    for handler in handlers:
        logger.addHandler(handler)

    if log_path:
        logger.debug(f"Logging initialized. Writing logs to {log_path}")
    else:
        logger.debug("Logging initialized. Logs will only appear in stdout.")
    return logger


def redact_api_key(key: str) -> str:
    """
    Redacts the Flowise API key for safe logging output.

    Args:
        key (str): The API key to redact.

    Returns:
        str: The redacted API key or '<not set>' if the key is invalid.
    """
    if not key or len(key) <= 4:
        return "<not set>"
    return f"{key[:2]}{'*' * (len(key) - 4)}{key[-2:]}"


def normalize_tool_name(name: str) -> str:
    """
    Normalize tool names by converting to lowercase and replacing non-alphanumeric characters with underscores.

    Args:
        name (str): Original tool name.

    Returns:
        str: Normalized tool name. Returns 'unknown_tool' if the input is invalid.
    """
    logger = logging.getLogger(__name__)
    if not name or not isinstance(name, str):
        logger.warning("Invalid tool name input: %s. Using default 'unknown_tool'.", name)
        return "unknown_tool"
    normalized = re.sub(r"[^a-zA-Z0-9]", "_", name).lower()
    logger.debug("Normalized tool name from '%s' to '%s'", name, normalized)
    return normalized or "unknown_tool"


def filter_chatflows(chatflows: list[dict]) -> list[dict]:
    """
    Filters chatflows based on whitelist and blacklist criteria.
    Whitelist takes precedence over blacklist.

    Args:
        chatflows (list[dict]): A list of chatflow dictionaries.

    Returns:
        list[dict]: Filtered list of chatflows.
    """
    logger = logging.getLogger(__name__)

    # Dynamically fetch filtering criteria
    whitelist_ids = set(filter(bool, os.getenv("FLOWISE_WHITELIST_ID", "").split(",")))
    blacklist_ids = set(filter(bool, os.getenv("FLOWISE_BLACKLIST_ID", "").split(",")))
    whitelist_name_regex = os.getenv("FLOWISE_WHITELIST_NAME_REGEX", "")
    blacklist_name_regex = os.getenv("FLOWISE_BLACKLIST_NAME_REGEX", "")

    filtered_chatflows = []

    for chatflow in chatflows:
        chatflow_id = chatflow.get("id", "")
        chatflow_name = chatflow.get("name", "")

        # Flags to determine inclusion
        is_whitelisted = False

        # Check Whitelist
        if whitelist_ids or whitelist_name_regex:
            if whitelist_ids and chatflow_id in whitelist_ids:
                is_whitelisted = True
            if whitelist_name_regex and re.search(whitelist_name_regex, chatflow_name):
                is_whitelisted = True

            if is_whitelisted:
                # If whitelisted, include regardless of blacklist
                logger.debug("Including whitelisted chatflow '%s' (ID: '%s').", chatflow_name, chatflow_id)
                filtered_chatflows.append(chatflow)
                continue  # Skip blacklist checks
            else:
                # If not whitelisted, exclude regardless of blacklist
                logger.debug("Excluding non-whitelisted chatflow '%s' (ID: '%s').", chatflow_name, chatflow_id)
                continue
        else:
            # If no whitelist, apply blacklist directly
            if blacklist_ids and chatflow_id in blacklist_ids:
                logger.debug("Skipping chatflow '%s' (ID: '%s') - In blacklist.", chatflow_name, chatflow_id)
                continue  # Exclude blacklisted by ID
            if blacklist_name_regex and re.search(blacklist_name_regex, chatflow_name):
                logger.debug("Skipping chatflow '%s' (ID: '%s') - Name matches blacklist regex.", chatflow_name, chatflow_id)
                continue  # Exclude blacklisted by name

            # Include the chatflow if it passes all filters
            logger.debug("Including chatflow '%s' (ID: '%s').", chatflow_name, chatflow_id)
            filtered_chatflows.append(chatflow)

    logger.debug("Filtered chatflows: %d out of %d", len(filtered_chatflows), len(chatflows))
    return filtered_chatflows

def flowise_predict(chatflow_id: str, question: str) -> str:
    """
    Sends a question to a specific chatflow ID via the Flowise API and returns the response JSON text.

    Args:
        chatflow_id (str): The ID of the Flowise chatflow to be used.
        question (str): The question or prompt to send to the chatflow.

    Returns:
        str: The raw JSON response text from the Flowise API, or an error message if something goes wrong.
    """
    logger = logging.getLogger(__name__)

    # Construct the Flowise API URL for predictions
    url = f"{FLOWISE_API_ENDPOINT.rstrip('/')}/api/v1/prediction/{chatflow_id}"
    headers = {
        "Content-Type": "application/json",
    }
    if FLOWISE_API_KEY:
        headers["Authorization"] = f"Bearer {FLOWISE_API_KEY}"

    payload = {"question": question}
    logger.debug(f"Sending prediction request to {url} with payload: {payload}")

    try:
        # Send POST request to the Flowise API
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        logger.debug(f"Prediction response code: HTTP {response.status_code}")
        # response.raise_for_status()

        # Log the raw response text for debugging
        logger.debug(f"Raw prediction response: {response.text}")

        # Return the raw JSON response text
        return response.text

    #except requests.exceptions.RequestException as e:
    except Exception as e:
        # Log and return an error message
        logger.error(f"Error during prediction: {e}")
        return json.dumps({"error": str(e)})


def fetch_chatflows() -> list[dict]:
    """
    Fetch a list of all chatflows from the Flowise API.

    Returns:
        list of dict: Each dict contains the 'id' and 'name' of a chatflow.
                      Returns an empty list if there's an error.
    """
    logger = logging.getLogger(__name__)

    # Construct the Flowise API URL for fetching chatflows
    url = f"{FLOWISE_API_ENDPOINT.rstrip('/')}/api/v1/chatflows"
    headers = {}
    if FLOWISE_API_KEY:
        headers["Authorization"] = f"Bearer {FLOWISE_API_KEY}"

    logger.debug(f"Fetching chatflows from {url}")

    try:
        # Send GET request to the Flowise API
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()

        # Parse and simplify the response data
        chatflows_data = response.json()
        simplified_chatflows = [{"id": cf["id"], "name": cf["name"]} for cf in chatflows_data]

        logger.debug(f"Fetched chatflows: {simplified_chatflows}")
        return filter_chatflows(simplified_chatflows)
    #except requests.exceptions.RequestException as e:
    except Exception as e:
        # Log and return an empty list on error
        logger.error(f"Error fetching chatflows: {e}")
        return []


# Set up logging before obtaining the logger
DEBUG = os.getenv("DEBUG", "").lower() in ("true", "1", "yes")
logger = setup_logging(debug=DEBUG)

# Log key environment variable values
logger.debug(f"Flowise API Key (redacted): {redact_api_key(FLOWISE_API_KEY)}")
logger.debug(f"Flowise API Endpoint: {FLOWISE_API_ENDPOINT}")


def create_flowise_chatflow(name: str, description: str = "", flow_data: str = "{}") -> str:
    """
    Create a new chatflow in Flowise.

    Args:
        name (str): The name of the new chatflow.
        description (str): Optional description of the chatflow.
        flow_data (str): JSON string containing the flow configuration.

    Returns:
        str: JSON response with the created chatflow details or error message.
    """
    logger = logging.getLogger(__name__)
    
    # Construct the Flowise API URL for creating chatflows
    url = f"{FLOWISE_API_ENDPOINT.rstrip('/')}/api/v1/chatflows"
    headers = {
        "Content-Type": "application/json",
    }
    if FLOWISE_API_KEY:
        headers["Authorization"] = f"Bearer {FLOWISE_API_KEY}"

    # Parse flow_data if it's a string
    try:
        flow_config = json.loads(flow_data) if isinstance(flow_data, str) else flow_data
    except json.JSONDecodeError:
        flow_config = {}

    payload = {
        "name": name,
        "description": description,
        "type": "CHATFLOW",
        "flowData": json.dumps(flow_config) if isinstance(flow_config, dict) else flow_config
    }
    
    logger.debug(f"Creating chatflow at {url} with payload: {payload}")

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        logger.debug(f"Create chatflow response code: HTTP {response.status_code}")
        
        if response.status_code == 201:
            return response.text
        else:
            return json.dumps({"error": f"Failed to create chatflow: HTTP {response.status_code}", "response": response.text})
            
    except Exception as e:
        logger.error(f"Error creating chatflow: {e}")
        return json.dumps({"error": str(e)})


def update_flowise_chatflow(chatflow_id: str, name: str = None, description: str = None, flow_data: str = None) -> str:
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
    logger = logging.getLogger(__name__)
    
    # Construct the Flowise API URL for updating chatflows
    url = f"{FLOWISE_API_ENDPOINT.rstrip('/')}/api/v1/chatflows/{chatflow_id}"
    headers = {
        "Content-Type": "application/json",
    }
    if FLOWISE_API_KEY:
        headers["Authorization"] = f"Bearer {FLOWISE_API_KEY}"

    # Build payload with only provided fields
    payload = {}
    if name is not None:
        payload["name"] = name
    if description is not None:
        payload["description"] = description
    if flow_data is not None:
        try:
            payload["flowData"] = json.loads(flow_data) if isinstance(flow_data, str) else flow_data
        except json.JSONDecodeError:
            return json.dumps({"error": "Invalid JSON in flow_data"})
    
    logger.debug(f"Updating chatflow {chatflow_id} at {url} with payload: {payload}")

    try:
        response = requests.put(url, json=payload, headers=headers, timeout=30)
        logger.debug(f"Update chatflow response code: HTTP {response.status_code}")
        
        if response.status_code == 200:
            return response.text
        else:
            return json.dumps({"error": f"Failed to update chatflow: HTTP {response.status_code}", "response": response.text})
            
    except Exception as e:
        logger.error(f"Error updating chatflow: {e}")
        return json.dumps({"error": str(e)})


def delete_flowise_chatflow(chatflow_id: str) -> str:
    """
    Delete a chatflow from Flowise.

    Args:
        chatflow_id (str): The ID of the chatflow to delete.

    Returns:
        str: JSON response confirming deletion or error message.
    """
    logger = logging.getLogger(__name__)
    
    # Construct the Flowise API URL for deleting chatflows
    url = f"{FLOWISE_API_ENDPOINT.rstrip('/')}/api/v1/chatflows/{chatflow_id}"
    headers = {}
    if FLOWISE_API_KEY:
        headers["Authorization"] = f"Bearer {FLOWISE_API_KEY}"
    
    logger.debug(f"Deleting chatflow {chatflow_id} at {url}")

    try:
        response = requests.delete(url, headers=headers, timeout=30)
        logger.debug(f"Delete chatflow response code: HTTP {response.status_code}")
        
        if response.status_code == 200:
            return json.dumps({"success": True, "message": f"Chatflow {chatflow_id} deleted successfully"})
        else:
            return json.dumps({"error": f"Failed to delete chatflow: HTTP {response.status_code}", "response": response.text})
            
    except Exception as e:
        logger.error(f"Error deleting chatflow: {e}")
        return json.dumps({"error": str(e)})


def get_flowise_chatflow_details(chatflow_id: str) -> str:
    """
    Get detailed information about a specific chatflow.

    Args:
        chatflow_id (str): The ID of the chatflow to retrieve.

    Returns:
        str: JSON response with detailed chatflow information or error message.
    """
    logger = logging.getLogger(__name__)
    
    # Construct the Flowise API URL for getting chatflow details
    url = f"{FLOWISE_API_ENDPOINT.rstrip('/')}/api/v1/chatflows/{chatflow_id}"
    headers = {}
    if FLOWISE_API_KEY:
        headers["Authorization"] = f"Bearer {FLOWISE_API_KEY}"
    
    logger.debug(f"Getting chatflow details for {chatflow_id} from {url}")

    try:
        response = requests.get(url, headers=headers, timeout=30)
        logger.debug(f"Get chatflow details response code: HTTP {response.status_code}")
        
        if response.status_code == 200:
            return response.text
        else:
            return json.dumps({"error": f"Failed to get chatflow details: HTTP {response.status_code}", "response": response.text})
            
    except Exception as e:
        logger.error(f"Error getting chatflow details: {e}")
        return json.dumps({"error": str(e)})


def list_flowise_tools() -> str:
    """
    List all available tools from the Flowise API.

    Returns:
        str: JSON response with list of tools or error message.
    """
    logger = logging.getLogger(__name__)
    
    # Construct the Flowise API URL for listing tools
    url = f"{FLOWISE_API_ENDPOINT.rstrip('/')}/api/v1/tools"
    headers = {}
    if FLOWISE_API_KEY:
        headers["Authorization"] = f"Bearer {FLOWISE_API_KEY}"
    
    logger.debug(f"Listing tools from {url}")

    try:
        response = requests.get(url, headers=headers, timeout=30)
        logger.debug(f"List tools response code: HTTP {response.status_code}")
        
        if response.status_code == 200:
            return response.text
        else:
            return json.dumps({"error": f"Failed to list tools: HTTP {response.status_code}", "response": response.text})
            
    except Exception as e:
        logger.error(f"Error listing tools: {e}")
        return json.dumps({"error": str(e)})


def create_flowise_tool(name: str, description: str, schema: str = None, func: str = None) -> str:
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
    logger = logging.getLogger(__name__)
    
    # Construct the Flowise API URL for creating tools
    url = f"{FLOWISE_API_ENDPOINT.rstrip('/')}/api/v1/tools"
    headers = {
        "Content-Type": "application/json",
    }
    if FLOWISE_API_KEY:
        headers["Authorization"] = f"Bearer {FLOWISE_API_KEY}"

    payload = {
        "name": name,
        "description": description,
    }
    
    if schema:
        payload["schema"] = schema
    if func:
        payload["func"] = func
    
    logger.debug(f"Creating tool at {url} with payload: {payload}")

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        logger.debug(f"Create tool response code: HTTP {response.status_code}")
        
        if response.status_code == 200:
            return response.text
        else:
            return json.dumps({"error": f"Failed to create tool: HTTP {response.status_code}", "response": response.text})
            
    except Exception as e:
        logger.error(f"Error creating tool: {e}")
        return json.dumps({"error": str(e)})


def list_flowise_assistants() -> str:
    """
    List all available assistants from the Flowise API.

    Returns:
        str: JSON response with list of assistants or error message.
    """
    logger = logging.getLogger(__name__)
    
    # Construct the Flowise API URL for listing assistants
    url = f"{FLOWISE_API_ENDPOINT.rstrip('/')}/api/v1/assistants"
    headers = {}
    if FLOWISE_API_KEY:
        headers["Authorization"] = f"Bearer {FLOWISE_API_KEY}"
    
    logger.debug(f"Listing assistants from {url}")

    try:
        response = requests.get(url, headers=headers, timeout=30)
        logger.debug(f"List assistants response code: HTTP {response.status_code}")
        
        if response.status_code == 200:
            return response.text
        else:
            return json.dumps({"error": f"Failed to list assistants: HTTP {response.status_code}", "response": response.text})
            
    except Exception as e:
        logger.error(f"Error listing assistants: {e}")
        return json.dumps({"error": str(e)})


def create_flowise_assistant(name: str, description: str, model: str = "gpt-4", instructions: str = "") -> str:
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
    logger = logging.getLogger(__name__)
    
    # Construct the Flowise API URL for creating assistants
    url = f"{FLOWISE_API_ENDPOINT.rstrip('/')}/api/v1/assistants"
    headers = {
        "Content-Type": "application/json",
    }
    if FLOWISE_API_KEY:
        headers["Authorization"] = f"Bearer {FLOWISE_API_KEY}"

    payload = {
        "details": {
            "name": name,
            "description": description,
            "model": model,
            "instructions": instructions,
            "temperature": 0.7,
            "top_p": 1.0,
            "tools": [],
            "tool_resources": {}
        }
    }
    
    logger.debug(f"Creating assistant at {url} with payload: {payload}")

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        logger.debug(f"Create assistant response code: HTTP {response.status_code}")
        
        if response.status_code == 200:
            return response.text
        else:
            return json.dumps({"error": f"Failed to create assistant: HTTP {response.status_code}", "response": response.text})
            
    except Exception as e:
        logger.error(f"Error creating assistant: {e}")
        return json.dumps({"error": str(e)})


# Document Store Management Functions
def list_flowise_document_stores() -> str:
    """
    List all document stores from the Flowise API.

    Returns:
        str: JSON response with list of document stores or error message.
    """
    logger = logging.getLogger(__name__)
    
    url = f"{FLOWISE_API_ENDPOINT.rstrip('/')}/api/v1/document-store/store"
    headers = {}
    if FLOWISE_API_KEY:
        headers["Authorization"] = f"Bearer {FLOWISE_API_KEY}"
    
    logger.debug(f"Listing document stores from {url}")

    try:
        response = requests.get(url, headers=headers, timeout=30)
        logger.debug(f"List document stores response code: HTTP {response.status_code}")
        
        if response.status_code == 200:
            return response.text
        else:
            return json.dumps({"error": f"Failed to list document stores: HTTP {response.status_code}", "response": response.text})
            
    except Exception as e:
        logger.error(f"Error listing document stores: {e}")
        return json.dumps({"error": str(e)})


def create_flowise_document_store(name: str, description: str = "", vector_store_config: str = "{}", embedding_config: str = "{}", record_manager_config: str = "{}") -> str:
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
    logger = logging.getLogger(__name__)
    
    url = f"{FLOWISE_API_ENDPOINT.rstrip('/')}/api/v1/document-store/store"
    headers = {
        "Content-Type": "application/json",
    }
    if FLOWISE_API_KEY:
        headers["Authorization"] = f"Bearer {FLOWISE_API_KEY}"

    try:
        vector_config = json.loads(vector_store_config) if isinstance(vector_store_config, str) else vector_store_config
        embedding_config_obj = json.loads(embedding_config) if isinstance(embedding_config, str) else embedding_config
        record_config = json.loads(record_manager_config) if isinstance(record_manager_config, str) else record_manager_config
    except json.JSONDecodeError:
        vector_config = {}
        embedding_config_obj = {}
        record_config = {}

    payload = {
        "name": name,
        "description": description,
        "vectorStoreConfig": json.dumps(vector_config) if isinstance(vector_config, dict) else vector_config,
        "embeddingConfig": json.dumps(embedding_config_obj) if isinstance(embedding_config_obj, dict) else embedding_config_obj,
        "recordManagerConfig": json.dumps(record_config) if isinstance(record_config, dict) else record_config
    }
    
    logger.debug(f"Creating document store at {url} with payload: {payload}")

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        logger.debug(f"Create document store response code: HTTP {response.status_code}")
        
        if response.status_code == 200:
            return response.text
        else:
            return json.dumps({"error": f"Failed to create document store: HTTP {response.status_code}", "response": response.text})
            
    except Exception as e:
        logger.error(f"Error creating document store: {e}")
        return json.dumps({"error": str(e)})


def get_flowise_document_store(store_id: str) -> str:
    """
    Get details of a specific document store.

    Args:
        store_id (str): The ID of the document store to retrieve.

    Returns:
        str: JSON response with document store details or error message.
    """
    logger = logging.getLogger(__name__)
    
    url = f"{FLOWISE_API_ENDPOINT.rstrip('/')}/api/v1/document-store/store/{store_id}"
    headers = {}
    if FLOWISE_API_KEY:
        headers["Authorization"] = f"Bearer {FLOWISE_API_KEY}"
    
    logger.debug(f"Getting document store {store_id} from {url}")

    try:
        response = requests.get(url, headers=headers, timeout=30)
        logger.debug(f"Get document store response code: HTTP {response.status_code}")
        
        if response.status_code == 200:
            return response.text
        else:
            return json.dumps({"error": f"Failed to get document store: HTTP {response.status_code}", "response": response.text})
            
    except Exception as e:
        logger.error(f"Error getting document store: {e}")
        return json.dumps({"error": str(e)})


def upsert_flowise_document(store_id: str, files: str, loader_config: str = "{}", splitter_config: str = "{}", embedding_config: str = "{}", vector_store_config: str = "{}", record_manager_config: str = "{}", metadata: str = "{}", replace_existing: bool = False) -> str:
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
    logger = logging.getLogger(__name__)
    
    url = f"{FLOWISE_API_ENDPOINT.rstrip('/')}/api/v1/document-store/upsert/{store_id}"
    headers = {
        "Content-Type": "application/json",
    }
    if FLOWISE_API_KEY:
        headers["Authorization"] = f"Bearer {FLOWISE_API_KEY}"

    try:
        files_obj = json.loads(files) if isinstance(files, str) else files
        loader_obj = json.loads(loader_config) if isinstance(loader_config, str) else loader_config
        splitter_obj = json.loads(splitter_config) if isinstance(splitter_config, str) else splitter_config
        embedding_obj = json.loads(embedding_config) if isinstance(embedding_config, str) else embedding_config
        vector_obj = json.loads(vector_store_config) if isinstance(vector_store_config, str) else vector_store_config
        record_obj = json.loads(record_manager_config) if isinstance(record_manager_config, str) else record_manager_config
        metadata_obj = json.loads(metadata) if isinstance(metadata, str) else metadata
    except json.JSONDecodeError:
        files_obj = {}
        loader_obj = {}
        splitter_obj = {}
        embedding_obj = {}
        vector_obj = {}
        record_obj = {}
        metadata_obj = {}

    payload = {
        "files": files_obj,
        "loader": loader_obj,
        "splitter": splitter_obj,
        "embedding": embedding_obj,
        "vectorStore": vector_obj,
        "recordManager": record_obj,
        "metadata": metadata_obj,
        "replaceExisting": replace_existing
    }
    
    logger.debug(f"Upserting document to {url} with payload: {payload}")

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        logger.debug(f"Upsert document response code: HTTP {response.status_code}")
        
        if response.status_code == 200:
            return response.text
        else:
            return json.dumps({"error": f"Failed to upsert document: HTTP {response.status_code}", "response": response.text})
            
    except Exception as e:
        logger.error(f"Error upserting document: {e}")
        return json.dumps({"error": str(e)})


def query_flowise_document_store(store_id: str, query: str) -> str:
    """
    Query a document store for relevant documents.

    Args:
        store_id (str): The ID of the document store to query.
        query (str): The search query.

    Returns:
        str: JSON response with query results or error message.
    """
    logger = logging.getLogger(__name__)
    
    url = f"{FLOWISE_API_ENDPOINT.rstrip('/')}/api/v1/document-store/vectorstore/query"
    headers = {
        "Content-Type": "application/json",
    }
    if FLOWISE_API_KEY:
        headers["Authorization"] = f"Bearer {FLOWISE_API_KEY}"

    payload = {
        "storeId": store_id,
        "query": query
    }
    
    logger.debug(f"Querying document store at {url} with payload: {payload}")

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        logger.debug(f"Query document store response code: HTTP {response.status_code}")
        
        if response.status_code == 200:
            return response.text
        else:
            return json.dumps({"error": f"Failed to query document store: HTTP {response.status_code}", "response": response.text})
            
    except Exception as e:
        logger.error(f"Error querying document store: {e}")
        return json.dumps({"error": str(e)})


def delete_flowise_document_store(store_id: str) -> str:
    """
    Delete a document store.

    Args:
        store_id (str): The ID of the document store to delete.

    Returns:
        str: JSON response confirming deletion or error message.
    """
    logger = logging.getLogger(__name__)
    
    url = f"{FLOWISE_API_ENDPOINT.rstrip('/')}/api/v1/document-store/store/{store_id}"
    headers = {}
    if FLOWISE_API_KEY:
        headers["Authorization"] = f"Bearer {FLOWISE_API_KEY}"
    
    logger.debug(f"Deleting document store {store_id} from {url}")

    try:
        response = requests.delete(url, headers=headers, timeout=30)
        logger.debug(f"Delete document store response code: HTTP {response.status_code}")
        
        if response.status_code == 200:
            return json.dumps({"success": True, "message": f"Document store {store_id} deleted successfully"})
        else:
            return json.dumps({"error": f"Failed to delete document store: HTTP {response.status_code}", "response": response.text})
            
    except Exception as e:
        logger.error(f"Error deleting document store: {e}")
        return json.dumps({"error": str(e)})


# Variable Management Functions
def list_flowise_variables() -> str:
    """
    List all variables from the Flowise API.

    Returns:
        str: JSON response with list of variables or error message.
    """
    logger = logging.getLogger(__name__)
    
    url = f"{FLOWISE_API_ENDPOINT.rstrip('/')}/api/v1/variables"
    headers = {}
    if FLOWISE_API_KEY:
        headers["Authorization"] = f"Bearer {FLOWISE_API_KEY}"
    
    logger.debug(f"Listing variables from {url}")

    try:
        response = requests.get(url, headers=headers, timeout=30)
        logger.debug(f"List variables response code: HTTP {response.status_code}")
        
        if response.status_code == 200:
            return response.text
        else:
            return json.dumps({"error": f"Failed to list variables: HTTP {response.status_code}", "response": response.text})
            
    except Exception as e:
        logger.error(f"Error listing variables: {e}")
        return json.dumps({"error": str(e)})


def create_flowise_variable(name: str, value: str = "", var_type: str = "string") -> str:
    """
    Create a new variable in Flowise.

    Args:
        name (str): The name of the new variable.
        value (str): The value of the variable.
        var_type (str): The type of the variable.

    Returns:
        str: JSON response with the created variable details or error message.
    """
    logger = logging.getLogger(__name__)
    
    url = f"{FLOWISE_API_ENDPOINT.rstrip('/')}/api/v1/variables"
    headers = {
        "Content-Type": "application/json",
    }
    if FLOWISE_API_KEY:
        headers["Authorization"] = f"Bearer {FLOWISE_API_KEY}"

    payload = {
        "name": name,
        "value": value,
        "type": var_type
    }
    
    logger.debug(f"Creating variable at {url} with payload: {payload}")

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        logger.debug(f"Create variable response code: HTTP {response.status_code}")
        
        if response.status_code == 200:
            return response.text
        else:
            return json.dumps({"error": f"Failed to create variable: HTTP {response.status_code}", "response": response.text})
            
    except Exception as e:
        logger.error(f"Error creating variable: {e}")
        return json.dumps({"error": str(e)})


def update_flowise_variable(var_id: str, name: str = None, value: str = None, var_type: str = None) -> str:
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
    logger = logging.getLogger(__name__)
    
    url = f"{FLOWISE_API_ENDPOINT.rstrip('/')}/api/v1/variables/{var_id}"
    headers = {
        "Content-Type": "application/json",
    }
    if FLOWISE_API_KEY:
        headers["Authorization"] = f"Bearer {FLOWISE_API_KEY}"

    payload = {}
    if name is not None:
        payload["name"] = name
    if value is not None:
        payload["value"] = value
    if var_type is not None:
        payload["type"] = var_type
    
    logger.debug(f"Updating variable {var_id} at {url} with payload: {payload}")

    try:
        response = requests.put(url, json=payload, headers=headers, timeout=30)
        logger.debug(f"Update variable response code: HTTP {response.status_code}")
        
        if response.status_code == 200:
            return response.text
        else:
            return json.dumps({"error": f"Failed to update variable: HTTP {response.status_code}", "response": response.text})
            
    except Exception as e:
        logger.error(f"Error updating variable: {e}")
        return json.dumps({"error": str(e)})


def delete_flowise_variable(var_id: str) -> str:
    """
    Delete a variable in Flowise.

    Args:
        var_id (str): The ID of the variable to delete.

    Returns:
        str: JSON response confirming deletion or error message.
    """
    logger = logging.getLogger(__name__)
    
    url = f"{FLOWISE_API_ENDPOINT.rstrip('/')}/api/v1/variables/{var_id}"
    headers = {}
    if FLOWISE_API_KEY:
        headers["Authorization"] = f"Bearer {FLOWISE_API_KEY}"
    
    logger.debug(f"Deleting variable {var_id} from {url}")

    try:
        response = requests.delete(url, headers=headers, timeout=30)
        logger.debug(f"Delete variable response code: HTTP {response.status_code}")
        
        if response.status_code == 200:
            return json.dumps({"success": True, "message": f"Variable {var_id} deleted successfully"})
        else:
            return json.dumps({"error": f"Failed to delete variable: HTTP {response.status_code}", "response": response.text})
            
    except Exception as e:
        logger.error(f"Error deleting variable: {e}")
        return json.dumps({"error": str(e)})


# Chat Message Management Functions
def list_flowise_chat_messages(chatflow_id: str, chat_type: str = "INTERNAL", order: str = "DESC", chat_id: str = None, memory_type: str = None, session_id: str = None, start_date: str = None, end_date: str = None, feedback: bool = None, feedback_type: str = None) -> str:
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
    logger = logging.getLogger(__name__)
    
    url = f"{FLOWISE_API_ENDPOINT.rstrip('/')}/api/v1/chatmessage/{chatflow_id}"
    headers = {}
    if FLOWISE_API_KEY:
        headers["Authorization"] = f"Bearer {FLOWISE_API_KEY}"
    
    params = {
        "chatType": chat_type,
        "order": order
    }
    
    if chat_id:
        params["chatId"] = chat_id
    if memory_type:
        params["memoryType"] = memory_type
    if session_id:
        params["sessionId"] = session_id
    if start_date:
        params["startDate"] = start_date
    if end_date:
        params["endDate"] = end_date
    if feedback is not None:
        params["feedback"] = feedback
    if feedback_type:
        params["feedbackType"] = feedback_type
    
    logger.debug(f"Listing chat messages for {chatflow_id} from {url} with params: {params}")

    try:
        response = requests.get(url, headers=headers, params=params, timeout=30)
        logger.debug(f"List chat messages response code: HTTP {response.status_code}")
        
        if response.status_code == 200:
            return response.text
        else:
            return json.dumps({"error": f"Failed to list chat messages: HTTP {response.status_code}", "response": response.text})
            
    except Exception as e:
        logger.error(f"Error listing chat messages: {e}")
        return json.dumps({"error": str(e)})


def delete_flowise_chat_messages(chatflow_id: str, chat_id: str = None, memory_type: str = None, session_id: str = None, chat_type: str = "INTERNAL", start_date: str = None, end_date: str = None, feedback_type: str = None, hard_delete: bool = False) -> str:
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
    logger = logging.getLogger(__name__)
    
    url = f"{FLOWISE_API_ENDPOINT.rstrip('/')}/api/v1/chatmessage/{chatflow_id}"
    headers = {}
    if FLOWISE_API_KEY:
        headers["Authorization"] = f"Bearer {FLOWISE_API_KEY}"
    
    params = {
        "chatType": chat_type,
        "hardDelete": hard_delete
    }
    
    if chat_id:
        params["chatId"] = chat_id
    if memory_type:
        params["memoryType"] = memory_type
    if session_id:
        params["sessionId"] = session_id
    if start_date:
        params["startDate"] = start_date
    if end_date:
        params["endDate"] = end_date
    if feedback_type:
        params["feedbackType"] = feedback_type
    
    logger.debug(f"Deleting chat messages for {chatflow_id} from {url} with params: {params}")

    try:
        response = requests.delete(url, headers=headers, params=params, timeout=30)
        logger.debug(f"Delete chat messages response code: HTTP {response.status_code}")
        
        if response.status_code == 200:
            return json.dumps({"success": True, "message": f"Chat messages for {chatflow_id} deleted successfully"})
        else:
            return json.dumps({"error": f"Failed to delete chat messages: HTTP {response.status_code}", "response": response.text})
            
    except Exception as e:
        logger.error(f"Error deleting chat messages: {e}")
        return json.dumps({"error": str(e)})
