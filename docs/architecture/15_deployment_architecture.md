# 01. Purpose and Scope

Define how the laboratory can be installed, executed and eventually operated across local, CI, research-compute and serving environments. The first target is a reproducible local research workflow, not a distributed production service. Deployment owns infrastructure and runtime configuration; serving (11) owns inference semanticsl tracking (12) owns experiment evidence.

---

# 02. Deployment Principles

Local-first, offline-capable core; portable configuration; pinned dependencies; explicit resource requirements; immutable run evidence; least privilege; no decrets in source or artifacts. Introduce infrastructure only when a measured need justifies it. Keep training, evaluation and serving separable. 

---

# 03. Environment Topology 

```mermaid
flowchart TD
A[Git repository and dependency lock] --> B[Local developer environment]
A --> C[CI clean environment]
A --> D[Research CPU/GPU worker]
B --> E[Local experiment artifacts]
D --> F[Versioned research artifact storage]
F --> G[Approved model artifact]
G --> H[Batch inference or optional API]
C --> I[Test and release evidence]
```

The current working environment is Windows with VS Code and Python. The repository has `pyproject.toml` and `uv.lock`; the reported workflow uses a local virtual environment. CI, remote workers, shared artifact storage and API hosting are proposed, not verified deployments. 

---

# 04. Packaging and Installation 

Use the existing Python package and dependency declarations. A clean checkout must be installed without copying a virtual environment from another machine. The project declares Python>=3.10; actual supported versions should be tested before publishing a compatible matrix. 

Example local setup using the existing lockfilem where uv is isntalled:

```powershell
uv sync --locked
uv run python -m pytest -q
uv run python scripts/experiment_01.py
```

Validate these commands on a clean checkout before declaring them release instructions. An editable pip installation in a fresh virtual environment remains a development alternative, but is no tequivalent to a lockfile-resolved environment unless dependencies are pinned. Never commit `.venv/`

Optional dependency groups should separate statistical, ML, deep learning, foundation and serving workloads when implemented. CPU-only core installation must not require CUDA or pretrained checkpoints. record accelerator, driver and framework versions of GPU experiments.  

---

# 05. Configuration and Runtime Boundaries 

Use validated configuration from the existing configuration architecture. Separate experiment parameters from deployment settings such as artifact root, device, worker count, cache path and logging level. Environment variables may supply deployment overrides and secrets; record sanitized resolved values, never credentials. Validate paths and resource compatibility before execution. 

---

# 06. Storage and Artifact Lifecycle

Current output layout:

```text
artifacts/experiments/<experiment_name>/<run_id>/
    forecasts.csv
    metrics_overall.csv
    metrics_by_fold.csv
    metrics_by_horizon.csv
    metadata.json
```

The directory is ignored by Git. This preserves local files but does not back them up. Older development runs may be incomplete and must not be treated as finalized evidence. Future tracking manifests, checksums, atomic publication and failure recovery follow document 12. Do not silently migrate historical outputs.

For remote research execution, use a versioned artifact store or explicitly managed filesystem with access control, retention and backups. Separate raw datasets, model caches, temporary files and finalized evidence. Define retention by scientific value, license and cost; never delete the sole copy of a research result automatically. Verify restired artifacts using checksums when available. 

---

# 07. Execution Profiles 

| Profile | Intended workload | Infrastructure |
|---|---|---|
| Developer | Unit tests, small experiments | Local CPU, optional GPU | 
| CI | Clean install and regression | Ephemeral CPU worker |
| Research CPU | Statistical/ML benchmarks | Local or remote batch workers |
| Research GPU | Neural training, pretrained inference/fine-tuning | Compatible accelerator, pinned runtime | 
| Batch serving | Approved model inference | Scheduled processor or container |
| Online serving | Request-based inference if justified | API runtime, health checks, resource limits | 

Do not require Kubernetes, a database, a message broker or cloud accounts for the initial research platform.  

---

# 08. Resource Management 

Estimate compute from model size, training windows, batch size, horizon, number of folds, seeds and datasets. Record wait time, peak memory where measurable, hardware and precision. Set explicit device selection and fail clearly when requirements cannot be met. Do not silently switch GPU to CPU or reduce context length without recording the changed protocol. 

For foundation models, pin checkpoint revisions, respect licenses, cache weights outside Git and distinguish download time from inference time. For neural training, store checkpoints and optimizer state only where needed for reproducible resumption. Bound concurrency to available memory; isolate independent runs and avoid sharing mutable model state. 

--- 

# 09. Containerization and Serving 

Containerization is a later packaging option. Use a pinned base image, locked dependencies, non-root runtime and mounted artifact/configuration paths. Build separate CPU/GPU images only if required. Do not bake secrets or large datasets into images. 

Serving must consume approved fitted artifacts and must not silently train. Validate request schemas, model versions, input limits and readiness. Add authentication, TLS, timeouts, rate limits and monitoring before exposing and API publicly. Batch inference is the first serving milestone; online service is optional and follows demonstrated demand.  

---

# 10. Observability and Security 

Use structured logs with run IDs, component names and failure context as described in document 10. Monitor execution failure, latency, memory, disk capacity and artifact publication. Avoid logging raw sensitive observations or tokens. Use trusted dependencies and checkpoint sources; unsafe deserailization is prohibited for untrusted artifacts. Restrict write access to finalized research evidence. 

--- 

# 11. Release and Rollback

Release evidence includes Git revision/tag, dependency lock, test results, supported environment, known limitations and a reproducible smoke experiment. Rollback means selecting a previously verified code/model version, not rewriting historical runs. Configuration/schema changes require compatibility notes and migration tests. For remote deployment, verify backup and restore procedures before relying on the system. 

---

# 12. Incremental Implementation and Acceptance 

1. Verify clean local installation and the existing synthetic experiment.
2. Establish CI regression on supported environments.
3. Add optional model-family environments and CPU/GPU smoke tests.
4. Add remote batch execution and artifact synchronization when benchmark scale requires it. 
5. Implement batch serving with approved artifacts; consider API and container later.

Acceptance for the initial stage: a clean checkout runs the core suite and experiment without external services, generates a new run directory, leaves Git clean of generated artifacts, and documents environment requirements. This has not been independently verified on a clean machine. 

---