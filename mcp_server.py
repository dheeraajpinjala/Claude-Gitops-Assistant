#!/usr/bin/env python3
"""
Claude GitOps Assistant MCP Server
Bridges MCP protocol to your existing FastAPI GitOps tools
"""

import asyncio
import json
import sys
import os
import logging
import requests
from typing import Dict, List, Any, Optional

# Configure logging to stderr so it doesn't interfere with MCP communication
logging.basicConfig(
    level=logging.INFO, 
    stream=sys.stderr,
    format='%(asctime)s [%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)

class GitOpsMCPServer:
    def __init__(self, api_base_url: str = "http://localhost:8000", manifest_path: str = "tool_manifest.json"):
        self.api_base_url = api_base_url
        self.manifest_path = manifest_path
        self.tools: List[Dict[str, Any]] = []
        
    def load_tools_manifest(self):
        """Load tools from manifest file"""
        try:
            # Get the directory where this script is located
            script_dir = os.path.dirname(os.path.abspath(__file__))
            full_manifest_path = os.path.join(script_dir, self.manifest_path)
            
            logger.info(f"Looking for manifest at: {full_manifest_path}")
            
            if os.path.exists(full_manifest_path):
                with open(full_manifest_path, 'r', encoding='utf-8') as f:
                    manifest_tools = json.load(f)
                    
                # Convert manifest format to MCP tools format
                self.tools = []
                for tool in manifest_tools:
                    mcp_tool = self.convert_manifest_to_mcp_tool(tool)
                    self.tools.append(mcp_tool)
                    
                logger.info(f"Loaded {len(self.tools)} tools from manifest")
            else:
                logger.warning(f"Manifest file not found: {full_manifest_path}")
                # Fallback to hardcoded tools
                self.tools = self.get_fallback_tools()
                
        except Exception as e:
            logger.error(f"Error loading tools manifest: {e}")
            self.tools = self.get_fallback_tools()
            
    def convert_manifest_to_mcp_tool(self, manifest_tool: Dict[str, Any]) -> Dict[str, Any]:
        """Convert manifest tool format to MCP tool format"""
        tool_name = manifest_tool["tool_name"]
        description = manifest_tool["description"]
        args_schema = manifest_tool.get("args_schema", {})
        
        # Convert args_schema to proper JSON schema
        properties = {}
        required = []
        
        for arg_name, arg_type in args_schema.items():
            if arg_type == "str":
                properties[arg_name] = {"type": "string"}
            elif arg_type == "bool":
                properties[arg_name] = {"type": "boolean"}
            elif arg_type == "int":
                properties[arg_name] = {"type": "integer"}
            else:
                properties[arg_name] = {"type": "string"}  # Default to string
                
            # Add descriptions based on tool name and argument
            if arg_name == "repo_name":
                properties[arg_name]["description"] = "Name of the GitHub repository"
            elif arg_name == "repo_url":
                properties[arg_name]["description"] = "GitHub repository URL (https://github.com/username/repo.git)"
            elif arg_name == "local_path":
                properties[arg_name]["description"] = "Local file/directory path (default: current directory)"
            elif arg_name == "commit_message":
                properties[arg_name]["description"] = "Git commit message"
            elif arg_name == "description":
                properties[arg_name]["description"] = "Repository description"
            elif arg_name == "private":
                properties[arg_name]["description"] = "Whether the repository should be private"
            else:
                properties[arg_name]["description"] = f"Parameter for {tool_name}"
                
            # Mark required fields based on common patterns
            if arg_name in ["repo_name", "repo_url"] or (tool_name == "push_code" and arg_name == "repo_url"):
                required.append(arg_name)
        
        return {
            "name": f"gitops_{tool_name}",  # CHANGED: Use underscore instead of colon
            "description": description,
            "inputSchema": {
                "type": "object",
                "properties": properties,
                "required": required
            }
        }
        
    def get_fallback_tools(self) -> List[Dict[str, Any]]:
        """Fallback tools if manifest can't be loaded"""
        return [
            {
                "name": "gitops_create_repo",  # CHANGED: Use underscore instead of colon
                "description": "Creates a new GitHub repository",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "repo_name": {"type": "string", "description": "Name of the repository"},
                        "private": {"type": "boolean", "description": "Whether the repository should be private"},
                        "description": {"type": "string", "description": "Repository description"}
                    },
                    "required": ["repo_name"]
                }
            },
            {
                "name": "gitops_push_code",  # CHANGED: Use underscore instead of colon
                "description": "Push local code to an existing GitHub repository",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "repo_url": {"type": "string", "description": "GitHub repository URL"},
                        "commit_message": {"type": "string", "description": "Commit message"},
                        "local_path": {"type": "string", "description": "Local path to push (default: current directory)"}
                    },
                    "required": ["repo_url"]
                }
            },
            {
                "name": "gitops_create_and_push_repo",  # CHANGED: Use underscore instead of colon
                "description": "Create a new GitHub repository and push local code to it",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "repo_name": {"type": "string", "description": "Name of the repository"},
                        "description": {"type": "string", "description": "Repository description"},
                        "private": {"type": "boolean", "description": "Whether the repository should be private"},
                        "local_path": {"type": "string", "description": "Local path to push (default: current directory)"}
                    },
                    "required": ["repo_name"]
                }
            }
        ]

    def handle_message(self, message: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Handle incoming MCP messages"""
        try:
            method = message.get("method")
            params = message.get("params", {})
            message_id = message.get("id")

            logger.info(f"Handling method: {method} with id: {message_id}")

            # Handle notifications (no response needed)
            if message_id is None:
                logger.info(f"Notification received: {method}")
                return None

            if method == "initialize":
                return {
                    "jsonrpc": "2.0",
                    "id": message_id,
                    "result": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {
                            "tools": {}
                        },
                        "serverInfo": {
                            "name": "claude-gitops-assistant",
                            "version": "1.0.0"
                        }
                    }
                }

            elif method == "tools/list":
                return {
                    "jsonrpc": "2.0",
                    "id": message_id,
                    "result": {
                        "tools": self.tools
                    }
                }

            elif method == "tools/call":
                tool_name = params.get("name")
                arguments = params.get("arguments", {})
                
                logger.info(f"Calling tool: {tool_name} with args: {arguments}")
                
                # Check if tool exists
                tool_names = [tool["name"] for tool in self.tools]
                if tool_name not in tool_names:
                    return {
                        "jsonrpc": "2.0",
                        "id": message_id,
                        "error": {
                            "code": -32601,
                            "message": f"Unknown tool: {tool_name}. Available tools: {', '.join(tool_names)}"
                        }
                    }
                
                # EXTRACT THE ACTUAL TOOL NAME (remove gitops_ prefix)
                actual_tool_name = tool_name.replace("gitops_", "") if tool_name.startswith("gitops_") else tool_name
                
                # Call the FastAPI endpoint
                result = self.call_gitops_api_sync(actual_tool_name, arguments)
                
                return {
                    "jsonrpc": "2.0",
                    "id": message_id,
                    "result": {
                        "content": [
                            {
                                "type": "text",
                                "text": result
                            }
                        ]
                    }
                }

            else:
                return {
                    "jsonrpc": "2.0",
                    "id": message_id,
                    "error": {
                        "code": -32601,
                        "message": f"Unknown method: {method}"
                    }
                }

        except Exception as e:
            logger.error(f"Error handling message: {e}")
            if message_id is not None:
                return {
                    "jsonrpc": "2.0",
                    "id": message_id,
                    "error": {
                        "code": -32603,
                        "message": f"Internal error: {str(e)}"
                    }
                }
            return None

    def call_gitops_api_sync(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        """Call your FastAPI GitOps API using requests (synchronous)"""
        try:
            import requests
            
            url = f"{self.api_base_url}/run_tool"
            payload = {
                "tool_name": tool_name,
                "args": arguments
            }
            
            logger.info(f"Calling API: {url} with payload: {payload}")
            
            response = requests.post(url, json=payload, timeout=30)
            response_data = response.json()
            
            logger.info(f"API response status: {response.status_code}")
            logger.info(f"API response: {response_data}")
            
            if response.status_code == 200:
                if response_data.get("status") == "success":
                    output = response_data.get("output", {})
                    if isinstance(output, dict):
                        if output.get("status") == "success":
                            message = output.get("message", "Operation completed successfully")
                            repo_url = output.get("repo_url", "")
                            if repo_url:
                                return f"✅ {message}\n🔗 Repository: {repo_url}"
                            else:
                                return f"✅ {message}"
                        else:
                            error_msg = output.get("message", "Unknown error occurred")
                            details = output.get("details", "")
                            return f"❌ Error: {error_msg}\n📝 Details: {details}"
                    else:
                        return f"✅ {str(output)}"
                else:
                    error_msg = response_data.get("message", "Unknown error")
                    trace = response_data.get("trace", "")
                    return f"❌ API Error: {error_msg}\n📝 Trace: {trace}"
            else:
                return f"❌ HTTP Error {response.status_code}: {response_data}"
                    
        except requests.exceptions.ConnectionError as e:
            return f"❌ Connection Error: Could not connect to GitOps API at {self.api_base_url}. Make sure your FastAPI server is running.\nError: {str(e)}"
        except Exception as e:
            logger.error(f"API call failed: {e}")
            return f"❌ API call failed: {str(e)}"

def main():
    """Main server loop"""
    logger.info("Claude GitOps MCP Server starting...")
    
    try:
        # Initialize server
        server = GitOpsMCPServer()
        server.load_tools_manifest()
        
        logger.info(f"API Base URL: {server.api_base_url}")
        logger.info(f"Loaded {len(server.tools)} tools")
        
        # Main message processing loop
        while True:
            try:
                # Read message from stdin
                line = sys.stdin.readline()
                if not line:
                    break
                    
                line = line.strip()
                if not line:
                    continue
                
                try:
                    message = json.loads(line)
                    logger.info(f"Received message: {message.get('method', 'unknown')}")
                    
                    response = server.handle_message(message)
                    
                    # Only send response if one is expected (not for notifications)
                    if response is not None:
                        print(json.dumps(response), flush=True)
                        logger.info(f"Sent response for: {message.get('method', 'unknown')}")
                    else:
                        logger.info(f"No response needed for: {message.get('method', 'unknown')}")
                    
                except json.JSONDecodeError as e:
                    logger.error(f"Invalid JSON received: {e}")
                    continue
                    
            except EOFError:
                logger.info("EOF received, shutting down")
                break
            except KeyboardInterrupt:
                logger.info("Keyboard interrupt, shutting down")
                break
                
    except Exception as e:
        logger.error(f"Server error: {e}")
        sys.exit(1)
    
    logger.info("Server shutdown complete")

if __name__ == "__main__":
    main()