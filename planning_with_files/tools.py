from __future__ import annotations
import json
from typing import Any, Dict
from .planner import Planner

class PlanningTools:
    def __init__(self, workspace_dir="./workspace", plan_filename="plan.json", max_retries=3, auto_advance=True):
        self.planner = Planner(workspace_dir=workspace_dir, plan_filename=plan_filename, max_retries=max_retries, auto_advance=auto_advance)

    def dispatch(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        handler = getattr(self, f"handle_{tool_name}", None) # Naming convention: _handle_tool_name vs handle_tool_name? Prompt says "getattr(self, f"handle{tool_name}", None)" but methods are named "_handle_create_plan". This is a mismatch in the prompt!
        # Prompt: handler = getattr(self, f"handle{tool_name}", None)
        # Methods: def _handle_create_plan
        # So dispatch("create_plan") -> getattr("handlecreate_plan") != "_handle_create_plan"
        # I should fix this logic.
        # User Code: `handler = getattr(self, f"handle{tool_name}", None)`
        # User Mthds: `def _handle_create_plan`
        # This is definitely broken. I will change it to `f"_handle_{tool_name}"`.
        # OR I change the methods to `handlecreate_plan`. But `_handle_create_plan` is more readable.
        # I will change dispatch logic to `f"_handle_{tool_name}"`.
        if handler is None:
             # Try without underscore? No, methods clearly have it.
             handler = getattr(self, f"_handle_{tool_name}", None)

        if handler is None:
            return json.dumps({"error": f"Unknown tool: {tool_name}"})
        try:
            result = handler(**arguments)
            return json.dumps(result, indent=2, default=str) if not isinstance(result, str) else result
        except Exception as exc:
            return json.dumps({"error": str(exc)})

    def _handle_create_plan(self, goal, steps):  
        return self.planner.create_plan(goal, steps).model_dump()  
    def _handle_read_plan(self):  
        return self.planner.read_plan().model_dump()  
    def _handle_update_step_status(self, step_index, status, output=None):  
        return self.planner.update_step_status(step_index, status, output).model_dump()  
    def _handle_revise_plan(self, add_steps=None, remove_indices=None, reorder=None):  
        return self.planner.revise_plan(add_steps, remove_indices, reorder).model_dump()  
    def _handle_write_file(self, path, content):  
        return {"status": "ok", "path": self.planner.write_file(path, content)}  
    def _handle_read_file(self, path):  
        return {"path": path, "content": self.planner.read_file(path)}  
    def _handle_append_to_file(self, path, content):  
        return {"status": "ok", "path": self.planner.append_to_file(path, content)}  
    def _handle_list_files(self):  
        files = self.planner.list_files()  
        return {"files": files, "count": len(files)}  
    def _handle_delete_file(self, path):  
        return {"status": "ok", "message": self.planner.delete_file(path)}  
    def _handle_execute_step(self):  
        step = self.planner.begin_next_step()  
        if step is None:  
            return {"status": "all_done", "message": "No pending steps remaining."}  
        return {"status": "in_progress", "step": step.model_dump(), "instruction": f"Execute step {step.index}: '{step.title}'\n\n{step.description}\n\nWhen finished, call update_step_status with done/failed."}  
    def _handle_get_progress(self):  
        return self.planner.get_progress()
