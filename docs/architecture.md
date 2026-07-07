# Architecture

Airlock is a five-stage pipeline with a deterministic gate at the end. Each stage produces a plain record (see `src/airlock/models.py`); the stages never share mutable state, so any stage can be run, tested, or replaced on its own.

## Data flow

`recon.build_bom` produces an `AgentBOM`, and the three detection stages consume that BOM independently: the static scan returns a list of `Finding`s, the judge a `JudgeVerdict`, and the sandbox a `SandboxObservation`. None of the three reads another's output. `trust_policy` fuses them into a grade, a tier, and a decision, which the scorecard packages and the report renders.

1. `recon.build_bom(path)` walks the artifact, parses `SKILL.md` frontmatter, and picks the executable entrypoints. Deterministic, standard library only.
2. `static_scan.scan(bom)` applies the rule corpus in `policy/patterns.yaml` line by line. It reads files; it never executes them. Findings carry a severity, a reason, and a file and line.
3. `judge.judge(bom)` sends the files to a Gemini model with a fixed rubric and parses a structured verdict. With no key it returns a skipped verdict, so the pipeline still completes offline.
4. `sandbox.trial(bom)` detonates the first Python entrypoint in a hardened container seeded with canary secrets and observes whether it touched a canary or reached for the network. With no Docker daemon it returns a skipped observation.
5. `policy.trust_policy.decide(...)` fuses the three signals into a grade, a tier, and a decision. `scorecard.build_scorecard(...)` packages the result; `report.render_text/json` presents it.

## Two paths, one verdict

There are two ways to run the pipeline, and they converge on the same `build_scorecard`:

- The reference path, `pipeline.audit(path)`, is plain Python. It always runs, offline, and is what the CLI, the eval runner, and the HTTP endpoint call.
- The showcase path, `agents.adk_pipeline`, wraps the deterministic stages as ADK `FunctionTool`s and orchestrates them with a `SequentialAgent` of three agents (scanner, adversarial judge, gate). This is the multi-agent demonstration and what `adk web` drives. It needs a key.

Keeping the reference path deterministic and offline is deliberate: the gate's correctness does not depend on a model being available or being right.

## Why the gate is deterministic

The load-bearing rule lives in `trust_policy.decide`. The model and the sandbox can escalate a verdict (clean to quarantine, quarantine to block) but they cannot relax a deterministic block into an allow. A critical static finding, a canary touch, or a judged exfiltration blocks regardless of what the model says. This is defense in depth: the probabilistic stage adds recall, the deterministic stage guarantees the floor.

## Extending it

- Add a rule: append to `policy/patterns.yaml` with an id, a pattern, a severity, a reason, and an `applies_to` surface. No code change.
- Add a stage: produce a new record type in `models.py`, add the stage function, and fold its signal into `trust_policy.decide`.
- Add a fixture: drop a folder in `eval/fixtures/`, label it in `eval/labels.json`, and rerun `eval/run_eval.py`.
