import requests
import json
import base64
import os

# --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- ---
# CONFIGURATION
# --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- ---

# GITHUB_TOKEN: Fetched from environment variables for security.
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")

# Target repository: pass "owner/repo" on the command line (default amzn/smoke-framework)
import sys
ORG_NAME, REPO_NAME = (sys.argv[1] if len(sys.argv) > 1 else "amzn/smoke-framework").split("/", 1)
OUTPUT_FILE = f"{ORG_NAME}_{REPO_NAME}_bundle.txt"

# --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- ---

def get_auth_headers():
    """
    Creates the authorization headers for the GitHub API.

    Returns:
        dict: Headers for the request, or None if token is missing.
    """
    if not GITHUB_TOKEN:
        print("Error: GITHUB_TOKEN environment variable is not set.")
        return None
        
    return {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3+json"
    }

def get_raw_dependency_files(owner, repo, headers):
    """
    Fetches the raw content of common dependency files from the repo root.
    The content is returned as a dictionary of strings to be parsed by an LLM.

    Args:
        owner (str): The repository owner.
        repo (str): The repository name.
        headers (dict): The authorization headers.

    Returns:
        dict: A dictionary where keys are filenames (e.g., "package_json_content")
              and values are the raw text content of those files.
    """
    print(f"\n--- Fetching Raw Dependency Files for {owner}/{repo} ---")
    
    dependency_files_to_check = [
        ("package.json", "Node.js (npm)"),
        ("requirements.txt", "Python (pip)"),
        ("pom.xml", "Java (Maven)"),
        ("build.gradle", "Java (Gradle)"),
        ("build.gradle.kts", "Java (Gradle Kotlin DSL)"),
        ("Gemfile", "Ruby (Bundler)"),
        ("go.mod", "Go (Go Modules)"),
        ("Cargo.toml", "Rust (Cargo)"),
        ("composer.json", "PHP (Composer)"),
        ("Package.swift", "Swift (SwiftPM)"),
    ]
    
    raw_dependency_content = {}

    for filename, file_type in dependency_files_to_check:
        url = f"https://api.github.com/repos/{owner}/{repo}/contents/{filename}"
        response = requests.get(url, headers=headers)
        
        print(f"Checking for {filename} ({file_type})...")
        
        if response.status_code == 200:
            print(f"  -> Found {filename}! Fetching content...")
            data = response.json()
            
            if data.get('encoding') != 'base64':
                print(f"  -> Skipping {filename}: unexpected encoding.")
                continue
            
            try:
                # Decode the base64 content into a plain string
                content_base64 = data.get('content', '')
                decoded_content = base64.b64decode(content_base64).decode('utf-8')
                
                key_name = f"{filename.replace('.', '_')}_content"
                raw_dependency_content[key_name] = decoded_content
                
            except Exception as e:
                print(f"  -> Error decoding {filename}: {e}")
                raw_dependency_content[f"{filename}_error"] = f"Found but could not decode: {e}"
        
    if not raw_dependency_content:
        return {"error": "No common dependency files found in the repository root."}
        
    return raw_dependency_content

def get_open_pull_requests(owner, repo, headers):
    """
    Fetches the 10 most recent open pull requests.

    Args:
        owner (str): The repository owner.
        repo (str): The repository name.
        headers (dict): The authorization headers.

    Returns:
        list or dict: A list of simplified PR data, or an error dict.
    """
    print(f"\n--- Fetching Open Pull Requests for {owner}/{repo} ---")
    
    url = f"https://api.github.com/repos/{owner}/{repo}/pulls?state=open&per_page=10&sort=created"
    response = requests.get(url, headers=headers)
    
    if response.status_code != 200:
        print(f"Error fetching pull requests. Status code: {response.status_code}")
        return {"error": "Could not fetch PRs"}
        
    prs_data = response.json()
    
    # Extract key information for the LLM
    pull_requests = []
    for pr in prs_data:
        pull_requests.append({
            "title": pr.get('title'),
            "author": pr.get('user', {}).get('login'),
            "url": pr.get('html_url'),
            "created_at": pr.get('created_at')
        })
        
    return pull_requests

def get_commit_history(owner, repo, headers):
    """
    Fetches the 10 most recent commits to the default branch.

    Args:
        owner (str): The repository owner.
        repo (str): The repository name.
        headers (dict): The authorization headers.

    Returns:
        list or dict: A list of simplified commit data, or an error dict.
    """
    print(f"\n--- Fetching Commit History for {owner}/{repo} ---")
    
    url = f"https://api.github.com/repos/{owner}/{repo}/commits?per_page=10"
    response = requests.get(url, headers=headers)
    
    if response.status_code != 200:
        print(f"Error fetching commits. Status code: {response.status_code}")
        return {"error": "Could not fetch commits"}
        
    commits_data = response.json()
    
    # Extract key information for the LLM
    commits = []
    for commit in commits_data:
        commits.append({
            # Get only the first line of the commit message
            "message": commit.get('commit', {}).get('message').split('\n')[0],
            "author": commit.get('commit', {}).get('author', {}).get('name'),
            "date": commit.get('commit', {}).get('author', {}).get('date'),
            "url": commit.get('html_url')
        })
        
    return commits

def main():
    """
    Main function to fetch all repository data, build a formatted text
    bundle, and save it to <owner>_<repo>_bundle.txt for the LLM to analyze.
    """
    headers = get_auth_headers()
    if not headers:
        return

    # --- 1. Get All Data ---
    dependency_files_info = get_raw_dependency_files(ORG_NAME, REPO_NAME, headers)
    pull_requests_info = get_open_pull_requests(ORG_NAME, REPO_NAME, headers)
    commit_history_info = get_commit_history(ORG_NAME, REPO_NAME, headers)
    
    # --- 2. Build the Text Bundle for the LLM ---
    print("\n--- Building Plain Text Bundle for AI ---")
    
    data_text_bundle = f"[REPOSITORY ANALYSIS BUNDLE: {ORG_NAME}/{REPO_NAME}]\n"
    data_text_bundle += "=" * (30 + len(ORG_NAME) + len(REPO_NAME)) + "\n\n"

    # Add Dependency Files
    data_text_bundle += "[DEPENDENCY FILES]\n"
    data_text_bundle += "--------------------\n\n"
    if isinstance(dependency_files_info, dict) and not dependency_files_info.get("error"):
        for key, content in dependency_files_info.items():
            # Use XML tags for the LLM to easily parse file boundaries
            filename_tag = key.replace('_content', '')
            data_text_bundle += f"<{filename_tag}>\n"
            data_text_bundle += f"{content.strip()}\n"
            data_text_bundle += f"</{filename_tag}>\n\n"
    else:
        data_text_bundle += "No common dependency files found.\n\n"

    # Add Open PRs
    data_text_bundle += "[OPEN PULL REQUESTS (LIMIT 10)]\n"
    data_text_bundle += "-------------------------------\n\n"
    if isinstance(pull_requests_info, list) and pull_requests_info:
        # Format as a clean, bulleted list for the LLM
        for i, pr in enumerate(pull_requests_info, 1):
            data_text_bundle += f"{i}. Title: {pr['title']}\n"
            data_text_bundle += f"   Author: {pr['author']}\n"
            data_text_bundle += f"   URL: {pr['url']}\n\n"
    else:
        data_text_bundle += "No open pull requests found.\n\n"
        
    # Add Commit History
    data_text_bundle += "[RECENT COMMIT HISTORY (LIMIT 10)]\n"
    data_text_bundle += "----------------------------------\n\n"
    if isinstance(commit_history_info, list) and commit_history_info:
        # Format as a clean, bulleted list for the LLM
        for i, commit in enumerate(commit_history_info, 1):
            data_text_bundle += f"{i}. Message: {commit['message']}\n"
            data_text_bundle += f"   Author: {commit['author']}\n"
            data_text_bundle += f"   Date: {commit['date']}\n\n"
    else:
        data_text_bundle += "No commit history found.\n\n"

    # --- 3. Save the Bundle to a File ---
    try:
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            f.write(data_text_bundle)
        print(f"\n--- Successfully saved data bundle to {OUTPUT_FILE} ---")
    except Exception as e:
        print(f"\n--- Error writing to file: {e} ---")
    
    # --- 4. Show the AI Prompt (Optional) ---
    print("\n--- Example AI Prompt (This is what we will send to Bedrock) ---")
    final_prompt = f"""
Human: You are an expert code analyst. A developer needs a high-level summary
of a GitHub repository.

Here is a text file containing all the data I fetched for the repo, formatted with
headers [LIKE_THIS] and <XML_tags> for files:

<repository_data_bundle>
{data_text_bundle}
</repository_data_bundle>

Please parse all the information inside <repository_data_bundle> to answer the following questions:

1.  **Project Type:** What kind of project is this (e.g., "Node.js," "Java," "Python")?
2.  **Key Dependencies:** Based *only* on the dependency files provided, list the 5-7 most important frameworks or libraries it uses.
3.  **Current Activity:** Based on the recent commits and open PRs, what is the team actively working on right now?

Provide your answer in a clean, professional, markdown-formatted report.

Assistant:
"""
    print(final_prompt[:1500] + "\n...[rest of the data bundle]...")


if __name__ == "__main__":
    main()