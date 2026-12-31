# VS Code MCP integration

Start PostgreSQL, apply migrations, run the API, and run the MCP Gateway. The MCP endpoint is `http://localhost:8001/mcp`.

1. Open the Agent Platform portal at `http://localhost:5173`.
2. Create a local account or sign in.
3. Open **API keys**, create a key, and copy it immediately. The raw key is displayed once.
4. Add this MCP server to the VS Code user MCP configuration (`mcp.json`):

```json
{
  "servers": {
    "agent-platform": {
      "type": "http",
      "url": "http://localhost:8001/mcp",
      "headers": {
        "Authorization": "Bearer ${input:agentPlatformToken}"
      }
    }
  },
  "inputs": [
    {
      "id": "agentPlatformToken",
      "type": "promptString",
      "description": "Agent Platform personal API key",
      "password": true
    }
  ]
}
```

5. When VS Code prompts for the input, paste the API key. Do not place the raw key directly in a checked-in JSON file.
6. Use the `list_agents` MCP tool. The current demo gateway returns a static Code Review Agent catalogue entry; agent execution is not implemented in this increment.
7. Revoke the credential from the portal when it is no longer needed.

The gateway delegates API-key validation to the API using the private `INTERNAL_SERVICE_SECRET`. Keep this secret only in server-side environment configuration.
