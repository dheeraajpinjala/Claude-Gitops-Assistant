# main.py

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
import importlib.util
import os
import traceback

app = FastAPI()

# Get the directory where this script is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SKILLS_DIR = os.path.join(BASE_DIR, "skills")

print(f"FastAPI starting...")
print(f"BASE_DIR: {BASE_DIR}")
print(f"SKILLS_DIR: {SKILLS_DIR}")
print(f"Current working directory: {os.getcwd()}")

@app.get("/")
async def root():
    return {
        "message": "Claude GitOps Assistant API", 
        "base_dir": BASE_DIR,
        "skills_dir": SKILLS_DIR,
        "cwd": os.getcwd(),
        "skills_exist": os.path.exists(SKILLS_DIR)
    }

@app.post("/run_tool")
async def run_tool(request: Request):
    try:
        data = await request.json()
        tool_name = data.get("tool_name")
        args = data.get("args", {})
        
        print(f"=== RECEIVED REQUEST ===")
        print(f"tool_name: {tool_name}")
        print(f"args: {args}")
        print(f"Current working directory: {os.getcwd()}")
        print(f"BASE_DIR: {BASE_DIR}")
        print(f"SKILLS_DIR: {SKILLS_DIR}")

        if not tool_name:
            print(f"ERROR: Missing tool_name")
            raise HTTPException(status_code=400, detail="Missing 'tool_name'")

        skill_path = os.path.join(SKILLS_DIR, f"{tool_name}.py")
        
        print(f"Looking for skill at: {skill_path}")
        print(f"Skills directory exists: {os.path.exists(SKILLS_DIR)}")
        print(f"Skill file exists: {os.path.exists(skill_path)}")
        
        # List all files in skills directory
        if os.path.exists(SKILLS_DIR):
            files_in_skills = os.listdir(SKILLS_DIR)
            print(f"Files in skills directory: {files_in_skills}")
        else:
            print(f"Skills directory does not exist!")

        if not os.path.exists(skill_path):
            # List available skills for debugging
            if os.path.exists(SKILLS_DIR):
                available_skills = [f.replace('.py', '') for f in os.listdir(SKILLS_DIR) if f.endswith('.py')]
                print(f"Available skills: {available_skills}")
                raise HTTPException(
                    status_code=404, 
                    detail=f"No skill script found for '{tool_name}'. Available skills: {available_skills}. Looking in: {SKILLS_DIR}"
                )
            else:
                raise HTTPException(
                    status_code=404, 
                    detail=f"Skills directory not found: {SKILLS_DIR}"
                )

        print(f"Loading skill from: {skill_path}")
        
        # Load the script dynamically
        spec = importlib.util.spec_from_file_location(tool_name, skill_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        # Call the main() function in the skill file
        if not hasattr(module, "main"):
            print(f"ERROR: main() function not found in {tool_name}.py")
            raise HTTPException(status_code=500, detail=f"'main' function not found in {tool_name}.py")

        print(f"Calling {tool_name}.main() with args: {args}")
        result = module.main(**args)
        print(f"Result from {tool_name}.main(): {result}")
        
        return {"status": "success", "output": result}

    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        print(f"UNEXPECTED ERROR: {str(e)}")
        print(f"Full traceback: {traceback.format_exc()}")
        return JSONResponse(
            status_code=500,
            content={"status": "error", "message": str(e), "trace": traceback.format_exc()}
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)