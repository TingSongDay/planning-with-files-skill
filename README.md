# planning-with-files-skill

An **OpenClaw skill** that breaks complex goals into actionable steps, persists the plan and progress in local files, and iteratively executes, verifies, and revises each step until the goal is complete.

Converted from [othmanadi/planning-with-files](https://github.com/othmanadi/planning-with-files).

## Installation

```bash
pip install -r requirements.txt
```

### Quick Start

```python
from planning_with_files import PlanningWithFilesSkill

skill = PlanningWithFilesSkill(workspace_dir="./my_project")

system_prompt = skill.get_system_prompt()
tool_schemas  = skill.get_tool_schemas()

result = skill.handle_tool_call("create_plan", {
    "goal": "Build a CLI app",
    "steps": [
        {"title": "Setup project", "description": "Create project structure"},
        {"title": "Write CLI", "description": "Implement argparse commands"},
    ]
})
```

## Tools

| Tool | Description |
| --- | --- |
| `create_plan` | Decompose a goal into ordered steps |
| `read_plan` | Read current plan with step statuses |
| `update_step_status` | Mark a step as pending/in_progress/done/failed |
| `revise_plan` | Add, remove, or reorder steps |
| `execute_step` | Begin the next pending step |
| `get_progress` | Get completion summary |
| `write_file` | Create/overwrite a workspace file |
| `read_file` | Read a workspace file |
| `append_to_file` | Append to a workspace file |
| `list_files` | List all workspace files |
| `delete_file` | Delete a workspace file |

## License

MIT
