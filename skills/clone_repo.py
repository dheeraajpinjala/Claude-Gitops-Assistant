"""
Git Clone Repository Skill
Clones repositories with enhanced features for non-technical users
"""

import os
import subprocess
import tempfile
import shutil
import json
from pathlib import Path

def debug_log(message):
    """Enhanced logging for debugging"""
    print(f"🔍 CLONE DEBUG: {message}")

def run_cmd(cmd, cwd=None, ignore_errors=False):
    """Run command with enhanced error handling"""
    debug_log(f"Executing: {' '.join(cmd)}")
    
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
    
    debug_log(f"Command exit code: {result.returncode}")
    debug_log(f"Command stdout: {result.stdout}")
    debug_log(f"Command stderr: {result.stderr}")
    
    if result.returncode != 0 and not ignore_errors:
        error_msg = f"Command failed: {' '.join(cmd)}\nstdout: {result.stdout}\nstderr: {result.stderr}"
        debug_log(f"❌ {error_msg}")
        raise Exception(error_msg)
    
    return result

def validate_repo_url(repo_url):
    """Validate and normalize repository URL"""
    debug_log(f"Validating repo URL: {repo_url}")
    
    # Common URL patterns
    github_patterns = [
        r"github\.com[:/]([^/]+)/([^/]+?)(?:\.git)?/?$",
        r"^([^/]+)/([^/]+)$"  # shorthand: username/repo
    ]
    
    import re
    
    # If it's a shorthand format (username/repo), convert to full URL
    if "/" in repo_url and not repo_url.startswith(("http", "git")):
        repo_url = f"https://github.com/{repo_url}.git"
        debug_log(f"Converted to full URL: {repo_url}")
    
    # Ensure .git extension
    if repo_url.startswith("https://github.com") and not repo_url.endswith(".git"):
        repo_url = repo_url + ".git"
        debug_log(f"Added .git extension: {repo_url}")
    
    return repo_url

def get_repo_info(repo_url):
    """Extract repository information from URL"""
    import re
    
    # Extract owner and repo name
    pattern = r"github\.com[:/]([^/]+)/([^/]+?)(?:\.git)?/?$"
    match = re.search(pattern, repo_url)
    
    if match:
        owner = match.group(1)
        repo_name = match.group(2)
        return {
            "owner": owner,
            "repo_name": repo_name,
            "full_name": f"{owner}/{repo_name}"
        }
    
    return {"owner": "unknown", "repo_name": "unknown", "full_name": "unknown"}

def scan_repository_structure(clone_path):
    """Scan cloned repository to provide useful information"""
    debug_log(f"Scanning repository structure: {clone_path}")
    
    structure = {
        "total_files": 0,
        "directories": [],
        "file_types": {},
        "main_files": [],
        "has_readme": False,
        "has_gitignore": False,
        "programming_languages": []
    }
    
    try:
        for root, dirs, files in os.walk(clone_path):
            # Skip .git directory
            if '.git' in dirs:
                dirs.remove('.git')
            
            # Count directories
            for d in dirs:
                rel_dir = os.path.relpath(os.path.join(root, d), clone_path)
                if not rel_dir.startswith('.'):
                    structure["directories"].append(rel_dir)
            
            # Analyze files
            for file in files:
                if file.startswith('.'):
                    if file.lower() == '.gitignore':
                        structure["has_gitignore"] = True
                    continue
                
                structure["total_files"] += 1
                
                # Check for README
                if file.lower().startswith('readme'):
                    structure["has_readme"] = True
                    structure["main_files"].append(file)
                
                # Check for main files
                if file.lower() in ['main.py', 'app.py', 'index.js', 'index.html', 'main.js', 'server.py']:
                    structure["main_files"].append(file)
                
                # Count file types
                ext = os.path.splitext(file)[1].lower()
                if ext:
                    structure["file_types"][ext] = structure["file_types"].get(ext, 0) + 1
        
        # Determine programming languages
        language_map = {
            '.py': 'Python',
            '.js': 'JavaScript',
            '.ts': 'TypeScript',
            '.java': 'Java',
            '.cpp': 'C++',
            '.c': 'C',
            '.cs': 'C#',
            '.php': 'PHP',
            '.rb': 'Ruby',
            '.go': 'Go',
            '.rs': 'Rust',
            '.html': 'HTML',
            '.css': 'CSS',
            '.sql': 'SQL',
            '.sh': 'Shell',
            '.yml': 'YAML',
            '.yaml': 'YAML',
            '.json': 'JSON',
            '.xml': 'XML'
        }
        
        for ext, count in structure["file_types"].items():
            if ext in language_map:
                structure["programming_languages"].append(language_map[ext])
        
        structure["programming_languages"] = list(set(structure["programming_languages"]))
        
    except Exception as e:
        debug_log(f"Error scanning repository: {e}")
    
    return structure

def clone_repository(repo_url, destination=None, branch=None, depth=None):
    """
    Clone a repository with enhanced features
    
    Args:
        repo_url: Repository URL or shorthand (username/repo)
        destination: Local destination path (optional)
        branch: Specific branch to clone (optional)
        depth: Shallow clone depth (optional)
    """
    debug_log("=== STARTING REPOSITORY CLONE ===")
    debug_log(f"Repository: {repo_url}")
    debug_log(f"Destination: {destination}")
    debug_log(f"Branch: {branch}")
    debug_log(f"Depth: {depth}")
    
    try:
        # Validate and normalize URL
        validated_url = validate_repo_url(repo_url)
        repo_info = get_repo_info(validated_url)
        
        debug_log(f"Validated URL: {validated_url}")
        debug_log(f"Repository info: {repo_info}")
        
        # Determine destination path
        if not destination:
            destination = os.path.join(os.getcwd(), repo_info["repo_name"])
        
        # Ensure destination doesn't exist or is empty
        if os.path.exists(destination):
            if os.listdir(destination):
                raise Exception(f"Destination directory '{destination}' already exists and is not empty")
        
        # Build clone command
        clone_cmd = ["git", "clone"]
        
        # Add branch if specified
        if branch:
            clone_cmd.extend(["-b", branch])
        
        # Add depth if specified (shallow clone)
        if depth:
            clone_cmd.extend(["--depth", str(depth)])
        
        # Add URL and destination
        clone_cmd.extend([validated_url, destination])
        
        # Execute clone
        debug_log(f"Cloning repository...")
        result = run_cmd(clone_cmd)
        
        # Scan repository structure
        debug_log("Scanning repository structure...")
        structure = scan_repository_structure(destination)
        
        success_msg = f"✅ Successfully cloned repository '{repo_info['full_name']}'"
        debug_log(success_msg)
        
        return {
            "status": "success",
            "message": success_msg,
            "repository_info": repo_info,
            "clone_path": destination,
            "structure": structure,
            "clone_details": {
                "url": validated_url,
                "branch": branch or "default",
                "shallow": depth is not None,
                "depth": depth
            }
        }
        
    except Exception as e:
        error_msg = f"Clone operation failed: {str(e)}"
        debug_log(f"❌ {error_msg}")
        
        return {
            "status": "error",
            "message": str(e),
            "details": {
                "original_url": repo_url,
                "validated_url": validated_url if 'validated_url' in locals() else None,
                "destination": destination
            }
        }

def clone_repository_skill(input_data):
    """
    Main skill function for cloning repositories
    Expected input_data format:
    {
        "repo_url": "https://github.com/user/repo.git" or "user/repo",
        "destination": "/path/to/clone" (optional),
        "branch": "main" (optional),
        "depth": 1 (optional, for shallow clone)
    }
    """
    debug_log("Git Clone Skill activated")
    debug_log(f"Input data: {input_data}")
    
    # Validate input
    if not input_data or not isinstance(input_data, dict):
        return {
            "status": "error",
            "message": "Invalid input data. Expected dictionary with 'repo_url' field."
        }
    
    repo_url = input_data.get("repo_url")
    if not repo_url:
        return {
            "status": "error",
            "message": "Missing required field 'repo_url'"
        }
    
    destination = input_data.get("destination")
    branch = input_data.get("branch")
    depth = input_data.get("depth")
    
    return clone_repository(repo_url, destination, branch, depth)

# Alias for backwards compatibility
def main(input_data):
    """Main entry point"""
    return clone_repository_skill(input_data)

if __name__ == "__main__":
    # Test the skill
    test_data = {
        "repo_url": "microsoft/vscode",
        "depth": 1  # Shallow clone for testing
    }
    
    result = clone_repository_skill(test_data)
    print(json.dumps(result, indent=2))