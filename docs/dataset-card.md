---
pretty_name: SWE-bench CLB
language:
  - en
tags:
  - benchmark
  - software-engineering
  - swe-bench
configs:
  - config_name: default
    data_files:
      - split: test
        path: test.parquet
---

# SWE-bench CLB

[简体中文使用说明](https://github.com/Alex-cpu0814/swe-bench-clb-tasks/blob/main/docs/README.zh-CN.md)

SWE-bench CLB is a cross-language software repair benchmark for Python–C and Java–C projects. Its `default` configuration has one `test` split containing 66 cross-language tasks.

| Task group | Instances |
| --- | ---: |
| Python–C with upstream tests | 49 |
| Java–C with CLB-authored tests | 11 |
| Java–C with upstream tests | 6 |

The [task index](https://github.com/Alex-cpu0814/swe-bench-clb-tasks/blob/main/tasks/README.md) lists all 66 instances by language combination and test source.
Predictions with legacy IDs can be evaluated against the [historical 72-task revision](https://huggingface.co/datasets/Alex-cpu0814/SWE-bench_CLB/tree/6814e83d0ddb3437fdb58fe6955b650dac5a32f0).

## Dataset Structure

The `test` split contains one row per repair task. Each row has these fields.

```text
instance_id       (str)        Task ID in the form owner__repo-N (upstream PR/issue number or reference commit prefix).
repo              (str)        Upstream GitHub repository in owner/repo form.
base_commit       (str)        Commit SHA at which the repair starts.
version           (str)        CLB release identifier.
image             (str)        Published CLB image on Docker Hub.
log_parser        (str)        Parser used to extract test results from logs.
eval_type         (str)        Grading mode, set to pass_and_fail.
patch             (str)        Reference repair (Gold patch).
test_patch        (str)        Patch that adds or updates evaluation tests.
eval_script       (str)        Shell script that prepares and runs the tests.
problem_statement (str)        Bug report or task description given to the model.
hints_text        (str)        Additional issue context, when available.
FAIL_TO_PASS      (list[str])  Tests expected to fail on Base and pass after repair.
PASS_TO_PASS      (list[str])  Tests expected to pass on Base and after repair.
```

Images are published under `yutu0814/sweb.eval.x86_64.*:latest`.

## Install

Use Linux or WSL 2 with Python 3.10+, Git, and Docker with Linux amd64 support.
Installing the CLB task repository installs the pinned SWE-bench 5.0.2 and its dependencies.

```bash
git clone https://github.com/Alex-cpu0814/swe-bench-clb-tasks.git
cd swe-bench-clb-tasks
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

## Prepare local images

Before running inference, run the preparation command on the same Docker host that will run mini-SWE-agent. The command refreshes the published tags from `yutu0814/` and assigns the local `swebench/` tags that mini-SWE-agent derives from task IDs.

```bash
python prepare_dataset.py -o scratch/local-swebench
```

To check the generated task repository, run `swebench dataset check scratch/local-swebench/swe-bench-clb-tasks`. The inference and evaluation examples below use the exported dataset so their task IDs match this checkout.
Pass `--use-cached-images` to reuse local source images and pull only missing ones.

## Validate the reference patch

Run `--gold` on Fast Histogram 159 to check the image, tests, and scoring.

```bash
swebench eval scratch/local-swebench/dataset/SWE-bench_CLB --gold \
    -i astrofrog__fast-histogram-52 \
    --run-id fast-histogram-52-gold \
    --task-repo scratch/local-swebench/swe-bench-clb-tasks
```

The validation records distinguish the checks over the current 66 tasks from historical runs and individual Gold and Base results. [Validation results](https://github.com/Alex-cpu0814/swe-bench-clb-tasks/blob/main/docs/validation.md)

## Generate predictions

Install mini-SWE-agent in the same environment, configure your model provider, and set `MODEL` to your model ID. Mini-SWE-agent starts from the local image tag prepared above.
Follow the official guide to configure your provider and API credentials. [Model setup](https://mini-swe-agent.com/latest/models/quickstart/)

```bash
python -m pip install mini-swe-agent
swebench infer scratch/local-swebench/dataset/SWE-bench_CLB \
    -m "$MODEL" \
    --run-id fast-histogram-52 \
    -w 1 \
    -- --filter '^astrofrog__fast-histogram-52$'
```

The runner writes `logs/inference/fast-histogram-52/preds.json` and the task trajectory.

## Evaluation

With `--task-repo`, SWE-bench reads the tasks from the prepared local checkout, validates it, and checks or builds the required images from its Dockerfiles. The evaluator then starts a fresh container and applies the candidate patch. The evaluation script applies the test patch, writes the evaluation fixtures, and runs the tests.

Evaluate the prediction for Fast Histogram 159 generated above.

```bash
swebench eval scratch/local-swebench/dataset/SWE-bench_CLB \
    -p logs/inference/fast-histogram-52/preds.json \
    -i astrofrog__fast-histogram-52 \
    --run-id fast-histogram-52 \
    --task-repo scratch/local-swebench/swe-bench-clb-tasks
```

For a batch of predictions, pass the batch file to `-p` and omit `-i` to evaluate the instances in that file. SWE-bench writes the summary to `logs/evaluation/<run_id>/results.json`. A task is resolved when all `FAIL_TO_PASS` and `PASS_TO_PASS` tests pass. Use a fresh run ID when grading a new patch. [SWE-bench CLI reference](https://github.com/SWE-bench/SWE-bench/blob/main/docs/reference/cli.md#swebench-eval-dataset)
