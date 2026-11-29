# 01. Purpose

Enable independently developed forecasting models and extensions to participate in common experiments without changing the backtesting or evaluation engines for every new model. Extensibility must preserve scientific comparibility, temporal integrity and reproducibility. 

The initial implementation should use explicit Python factories and the existing model registry design (06). Dynamic third-party discovery is a later capability, not a prerequisite for adding models. 

---

# 02. Responsibilities and boundaries

| Component | Responsibility |
|---|---|
| Model interface (03) | Common fir/predict and result contracts |
| Registry (06) | Stable identifiers, configuration, discovery and construction |
| Plugin architecture (13) | Extension contracts, compatibility and isolation |
| Backtesting (07) | Fold construction and model execution |
| Evaluation (08) | Metrics and comparable evaluation cohorts |
| Pipeline (09) | Orchestration and capability checks |
| Tracking (12) | Provenance and persisted evidence |
| Testing (14) | Contract and integration verification |

Plugins must not bypass temporal splitting, silently alter metrics, or own the experiment lifecycle. Reuse existing packages; introduce new directories only when justified by implementation. 

---

# 03. Extension categories

| Category | Examples | Priority |
|---|---|---|
| Forecasting models | Mean, ETS, ARIMA, gradient boosting, neural and pretrained models | First |
| Dataset adapters |Public benchmrk loaders and synthetic generators | Early |
| Feature transforms | Lag, calendar and rolling features | Early |
| Evaluation extensions | MASE, pinball loss, calibration | Early |
| Tracking backends | Local files, optional MLFlow adapter | Later |
| Serving adapters | Batch and API inference | Later |

Each extension category needs its own narrow contract. Do not force every extension into a model-shaped interface. 

---

# 04. Architecture

```mermaid
flowchart TD
A[Validated experiment configuration] --> B[Model registry]
B --> C[Explicit factory or trusted plugin]
C --> D[BaseForecaster adapter]
D --> E[Backtesting runner]
E --> F[Forecast records]
F --> G[Evaluation engine]
G --> H[Experiment Tracking]
B --> I[Capability metadata]
I --> E
```

The registry resolves an implementation; the runner receives a factory that produces a fresh instance for each fold. Model-specific libraries remain behind adapters. . No plugin may retain fitted state across independent folds unless an explicitly designed and separately evaluated online protocol permits it.

---

# 05. Model Plugin Contract

Reuse `BaseForecaster` and `ForecastResult` as the authoratative current interfaces. Inspect their signatures before implementing adapters. The following descriptor is illustrative, not a mandatory new runtime schema:

```yaml
model_id: seasonal_naive
plugin_api_version: 1
family: statistical
implementation_version: "1"
capabilities:
point_forecast: true
quantile_forecast: false
multi_series: false
future_covariates: false
gpu_required: false
```

The registry must reject duplicate identifiers, unsupported API versions, unknown parameters and incompatible requests. Model factories must return independent instances. Parameter validation should use the existing configuration system rather than ad hoc string parsing. 

---

# 06. Model Family Indegration 

| Family | Adapter responsibility | Scientific safeguards |
|---|---|---|
| Statistical |
| Machine Learning |
| Deep Learning |
| Foundation Models |

Deep learning and foundation models are first class research targets, not optional demonstartion plugins. Support- point, quantile and distribution predictions through explicitly versioned extensions to the common result contract. Do not squeeze probabilistic outputs into a point-only schema without docuementinbg the reduction.

For pretrained models, record: checkpoint identifier and revision, library version, license, context length, sampling settings, device and adaption mode. Zero-shot, few-shot and fine-tuned runs must remain distinct cohorts. Unknown training-data overlap must be reported rather than assumed absent. 

---

# 07. Discovery and Dependency Management 

Stage 1: explicit built-in registration and validated factories
Stage 2: optional dependency group for model families
Stage 3: trusted external packages discovered through Python entry points if a cocnrete use case emerges.

A future entry-point group could be `ts_forecasting_lab.models`; this is a proposed name. Discovery must be deterministic, report conflicts and avoid importing heavy weight optional libraries unless requested. Missing dependencies should produce actionable errors. Do not install packages automatically during an experiment. 

Plugins execute Python code with process privileges; registration is not a security sandbox. Only trusted implementation should run in-process. External untrusted code requires a separately designed isolated boundary. Never load arbitrary pickle/checkpoint files from untrusted sources. 

---

# 08. Execution and Failure Semantics

1. Resolve and validate experiment configuration.
2. Resolve model descriptor and check dataset/protocol compatibility.
3. Construct independent model per fold.
4. Fit only on permitted training observations; predict requested horizon.
5. Validate result shape, timestamps and identity through shared contracts.
6. Record failures explicitly; do not silently discard failed folds.
7. Evaluate and persist through existing engines. 

Model errors should include Model ID, fold ID and actionable context without leaking secrets. Optional retry policies must not alter the scientific protocol. Resource limits and device selection belong to orchestration/deployment, not evaluation.

---

# 09. Versioning and Reproducibility 

Record model ID, implementation version, plugin API version, resolved parameters, package versions, source revision, seed and checkpoint revision where relevant. API=breaking changes require a documented migration and compatibility tests. Identical model names do not imply identical implementations or comparable runs. 

---

# 10. Acceptance Tests

- Register two built-in models and instantiate each without modifying the runner.
- Reject duplicate IDs, unknown models, invalid parameters and incompatible capabilities.
- Verify fresh instances across folds and no temporal leakage. 
- Verify optional dependency absence does not break unrealted models.
- Compare both models on identical folds and matched forecast records.
- Verify tracking captures resolved identity and parameters.
- Later: contract tests for quantiles, global models, checkpoint loading and external discovery.

---

# 11. Implementation Sequence

First add the Mean Forecaster using the current interface and explicit factory. Then implement the registry and capability checks, configuration-driven orchestration and optional model dependencies. Extend contracts for probabilistic/global models before integrating those families. External discovery follows demonstrated need. 

---

# 12. Current Status and Open Decisions

Seasonal naive, single-series backtesting, point evaluation and basic local tracking are implemented according to the reported milestone. Runtime plugin discovery, capability negotiation and probabilistic/global contracts are not estbalished by the milestone. Final descriptor schema, compatibility policy and external isolation mechanism remain design decisions to validate during implementation. 

---
