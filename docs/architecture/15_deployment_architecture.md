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



---

# 05. Configuration and Runtime Boundaries 



---

# 06. Storage and Artifact Lifecycle



---

# 07. Execution Profiles 



---

# 08. Resource Management 



--- 

# 09. Containerization and Serving 



---

# 10. Observability and Security 



--- 

# 11. Release and Rollback



---

# 12. Incremental Implementation and Acceptance 



---