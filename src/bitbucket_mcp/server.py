import os
import sys
from mcp.server.fastmcp import FastMCP
from bitbucket_mcp.client import BitbucketClient

# Initialize FastMCP server
mcp = FastMCP("bitbucket-mcp")

def get_client() -> BitbucketClient:
    url = os.environ.get("BITBUCKET_URL")
    token = os.environ.get("BITBUCKET_TOKEN")
    
    if not url or not token:
        raise ValueError("BITBUCKET_URL and BITBUCKET_TOKEN environment variables must be set")
        
    return BitbucketClient(url, token)

@mcp.tool()
async def list_prs(project_key: str, repo_slug: str, limit: int = 25) -> str:
    """
    List open pull requests for a repository.
    
    Args:
        project_key: The project key (e.g. 'PROJ')
        repo_slug: The repository slug (e.g. 'my-repo')
        limit: Max number of PRs to return
    """
    client = get_client()
    try:
        prs = await client.list_prs(project_key, repo_slug, limit)
        # Format as Markdown list
        if not prs:
            return "No open PRs found."
            
        output = [f"Open PRs for {project_key}/{repo_slug}:"]
        for pr in prs:
            title = pr.get("title", "No Title")
            pr_id = pr.get("id", "Unknown ID")
            author = pr.get("author", {}).get("user", {}).get("displayName", "Unknown Author")
            link =  pr.get("links", {}).get("self", [{}])[0].get("href", "")
            
            output.append(f"- [DEBUG: ID {pr_id}] {title} by {author} ({link})")
            
        return "\n".join(output)
    except Exception as e:
        return f"Error listing PRs: {str(e)}"

@mcp.tool()
async def get_pr_diff(project_key: str, repo_slug: str, pr_id: int) -> str:
    """
    Get the diff of a specific pull request.
    
    Args:
        project_key: The project key
        repo_slug: The repository slug
        pr_id: The Pull Request ID
    """
    client = get_client()
    try:
        diff = await client.get_pr_diff(project_key, repo_slug, pr_id)
        return diff
    except Exception as e:
        return f"Error getting PR diff: {str(e)}"

@mcp.tool()
async def get_pr_title(project_key: str, repo_slug: str, pr_id: int) -> str:
    """
    Get the title of a specific pull request.
    
    Args:
        project_key: The project key
        repo_slug: The repository slug
        pr_id: The Pull Request ID
    """
    client = get_client()
    try:
        pr = await client.get_pr(project_key, repo_slug, pr_id)
        title = pr.get("title", "")
        if not title:
            return "No title provided for this PR."
        return title
    except Exception as e:
        return f"Error getting PR title: {str(e)}"

def main():
    mcp.run()

if __name__ == "__main__":
    main()
