import os
import requests
from dotenv import load_dotenv

# Load .env from the project root (parent directory of skills)
env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
load_dotenv(env_path)

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_USERNAME = os.getenv("GITHUB_USERNAME")

def main(repo_name: str, private: bool = True, description: str = "Repo created by Claude GitOps Assistant"):
    if not GITHUB_TOKEN:
        return {
            "status": "error",
            "message": "GitHub token not found",
            "details": "Please set GITHUB_TOKEN in your .env file"
        }
        
    url = "https://api.github.com/user/repos"
    headers = {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3+json"
    }
    data = {
        "name": repo_name,
        "private": private,
        "auto_init": True,
        "description": description
    }

    try:
        response = requests.post(url, json=data, headers=headers)
        if response.status_code == 201:
            return {
                "status": "success",
                "message": f"Repository '{repo_name}' created successfully!",
                "repo_url": response.json()["html_url"]
            }
        elif response.status_code == 422:
            error_data = response.json()
            if "name already exists" in str(error_data):
                return {
                    "status": "error",
                    "message": f"Repository '{repo_name}' already exists",
                    "details": "Choose a different repository name"
                }
            else:
                return {
                    "status": "error",
                    "message": "Validation error",
                    "details": error_data.get("message", str(error_data))
                }
        elif response.status_code == 401:
            return {
                "status": "error",
                "message": "Authentication failed",
                "details": "Please check your GitHub token"
            }
        else:
            return {
                "status": "error",
                "message": f"Failed to create repo: {response.status_code}",
                "details": response.json()
            }
    except Exception as e:
        return {
            "status": "error",
            "message": "Exception occurred",
            "details": str(e)
        }