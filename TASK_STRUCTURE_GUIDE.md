# Terminal-Bench Task Structure Guide

## Overview

This document explains the structure and components of a Terminal-Bench task, using `machine-learning-scikit-learn-binary-classifier-01` as a reference example.

Terminal-Bench is a benchmark for testing AI agents in real terminal environments. Each task is self-contained and designed to test an agent's ability to solve realistic problems.

---

## Directory Structure

```
machine-learning-scikit-learn-binary-classifier-01/
├── task.yaml                 # Task definition & requirements (seen by agent)
├── Dockerfile                # Container setup with dependencies
├── docker-compose.yaml       # Optional: multi-container orchestration
├── .dockerignore             # Files to exclude from Docker build
├── solution.sh               # Reference solution (NOT seen by agent)
├── run-tests.sh              # Test runner script (NOT seen by agent)
├── data/                     # Input data
│   └── signups.csv          # Sample dataset
└── tests/                    # Test suite (NOT seen by agent)
    └── test_outputs.py      # Pytest validation tests
```

---

## Key Components

### 1. **task.yaml** - The Task Definition

This is the **only file the agent sees** at runtime. It contains:

**Metadata:**
- `instruction`: Detailed description of what needs to be accomplished
- `author_name`, `author_email`: Creator info
- `difficulty`: Task complexity level (e.g., "hard")
- `category`, `tags`: Classification
- `max_agent_timeout_sec`: Time limit for agent
- `estimated_duration_sec`: How long it should take

**The Instruction Section:**
- Clear narrative of the problem (e.g., "build a binary classifier to predict customer signups")
- INPUT DATA section: where data files are located, format, structure
- YOUR MISSION: high-level goal
- REQUIREMENTS: specific technical requirements organized by topic
- SUCCESS CRITERIA: explicit checkpoints the agent must meet

**Example from this task:**
```yaml
instruction: |-
  You're a data scientist at a fintech company.
  Your job is to build a machine learning model, a calibrated binary classifier 
  within a pipeline, that predicts which new signups will convert to paying customers.
  
  INPUT DATA:
  - Dataset: /app/data/signups.csv
  - ~1,000 rows with "converted" target (0 or 1) and multiple feature columns
  ...
  
  YOUR MISSION:
  Build an end-to-end ML system that:
  - Cleans and preprocesses messy real-world data
  - Trains a binary classifier with calibrated probability outputs
  ...
  
  REQUIREMENTS:
  1. Data Splitting & Evaluation Strategy
  2. Feature Preprocessing (behavior, not recipes)
  3. Model Training & Calibration
  ...
  
  SUCCESS CRITERIA:
  - All artifacts exist and follow required formats
  - Test ROC-AUC ≥ 0.58; CV vs Test AUC gap ≤ 0.15
  ...
```

---

### 2. **Dockerfile** - Environment Setup

Defines the container environment where the agent will work:

```dockerfile
FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /app

# Runtime dependencies only
RUN apt-get update && apt-get install -y \
    tmux asciinema build-essential gcc g++

# Exact Python package versions (pinned for reproducibility)
RUN pip install \
    numpy==1.26.4 \
    pandas==2.2.2 \
    scikit-learn==1.5.2 \
    matplotlib==3.8.4 \
    joblib==1.4.2

# Create output directories
RUN mkdir -p /app/data /app/output

# Copy input data
COPY data/signups.csv /app/data/signups.csv
```

**Key points:**
- **Pinned versions**: All dependencies are versioned (e.g., `scikit-learn==1.5.2`) for reproducibility
- **No test dependencies in build**: Test packages are installed in `run-tests.sh` instead
- **Data included**: Input datasets are copied into the image
- **Output directory ready**: `/app/output` is created for agent to write results

---

### 3. **solution.sh** - Reference Implementation

An expert-authored solution that **reliably completes the task**. The agent cannot see this.

**Structure:**
1. **Validation**: Check that required input files exist
2. **Setup**: Create directories and helper modules
3. **Main logic**: Execute the solution (often Python scripts embedded as heredocs)
4. **Output**: Generate all required deliverables

**From this task's solution:**
```bash
#!/bin/bash
set -e

# STEP 1: Create custom transformer module
cat > /app/src/mlutils.py << 'PYUTIL'
class PercentileClipper(BaseEstimator, TransformerMixin):
    """Custom transformer for outlier handling"""
    ...
PYUTIL

# STEP 2: Create main training script
cat > /app/train_and_evaluate.py << 'PYTHON_SCRIPT'
# Main ML pipeline implementation
def main():
    # Load data
    df = pd.read_csv("/app/data/signups.csv")
    
    # Preprocessing pipeline
    preprocessor = ColumnTransformer([...])
    
    # Train/test split with stratification
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=RANDOM_STATE
    )
    
    # Model training with calibration
    final_pipe = Pipeline([
        ("preprocessor", preprocessor),
        ("calibrated_classifier", CalibratedClassifierCV(...))
    ])
    final_pipe.fit(X_train, y_train)
    
    # Generate all required outputs
    # - model.joblib (the trained pipeline)
    # - report.json (metrics)
    # - oof_predictions.csv (cross-validation predictions)
    # - roc_curve.png, pr_curve.png (visualizations)
    # - summary.txt (human-readable summary)
    # - splits.json (train/test indices)
    # - encoder_stats.json (feature dimensionality)
    # - model_meta.json (metadata)
PYTHON_SCRIPT

# STEP 3: Run training
/usr/local/bin/python3 /app/train_and_evaluate.py
```

**Important:** The solution demonstrates a complete, working approach but an agent can implement the task differently as long as it meets the success criteria.

---

### 4. **run-tests.sh** - Test Execution

Orchestrates the testing process after the agent completes the task:

```bash
#!/bin/bash
set -e

# Install test-only dependencies
uv venv .tbench-testing
source .tbench-testing/bin/activate
pip install pytest==8.2.0 pillow==10.4.0 joblib==1.4.2 ...

# Set up Python path for custom modules
export PYTHONPATH="/app/src:${PYTHONPATH:-}"

# Run pytest
pytest tests/test_outputs.py -rA
```

**Key points:**
- Creates isolated environment for testing
- Installs exact test dependencies
- Sets PYTHONPATH so custom modules can be imported
- Runs pytest on the test suite

---

### 5. **tests/test_outputs.py** - Validation Suite

Comprehensive pytest tests that verify the agent's work:

```python
def test_artifacts_exist():
    """Check all required output files exist."""
    assert MODEL_PATH.exists()
    assert REPORT_PATH.exists()
    assert OOF_PATH.exists()
    ...

def test_report_schema_and_thresholds():
    """Report must follow schema, have 4-decimal rounding, and meet thresholds."""
    rep = json.loads(read_lf(REPORT_PATH))
    assert rep["test_metrics"]["roc_auc"] >= 0.58
    assert abs(rep["cv_metrics"]["roc_auc"] - rep["test_metrics"]["roc_auc"]) <= 0.15
    ...

def test_metrics_recompute_match():
    """Recompute metrics from saved model; must match report.json within 0.01."""
    pipe = joblib.load(MODEL_PATH)
    # Reload model and verify predictions match saved metrics
    ...

def test_calibration_quality():
    """Verify calibrated probabilities are better than uncalibrated."""
    # Brier score on calibrated vs uncalibrated
    ...

def test_pngs_and_text_line_endings():
    """PNGs must be exactly 640x480, non-empty; text files use LF only."""
    for p in [ROC_PATH, PR_PATH]:
        assert Image.open(p).size == (640, 480)
        assert p.stat().st_size > 5000
    ...
```

**Tests check:**
- ✅ All output files exist
- ✅ File formats are correct (JSON schema, PNG dimensions, LF line endings)
- ✅ Metrics meet performance thresholds
- ✅ Model can be reloaded and produces consistent predictions
- ✅ No data leakage (test set held out)
- ✅ Calibration quality meets standards
- ✅ Feature engineering doesn't explode dimensionality

---

### 6. **data/** - Input Datasets

In this example, `data/signups.csv` contains:

```csv
converted,age,income,last_login_days,plan_tier,source,country,sessions,...
1,41.0,39000.0,45.0,basic,organic,US,3.0,5.0,...
1,,43000.0,300.0,basic,,US,2.0,6.858700648177589,...
0,28.0,52000.0,3.0,pro,,US,,12.5,...
```

**Data characteristics:**
- ~1,000 rows
- Binary target: `converted` (0 or 1)
- Mixed feature types: numeric (age, income) and categorical (source, country)
- Missing values (represented as empty cells)
- Real-world messiness to test preprocessing robustness

---

## Task Design Principles

### 1. **Behavioral Requirements, Not Prescriptive Recipes**

Instead of saying "use StandardScaler," the task says:
> "Numeric features: your approach must be robust to outliers learned from train-only. Concretely, if you retrain on a winsorized version... Test ROC-AUC must change by ≤ 0.01"

This lets agents use their own techniques (StandardScaler, RobustScaler, custom clipping, etc.) as long as they meet the behavioral spec.

### 2. **Anti-Cheating Measures**

- Tests and solution are NOT visible to the agent
- Data is not randomized in a way the agent could exploit
- Success criteria are measurable and can't be gamed (e.g., "Test ROC-AUC ≥ 0.58")
- No way to hardcode results; must genuinely train a model

### 3. **Deterministic and Reproducible**

- All dependencies are pinned to specific versions
- Random seeds are controlled (`random_state=42`)
- Docker ensures identical environment across runs
- Agent must produce identical outputs on repeated runs

### 4. **Complete Success Criteria**

Explicit, measurable checkpoints:
- Artifacts must exist and have correct formats
- Metrics must meet thresholds (e.g., ROC-AUC ≥ 0.58)
- Generalization gap (CV vs Test) must be reasonable (≤ 0.15)
- Model must be portable (reloads with joblib)
- No data leakage (strict train/test separation)

---

## Workflow

### Agent's Perspective:

1. **Reads task.yaml** → Understands the problem and requirements
2. **Accesses data in /app/data/** → Loads signups.csv
3. **Writes code** → Creates preprocessing, training, evaluation pipeline
4. **Generates outputs to /app/output/** → model.joblib, report.json, curves, etc.
5. **Tests run** → run-tests.sh executes tests to verify success

### What Happens Behind the Scenes:

1. Docker container built with Dockerfile
2. Agent shell started in container at /app
3. Agent has no visibility into solution.sh, run-tests.sh, or tests/
4. Agent performs the task
5. Once done, tests/ run and evaluate all outputs
6. Results passed or failed based on test suite

---

## Creating Similar Deliverables for Other Problems

### Template Structure

To create a new task, you need:

```
new-task-name/
├── task.yaml                    # Define requirements
├── Dockerfile                   # Set up environment
├── docker-compose.yaml          # (Optional)
├── .dockerignore                # Usually empty or minimal
├── solution.sh                  # Reference solution
├── run-tests.sh                 # Test orchestration
├── data/                        # Input datasets
│   ├── dataset1.csv
│   └── dataset2.csv
└── tests/
    ├── test_outputs.py          # Pytest validation
    └── conftest.py              # (Optional) Shared fixtures
```

### Guidelines (from AGENTS.md)

1. **Behavior in Task Description**: All tested behavior should be documented in task.yaml
2. **Behavior in Tests**: All described behavior should be checked in tests
3. **Anti-Cheating**: Make it hard for agents to cheat; use behavioral requirements
4. **Structured Data Schema**: If producing structured data, define the exact schema
5. **Pinned Dependencies**: Version all external dependencies
6. **Tests & Solution NOT in Image**: Don't copy tests/ or solution.sh into Docker
7. **Test Dependencies**: Install test-only packages in run-tests.sh, not Dockerfile
8. **Hardcoded Solutions**: Solution should demonstrate computation, not just echo answers

---

## Example Output Directory (What Agent Generates)

```
/app/output/
├── model.joblib                 # Trained scikit-learn Pipeline (joblib compressed)
├── report.json                  # Metrics: {"cv_metrics": {...}, "test_metrics": {...}, "test_confusion_matrix": [...]}
├── splits.json                  # {"train_indices": [...], "test_indices": [...]}
├── oof_predictions.csv          # Cross-fold predictions with columns: index,fold,y_true,y_pred_proba,y_pred_proba_uncalibrated
├── encoder_stats.json           # {"n_features_after_encoding": <int>}
├── roc_curve.png                # ROC curve (exactly 640x480 pixels)
├── pr_curve.png                 # Precision-Recall curve (exactly 640x480 pixels)
├── summary.txt                  # Human-readable summary with metrics and "compression: 3" note
└── model_meta.json              # {"compression": 3}
```

---

## Summary

A Terminal-Bench task is a **complete, self-contained problem definition** consisting of:

1. **task.yaml**: What to build (the spec)
2. **Dockerfile**: The sandbox environment
3. **data/**: Input datasets
4. **solution.sh**: Reference implementation (hidden from agent)
5. **run-tests.sh**: Test harness (hidden from agent)
6. **tests/**: Validation suite (hidden from agent)

The agent only sees `task.yaml` and `data/`, and must produce all required outputs to `/app/output/`. The test suite rigorously validates that the outputs meet all requirements without being overly prescriptive about *how* to achieve them.

This design ensures tasks are realistic, non-adversarial, reproducible, and fair for evaluating AI agent capabilities.
