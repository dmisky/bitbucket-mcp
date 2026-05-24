import httpx
from typing import List, Dict, Any

class BitbucketClient:
    def __init__(self, base_url: str, token: str):
        self.base_url = base_url.rstrip('/')
        self.token = token
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/json"
        }

    async def list_prs(self, project_key: str, repo_slug: str, limit: int = 25) -> List[Dict[str, Any]]:
        """
        List open PRs for a repo.
        Docs: https://docs.atlassian.com/bitbucket-server/rest/7.21.0/bitbucket-rest.html#idp238
        Path: /rest/api/1.0/projects/{projectKey}/repos/{repositorySlug}/pull-requests
        """
        url = f"{self.base_url}/rest/api/1.0/projects/{project_key}/repos/{repo_slug}/pull-requests"
        params = {"limit": limit, "state": "OPEN"}
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            data = response.json()
            return data.get("values", [])

    async def get_pr_diff(self, project_key: str, repo_slug: str, pr_id: int) -> str:
        """
        Get the diff for a PR and format it as a unified diff.
        """
        url = f"{self.base_url}/rest/api/1.0/projects/{project_key}/repos/{repo_slug}/pull-requests/{pr_id}/diff"
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=self.headers)
            response.raise_for_status()
            data = response.json()
            
            # Bitbucket Server Diff JSON structure parsing
            # Top level: "diffs" array of file changes
            diff_output = []
            
            diffs = data.get("diffs", [])
            for file_diff in diffs:
                source = file_diff.get("source", {})
                destination = file_diff.get("destination", {})
                
                src_path = source.get("toString", "dev/null") if source else "dev/null"
                dst_path = destination.get("toString", "dev/null") if destination else "dev/null"
                
                diff_output.append(f"diff --git a/{src_path} b/{dst_path}")
                if src_path != "dev/null":
                    diff_output.append(f"--- a/{src_path}")
                if dst_path != "dev/null":
                    diff_output.append(f"+++ b/{dst_path}")
                
                for hunk in file_diff.get("hunks", []):
                    # Hunk header (approximate context if not provided)
                    # Bitbucket doesn't always provide the exact @@ header in the JSON, but provides segments
                    # We can construct it if we tracked line numbers, but for LLM, just the content is often enough.
                    # However, let's try to reconstruct if possible or just dump lines.
                    
                    for segment in hunk.get("segments", []):
                        # type: CONTEXT, ADDED, REMOVED
                        seg_type = segment.get("type")
                        for line in segment.get("lines", []):
                            line_content = line.get("line", "")
                            if seg_type == "CONTEXT":
                                diff_output.append(f" {line_content}")
                            elif seg_type == "ADDED":
                                diff_output.append(f"+{line_content}")
                            elif seg_type == "REMOVED":
                                diff_output.append(f"-{line_content}")
                
                diff_output.append("") # Empty line between files
                
            return "\n".join(diff_output)

    async def get_pr(self, project_key: str, repo_slug: str, pr_id: int) -> Dict[str, Any]:
        """
        Get a specific PR.
        Docs: https://docs.atlassian.com/bitbucket-server/rest/7.21.0/bitbucket-rest.html#idp244
        Path: /rest/api/1.0/projects/{projectKey}/repos/{repositorySlug}/pull-requests/{pullRequestId}
        """
        url = f"{self.base_url}/rest/api/1.0/projects/{project_key}/repos/{repo_slug}/pull-requests/{pr_id}"
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=self.headers)
            response.raise_for_status()
            return response.json()

    async def add_pr_comment(self, project_key: str, repo_slug: str, pr_id: int, text: str) -> Dict[str, Any]:
        """
        Add a comment to a specific PR.
        Path: /rest/api/1.0/projects/{projectKey}/repos/{repositorySlug}/pull-requests/{pullRequestId}/comments
        """
        url = f"{self.base_url}/rest/api/1.0/projects/{project_key}/repos/{repo_slug}/pull-requests/{pr_id}/comments"
        
        payload = {"text": text}
        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=self.headers, json=payload)
            response.raise_for_status()
            return response.json()

