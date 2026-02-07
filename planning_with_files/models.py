from __future__ import annotations
import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field

class StepStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    FAILED = "failed"
    SKIPPED = "skipped"

class PlanStep(BaseModel):
    id: str = Field(default_factory=lambda: uuid.uuid4().hex[:8])
    index: int
    title: str
    description: str
    status: StepStatus = StepStatus.PENDING
    output: Optional[str] = None
    files_created: List[str] = Field(default_factory=list)
    retries: int = 0
    updated_at: Optional[str] = None

    def mark(self, status: StepStatus, output: str | None = None) -> None:
        self.status = status
        self.output = output
        self.updated_at = datetime.now(timezone.utc).isoformat()

class Plan(BaseModel):
    goal: str
    steps: List[PlanStep] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    status: str = "active"

    @property
    def next_pending_step(self) -> PlanStep | None:
        for s in self.steps:
            if s.status == StepStatus.PENDING:
                return s
        return None

    @property  
    def progress(self) -> dict:  
        total = len(self.steps)  
        done = sum(1 for s in self.steps if s.status == StepStatus.DONE)  
        failed = sum(1 for s in self.steps if s.status == StepStatus.FAILED)  
        return {  
            "total": total, "done": done, "failed": failed,  
            "pending": total - done - failed,  
            "percent_complete": round(done / total * 100, 1) if total else 0.0,  
        }  

    def touch(self) -> None:  
        self.updated_at = datetime.now(timezone.utc).isoformat()
