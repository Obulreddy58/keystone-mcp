# Keystone MCP

AI integration layer for the Keystone IDP using the [Model Context Protocol (MCP)](https://modelcontextprotocol.io/). Enables AI agents (Claude, OpenAI) to interact with the platform via natural language.

## What It Does

Instead of navigating to the portal and filling forms, developers can simply ask:

> "Show me all deployed resources for the data-engineering team"

The AI agent calls MCP tools that hit the Keystone API and returns the answer.

## Tools (10)

| Tool | Description |
|------|-------------|
| `list_services` | Show all 22 infrastructure services in the catalog |
| `get_platform_stats` | Dashboard stats — total, deployed, failed, by team/type |
| `list_requests` | Filter requests by status, type, team, environment, search |
| `get_request_details` | Full request detail with deployment outputs and timeline |
| `list_team_accounts` | All AWS accounts with statuses |
| `get_team_account` | Single team account details |
| `get_request_timeline` | Event-by-event lifecycle for a request |
| `list_eks_clusters` | EKS clusters with upgrade eligibility |
| `get_account_stats` | Account stats by status/business unit |
| `lookup_team` | Quick team → AWS account/GitHub mapping |

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure in VS Code
Add to `.vscode/mcp.json`:
```json
{
  "servers": {
    "keystone-idp": {
      "type": "stdio",
      "command": "python",
      "args": ["keystone_mcp.py"]
    }
  }
}
```

### 3. Use in Copilot Chat
1. Open VS Code → Command Palette → **MCP: List Servers** → Start `keystone-idp`
2. Switch to **Agent** mode in Copilot Chat
3. Ask: "How many requests are deployed?" or "Show me INFRA-2070 details"

## Test

```bash
python test_mcp.py
```

Runs 10 tests against the live Keystone API (must be running on `localhost:8080`).

## Related Repos

| Repo | Description |
|------|-------------|
| [keystone-platform](https://github.com/Obulreddy58/keystone-platform) | The API that MCP tools call |
| [keystone-docs](https://github.com/Obulreddy58/keystone-docs) | Platform documentation |
