"""
Keystone IDP — MCP Server
Exposes the Keystone self-service platform as MCP tools
so AI agents can provision infrastructure via natural language.
"""

import httpx
from mcp.server.fastmcp import FastMCP

KEYSTONE_API = "http://localhost:8080"

mcp = FastMCP(
    "Keystone IDP",
    instructions=(
        "You are an infrastructure assistant for the Keystone Internal Developer Platform. "
        "Use these tools to help developers provision AWS infrastructure, check request status, "
        "and manage their team resources. Always confirm destructive actions before proceeding."
    ),
)

# ── Shared HTTP client ───────────────────────────────────────────────────────

def _client() -> httpx.Client:
    return httpx.Client(base_url=KEYSTONE_API, timeout=10)


# ═══════════════════════════════════════════════════════════════════════════════
# TOOL 1 — List Service Catalog
# ═══════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def list_services() -> str:
    """List all 22 infrastructure services available in the Keystone platform.
    Returns service names, types, and categories (compute, data, networking, etc.)."""

    services = {
        "compute": [
            {"name": "EKS Cluster", "type": "eks-cluster", "desc": "Managed Kubernetes cluster with Karpenter, ArgoCD, ALB controller"},
            {"name": "ECS Fargate", "type": "ecs-service", "desc": "Serverless container service with ALB and auto-scaling"},
            {"name": "Lambda Function", "type": "lambda", "desc": "Serverless function with API Gateway, VPC, and event triggers"},
        ],
        "data_storage": [
            {"name": "RDS Database", "type": "rds-database", "desc": "PostgreSQL/MySQL with Multi-AZ, encryption, automated backups"},
            {"name": "DocumentDB", "type": "documentdb-database", "desc": "MongoDB-compatible document database cluster"},
            {"name": "DynamoDB", "type": "dynamodb", "desc": "Serverless NoSQL with auto-scaling and global tables"},
            {"name": "S3 Bucket", "type": "s3-bucket", "desc": "Object storage with encryption, versioning, lifecycle policies"},
            {"name": "ElastiCache Redis", "type": "redis", "desc": "In-memory cache/store with cluster mode and encryption"},
            {"name": "MSK (Kafka)", "type": "msk", "desc": "Managed Kafka cluster for event streaming"},
            {"name": "Iceberg Data Lake", "type": "iceberg-table", "desc": "Apache Iceberg table on Glue with S3 storage"},
            {"name": "Vector Store", "type": "vector-store", "desc": "pgvector or OpenSearch for AI/ML vector embeddings"},
            {"name": "Lake Formation", "type": "lake-formation", "desc": "Data governance with LF-tags and location registration"},
            {"name": "Data Access Provisioning", "type": "data-access", "desc": "IAM roles for least-privilege data access"},
            {"name": "Data Classification", "type": "data-classification", "desc": "Macie-based PII/sensitive data scanning"},
            {"name": "Cross-Account Sharing", "type": "cross-account-share", "desc": "RAM + KMS grants for cross-account data sharing"},
        ],
        "networking": [
            {"name": "VPC Network", "type": "vpc", "desc": "VPC with public/private subnets, NAT, flow logs"},
            {"name": "Route53 DNS", "type": "route53", "desc": "DNS hosted zones with health checks and failover"},
        ],
        "onboarding": [
            {"name": "AWS Account Vending", "type": "aws-account", "desc": "New AWS account with SSO, OIDC, and Terraform state"},
            {"name": "SRE Onboarding", "type": "sre-onboarding", "desc": "Observability stack — DataDog, PagerDuty, SLOs"},
            {"name": "ArgoCD Onboarding", "type": "argocd-onboarding", "desc": "GitOps setup with ApplicationSets and Helm"},
        ],
        "operations": [
            {"name": "XCR Onboarding", "type": "xcr-onboarding", "desc": "Cross-region container registry replication"},
            {"name": "EKS Upgrade", "type": "eks-upgrade", "desc": "Managed EKS version upgrade with addon compatibility"},
        ],
    }

    lines = ["# Keystone Service Catalog (22 services)\n"]
    for category, items in services.items():
        lines.append(f"\n## {category.replace('_', ' ').title()} ({len(items)})")
        for s in items:
            lines.append(f"  - **{s['name']}** (`{s['type']}`) — {s['desc']}")
    return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════════════════════
# TOOL 2 — Get Platform Statistics
# ═══════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def get_platform_stats() -> dict:
    """Get dashboard statistics — total requests, deployed, pending, failed,
    breakdown by type, team, and environment."""
    with _client() as c:
        r = c.get("/api/stats")
        r.raise_for_status()
        return r.json()


# ═══════════════════════════════════════════════════════════════════════════════
# TOOL 3 — List Infrastructure Requests
# ═══════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def list_requests(
    status: str = "",
    request_type: str = "",
    team: str = "",
    environment: str = "",
    search: str = "",
    limit: int = 20,
) -> dict:
    """List infrastructure requests with optional filters.

    Args:
        status: Filter by status (PENDING, DEPLOYED, FAILED, PROVISIONING, etc.)
        request_type: Filter by service type (e.g. 'rds-database', 'eks-cluster')
        team: Filter by team name (e.g. 'data-engineering', 'payments')
        environment: Filter by environment (dev, staging, prod)
        search: Free-text search across ticket key, resource name, team
        limit: Max results to return (default 20)
    """
    params = {"limit": limit}
    if status:
        params["status"] = status
    if request_type:
        params["request_type"] = request_type
    if team:
        params["team"] = team
    if environment:
        params["environment"] = environment
    if search:
        params["search"] = search

    with _client() as c:
        r = c.get("/api/requests", params=params)
        r.raise_for_status()
        return r.json()


# ═══════════════════════════════════════════════════════════════════════════════
# TOOL 4 — Get Request Details
# ═══════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def get_request_details(jira_key: str) -> dict:
    """Get full details of an infrastructure request by Jira ticket key.
    Includes request configuration, deployment outputs, PR info, and full timeline.

    Args:
        jira_key: The Jira ticket key (e.g. 'INFRA-1001', 'INFRA-2070')
    """
    with _client() as c:
        r = c.get(f"/api/requests/{jira_key}")
        r.raise_for_status()
        return r.json()


# ═══════════════════════════════════════════════════════════════════════════════
# TOOL 5 — List Team Accounts
# ═══════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def list_team_accounts(status: str = "", search: str = "") -> dict:
    """List all team AWS accounts (account vending).

    Args:
        status: Filter by status (ACTIVE, PENDING_APPROVAL, PROVISIONING, etc.)
        search: Search by team name or account ID
    """
    params = {}
    if status:
        params["status"] = status
    if search:
        params["search"] = search

    with _client() as c:
        r = c.get("/api/accounts", params=params)
        r.raise_for_status()
        return r.json()


# ═══════════════════════════════════════════════════════════════════════════════
# TOOL 6 — Get Team Account Details
# ═══════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def get_team_account(team_name: str) -> dict:
    """Get full details of a team's AWS account including provisioning outputs.

    Args:
        team_name: The team name (e.g. 'data-engineering', 'payments')
    """
    with _client() as c:
        r = c.get(f"/api/accounts/{team_name}")
        r.raise_for_status()
        return r.json()


# ═══════════════════════════════════════════════════════════════════════════════
# TOOL 7 — Get Request Timeline
# ═══════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def get_request_timeline(jira_key: str) -> dict:
    """Get the complete timeline of events for an infrastructure request.
    Shows creation, PR, security scans, plan, approval, deployment stages.

    Args:
        jira_key: The Jira ticket key (e.g. 'INFRA-1001')
    """
    with _client() as c:
        r = c.get(f"/api/requests/{jira_key}/events")
        r.raise_for_status()
        return r.json()


# ═══════════════════════════════════════════════════════════════════════════════
# TOOL 8 — List EKS Clusters (Upgrades)
# ═══════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def list_eks_clusters() -> dict:
    """List all deployed EKS clusters with their current versions
    and upgrade eligibility. Shows addon compatibility matrix."""
    with _client() as c:
        r = c.get("/api/upgrades/clusters")
        r.raise_for_status()
        return r.json()


# ═══════════════════════════════════════════════════════════════════════════════
# TOOL 9 — Get Account Stats
# ═══════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def get_account_stats() -> dict:
    """Get account statistics — breakdown by status, business unit, and environment."""
    with _client() as c:
        r = c.get("/api/accounts/stats")
        r.raise_for_status()
        return r.json()


# ═══════════════════════════════════════════════════════════════════════════════
# TOOL 10 — Lookup Team Info
# ═══════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def lookup_team(team_name: str) -> dict:
    """Quick lookup of a team's AWS account ID, GitHub group, repo, and OIDC role.

    Args:
        team_name: The team name (e.g. 'platform-engineering')
    """
    with _client() as c:
        r = c.get(f"/api/accounts/lookup/{team_name}")
        r.raise_for_status()
        return r.json()


# ═══════════════════════════════════════════════════════════════════════════════
# Entry point
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    mcp.run(transport="stdio")
