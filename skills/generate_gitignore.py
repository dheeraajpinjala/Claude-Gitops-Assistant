"""
Auto-Generate .gitignore Skill
Intelligently generates .gitignore files based on project analysis
"""

import os
import json
from pathlib import Path

def debug_log(message):
    """Enhanced logging for debugging"""
    print(f"🔍 GITIGNORE DEBUG: {message}")

def analyze_project_structure(directory_path):
    """Analyze project to determine technology stack"""
    debug_log(f"Analyzing project structure: {directory_path}")
    
    technologies = set()
    file_patterns = {
        # Python
        '.py': 'python',
        'requirements.txt': 'python',
        'setup.py': 'python',
        'pyproject.toml': 'python',
        'Pipfile': 'python',
        '__pycache__': 'python',
        
        # JavaScript/Node.js
        '.js': 'node',
        '.ts': 'node',
        'package.json': 'node',
        'package-lock.json': 'node',
        'yarn.lock': 'node',
        'node_modules': 'node',
        
        # Java
        '.java': 'java',
        '.class': 'java',
        'pom.xml': 'maven',
        'build.gradle': 'gradle',
        
        # C/C++
        '.c': 'c',
        '.cpp': 'cpp',
        '.h': 'c',
        '.hpp': 'cpp',
        'Makefile': 'c',
        
        # C#
        '.cs': 'csharp',
        '.csproj': 'visualstudio',
        '.sln': 'visualstudio',
        
        # Go
        '.go': 'go',
        'go.mod': 'go',
        
        # Rust
        '.rs': 'rust',
        'Cargo.toml': 'rust',
        
        # PHP
        '.php': 'php',
        'composer.json': 'composer',
        
        # Ruby
        '.rb': 'ruby',
        'Gemfile': 'ruby',
        
        # Swift
        '.swift': 'swift',
        '.xcodeproj': 'xcode',
        
        # Kotlin
        '.kt': 'kotlin',
        
        # Dart/Flutter
        '.dart': 'dart',
        'pubspec.yaml': 'flutter',
        
        # Web frameworks
        'webpack.config.js': 'webpack',
        'vite.config.js': 'vite',
        'next.config.js': 'nextjs',
        'nuxt.config.js': 'nuxtjs',
        'angular.json': 'angular',
        'vue.config.js': 'vue',
        
        # Databases
        '.db': 'database',
        '.sqlite': 'database',
        '.sql': 'database',
        
        # IDEs
        '.vscode': 'vscode',
        '.idea': 'intellij',
        '.vs': 'visualstudio',
        
        # OS
        '.DS_Store': 'macos',
        'Thumbs.db': 'windows',
        
        # Others
        'Dockerfile': 'docker',
        'docker-compose.yml': 'docker',
        '.env': 'environment',
        '.log': 'logs'
    }
    
    try:
        for root, dirs, files in os.walk(directory_path):
            # Limit depth to avoid deep scanning
            level = root.replace(directory_path, '').count(os.sep)
            if level >= 3:
                del dirs[:]
                continue
            
            # Check directories
            for d in dirs:
                if d in file_patterns:
                    technologies.add(file_patterns[d])
            
            # Check files
            for file in files:
                # Check exact filename
                if file in file_patterns:
                    technologies.add(file_patterns[file])
                
                # Check file extension
                ext = os.path.splitext(file)[1].lower()
                if ext in file_patterns:
                    technologies.add(file_patterns[ext])
    
    except Exception as e:
        debug_log(f"Error analyzing project: {e}")
    
    debug_log(f"Detected technologies: {technologies}")
    return list(technologies)

def get_gitignore_templates():
    """Get predefined .gitignore templates"""
    templates = {
        'python': """# Byte-compiled / optimized / DLL files
__pycache__/
*.py[cod]
*$py.class

# C extensions
*.so

# Distribution / packaging
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
pip-wheel-metadata/
share/python-wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# PyInstaller
*.manifest
*.spec

# Installer logs
pip-log.txt
pip-delete-this-directory.txt

# Unit test / coverage reports
htmlcov/
.tox/
.nox/
.coverage
.coverage.*
.cache
nosetests.xml
coverage.xml
*.cover
*.py,cover
.hypothesis/
.pytest_cache/

# Translations
*.mo
*.pot

# Django stuff:
*.log
local_settings.py
db.sqlite3
db.sqlite3-journal

# Flask stuff:
instance/
.webassets-cache

# Scrapy stuff:
.scrapy

# Sphinx documentation
docs/_build/

# PyBuilder
target/

# Jupyter Notebook
.ipynb_checkpoints

# IPython
profile_default/
ipython_config.py

# pyenv
.python-version

# pipenv
Pipfile.lock

# PEP 582
__pypackages__/

# Celery stuff
celerybeat-schedule
celerybeat.pid

# SageMath parsed files
*.sage.py

# Environments
.env
.venv
env/
venv/
ENV/
env.bak/
venv.bak/

# Spyder project settings
.spyderproject
.spyproject

# Rope project settings
.ropeproject

# mkdocs documentation
/site

# mypy
.mypy_cache/
.dmypy.json
dmypy.json

# Pyre type checker
.pyre/
""",

        'node': """# Logs
logs
*.log
npm-debug.log*
yarn-debug.log*
yarn-error.log*
lerna-debug.log*

# Diagnostic reports
report.[0-9]*.[0-9]*.[0-9]*.[0-9]*.json

# Runtime data
pids
*.pid
*.seed
*.pid.lock

# Directory for instrumented libs generated by jscoverage/JSCover
lib-cov

# Coverage directory used by tools like istanbul
coverage
*.lcov

# nyc test coverage
.nyc_output

# Grunt intermediate storage
.grunt

# Bower dependency directory
bower_components

# node-waf configuration
.lock-wscript

# Compiled binary addons
build/Release

# Dependency directories
node_modules/
jspm_packages/

# Snowpack dependency directory
web_modules/

# TypeScript cache
*.tsbuildinfo

# Optional npm cache directory
.npm

# Optional eslint cache
.eslintcache

# Microbundle cache
.rpt2_cache/
.rts2_cache_cjs/
.rts2_cache_es/
.rts2_cache_umd/

# Optional REPL history
.node_repl_history

# Output of 'npm pack'
*.tgz

# Yarn Integrity file
.yarn-integrity

# dotenv environment variables file
.env
.env.test

# parcel-bundler cache
.cache
.parcel-cache

# Next.js build output
.next

# Nuxt.js build / generate output
.nuxt
dist

# Gatsby files
.cache/
public

# Storybook build outputs
.out
.storybook-out

# Temporary folders
tmp/
temp/

# Editor directories and files
.vscode/*
!.vscode/extensions.json
.idea
.DS_Store
*.suo
*.ntvs*
*.njsproj
*.sln
*.sw?
""",

        'java': """# Compiled class file
*.class

# Log file
*.log

# BlueJ files
*.ctxt

# Mobile Tools for Java (J2ME)
.mtj.tmp/

# Package Files #
*.jar
*.war
*.nar
*.ear
*.zip
*.tar.gz
*.rar

# virtual machine crash logs
hs_err_pid*

# IDE
.idea/
.vscode/
*.iml
*.ipr
*.iws

# Maven
target/
pom.xml.tag
pom.xml.releaseBackup
pom.xml.versionsBackup
pom.xml.next
release.properties
dependency-reduced-pom.xml
buildNumber.properties
.mvn/timing.properties
.mvn/wrapper/maven-wrapper.jar

# Gradle
.gradle
**/build/
!src/**/build/
gradle-app.setting
!gradle-wrapper.jar
!gradle-wrapper.properties

# OS
.DS_Store
Thumbs.db
""",

        'general': """# OS generated files
.DS_Store
.DS_Store?
._*
.Spotlight-V100
.Trashes
ehthumbs.db
Thumbs.db

# Editor files
*.swp
*.swo
*~
.vscode/
.idea/

# Logs
*.log

# Temporary files
*.tmp
*.temp

# Environment variables
.env
.env.local
.env.development.local
.env.test.local
.env.production.local
""",

        'web': """# Dependencies
node_modules/
bower_components/

# Build outputs
dist/
build/
public/
.next/
.nuxt/
.cache/

# Environment variables
.env
.env.local
.env.development.local
.env.test.local
.env.production.local

# IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db

# Logs
*.log
logs/
""",

        'database': """# Database files
*.db
*.sqlite
*.sqlite3
*.mdb
*.accdb

# Database logs
*.ldf
*.mdf

# Backup files
*.bak
*.backup
*.sql.gz
""",

        'docker': """# Docker
.dockerignore
Dockerfile.prod
docker-compose.override.yml
docker-compose.prod.yml
""",

        'macos': """# macOS
.DS_Store
.AppleDouble
.LSOverride

# Icon must end with two \r
Icon

# Thumbnails
._*

# Files that might appear in the root of a volume
.DocumentRevisions-V100
.fseventsd
.Spotlight-V100
.TemporaryItems
.Trashes
.VolumeIcon.icns
.com.apple.timemachine.donotpresent

# Directories potentially created on remote AFP share
.AppleDB
.AppleDesktop
Network Trash Folder
Temporary Items
.apdisk
""",

        'windows': """# Windows thumbnail cache files
Thumbs.db
Thumbs.db:encryptable
ehthumbs.db
ehthumbs_vista.db

# Dump file
*.stackdump

# Folder config file
[Dd]esktop.ini

# Recycle Bin used on file shares
$RECYCLE.BIN/

# Windows Installer files
*.cab
*.msi
*.msix
*.msm
*.msp

# Windows shortcuts
*.lnk
"""
    }
    
    return templates

def generate_custom_gitignore(technologies, custom_patterns=None):
    """Generate a custom .gitignore based on detected technologies"""
    debug_log(f"Generating custom .gitignore for technologies: {technologies}")
    
    templates = get_gitignore_templates()
    
    # Start with general template
    gitignore_content = "# Auto-generated .gitignore by Claude GitOps Assistant\n"
    gitignore_content += "# Generated on: " + str(os.popen('date').read().strip()) + "\n\n"
    
    # Add technology-specific sections
    added_sections = set()
    
    for tech in technologies:
        if tech in templates and tech not in added_sections:
            gitignore_content += f"# ===== {tech.upper()} =====\n"
            gitignore_content += templates[tech] + "\n"
            added_sections.add(tech)
    
    # Always add general patterns if not already added
    if 'general' not in added_sections:
        gitignore_content += "# ===== GENERAL =====\n"
        gitignore_content += templates['general'] + "\n"
    
    # Add custom patterns if provided
    if custom_patterns:
        gitignore_content += "# ===== CUSTOM PATTERNS =====\n"
        for pattern in custom_patterns:
            gitignore_content += f"{pattern}\n"
        gitignore_content += "\n"
    
    return gitignore_content

def create_gitignore_file(directory_path, content, backup_existing=True):
    """Create .gitignore file with optional backup"""
    gitignore_path = os.path.join(directory_path, '.gitignore')
    
    # Backup existing .gitignore if it exists
    if os.path.exists(gitignore_path) and backup_existing:
        backup_path = gitignore_path + '.backup'
        counter = 1
        while os.path.exists(backup_path):
            backup_path = f"{gitignore_path}.backup.{counter}"
            counter += 1
        
        import shutil
        shutil.copy2(gitignore_path, backup_path)
        debug_log(f"Backed up existing .gitignore to: {backup_path}")
    
    # Write new .gitignore
    with open(gitignore_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    debug_log(f"Created .gitignore at: {gitignore_path}")
    return gitignore_path

def auto_generate_gitignore(directory_path=None, technologies=None, custom_patterns=None, backup_existing=True):
    """
    Auto-generate .gitignore file
    
    Args:
        directory_path: Target directory (defaults to current directory)
        technologies: List of technologies to include (auto-detected if None)
        custom_patterns: List of custom patterns to add
        backup_existing: Whether to backup existing .gitignore
    """
    debug_log("=== STARTING GITIGNORE GENERATION ===")
    
    try:
        # Set default directory
        if not directory_path:
            directory_path = os.getcwd()
        
        directory_path = os.path.abspath(directory_path)
        debug_log(f"Target directory: {directory_path}")
        
        # Validate directory
        if not os.path.exists(directory_path):
            raise Exception(f"Directory does not exist: {directory_path}")
        
        if not os.path.isdir(directory_path):
            raise Exception(f"Path is not a directory: {directory_path}")
        
        # Auto-detect technologies if not provided
        if not technologies:
            technologies = analyze_project_structure(directory_path)
        
        debug_log(f"Technologies to include: {technologies}")
        
        # Generate .gitignore content
        gitignore_content = generate_custom_gitignore(technologies, custom_patterns)
        
        # Create .gitignore file
        gitignore_path = create_gitignore_file(directory_path, gitignore_content, backup_existing)
        
        # Calculate stats
        line_count = len(gitignore_content.split('\n'))
        pattern_count = len([line for line in gitignore_content.split('\n') if line.strip() and not line.strip().startswith('#')])
        
        success_msg = f"✅ Successfully generated .gitignore with {pattern_count} ignore patterns"
        debug_log(success_msg)
        
        return {
            "status": "success",
            "message": success_msg,
            "gitignore_path": gitignore_path,
            "technologies_detected": technologies,
            "statistics": {
                "total_lines": line_count,
                "ignore_patterns": pattern_count,
                "technologies_included": len(technologies)
            },
            "content_preview": gitignore_content[:500] + "..." if len(gitignore_content) > 500 else gitignore_content
        }
        
    except Exception as e:
        error_msg = f"Gitignore generation failed: {str(e)}"
        debug_log(f"❌ {error_msg}")
        
        return {
            "status": "error",
            "message": str(e),
            "details": {
                "directory_path": directory_path,
                "technologies": technologies,
                "directory_exists": os.path.exists(directory_path) if directory_path else False
            }
        }

def gitignore_generator_skill(input_data):
    """
    Main skill function for generating .gitignore
    Expected input_data format:
    {
        "directory_path": "/path/to/project" (optional, defaults to current directory),
        "technologies": ["python", "node", "java"] (optional, auto-detected if not provided),
        "custom_patterns": ["*.custom", "temp/"] (optional),
        "backup_existing": true (optional, defaults to true)
    }
    """
    debug_log("Gitignore Generator Skill activated")
    debug_log(f"Input data: {input_data}")
    
    # Handle empty or None input
    if not input_data:
        input_data = {}
    
    if not isinstance(input_data, dict):
        return {
            "status": "error",
            "message": "Invalid input data. Expected dictionary."
        }
    
    directory_path = input_data.get("directory_path")
    technologies = input_data.get("technologies")
    custom_patterns = input_data.get("custom_patterns")
    backup_existing = input_data.get("backup_existing", True)
    
    return auto_generate_gitignore(directory_path, technologies, custom_patterns, backup_existing)

# Alias for backwards compatibility
def main(input_data):
    """Main entry point"""
    return gitignore_generator_skill(input_data)

if __name__ == "__main__":
    # Test the skill
    test_data = {
        "directory_path": ".",
        "technologies": ["python", "node"],
        "custom_patterns": ["*.custom", "temp/"]
    }
    
    result = gitignore_generator_skill(test_data)
    print(json.dumps(result, indent=2))