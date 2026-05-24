# Bitbucket MCP Server

MCP server for retrieving data from Bitbucket Server.

## Installation

```bash
pip install -e .
```

## Configuration

The server requires the following environment variables to be set:

- `BITBUCKET_URL`: The base URL of your Bitbucket Server instance (e.g., `https://bitbucket.example.com`).
- `BITBUCKET_TOKEN`: A personal access token (HTTP access token) with permissions to read projects and repositories.
- `JIRA_BASE_URL` (optional): The base URL of your Jira instance (e.g., `https://jira.example.com`), used for dynamically rendering Jira links in PR comments.

### Usage with Claude Desktop

Add the following to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "bitbucket": {
      "command": "uv",
      "args": [
        "--directory",
        "/path/to/bitbucket-mcp",
        "run",
        "bitbucket-mcp"
      ],
      "env": {
        "BITBUCKET_URL": "https://your-bitbucket-instance.com",
        "BITBUCKET_TOKEN": "your-personal-access-token",
        "JIRA_BASE_URL": "https://your-jira-instance.com"
      }
    }
  }
}
```
