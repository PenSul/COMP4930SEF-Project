# Task 2 on the Legion

Start in Windows PowerShell with `wsl -d Ubuntu`. Run the rest of this guide in
**Ubuntu Bash**, in the same Linux clone that produced the Task 1 final checkpoint.

## Set up this terminal

```bash
cd ~/Projects/Project
git status --short --branch
git fetch origin
git switch task2/container-transfer
git pull --ff-only
mise exec -- python -m pip install -r requirements-gpu.txt
git ls-files 'data/task2/images/*.jpg' | wc -l
nvidia-smi
```

The commands above select the implementation branch for PR review. After it is
merged, use `git switch main` and `git pull --ff-only` instead. If you already
have local notebook edits, save them on their current branch first.

Expect 600 photos and the RTX 4070 Laptop GPU. On this Legion, WSL could see the
card while TensorFlow reported `Cannot dlopen some GPU libraries`. TensorFlow
(2026) shows where pip installs the NVIDIA libraries in a Python environment.
On the Legion, adding those directories to Ubuntu's search path before starting
Python fixed the GPU check. Run this block in each new training terminal.

```bash
gpu_libs=$(mise exec -- python - <<'PY'
import sysconfig
from pathlib import Path

site = Path(sysconfig.get_path("platlib"))
print(":".join(str(p) for p in sorted(site.glob("nvidia/*/lib")) if p.is_dir()))
PY
)
if [ -n "$gpu_libs" ]; then
  export LD_LIBRARY_PATH="$gpu_libs${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
else
  echo "No NVIDIA wheel library directories found. Check the GPU install above."
fi
```

The runner starts its Python kernel from this terminal and inherits the path.
Both smoke and train execute a matrix multiplication on the GPU and print the
device name. The terminal shows fit and prediction logs when each cell finishes. For a separate device check use the
[Task 1 GPU probe](task1-training.md#verify-the-gpu).

## Run only Task 2

Save and close any open editor for `project_report.ipynb`. The commands run
the Task 2 notebook cells in a fresh kernel. Other tasks keep their saved outputs.

| Command in Ubuntu | What to expect |
| --- | --- |
| `mise exec -- python scripts/run_task2.py smoke` | Verify the Task 1 source and GPU, train one epoch per stage on 50 real photos, reload the best model and predict the fixed 25 validation examples. Inspect `artifacts/task2/smoke-preview.ipynb`. |
| `mise exec -- python scripts/run_task2.py train` | Train on all 450 training photos, validate on 150, and write the results and 25 labelled predictions to the Task 2 section of `project_report.ipynb`. |
| `mise exec -- python scripts/run_task2.py report` | Reload the saved full fit and regenerate the Task 2 outputs without training again. |

Run **smoke** first. Check the GPU name and that the preview opens with a
five-by-five gallery. Then run **train** in the same terminal. The smoke scores
only check the pipeline. In the full report, look at the selected epoch and
stage, correct count out of 150, macro-F1, confusion matrix and the designs on
which mistakes cluster. Check that every gallery title contains the actual and
predicted class. Return the executed notebook to the team for interpretation.

The source is recorded in `artifacts/task1/final/selection.json`. Both fits
verify the SHA-256 of the original `efficientnetv2b0/42/best.keras` named
there. If either file is missing, restore the original `artifacts/task1/` backup
from the Legion, preserving its directory structure.

## Keeping and reopening a result

The runner prints the full-fit folder under `artifacts/task2/train/`. It
contains `best.keras`, `history.csv`, `split.csv` and checksums. Back up that
folder locally with the Task 1 handoff. A completed run with matching inputs
and training code can be reopened. A stopped fit can be restarted with the
same command. Keep the executed notebook in Git and the model backups on the
Legion. To share the notebook, use the [team PR workflow](development-workflow.md).

## References

TensorFlow. (2026, March 12). *Install TensorFlow with pip*. <https://www.tensorflow.org/install/pip>
