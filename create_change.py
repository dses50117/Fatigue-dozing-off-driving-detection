import os
import re
import sys
import argparse
import datetime
from pathlib import Path

# Configuration
CHANGES_DIR = Path("final-report/openspec/changes")
README_PATH = CHANGES_DIR / "README.md"

def get_next_change_number():
    """
    Scans the changes directory to find the highest numbered change
    and returns the next number in the sequence.
    """
    if not CHANGES_DIR.exists():
        print(f"Error: Directory {CHANGES_DIR} not found.")
        sys.exit(1)

    max_num = 0
    pattern = re.compile(r"^(\d{2})-")

    print(f"Scanning {CHANGES_DIR} for existing changes...")
    
    for item in CHANGES_DIR.iterdir():
        if item.is_dir():
            match = pattern.match(item.name)
            if match:
                num = int(match.group(1))
                if num > max_num:
                    max_num = num
    
    next_num = max_num + 1
    return next_num

def create_change_scaffold(change_num: int, verb: str, description: str):
    """
    Creates the directory structure and initial files for a new change.
    """
    prefix = f"{change_num:02d}"
    
    # Sanitize description for folder name
    safe_desc = re.sub(r"[^a-zA-Z0-9-]", "-", description.strip().lower())
    safe_desc = re.sub(r"-+", "-", safe_desc)  # collapse multiple dashes
    
    # Sanitize verb
    safe_verb = verb.strip().lower()

    folder_name = f"{prefix}-{safe_verb}-{safe_desc}"
    change_path = CHANGES_DIR / folder_name
    
    if change_path.exists():
        print(f"Error: Change directory {change_path} already exists!")
        sys.exit(1)
        
    print(f"Creating new change: {folder_name}")
    
    # Create directories
    change_path.mkdir(parents=True)
    (change_path / "specs").mkdir()
    
    # 1. Create proposal.md
    create_proposal(change_path, change_num, verb, description)
    
    # 2. Create tasks.md
    create_tasks(change_path)
    
    # 3. Create placeholder spec delta
    create_spec_delta(change_path)

    # 4. Update README
    update_readme(folder_name, change_num, verb, description)
    
    print(f"\n[SUCCESS] Change scaffolded at: {change_path}")
    print(f"Next steps:")
    print(f"1. Edit {change_path}/proposal.md")
    print(f"2. Define tasks in {change_path}/tasks.md")
    print(f"3. Add spec deltas in {change_path}/specs/")

def create_proposal(path: Path, num: int, verb: str, desc: str):
    today = datetime.date.today().isoformat()
    content = f"""# {num:02d} - {verb.title()} {desc}

**Status**: Proposed
**Created**: {today}
**Author**: {os.getenv('USERNAME', 'user')}

## Summary

[Brief summary of what this change accomplishes]

## Motivation

[Why is this change necessary? What problem does it solve?]

## Changes Made

### Key Changes
- [Change 1]
- [Change 2]

## Impact
- Affected specs: [list capabilities]
- Affected code: [key files]

"""
    with open(path / "proposal.md", "w", encoding="utf-8") as f:
        f.write(content)

def create_tasks(path: Path):
    content = """# Implementation Tasks

## 1. Implementation
- [ ] 1.1 Create core logic
- [ ] 1.2 Update integration points
- [ ] 1.3 Add tests
- [ ] 1.4 Verify implementation

## 2. Documentation
- [ ] 2.1 Update specs
- [ ] 2.2 Update user guide
"""
    with open(path / "tasks.md", "w", encoding="utf-8") as f:
        f.write(content)

def create_spec_delta(path: Path):
    # Create a dummy category folder and spec file as an example
    category_dir = path / "specs" / "example_capability"
    category_dir.mkdir(parents=True, exist_ok=True)
    
    content = """## ADDED Requirements
### Requirement: New Feature Requirement
The system SHALL ...

#### Scenario: Happy path
- **WHEN** ...
- **THEN** ...
"""
    with open(category_dir / "spec.md", "w", encoding="utf-8") as f:
        f.write(content)

def update_readme(folder_name: str, num: int, verb: str, desc: str):
    if not README_PATH.exists():
        print("Warning: README.md not found in changes directory. Skipping update.")
        return

    entry = f"""
### [{num:02d} - {verb.title()} {desc}](file:///{CHANGES_DIR.resolve()}/{folder_name}/proposal.md)
**Status**: 📝 Proposed
**Created**: {datetime.date.today().isoformat()}

[Pending description]

---
"""
    
    try:
        with open(README_PATH, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        # Insert after "## Active Changes"
        insert_idx = -1
        for i, line in enumerate(lines):
            if "## Active Changes" in line:
                insert_idx = i + 2 # Skip header and blank line
                break
        
        if insert_idx != -1:
            lines.insert(insert_idx, entry)
            
            with open(README_PATH, "w", encoding="utf-8") as f:
                f.writelines(lines)
            print("Updated changes/README.md")
        else:
            print("Could not find '## Active Changes' section in README.md")
            
    except Exception as e:
        print(f"Error updating README: {e}")

def main():
    print("=== OpenSpec Auto-Numbering Change Creator ===")
    
    # Check if we are in the right relative path, or adjust
    global CHANGES_DIR, README_PATH
    if not CHANGES_DIR.exists():
        # Try finding it relative to current script if run from root
        script_dir = Path(__file__).parent
        potential_path = script_dir / "final-report/openspec/changes"
        if potential_path.exists():
            CHANGES_DIR = potential_path
            README_PATH = CHANGES_DIR / "README.md"
        else:
            # Maybe we are already inside final-report?
            potential_path_2 = Path("openspec/changes")
            if potential_path_2.exists():
                CHANGES_DIR = potential_path_2
                README_PATH = CHANGES_DIR / "README.md"
            else:
                 # Fallback: create if missing? No, safer to fail.
                 print(f"Could not locate openspec/changes directory. Checked:")
                 print(f" - {CHANGES_DIR}")
                 print(f" - {potential_path}")
                 print(f" - {potential_path_2}")
                 sys.exit(1)

    next_num = get_next_change_number()
    print(f"Next Change ID: {next_num:02d}")
    
    if len(sys.argv) > 1:
        # Args provided
        verb = sys.argv[1]
        desc = " ".join(sys.argv[2:])
    else:
        # Interactive
        verb = input("Enter change verb (e.g., add, update, fix): ").strip()
        desc = input("Enter short description: ").strip()
        
    if not verb or not desc:
        print("Verb and description are required.")
        sys.exit(1)
        
    create_change_scaffold(next_num, verb, desc)

if __name__ == "__main__":
    main()
