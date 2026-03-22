import os, requests
from dotenv import load_dotenv

load_dotenv()
headers = {
    "Authorization": f"token {os.getenv('GITHUB_TOKEN')}",
    "Accept": "application/vnd.github.v3+json"
}


def validate_config():
    required = ["GITHUB_TOKEN", "REPO_OWNER", "REPO_NAME"]
    missing = [name for name in required if not os.getenv(name)]
    if missing:
        raise RuntimeError(f"Missing required environment variables: {', '.join(missing)}")

def get_pull_requests():
    # endpoint to list pull requests
    url = f"https://api.github.com/repos/{os.getenv('REPO_OWNER')}/{os.getenv('REPO_NAME')}/pulls"
    response = requests.get(url, headers=headers, timeout=30)
    response.raise_for_status()
    return response.json()

def get_pr_files(pr_number):
    # endpoint to get the specific files changed in a PR
    url = f"https://api.github.com/repos/{os.getenv('REPO_OWNER')}/{os.getenv('REPO_NAME')}/pulls/{pr_number}/files"
    response = requests.get(url, headers=headers, timeout=30)
    response.raise_for_status()
    return response.json()


def post_comment(pr_number, comment):
    # GitHub API treats PR comments as issue comments
    url = f"https://api.github.com/repos/{os.getenv('REPO_OWNER')}/{os.getenv('REPO_NAME')}/issues/{pr_number}/comments"
    data = {
        "body": f"AI Code Review Suggestions:\n\n{comment}"
    }
    response = requests.post(url, headers=headers, json=data, timeout=30)
    response.raise_for_status()

if __name__ == "__main__":
    print("Starting AI GitHub code review bot...")
    try:
        validate_config()
        prs = get_pull_requests()
        if not prs:
            print("No open pull requests found.")
        for pr in prs:
            pr_number = pr["number"]
            print(f"Processing PR #{pr_number}...")
            files = get_pr_files(pr_number)
            code_patch = ""
            for file in files:
                if file.get("status") in ["added", "modified"]:
                    patch = file.get("patch")
                    if not patch:
                        continue
                    code_patch += f"File: {file['filename']}\n"
                    code_patch += f"Patch:\n{patch}\n\n"

            if code_patch:
                from analyse_code import analyze_code
                suggestions = analyze_code(code_patch)
                post_comment(pr_number, suggestions)
                print(f"Posted review suggestions to PR #{pr_number}.")
            else:
                print(f"No text patch found for PR #{pr_number}; skipping analysis.")
    except requests.HTTPError as exc:
        print(f"GitHub API error: {exc}")
    except Exception as exc:
        print(f"Error: {exc}")
    finally:
        print("Done: AI GitHub code review bot finished.")