import asyncio
import os
import sys

# Add src directory to sys.path to allow running this script directly
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.abspath(os.path.join(current_dir, "../"))
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

from bitbucket_mcp.client import BitbucketClient

async def check_connection():
    url = os.environ.get("BITBUCKET_URL")
    token = os.environ.get("BITBUCKET_TOKEN")
    
    if not url or not token:
        print("Error: BITBUCKET_URL and BITBUCKET_TOKEN must be set.")
        print("Usage: BITBUCKET_URL=... BITBUCKET_TOKEN=... python3 src/bitbucket_mcp/test_connection.py [project] [repo]")
        return

    client = BitbucketClient(url, token)
    
    project = sys.argv[1] if len(sys.argv) > 1 else "PROJECT"
    repo = sys.argv[2] if len(sys.argv) > 2 else "REPO"
    
    print(f"Testing connection to {url}...")
    try:
        if len(sys.argv) > 2:
            print(f"Listing PRs for {project}/{repo}...")
            prs = await client.list_prs(project, repo, limit=5)
            print(f"Success! Found {len(prs)} PRs.")
            for pr in prs:
                print(f"- #{pr['id']}: {pr['title']}")
                
            if prs:
                latest_pr_id = prs[0]['id']
                print(f"\nFetching diff for PR #{latest_pr_id}...")
                try:
                    diff = await client.get_pr_diff(project, repo, latest_pr_id)
                    print("Diff retrieved successfully:")
                    print("-" * 40)
                    print("\n".join(diff.splitlines()[:20])) # Print first 20 lines
                    if len(diff.splitlines()) > 20:
                        print(f"... ({len(diff.splitlines()) - 20} lines more)")
                    print("-" * 40)
                except Exception as e:
                    print(f"Error fetching diff: {e}")
        else:
            print("No project/repo arguments provided. Skipping detailed check.")
            print("Please run with arguments to test specific repo access: python3 src/bitbucket_mcp/test_connection.py <PROJECT> <REPO>")
            
    except Exception as e:
        print(f"Connection failed: {e}")

if __name__ == "__main__":
    asyncio.run(check_connection())
