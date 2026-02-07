from __future__ import annotations
import shutil
from pathlib import Path
from typing import List, Optional
from .models import Plan

class FileStore:
    def __init__(self, workspace_dir: str = "./workspace", plan_filename: str = "plan.json"):
        self.root = Path(workspace_dir).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.plan_path = self.root / plan_filename

    def save_plan(self, plan: Plan) -> str:
        plan.touch()
        self.plan_path.write_text(plan.model_dump_json(indent=2), encoding="utf-8")
        return str(self.plan_path)

    def load_plan(self) -> Optional[Plan]:  
        if not self.plan_path.exists():  
            return None  
        return Plan.model_validate_json(self.plan_path.read_text(encoding="utf-8"))  

    def plan_exists(self) -> bool:  
        return self.plan_path.exists()  

    def _resolve(self, relative_path: str) -> Path:  
        target = (self.root / relative_path).resolve()  
        if not str(target).startswith(str(self.root)):  
            raise PermissionError(f"Path escapes workspace: {relative_path}")  
        return target  

    def write_file(self, relative_path: str, content: str) -> str:  
        p = self._resolve(relative_path)  
        p.parent.mkdir(parents=True, exist_ok=True)  
        p.write_text(content, encoding="utf-8")  
        return str(p)  

    def read_file(self, relative_path: str) -> str:  
        p = self._resolve(relative_path)  
        if not p.exists():  
            raise FileNotFoundError(f"File not found: {relative_path}")  
        return p.read_text(encoding="utf-8")  

    def append_to_file(self, relative_path: str, content: str) -> str:  
        p = self._resolve(relative_path)  
        if not p.exists():  
            raise FileNotFoundError(f"File not found: {relative_path}")  
        with p.open("a", encoding="utf-8") as f:  
            f.write(content)  
        return str(p)  

    def delete_file(self, relative_path: str) -> str:  
        p = self._resolve(relative_path)  
        if p.is_dir():  
            shutil.rmtree(p)  
        elif p.exists():  
            p.unlink()  
        else:  
            raise FileNotFoundError(f"File not found: {relative_path}")  
        return f"Deleted {relative_path}"  

    def list_files(self) -> List[str]:  
        return [str(item.relative_to(self.root)) for item in sorted(self.root.rglob("*")) if item.is_file()]
