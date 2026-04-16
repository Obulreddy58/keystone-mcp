"""Quick smoke test for the Keystone MCP server."""
import json
import keystone_mcp

print("=== Test 1: list_services ===")
result = keystone_mcp.list_services()
count = result.count("**")
print(f"  Found {count // 2} services in catalog")

print("\n=== Test 2: get_platform_stats ===")
stats = keystone_mcp.get_platform_stats()
print(f"  Total requests: {stats['total_requests']}")
print(f"  Deployed: {stats['deployed']}")
print(f"  By type: {len(stats['by_type'])} types")
print(f"  By team: {len(stats['by_team'])} teams")

print("\n=== Test 3: list_requests (limit=5) ===")
reqs = keystone_mcp.list_requests(limit=5)
for r in reqs:
    print(f"  {r['jira_ticket_key']} | {r['request_type']:20s} | {r['status']:15s} | {r['team_name']}")

print("\n=== Test 4: get_request_details INFRA-2070 (Iceberg) ===")
detail = keystone_mcp.get_request_details("INFRA-2070")
print(f"  Type: {detail['request_type']}")
print(f"  Status: {detail['status']}")
print(f"  Team: {detail['team_name']}")
print(f"  Resource: {detail['resource_name']}")
outputs = detail.get("deployment_outputs") or {}
print(f"  Outputs: {json.dumps(outputs, indent=4)}")
events = detail.get("events") or []
print(f"  Events: {len(events)} timeline entries")

print("\n=== Test 5: list_team_accounts ===")
accounts = keystone_mcp.list_team_accounts()
for a in accounts:
    print(f"  {a['team_name']:25s} | {a['account_id']:12s} | {a['status']}")

print("\n=== Test 6: list_eks_clusters ===")
clusters = keystone_mcp.list_eks_clusters()
for c in clusters:
    print(f"  {c['jira_ticket_key']} | {c['cluster_name']:20s} | v{c['current_version']} | upgrade_available={c['upgrade_available']}")

print("\n=== Test 7: Filter — data-engineering team only ===")
de_reqs = keystone_mcp.list_requests(team="data-engineering")
print(f"  Found {len(de_reqs)} requests for data-engineering")

print("\n=== Test 8: Filter — failed requests ===")
failed = keystone_mcp.list_requests(status="FAILED")
print(f"  Found {len(failed)} failed requests")

print("\n=== Test 9: lookup_team ===")
team = keystone_mcp.lookup_team("data-engineering")
print(f"  Account: {team['account_id']}")
print(f"  GitHub: {team['github_group']}/{team['github_repo']}")

print("\n=== Test 10: get_account_stats ===")
astats = keystone_mcp.get_account_stats()
print(f"  Total accounts: {astats['total_accounts']}")
print(f"  Active: {astats['active']}")

print("\n" + "=" * 50)
print("ALL 10 TESTS PASSED")
