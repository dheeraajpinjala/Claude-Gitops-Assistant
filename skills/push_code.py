import os
import subprocess
import tempfile
import shutil
import json
import time
from pathlib import Path

def debug_log(message):
    """Enhanced logging for debugging"""
    print(f"🔍 DEBUG: {message}")

def run_cmd(cmd, cwd=None, ignore_errors=False):
    """Run command with enhanced error handling"""
    debug_log(f"Executing: {' '.join(cmd)}")
    debug_log(f"Current directory: {cwd or os.getcwd()}")
    
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
    
    debug_log(f"Command exit code: {result.returncode}")
    debug_log(f"Command stdout: {result.stdout}")
    debug_log(f"Command stderr: {result.stderr}")
    
    if result.returncode != 0 and not ignore_errors:
        error_msg = f"Command failed: {' '.join(cmd)}\nstdout: {result.stdout}\nstderr: {result.stderr}"
        debug_log(f"❌ {error_msg}")
        raise Exception(error_msg)
    
    if result.stdout.strip():
        print(f"✅ Success: {result.stdout.strip()}")
    
    return result

def setup_git_config(cwd=None):
    """Setup git config with fallback values"""
    debug_log("Setting up git config...")
    try:
        # Try to get existing config first
        name_result = run_cmd(["git", "config", "user.name"], cwd=cwd, ignore_errors=True)
        email_result = run_cmd(["git", "config", "user.email"], cwd=cwd, ignore_errors=True)
        
        if name_result.returncode != 0:
            run_cmd(["git", "config", "user.name", "Claude GitOps Assistant"], cwd=cwd)
            debug_log("✅ Set git user.name")
        
        if email_result.returncode != 0:
            run_cmd(["git", "config", "user.email", "claude-gitops@assistant.ai"], cwd=cwd)
            debug_log("✅ Set git user.email")
            
    except Exception as e:
        debug_log(f"⚠️ Git config setup failed: {e}")

def find_files_to_push(directory):
    """Enhanced file discovery with comprehensive filtering"""
    debug_log(f"Scanning directory for files: {directory}")
    
    files_found = []
    exclude_patterns = {
        '.git', '__pycache__', '.env', '.DS_Store', 'node_modules', 
        '.pytest_cache', '.vscode', '.idea', '*.pyc', '.gitignore',
        'venv', 'env', '.venv', 'dist', 'build', '*.egg-info'
    }
    
    exclude_extensions = {'.pyc', '.pyo', '.pyd', '.so', '.dll', '.dylib'}
    
    try:
        for root, dirs, files in os.walk(directory):
            # Filter out excluded directories
            dirs[:] = [d for d in dirs if d not in exclude_patterns]
            
            for file in files:
                # Skip files with excluded extensions
                if any(file.endswith(ext) for ext in exclude_extensions):
                    continue
                    
                # Skip hidden files and excluded patterns
                if not file.startswith('.') and not any(pattern in file for pattern in exclude_patterns):
                    file_path = os.path.join(root, file)
                    rel_path = os.path.relpath(file_path, directory)
                    files_found.append(rel_path)
                    debug_log(f"Found file: {rel_path}")
        
        debug_log(f"Total files found: {len(files_found)}")
        return files_found
    
    except Exception as e:
        debug_log(f"Error scanning directory: {e}")
        return []

def smart_git_push(repo_url, temp_dir, commit_message, max_retries=3):
    """Smart git push with multiple strategies"""
    debug_log("Starting smart git push...")
    
    strategies = [
        ("normal_push", lambda: run_cmd(["git", "push", "-u", "origin", "main"], cwd=temp_dir)),
        ("force_push", lambda: run_cmd(["git", "push", "-u", "origin", "main", "--force"], cwd=temp_dir)),
        ("force_with_lease", lambda: run_cmd(["git", "push", "-u", "origin", "main", "--force-with-lease"], cwd=temp_dir))
    ]
    
    for strategy_name, strategy_func in strategies:
        debug_log(f"Trying strategy: {strategy_name}")
        try:
            result = strategy_func()
            if result.returncode == 0:
                debug_log(f"✅ Success with {strategy_name}")
                return True
        except Exception as e:
            debug_log(f"❌ {strategy_name} failed: {e}")
            continue
    
    debug_log("❌ All push strategies failed")
    return False

def handle_repository_state(repo_url, temp_dir):
    """Handle different repository states (empty, non-empty, conflicts)"""
    debug_log("Handling repository state...")
    
    try:
        # Try to fetch to see if repo exists and has content
        fetch_result = run_cmd(["git", "fetch", "origin"], cwd=temp_dir, ignore_errors=True)
        
        if fetch_result.returncode == 0:
            debug_log("Repository exists and is accessible")
            
            # Check if main branch exists on remote
            branch_result = run_cmd(["git", "ls-remote", "--heads", "origin", "main"], cwd=temp_dir, ignore_errors=True)
            
            if branch_result.stdout.strip():
                debug_log("Remote main branch exists, attempting to merge")
                
                # Try different merge strategies
                merge_strategies = [
                    ["git", "pull", "origin", "main", "--allow-unrelated-histories", "--no-edit"],
                    ["git", "merge", "origin/main", "--allow-unrelated-histories", "--strategy=ours", "--no-edit"],
                    ["git", "reset", "--hard", "origin/main"]  # Last resort - overwrite local changes
                ]
                
                for strategy in merge_strategies:
                    debug_log(f"Trying merge strategy: {' '.join(strategy)}")
                    result = run_cmd(strategy, cwd=temp_dir, ignore_errors=True)
                    if result.returncode == 0:
                        debug_log("✅ Merge strategy succeeded")
                        return True
                
                debug_log("⚠️ All merge strategies failed, will force push")
                return False
            else:
                debug_log("Remote repository exists but has no main branch")
                return True
        else:
            debug_log("Repository might be empty or inaccessible")
            return True
            
    except Exception as e:
        debug_log(f"Error handling repository state: {e}")
        return False

def robust_directory_push(repo_url, local_path, commit_message):
    """Ultra-robust directory push that handles all scenarios"""
    debug_log(f"🚀 Starting robust directory push from: {local_path}")
    
    # Validate input
    if not os.path.exists(local_path):
        raise Exception(f"Directory does not exist: {local_path}")
    
    if not os.path.isdir(local_path):
        raise Exception(f"Path is not a directory: {local_path}")
    
    # Find files to push
    files_to_push = find_files_to_push(local_path)
    
    if not files_to_push:
        debug_log("⚠️ No files found to push")
        return {"status": "success", "message": "No files found to push"}
    
    debug_log(f"Files to push: {files_to_push}")
    
    # Create clean temporary directory
    temp_dir = tempfile.mkdtemp(prefix='robust_gitops_')
    debug_log(f"Created temp directory: {temp_dir}")
    
    try:
        # Copy files to temp directory
        for file_rel_path in files_to_push:
            src_path = os.path.join(local_path, file_rel_path)
            dst_path = os.path.join(temp_dir, file_rel_path)
            
            # Create directory structure
            os.makedirs(os.path.dirname(dst_path), exist_ok=True)
            
            # Copy file
            shutil.copy2(src_path, dst_path)
            debug_log(f"Copied: {file_rel_path}")
        
        # Initialize git repository
        debug_log("Initializing git repository...")
        run_cmd(["git", "init"], cwd=temp_dir)
        
        # Ensure we're on main branch
        run_cmd(["git", "checkout", "-b", "main"], cwd=temp_dir, ignore_errors=True)
        
        # Setup git config
        setup_git_config(cwd=temp_dir)
        
        # Add remote
        run_cmd(["git", "remote", "add", "origin", repo_url], cwd=temp_dir)
        
        # Handle repository state
        repo_state_ok = handle_repository_state(repo_url, temp_dir)
        
        # Add all files
        run_cmd(["git", "add", "."], cwd=temp_dir)
        
        # Check if there are changes to commit
        status_result = run_cmd(["git", "status", "--porcelain"], cwd=temp_dir, ignore_errors=True)
        
        if status_result.stdout.strip():
            # Commit changes
            run_cmd(["git", "commit", "-m", commit_message], cwd=temp_dir)
            
            # Smart push with fallback strategies
            push_success = smart_git_push(repo_url, temp_dir, commit_message)
            
            if push_success:
                return {
                    "status": "success",
                    "message": f"✅ Successfully pushed {len(files_to_push)} files to repository",
                    "files_pushed": files_to_push
                }
            else:
                raise Exception("All push strategies failed")
        else:
            return {
                "status": "success", 
                "message": "No changes to commit",
                "files_checked": files_to_push
            }
    
    finally:
        # Cleanup
        try:
            shutil.rmtree(temp_dir, ignore_errors=True)
            debug_log(f"Cleaned up temp directory: {temp_dir}")
        except Exception as e:
            debug_log(f"⚠️ Cleanup warning: {e}")

def main(repo_url: str, commit_message: str = "Update from Claude GitOps", local_path: str = ".", files_dict=None):
    """
    ULTRA-ROBUST MAIN FUNCTION - Handles ALL scenarios
    
    Args:
        repo_url: GitHub repository URL
        commit_message: Commit message
        local_path: Path to local files
        files_dict: Optional dict of files to create
    """
    debug_log("=== STARTING ULTRA-ROBUST PUSH OPERATION ===")
    debug_log(f"Repository: {repo_url}")
    debug_log(f"Commit message: {commit_message}")
    debug_log(f"Local path: {local_path}")
    debug_log(f"Current working directory: {os.getcwd()}")
    
    try:
        working_dir = local_path
        temp_files_dir = None
        
        # Handle files_dict if provided
        if files_dict:
            debug_log("Processing files_dict...")
            temp_files_dir = tempfile.mkdtemp(prefix='gitops_files_')
            debug_log(f"Created temp dir for files_dict: {temp_files_dir}")
            
            if isinstance(files_dict, str):
                files_dict = json.loads(files_dict)
            
            created_files = []
            for filepath, content in files_dict.items():
                try:
                    full_path = os.path.join(temp_files_dir, filepath)
                    os.makedirs(os.path.dirname(full_path), exist_ok=True)
                    
                    with open(full_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                    
                    created_files.append(filepath)
                    debug_log(f"✅ Created file: {filepath}")
                    
                except Exception as e:
                    debug_log(f"❌ Failed to create file {filepath}: {e}")
            
            if created_files:
                working_dir = temp_files_dir
                debug_log(f"Using temp directory with {len(created_files)} files")
        
        # Convert to absolute path
        if not os.path.isabs(working_dir):
            working_dir = os.path.abspath(working_dir)
        
        debug_log(f"Working directory: {working_dir}")
        
        # Validate working directory
        if not os.path.exists(working_dir):
            raise Exception(f"Working directory does not exist: {working_dir}")
        
        # Perform robust push
        result = robust_directory_push(repo_url, working_dir, commit_message)
        
        return result
        
    except Exception as e:
        error_msg = f"Push operation failed: {str(e)}"
        debug_log(f"❌ {error_msg}")
        
        return {
            "status": "error",
            "message": str(e),
            "details": {
                "repo_url": repo_url,
                "local_path": local_path,
                "current_directory": os.getcwd(),
                "path_exists": os.path.exists(local_path) if local_path else False
            }
        }
    
    finally:
        # Cleanup temp files directory if created
        if files_dict and temp_files_dir and os.path.exists(temp_files_dir):
            try:
                shutil.rmtree(temp_files_dir, ignore_errors=True)
                debug_log(f"Cleaned up temp files directory: {temp_files_dir}")
            except Exception as e:
                debug_log(f"⚠️ Temp cleanup warning: {e}")

if __name__ == "__main__":
    debug_log("🚀 Ultra-robust push_code.py loaded and ready!")
    
    # Example usage for testing
    # result = main(
    #     repo_url="https://github.com/username/repo.git",
    #     commit_message="Test commit",
    #     local_path="."
    # )
    # print(json.dumps(result, indent=2))