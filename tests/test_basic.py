"""Smoke tests for the planning skill."""
import json
import shutil
import tempfile
import sys
import os
from pathlib import Path

# Add project root to path so we can import planning_with_files
sys.path.insert(0, str(Path(__file__).parent.parent))

from planning_with_files import PlanningWithFilesSkill


def test_create_and_read_plan():
    with tempfile.TemporaryDirectory() as tmp:
        skill = PlanningWithFilesSkill(workspace_dir=tmp)
        
        # Create
        result = json.loads(skill.handle_tool_call("create_plan", {
            "goal": "Test goal",
            "steps": [
                {"title": "Step 1", "description": "Do first thing"},
                {"title": "Step 2", "description": "Do second thing"},
            ]
        }))
        assert result["goal"] == "Test goal"
        assert len(result["steps"]) == 2

        # Read
        result = json.loads(skill.handle_tool_call("read_plan", {}))
        assert result["status"] == "active"

        # Progress
        progress = json.loads(skill.handle_tool_call("get_progress", {}))
        assert progress["total"] == 2
        assert progress["done"] == 0

        # Execute step
        step = json.loads(skill.handle_tool_call("execute_step", {}))
        assert step["status"] == "in_progress"
        assert step["step"]["index"] == 0

        # Complete step
        result = json.loads(skill.handle_tool_call("update_step_status", {
            "step_index": 0, "status": "done", "output": "Finished"
        }))
        assert result["status"] == "done"


def test_file_operations():
    with tempfile.TemporaryDirectory() as tmp:
        skill = PlanningWithFilesSkill(workspace_dir=tmp)

        # Write
        result = json.loads(skill.handle_tool_call("write_file", {
            "path": "hello.txt", "content": "Hello world"
        }))
        assert result["status"] == "ok"

        # Read
        result = json.loads(skill.handle_tool_call("read_file", {"path": "hello.txt"}))
        assert result["content"] == "Hello world"

        # List
        result = json.loads(skill.handle_tool_call("list_files", {}))
        assert "hello.txt" in result["files"]

        # Delete
        result = json.loads(skill.handle_tool_call("delete_file", {"path": "hello.txt"}))
        assert result["status"] == "ok"


if __name__ == "__main__":
    test_create_and_read_plan()
    test_file_operations()
    print("✅ All tests passed!")
