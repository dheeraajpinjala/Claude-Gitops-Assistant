"""
AI-Powered README Generator Skill
Intelligently generates comprehensive README files based on project analysis
"""

import os
import json
from pathlib import Path
import re

def debug_log(message):
    """Enhanced logging for debugging"""
    print(f"🔍 README DEBUG: {message}")

def analyze_project_for_readme(directory_path):
    """Comprehensive project analysis for README generation"""
    debug_log(f"Analyzing project for README: {directory_path}")
    
    analysis = {
        "project_name": os.path.basename(directory_path),
        "main_language": None,
        "technologies": [],
        "file_structure": {},
        "main_files": [],
        "config_files": [],
        "documentation_files": [],
        "test_files": [],
        "dependencies": {},
        "scripts": {},
        "project_type": "unknown",
        "entry_points": [],
        "api_endpoints": [],
        "database_files": [],
        "has_docker": False,
        "has_tests": False,
        "license_type": None,
        "repository_url": None
    }
    
    # File type mappings
    language_files = {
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
        '.swift': 'Swift',
        '.kt': 'Kotlin',
        '.dart': 'Dart'
    }
    
    config_patterns = [
        'package.json', 'requirements.txt', 'setup.py', 'pyproject.toml',
        'Cargo.toml', 'go.mod', 'pom.xml', 'build.gradle', 'composer.json',
        'Gemfile', 'webpack.config.js', 'vite.config.js', '.env.example'
    ]
    
    entry_patterns = [
        'main.py', 'app.py', 'server.py', 'index.js', 'main.js', 'app.js',
        'index.html', 'main.go', 'main.java', 'Main.java', 'Program.cs'
    ]
    
    try:
        language_count = {}
        total_files = 0
        
        for root, dirs, files in os.walk(directory_path):
            # Skip common ignored directories
            dirs[:] = [d for d in dirs if d not in ['.git', '__pycache__', 'node_modules', '.venv', 'venv', 'dist', 'build']]
            
            level = root.replace(directory_path, '').count(os.sep)
            if level >= 3:  # Limit depth
                del dirs[:]
                continue
            
            for file in files:
                if file.startswith('.'):
                    continue
                
                total_files += 1
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, directory_path)
                
                # Analyze file extension
                ext = os.path.splitext(file)[1].lower()
                if ext in language_files:
                    lang = language_files[ext]
                    language_count[lang] = language_count.get(lang, 0) + 1
                    analysis["technologies"].append(lang)
                
                # Check for specific file types
                if file.lower() in config_patterns:
                    analysis["config_files"].append(rel_path)
                    
                    # Parse specific config files
                    if file == 'package.json':
                        analysis["project_type"] = "Node.js"
                        try:
                            with open(file_path, 'r', encoding='utf-8') as f:
                                package_data = json.loads(f.read())
                                analysis["dependencies"]["npm"] = package_data.get("dependencies", {})
                                analysis["scripts"] = package_data.get("scripts", {})
                                if "name" in package_data:
                                    analysis["project_name"] = package_data["name"]
                        except:
                            pass
                    
                    elif file == 'requirements.txt':
                        analysis["project_type"] = "Python"
                        try:
                            with open(file_path, 'r', encoding='utf-8') as f:
                                deps = [line.strip().split('==')[0].split('>=')[0].split('<=')[0] 
                                       for line in f.readlines() if line.strip() and not line.startswith('#')]
                                analysis["dependencies"]["pip"] = deps
                        except:
                            pass
                
                if file.lower() in entry_patterns:
                    analysis["entry_points"].append(rel_path)
                    analysis["main_files"].append(rel_path)
                
                # Check for documentation
                if file.lower().startswith('readme'):
                    analysis["documentation_files"].append(rel_path)
                
                # Check for tests
                if 'test' in file.lower() or file.lower().endswith('_test.py') or file.lower().endswith('.test.js'):
                    analysis["test_files"].append(rel_path)
                    analysis["has_tests"] = True
                
                # Check for Docker
                if file.lower() in ['dockerfile', 'docker-compose.yml', 'docker-compose.yaml']:
                    analysis["has_docker"] = True
                
                # Check for database files
                if ext in ['.db', '.sqlite', '.sqlite3']:
                    analysis["database_files"].append(rel_path)
                
                # Check for license
                if file.lower().startswith('license'):
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            license_content = f.read().lower()
                            if 'mit' in license_content:
                                analysis["license_type"] = "MIT"
                            elif 'apache' in license_content:
                                analysis["license_type"] = "Apache"
                            elif 'gpl' in license_content:
                                analysis["license_type"] = "GPL"
                            else:
                                analysis["license_type"] = "Custom"
                    except:
                        pass
        
        # Determine main language
        if language_count:
            analysis["main_language"] = max(language_count, key=language_count.get)
            analysis["technologies"] = list(set(analysis["technologies"]))
        
        # Try to detect API endpoints (basic Flask/Express detection)
        try:
            if analysis["main_language"] == "Python":
                for file_path in analysis["main_files"]:
                    full_path = os.path.join(directory_path, file_path)
                    if os.path.exists(full_path):
                        with open(full_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                            # Look for Flask routes
                            routes = re.findall(r'@app\.route\(["\']([^"\']+)["\']', content)
                            analysis["api_endpoints"].extend(routes)
            
            elif analysis["main_language"] == "JavaScript":
                for file_path in analysis["main_files"]:
                    full_path = os.path.join(directory_path, file_path)
                    if os.path.exists(full_path):
                        with open(full_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                            # Look for Express routes
                            routes = re.findall(r'app\.(get|post|put|delete)\(["\']([^"\']+)["\']', content)
                            analysis["api_endpoints"].extend([route[1] for route in routes])
        except:
            pass
        
        # Detect project type if not already detected
        if analysis["project_type"] == "unknown":
            if analysis["main_language"] == "Python":
                if any("flask" in str(deps).lower() for deps in analysis["dependencies"].values()):
                    analysis["project_type"] = "Flask Web Application"
                elif any("django" in str(deps).lower() for deps in analysis["dependencies"].values()):
                    analysis["project_type"] = "Django Web Application"
                elif any("fastapi" in str(deps).lower() for deps in analysis["dependencies"].values()):
                    analysis["project_type"] = "FastAPI Application"
                else:
                    analysis["project_type"] = "Python Application"
            
            elif analysis["main_language"] == "JavaScript":
                if any("react" in str(deps).lower() for deps in analysis["dependencies"].values()):
                    analysis["project_type"] = "React Application"
                elif any("vue" in str(deps).lower() for deps in analysis["dependencies"].values()):
                    analysis["project_type"] = "Vue.js Application"
                elif any("express" in str(deps).lower() for deps in analysis["dependencies"].values()):
                    analysis["project_type"] = "Express.js Server"
                else:
                    analysis["project_type"] = "JavaScript Application"
        
        analysis["file_structure"]["total_files"] = total_files
        analysis["file_structure"]["language_distribution"] = language_count
        
    except Exception as e:
        debug_log(f"Error during project analysis: {e}")
    
    return analysis

def generate_readme_content(analysis, template_style="comprehensive", include_badges=True):
    """Generate README content based on project analysis"""
    debug_log(f"Generating README content with style: {template_style}")
    
    project_name = analysis["project_name"].replace("_", " ").replace("-", " ").title()
    
    # Start with title and description
    readme = f"# {project_name}\n\n"
    
    # Add badges if requested
    if include_badges:
        badges = []
        
        if analysis["main_language"]:
            lang_lower = analysis["main_language"].lower()
            badges.append(f"![{analysis['main_language']}](https://img.shields.io/badge/{lang_lower}-blue?style=flat-square&logo={lang_lower})")
        
        if analysis["license_type"]:
            badges.append(f"![License](https://img.shields.io/badge/license-{analysis['license_type']}-green?style=flat-square)")
        
        if analysis["has_tests"]:
            badges.append("![Tests](https://img.shields.io/badge/tests-passing-brightgreen?style=flat-square)")
        
        if analysis["has_docker"]:
            badges.append("![Docker](https://img.shields.io/badge/docker-ready-blue?style=flat-square&logo=docker)")
        
        if badges:
            readme += " ".join(badges) + "\n\n"
    
    # Generate description based on project type
    descriptions = {
        "Flask Web Application": f"A modern web application built with Flask, providing a robust and scalable solution for web development.",
        "Django Web Application": f"A comprehensive web application built with Django, featuring a clean architecture and powerful functionality.",
        "FastAPI Application": f"A high-performance API application built with FastAPI, offering automatic documentation and type validation.",
        "React Application": f"A dynamic frontend application built with React, providing an interactive user experience.",
        "Vue.js Application": f"A progressive web application built with Vue.js, featuring reactive components and modern development practices.",
        "Express.js Server": f"A robust server application built with Express.js, providing RESTful API endpoints and middleware support.",
        "Node.js": f"A Node.js application offering scalable server-side functionality with modern JavaScript features.",
        "Python Application": f"A Python application showcasing clean code practices and powerful functionality."
    }
    
    description = descriptions.get(analysis["project_type"], 
                                   f"A {analysis['main_language'] or 'software'} project designed to provide robust functionality and clean code architecture.")
    
    readme += f"{description}\n\n"
    
    # Table of Contents
    if template_style == "comprehensive":
        readme += """## 📋 Table of Contents

- [Features](#-features)
- [Prerequisites](#-prerequisites)
- [Installation](#-installation)
- [Usage](#-usage)"""
        
        if analysis["api_endpoints"]:
            readme += "\n- [API Endpoints](#-api-endpoints)"
        
        if analysis["has_tests"]:
            readme += "\n- [Testing](#-testing)"
        
        if analysis["has_docker"]:
            readme += "\n- [Docker](#-docker)"
        
        readme += """
- [Project Structure](#-project-structure)
- [Contributing](#-contributing)
- [License](#-license)

"""
    
    # Features section
    readme += "## ✨ Features\n\n"
    
    features = []
    if analysis["main_language"] == "Python":
        if "flask" in str(analysis["dependencies"]).lower():
            features.extend([
                "🌐 RESTful API endpoints",
                "🔧 Modular Flask application structure",
                "📝 Request/response handling"
            ])
        elif "django" in str(analysis["dependencies"]).lower():
            features.extend([
                "🌐 Full-featured web framework",
                "🔐 Built-in authentication system",
                "📊 Admin interface"
            ])
        else:
            features.extend([
                f"🐍 Built with {analysis['main_language']}",
                "🔧 Clean, maintainable code structure"
            ])
    
    elif analysis["main_language"] == "JavaScript":
        if "react" in str(analysis["dependencies"]).lower():
            features.extend([
                "⚛️ Modern React components",
                "🎨 Responsive user interface",
                "🔄 State management"
            ])
        elif "express" in str(analysis["dependencies"]).lower():
            features.extend([
                "🚀 Express.js server framework",
                "🌐 RESTful API design",
                "⚡ Fast and lightweight"
            ])
        else:
            features.extend([
                f"📜 Built with {analysis['main_language']}",
                "🔧 Modern development practices"
            ])
    
    if analysis["has_tests"]:
        features.append("✅ Comprehensive testing suite")
    
    if analysis["has_docker"]:
        features.append("🐳 Docker containerization ready")
    
    if analysis["database_files"]:
        features.append("💾 Database integration")
    
    # Add default features if none detected
    if not features:
        features = [
            "🔧 Clean, maintainable code",
            "📁 Well-organized project structure",
            "🚀 Easy to setup and run"
        ]
    
    for feature in features:
        readme += f"- {feature}\n"
    
    readme += "\n"
    
    # Prerequisites
    readme += "## 📋 Prerequisites\n\n"
    readme += "Before running this project, make sure you have the following installed:\n\n"
    
    if analysis["main_language"] == "Python":
        readme += "- Python 3.7 or higher\n"
        readme += "- pip (Python package manager)\n"
    elif analysis["main_language"] == "JavaScript":
        readme += "- Node.js (v14 or higher)\n"
        readme += "- npm or yarn\n"
    elif analysis["main_language"] == "Java":
        readme += "- Java JDK 11 or higher\n"
        readme += "- Maven or Gradle\n"
    
    if analysis["has_docker"]:
        readme += "- Docker (optional, for containerized deployment)\n"
    
    readme += "\n"
    
    # Installation
    readme += "## 🚀 Installation\n\n"
    readme += "1. **Clone the repository**\n\n"
    readme += "   ```bash\n"
    readme += f"   git clone <repository-url>\n"
    readme += f"   cd {analysis['project_name']}\n"
    readme += "   ```\n\n"
    
    readme += "2. **Install dependencies**\n\n"
    
    if analysis["main_language"] == "Python":
        if "requirements.txt" in [os.path.basename(f) for f in analysis["config_files"]]:
            readme += "   ```bash\n"
            readme += "   pip install -r requirements.txt\n"
            readme += "   ```\n\n"
        else:
            readme += "   ```bash\n"
            readme += "   pip install -e .\n"
            readme += "   ```\n\n"
    
    elif analysis["main_language"] == "JavaScript":
        readme += "   ```bash\n"
        readme += "   npm install\n"
        readme += "   # or\n"
        readme += "   yarn install\n"
        readme += "   ```\n\n"
    
    elif analysis["main_language"] == "Java":
        readme += "   ```bash\n"
        readme += "   mvn install\n"
        readme += "   # or\n"
        readme += "   gradle build\n"
        readme += "   ```\n\n"
    
    # Usage
    readme += "## 💻 Usage\n\n"
    
    if analysis["entry_points"]:
        main_file = analysis["entry_points"][0]
        if analysis["main_language"] == "Python":
            readme += f"Run the application:\n\n"
            readme += "```bash\n"
            readme += f"python {main_file}\n"
            readme += "```\n\n"
        elif analysis["main_language"] == "JavaScript":
            readme += f"Start the application:\n\n"
            readme += "```bash\n"
            readme += f"node {main_file}\n"
            readme += "# or\n"
            readme += "npm start\n"
            readme += "```\n\n"
    else:
        readme += "Detailed usage instructions will be added here.\n\n"
    
    # API Endpoints (if detected)
    if analysis["api_endpoints"]:
        readme += "## 🔗 API Endpoints\n\n"
        readme += "| Endpoint | Method | Description |\n"
        readme += "|----------|--------|-------------|\n"
        
        for endpoint in analysis["api_endpoints"][:10]:  # Limit to first 10
            readme += f"| `{endpoint}` | GET/POST | API endpoint |\n"
        
        readme += "\n"
    
    # Testing
    if analysis["has_tests"]:
        readme += "## 🧪 Testing\n\n"
        readme += "Run the test suite:\n\n"
        
        if analysis["main_language"] == "Python":
            readme += "```bash\n"
            readme += "python -m pytest\n"
            readme += "# or\n"
            readme += "python -m unittest discover\n"
            readme += "```\n\n"
        elif analysis["main_language"] == "JavaScript":
            readme += "```bash\n"
            readme += "npm test\n"
            readme += "# or\n"
            readme += "yarn test\n"
            readme += "```\n\n"
    
    # Docker
    if analysis["has_docker"]:
        readme += "## 🐳 Docker\n\n"
        readme += "Build and run with Docker:\n\n"
        readme += "```bash\n"
        readme += "docker build -t " + analysis["project_name"].lower() + " .\n"
        readme += "docker run -p 8000:8000 " + analysis["project_name"].lower() + "\n"
        readme += "```\n\n"
        readme += "Or use Docker Compose:\n\n"
        readme += "```bash\n"
        readme += "docker-compose up\n"
        readme += "```\n\n"
    
    # Project Structure
    readme += "## 📁 Project Structure\n\n"
    readme += "```\n"
    readme += f"{analysis['project_name']}/\n"
    
    # Add main files to structure
    structure_items = []
    for file in analysis["main_files"][:5]:
        structure_items.append(f"├── {file}")
    
    for file in analysis["config_files"][:3]:
        if file not in analysis["main_files"]:
            structure_items.append(f"├── {file}")
    
    if analysis["has_tests"]:
        structure_items.append("├── tests/")
    
    if analysis["has_docker"]:
        structure_items.append("├── Dockerfile")
    
    structure_items.append("└── README.md")
    
    for item in structure_items:
        readme += item + "\n"
    
    readme += "```\n\n"
    
    # Contributing
    readme += "## 🤝 Contributing\n\n"
    readme += "1. Fork the repository\n"
    readme += "2. Create your feature branch (`git checkout -b feature/amazing-feature`)\n"
    readme += "3. Commit your changes (`git commit -m 'Add some amazing feature'`)\n"
    readme += "4. Push to the branch (`git push origin feature/amazing-feature`)\n"
    readme += "5. Open a Pull Request\n\n"
    
    # License
    readme += "## 📄 License\n\n"
    if analysis["license_type"]:
        readme += f"This project is licensed under the {analysis['license_type']} License - see the [LICENSE](LICENSE) file for details.\n\n"
    else:
        readme += "This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.\n\n"
    
    # Footer
    readme += "---\n\n"
    readme += "**Made with ❤️ by [Your Name]**\n\n"
    readme += "*This README was auto-generated by Claude GitOps Assistant*\n"
    
    return readme

def create_readme_file(directory_path, content, backup_existing=True):
    """Create README.md file with optional backup"""
    readme_path = os.path.join(directory_path, 'README.md')
    
    # Backup existing README if it exists
    if os.path.exists(readme_path) and backup_existing:
        backup_path = readme_path + '.backup'
        counter = 1
        while os.path.exists(backup_path):
            backup_path = f"{readme_path}.backup.{counter}"
            counter += 1
        
        import shutil
        shutil.copy2(readme_path, backup_path)
        debug_log(f"Backed up existing README to: {backup_path}")
    
    # Write new README
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    debug_log(f"Created README.md at: {readme_path}")
    return readme_path

def ai_generate_readme(directory_path=None, template_style="comprehensive", include_badges=True, backup_existing=True, custom_sections=None):
    """
    AI-powered README generation
    
    Args:
        directory_path: Target directory (defaults to current directory)
        template_style: Style of README ("comprehensive", "minimal", "professional")
        include_badges: Whether to include badges
        backup_existing: Whether to backup existing README
        custom_sections: Dict of custom sections to add
    """
    debug_log("=== STARTING AI README GENERATION ===")
    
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
        
        # Analyze project
        debug_log("Analyzing project structure...")
        analysis = analyze_project_for_readme(directory_path)
        
        # Generate README content
        debug_log("Generating README content...")
        readme_content = generate_readme_content(analysis, template_style, include_badges)
        
        # Add custom sections if provided
        if custom_sections:
            for section_title, section_content in custom_sections.items():
                readme_content += f"\n## {section_title}\n\n{section_content}\n\n"
        
        # Create README file
        readme_path = create_readme_file(directory_path, readme_content, backup_existing)
        
        # Calculate stats
        word_count = len(readme_content.split())
        line_count = len(readme_content.split('\n'))
        section_count = readme_content.count('##')
        
        success_msg = f"✅ Successfully generated comprehensive README with {section_count} sections"
        debug_log(success_msg)
        
        return {
            "status": "success",
            "message": success_msg,
            "readme_path": readme_path,
            "project_analysis": analysis,
            "statistics": {
                "word_count": word_count,
                "line_count": line_count,
                "sections": section_count,
                "template_style": template_style
            },
            "content_preview": readme_content[:1000] + "..." if len(readme_content) > 1000 else readme_content
        }
        
    except Exception as e:
        error_msg = f"README generation failed: {str(e)}"
        debug_log(f"❌ {error_msg}")
        
        return {
            "status": "error",
            "message": str(e),
            "details": {
                "directory_path": directory_path,
                "directory_exists": os.path.exists(directory_path) if directory_path else False
            }
        }

def ai_readme_generator_skill(input_data):
    """
    Main skill function for AI README generation
    Expected input_data format:
    {
        "directory_path": "/path/to/project" (optional, defaults to current directory),
        "template_style": "comprehensive" (optional: "comprehensive", "minimal", "professional"),
        "include_badges": true (optional),
        "backup_existing": true (optional),
        "custom_sections": {"Custom Section": "Custom content"} (optional)
    }
    """
    debug_log("AI README Generator Skill activated")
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
    template_style = input_data.get("template_style", "comprehensive")
    include_badges = input_data.get("include_badges", True)
    backup_existing = input_data.get("backup_existing", True)
    custom_sections = input_data.get("custom_sections")
    
    return ai_generate_readme(directory_path, template_style, include_badges, backup_existing, custom_sections)

# Alias for backwards compatibility
def main(input_data):
    """Main entry point"""
    return ai_readme_generator_skill(input_data)

if __name__ == "__main__":
    # Test the skill
    test_data = {
        "directory_path": ".",
        "template_style": "comprehensive",
        "include_badges": True
    }
    
    result = ai_readme_generator_skill(test_data)
    print(json.dumps(result, indent=2))