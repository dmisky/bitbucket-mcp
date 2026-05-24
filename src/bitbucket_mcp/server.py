import os
import sys
import json
import jsonschema
from mcp.server.fastmcp import FastMCP
from bitbucket_mcp.client import BitbucketClient
from bitbucket_mcp.template_manager import TemplateManager

# Initialize FastMCP server
mcp = FastMCP("bitbucket-mcp")

# Initialize template manager
template_manager = TemplateManager()

def get_client() -> BitbucketClient:
    url = os.environ.get("BITBUCKET_URL")
    token = os.environ.get("BITBUCKET_TOKEN")
    
    if not url or not token:
        raise ValueError("BITBUCKET_URL and BITBUCKET_TOKEN environment variables must be set")
        
    return BitbucketClient(url, token)

# Dynamically register template tools
for template_def in template_manager.get_templates():
    template_name = template_def["name"]
    description = template_def.get("description", f"Add a {template_name} comment to a PR.")
    schema_str = json.dumps(template_def.get("schema", {}), indent=2)
    
    def make_tool_fn(t_name, t_desc, t_schema):
        async def dynamic_tool(project_key: str, repo_slug: str, pr_id: int, data: dict) -> str:
            client = get_client()
            try:
                rendered = template_manager.render_template(t_name, data)
                await client.add_pr_comment(project_key, repo_slug, pr_id, rendered)
                return f"Successfully added {t_name} comment to PR {pr_id}."
            except jsonschema.ValidationError as e:
                return f"Error: Invalid data format for '{t_name}' template.\n{str(e)}"
            except Exception as e:
                return f"Error adding comment: {str(e)}"
        
        dynamic_tool.__name__ = f"add_{t_name}_comment"
        dynamic_tool.__doc__ = f"{t_desc}\n\nArgs:\n    project_key: The project key\n    repo_slug: The repository slug\n    pr_id: The Pull Request ID\n    data: The JSON data required by the template schema. Expected schema:\n    {t_schema}"
        return dynamic_tool
        
    mcp.tool()(make_tool_fn(template_name, description, schema_str))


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
async def get_pr(project_key: str, repo_slug: str, pr_id: int) -> dict:
    """
    Get full details of a specific pull request.
    
    Args:
        project_key: The project key
        repo_slug: The repository slug
        pr_id: The Pull Request ID
    """
    client = get_client()
    try:
        pr = await client.get_pr(project_key, repo_slug, pr_id)
        return pr
    except Exception as e:
        return {"error": f"Error getting PR details: {str(e)}"}

def main():
    mcp.run()

if __name__ == "__main__":
    main()
