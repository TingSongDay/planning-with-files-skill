from __future__ import annotations
from typing import Dict, List
from .file_store import FileStore
from .models import Plan, PlanStep, StepStatus

class Planner:
    def __init__(self, workspace_dir="./workspace", plan_filename="plan.json", max_retries=3, auto_advance=True):
        self.store = FileStore(workspace_dir, plan_filename)
        self.max_retries = max_retries
        self.auto_advance = auto_advance

    def create_plan(self, goal: str, steps: List[Dict[str, str]]) -> Plan:
        if self.store.plan_exists():
            raise RuntimeError("A plan already exists. Use revise_plan or delete the plan file first.")
        plan_steps = [PlanStep(index=i, title=s["title"], description=s["description"]) for i, s in enumerate(steps)]
        plan = Plan(goal=goal, steps=plan_steps)
        self.store.save_plan(plan)
        return plan

    def read_plan(self) -> Plan:  
        plan = self.store.load_plan()  
        if plan is None:  
            raise FileNotFoundError("No plan found. Create one first.")  
        return plan  

    def get_progress(self) -> dict:  
        return self.read_plan().progress  

    def update_step_status(self, step_index: int, status: str, output: str | None = None) -> PlanStep:  
        plan = self.read_plan()  
        step = self._get_step(plan, step_index)  
        step.mark(StepStatus(status), output)  
        if all(s.status in (StepStatus.DONE, StepStatus.SKIPPED) for s in plan.steps):  
            plan.status = "completed"  
        elif any(s.status == StepStatus.FAILED for s in plan.steps):  
            if step.retries >= self.max_retries:  
                plan.status = "failed"  
        self.store.save_plan(plan)  
        return step  

    def revise_plan(self, add_steps=None, remove_indices=None, reorder=None) -> Plan:  
        plan = self.read_plan()  
        if remove_indices:  
            for idx in sorted(remove_indices, reverse=True):  
                plan.steps = [s for s in plan.steps if s.index != idx]  
        if add_steps:  
            next_idx = max((s.index for s in plan.steps), default=-1) + 1  
            for i, s in enumerate(add_steps):  
                plan.steps.append(PlanStep(index=next_idx + i, title=s["title"], description=s["description"]))  
        if reorder:  
            lookup = {s.index: s for s in plan.steps}  
            plan.steps = [lookup[i] for i in reorder if i in lookup]  
            for new_pos, s in enumerate(plan.steps):  
                s.index = new_pos  
        plan.status = "active"  
        self.store.save_plan(plan)  
        return plan  

    def begin_next_step(self) -> PlanStep | None:  
        plan = self.read_plan()  
        step = plan.next_pending_step  
        if step is None:  
            return None  
        step.mark(StepStatus.IN_PROGRESS)  
        self.store.save_plan(plan)  
        return step  

    def complete_step(self, step_index: int, output: str, files_created=None) -> PlanStep:  
        plan = self.read_plan()  
        step = self._get_step(plan, step_index)  
        step.mark(StepStatus.DONE, output)  
        if files_created:  
            step.files_created.extend(files_created)  
        if all(s.status in (StepStatus.DONE, StepStatus.SKIPPED) for s in plan.steps):  
            plan.status = "completed"  
        self.store.save_plan(plan)  
        return step  

    def fail_step(self, step_index: int, error: str) -> PlanStep:  
        plan = self.read_plan()  
        step = self._get_step(plan, step_index)  
        step.retries += 1  
        if step.retries >= self.max_retries:  
            step.mark(StepStatus.FAILED, error)  
        else:  
            step.mark(StepStatus.PENDING, f"Retry #{step.retries}: {error}")  
        self.store.save_plan(plan)  
        return step  

    def write_file(self, path, content):  
        return self.store.write_file(path, content)  
    def read_file(self, path):  
        return self.store.read_file(path)  
    def append_to_file(self, path, content):  
        return self.store.append_to_file(path, content)  
    def delete_file(self, path):  
        return self.store.delete_file(path)  
    def list_files(self):  
        return self.store.list_files()  

    @staticmethod  
    def _get_step(plan: Plan, index: int) -> PlanStep:  
        for s in plan.steps:  
            if s.index == index:  
                return s  
        raise IndexError(f"Step {index} not found in plan.")
