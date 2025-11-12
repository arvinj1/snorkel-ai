# Snorkel AI Task Implementation Template

Based on successful completion of `cmake-plugin-pic-linking` task.

**NOTE:** This template applies to ALL task types:
- ✅ C/C++ projects (CMake, compilation)
- ✅ Python scripts and projects
- ✅ Bash/Shell scripts
- ✅ Mixed language projects
- ✅ Data processing tasks
- ✅ System administration tasks

## Overview
This template outlines the standard workflow for implementing Terminal-Bench tasks for Snorkel AI.

## Phase 1: Task Setup & Validation

### 1.1 Environment Verification
- [ ] Verify Docker daemon is running: `docker info`
- [ ] Confirm Docker version compatibility
- [ ] Check `uv` package manager availability: `uv --version`
- [ ] Verify Git configuration: `git config --list`

### 1.2 Task Structure (Language Agnostic)
```
tasks/[task-name]/
├── .dockerignore              # Docker build ignore patterns
├── Dockerfile                 # Container image definition
├── docker-compose.yaml        # Multi-container orchestration
├── task.yaml                  # Task metadata and configuration
├── solution.sh                # Reference solution script (entry point)
├── run-tests.sh              # Test execution harness
├── src/                       # Source code directory (varies by task type)
│   ├── main.py               # Python entry point (if applicable)
│   ├── solution.sh           # Bash implementation (if applicable)
│   ├── *.cpp / *.h           # C++ source files (if applicable)
│   ├── Makefile / CMakeLists.txt  # Build configuration
│   └── dependencies/         # External libraries or data
└── tests/
    ├── test_*.py             # Pytest test suite
    ├── test_*.sh             # Bash tests (if applicable)
    └── fixtures/             # Test data and fixtures
```

## Phase 2: Dockerfile Configuration

### 2.1 Base Image Selection
```dockerfile
FROM ghcr.io/laude-institute/t-bench/ubuntu-24-04:20250624
```

### 2.2 Language-Specific Package Installation

#### **For C/C++ Projects**
```dockerfile
apt-get install -y --no-install-recommends \
    build-essential \
    cmake \
    gcc \
    g++ \
    gdb \
    make \
    binutils
```

#### **For Python Projects**
```dockerfile
apt-get install -y --no-install-recommends \
    python3 \
    python3-pip \
    python3-venv \
    python3-dev
```

#### **For Bash/Shell Scripts**
```dockerfile
apt-get install -y --no-install-recommends \
    bash \
    coreutils \
    curl \
    wget \
    grep \
    sed \
    awk
```

#### **Common Utilities (All Projects)**
```dockerfile
apt-get install -y --no-install-recommends \
    file \
    git \
    vim \
    less
```

### 2.3 Dockerfile Best Practices (All Languages)
- ✅ Use available package versions (DO NOT pin strictly)
- ✅ Remove `/var/lib/apt/lists/*` after install
- ✅ Set `WORKDIR /app`
- ✅ Copy source files before running commands
- ✅ DO NOT include tests or solution in final image
- ✅ DO NOT install test-only dependencies in image; install in run-tests.sh
- ✅ Minimize layer count by combining RUN commands
- ✅ Use .dockerignore to exclude unnecessary files

### 2.4 Example Dockerfile Patterns

**Python Project:**
```dockerfile
FROM ghcr.io/laude-institute/t-bench/ubuntu-24-04:20250624
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 python3-pip python3-venv && \
    rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src /app/
CMD ["python3", "main.py"]
```

**Bash Script Project:**
```dockerfile
FROM ghcr.io/laude-institute/t-bench/ubuntu-24-04:20250624
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends \
    bash curl wget jq && \
    rm -rf /var/lib/apt/lists/*
COPY src /app/
RUN chmod +x /app/*.sh
CMD ["/app/solution.sh"]
```

**Mixed C++/Python Project:**
```dockerfile
FROM ghcr.io/laude-institute/t-bench/ubuntu-24-04:20250624
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential cmake gcc g++ python3 python3-pip python3-venv && \
    rm -rf /var/lib/apt/lists/*
COPY CMakeLists.txt src /app/
RUN mkdir -p /app/build && cd /app/build && cmake .. && cmake --build .
```

## Phase 3: Docker Compose Configuration

### 3.1 Template Format (All Projects)
```yaml
services:
  client:
    build:
      dockerfile: Dockerfile
    image: ${T_BENCH_TASK_DOCKER_CLIENT_IMAGE_NAME}
    container_name: ${T_BENCH_TASK_DOCKER_CLIENT_CONTAINER_NAME}
    command: ["sh", "-c", "sleep infinity"]
    environment:
      - TEST_DIR=${T_BENCH_TEST_DIR}
    volumes:
      - ${T_BENCH_TASK_LOGS_PATH}:${T_BENCH_CONTAINER_LOGS_PATH}
      - ${T_BENCH_TASK_AGENT_LOGS_PATH}:${T_BENCH_CONTAINER_AGENT_LOGS_PATH}
```

### 3.2 Key Points
- Use environment variables prefixed with `T_BENCH_*`
- Command should be `sleep infinity` to keep container alive
- DO NOT use hardcoded container names or paths
- Volumes mount test output locations for TB harness

## Phase 4: Test Harness Implementation

### 4.1 run-tests.sh Structure (All Projects)
```bash
#!/bin/bash
set -e

echo "=========================================="
echo "[Task Name] - Test Suite"
echo "=========================================="

# Step 1: Install test dependencies
echo "Step 1: Installing test dependencies..."
apt-get update -qq
apt-get install -y --no-install-recommends curl

# Install uv
curl -fsSL https://astral.sh/uv/install.sh | sh
source $HOME/.local/bin/env

# Step 2: Create virtual environment
echo "Step 2: Setting up test environment..."
uv venv .tbench-testing
source .tbench-testing/bin/activate

# Step 3: Install test packages
echo "Step 3: Installing pytest and dependencies..."
pip install pytest==8.2.0 numpy==1.26.4

# Step 4: Verify prerequisites (language-specific)
echo "Step 4: Verifying prerequisites..."
# For C/C++: check binaries exist
if [ ! -f /app/build/output ]; then
  echo "ERROR: /app/build/output not found"
  exit 1
fi

# For Python: check modules importable
# python3 -c "import mymodule"

# For Bash: check scripts exist and are executable
# test -x /app/solution.sh || exit 1

# Step 5: Run test suite
echo "Step 5: Running test suite..."
pytest tests/test_outputs.py -v --tb=short

echo "=========================================="
echo "All tests passed!"
echo "=========================================="
```

### 4.2 Expected Output
- All pytest tests should pass
- Test output captured for TB harness
- Exit code 0 on success, non-zero on failure
- Clear error messages for debugging

## Phase 5: Test Suite (pytest) - All Languages

### 5.1 Python Test Example
```python
import subprocess
import os
import pytest

def test_script_executable():
    """Verify solution script exists and is executable."""
    assert os.path.exists("/app/solution.sh")
    assert os.access("/app/solution.sh", os.X_OK)

def test_script_runs_successfully():
    """Verify solution script executes without error."""
    result = subprocess.run(["/app/solution.sh"], capture_output=True)
    assert result.returncode == 0

def test_output_format():
    """Verify output matches expected format."""
    result = subprocess.run(["/app/solution.sh"], capture_output=True, text=True)
    lines = result.stdout.strip().split("\n")
    assert len(lines) > 0
    assert "expected_string" in result.stdout
```

### 5.2 Bash Test Example
```bash
#!/bin/bash
# tests/test_solution.sh

test_script_exists() {
    test -f /app/solution.sh || exit 1
    test -x /app/solution.sh || exit 1
}

test_script_runs() {
    /app/solution.sh > /tmp/output.txt 2>&1
    test $? -eq 0 || exit 1
}

test_output_valid() {
    grep "expected_pattern" /tmp/output.txt || exit 1
}

run_all_tests() {
    test_script_exists && echo "✓ Script exists and is executable"
    test_script_runs && echo "✓ Script runs successfully"
    test_output_valid && echo "✓ Output format valid"
}

run_all_tests
```

### 5.3 Best Practices (All Languages)
- ✅ Descriptive test docstrings/comments
- ✅ Test one behavior per test function
- ✅ Use clear assertions
- ✅ Avoid hardcoded magic strings
- ✅ Make 10-20 test cases total
- ✅ Test both success and failure cases
- ✅ Verify output format and content
- ✅ Test edge cases

## Phase 6: Solution Implementation

### 6.1 solution.sh Entry Point

**Python Project:**
```bash
#!/bin/bash
cd /app
python3 -m src.main "$@"
```

**Bash-Only Project:**
```bash
#!/bin/bash
# Solution script - can be executed directly
cd /app
source src/solution.sh
main "$@"
```

**C/C++ Project:**
```bash
#!/bin/bash
cd /app/build
./solution "$@"
```

### 6.2 Requirements
- solution.sh must be executable
- Should complete successfully (exit 0)
- Should demonstrate task completion
- Must be runnable from any working directory

## Phase 7: Build & Testing Workflow

### 7.1 Docker Image Build
```bash
cd /Users/aravind/work/snorkel-ai/snorkel-tb-tasks
docker build -t [task-name]:latest tasks/[task-name] --progress=plain
```

### 7.2 Manual Container Test

**For All Project Types:**
```bash
docker run --rm -it \
  -v $(pwd)/tasks/[task-name]:/workspace \
  -w /workspace \
  [task-name]:latest bash

# Inside container:
bash run-tests.sh
```

**C/C++ Projects (additional):**
```bash
# Inside container:
mkdir -p /app/build
cd /app/build
cmake ..
cmake --build . --parallel
bash /app/run-tests.sh
```

**Python Projects (additional):**
```bash
# Inside container:
python3 -m pip install -r requirements.txt
bash run-tests.sh
```

### 7.3 Interactive Testing
```bash
uv run tb tasks interact -t [task-name]
```
(Manually run build/test commands in interactive shell)

### 7.4 Automated Testing
```bash
# Full test suite run
uv run tb run --task-id [task-name] --agent oracle
```

**Expected Result:** Accuracy 100%, all trials resolved

## Phase 8: Source Control

### 8.1 Git Workflow
```bash
# On your feature branch
git add tasks/[task-name]/Dockerfile \
         tasks/[task-name]/docker-compose.yaml \
         tasks/[task-name]/src/ \
         tasks/[task-name]/tests/

git commit -m "feat: implement [task-name] task

- Description of what the task does
- Languages/technologies used: Python/Bash/C++
- Test results: X/X passed
- Oracle accuracy: 100%"

git push origin [your-branch-name]
```

### 8.2 Commit Message Format
```
[type]: [task-name] - [brief description]

- Specific change or feature 1
- Specific change or feature 2
- Languages/stack used
- Test results
- Final verification notes

Examples:
feat: python-log-analyzer - implement log parsing and statistics
fix: bash-file-organizer - correct file permission handling
chore: cmake-plugin-pic-linking - update docker configuration
```

## Phase 9: Validation Checklist

### Before Final Commit
- [ ] Dockerfile builds without errors
- [ ] All 10-20+ pytest tests pass (run locally)
- [ ] Interactive mode works (`tb tasks interact`)
- [ ] Oracle agent test passes (100% accuracy)
- [ ] No hardcoded paths (use environment variables)
- [ ] Solution.sh demonstrates task completion
- [ ] task.yaml metadata is complete and accurate
- [ ] Source files appropriately modified (no unnecessary changes)
- [ ] No test/solution files in Docker image
- [ ] Test dependencies NOT installed in image
- [ ] Run-tests.sh is executable and self-contained

### Documentation
- [ ] README.md explains the task clearly
- [ ] Instructions are step-by-step and reproducible
- [ ] Edge cases are documented
- [ ] Expected output formats specified
- [ ] Example usage provided
- [ ] Dependencies clearly listed

## Phase 10: Private Repository

### 10.1 Backup & Archive
```bash
cp -r tasks/[task-name] /tmp/[task-name]-backup
cd /tmp/[task-name]-backup
git init
git config user.name "Aravind"
git config user.email "sethuraman.aravind@gmail.com"
git add .
git commit -m "Initial commit: [task-name] task implementation"
```

### 10.2 Push to Private Repo
```bash
# Create private repo on GitHub: https://github.com/new
git remote add origin https://github.com/YOUR_USERNAME/[repo-name].git
git branch -M main
git push -u origin main
```

## Task Type Guide

### Python Script Tasks
- Use `python3` with standard library + specified packages
- Create `src/main.py` as entry point
- Use pytest for testing
- Include `requirements.txt` for dependencies
- solution.sh wraps Python execution

### Bash Script Tasks
- Use bash with standard utilities
- Direct execution of .sh files
- Can use bash unit testing or pytest with subprocess
- solution.sh is the main script
- Test with both `bash script.sh` and subprocess calls

### C/C++ Projects
- Use CMake for build configuration
- Compile to executables or libraries
- Test execution and output validation
- Example: cmake-plugin-pic-linking

### Data Processing Tasks
- Input: files, APIs, databases
- Processing: Python, bash, or compiled code
- Output: transformed data, reports, statistics
- Validate output format and content

### System Administration Tasks
- Install, configure, manage services
- Validate system state
- Use bash scripting
- Test configuration correctness

## Performance Benchmarks (Reference)

| Task Type | Build Time | Test Time | Oracle Result |
|-----------|-----------|-----------|---------------|
| C/C++ CMake | ~30s | ~0.02s | 100% |
| Python Script | ~15s | ~0.5s | 100% |
| Bash Script | ~5s | ~1s | 100% |

## Common Issues & Solutions

### Issue 1: Apt Package Version Conflicts
**Problem:** `E: Version '...' for package not found`
**Solution:** Remove strict version pins; use available versions in base image

### Issue 2: Virtual Environment Issues
**Problem:** `No module named ensurepip`
**Solution:** Install `python3-venv` package in Dockerfile

### Issue 3: Docker Compose Syntax Errors
**Problem:** `services.command must be a mapping`
**Solution:** Ensure command is properly indented under service definition

### Issue 4: External Commands Missing
**Problem:** `FileNotFoundError: [Errno 2] No such file or directory: 'file'`
**Solution:** Install required utility in Dockerfile

### Issue 5: Python Dependencies Missing
**Problem:** `ModuleNotFoundError: No module named 'X'`
**Solution:** Add package to requirements.txt and install in run-tests.sh

### Issue 6: Bash Script Not Executable
**Problem:** `Permission denied`
**Solution:** Use `chmod +x script.sh` or in Dockerfile: `RUN chmod +x /app/*.sh`

## Quick Reference Commands

```bash
# Navigate to workspace
cd /Users/aravind/work/snorkel-ai/snorkel-tb-tasks

# Build Docker image
docker build -t [task-name]:latest tasks/[task-name] --progress=plain

# Run container interactively
docker run --rm -it -v $(pwd)/tasks/[task-name]:/workspace -w /workspace [task-name]:latest bash

# Build project (C/C++)
cmake -S /app -B /app/build && cmake --build /app/build --parallel

# Run solution
/app/solution.sh

# Run test harness
bash run-tests.sh

# Interactive TB testing
uv run tb tasks interact -t [task-name]

# Oracle agent test (full automation)
uv run tb run --task-id [task-name] --agent oracle

# Git operations
git status
git add [files]
git commit -m "[message]"
git push origin [branch]
```

## Task Metadata (task.yaml)

```yaml
instruction: |
  [Clear, detailed task description]
  Include:
  - What the task does
  - Input requirements
  - Expected output
  - Success criteria

author_name: "Aravind"
author_email: "sethuraman.aravind@gmail.com"
difficulty: "medium"  # easy, medium, hard
category: "software_engineering"
tags:
  - "python" | "bash" | "c++" | "cmake"
  - "data-processing" | "system-admin" | "scripting"
  - [relevant tags]

parser_name: "pytest"
max_agent_timeout_sec: 360.0
max_test_timeout_sec: 60.0
run_tests_in_same_shell: false
expert_time_estimate_min: 15
junior_time_estimate_min: 45
```

## Resources

- [Terminal-Bench Documentation](https://github.com/snorkel-ai/terminal-bench)
- [Task Structure Guide](./TASK_STRUCTURE_GUIDE.md)
- [AGENTS.md](./AGENTS.md)
- [Pytest Documentation](https://docs.pytest.org/)
- [Docker Documentation](https://docs.docker.com/)
- [CMake Documentation](https://cmake.org/cmake/help/latest/)
- [Python Documentation](https://docs.python.org/3/)
- [Bash Documentation](https://www.gnu.org/software/bash/manual/)

---

**Template Version:** 2.0  
**Last Updated:** November 12, 2025  
**Based on:** cmake-plugin-pic-linking task  
**Applies To:** All task types (C/C++, Python, Bash, Mixed)  
**Status:** ✅ Validated & Production-Ready
