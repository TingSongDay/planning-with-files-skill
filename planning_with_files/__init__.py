from __future__ import annotations
import json
from pathlib import Path
from typing import Any, Dict, List
from .models import Plan, PlanStep, StepStatus
from .planner import Planner
from .file_store import FileStore
from .tools import PlanningTools

_SKILL_DIR = Path(__file__).parent 
# Note: Prompt said "Path(file).parent", but 'file' variable is not defined unless it meant '__file__'. I will correct to '__file__'.

class PlanningWithFilesSkill:
    def __init__(self, workspace_dir="./workspace", plan_filename="plan.json", max_retries=3, auto_advance=True):
        self._tools = PlanningTools(workspace_dir=workspace_dir, plan_filename=plan_filename, max_retries=max_retries, auto_advance=auto_advance)

    @staticmethod
    def get_system_prompt() -> str:
        return (_SKILL_DIR / "prompt.md").read_text(encoding="utf-8")

    @staticmethod  
    def get_tool_schemas() -> List[Dict[str, Any]]:  
        return json.loads((_SKILL_DIR / "schemas.json").read_text(encoding="utf-8"))["tools"]  

    def handle_tool_call(self, tool_name: str, arguments: Dict[str, Any]) -> str:  
        return self._tools.dispatch(tool_name, arguments)  

    @staticmethod  
    def metadata() -> Dict[str, Any]:  
        import yaml  
        return yaml.safe_load((_SKILL_DIR / "skill.yaml").read_text(encoding="utf-8"))

__all__ = ["PlanningWithFilesSkill", "PlanningTools", "Planner", "FileStore", "Plan", "PlanStep", "StepStatus"]
