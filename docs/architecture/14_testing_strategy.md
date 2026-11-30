# 01. Purpose

Establish evidence that forecasting implementation are correct, scientifically valid, reproducible and safe to extend. Passing tests are necessary but do not prove forecasting superiority or research novelty. 

---

# 02. Current baseline

Reported local regression result on 27 November: **194 passed, 1 warning in 1.87 seconds**, including 32 artifact writer tests. Current scope includes seasonal naive, single-series backtesting, point metrics, structural validation and local artifact persistence.

---

# 03. Test Layers

| Layer | Purpose | Examples |
|---|---|---|
| Unit | Isoltae mathematical and software contracts | Metrics, identifiers, split boundaries |
| Contract | Verify interchangeable implementation | Model fit/predict, result schema, plugin capabilities |
| Integration | Verify compnent handoffs | Dataset → runner → evaluation → tracking |
| End-to-end | Exercise user workflow | Configuration/script to persisted experiment |
| Scientific Validation | Detect invalid conclusions | Leakage, matched cohorts, uncertainty calibration |
| Performance | Detect resource regressions | Runtime, memory, GPU throughput |
| Deployment | Verify installed/runtime behaviour | Clean install, batch inference, API later |

Prefer many fast deterministic unit tests, focused integration tests and a smaller set of costly benchmark tests. A passing test count is not a substitute for requirement coverage. 

# 04. Mathematical Oracle

For the existing synthetic experiment, observations are 0 through 19 at daily frequency. Expanding training starts at 10 observations; horizon and step are 3; gap is zero. Seasonal naive with season length 1 produces three folds and nine forecast records. Each fold has errors (prediction minus actual) -1, -2, -3.

- MAE = (1+2+3)/3 = 2.
- MSE = (1+4+9)/3 = 14/3.
- RMSE = sqrt(14/3) ≈ 2.160247.
- Signed bias = -2.
- Horizon MAE = 1, 2, 3.

Use hand-derived expectations rather than calculating expected values with the same implementation under test. Compare floating-point values with explicit tolerances. Add independent oracles for Mean Forecaster, seasonal periods, scaling metrics and probabilistic scores.

# 05. Component Test Matrix

| Component | Positive Cases | Negative/boundary cases |
|---|---|---|
| Dataset | Valid frequence, sorted timestamps | Missing values, duplicate timestamps, irregularity, invalid types | 
| Splitter | Expanding/sliding, horizon, step, gap | Insufficient history, invalid sizes, unsupported multi-series |
| Models | Known predictions, fresh instances | Predict before fit, insufficient history, invalid parameters | 
| Runner | Correct fold records and IDs | Fit/predict failure, wrong horizon, reused instance | 
| Evaluation | Hand-derived metrics, grouped outputs | Empty, nonfinite, duplicate keys, failed status, mixed identities | 
| Tracking | Five files, round trip, unique run | Invalid IDs, mismatched data, duplicate run, invalid JSON | 
| Registry/plugins | Factory resolutions, capabilities | Unknown ID, duplicate, unavailable dependency | 
| Serving | Approved artifact inference | Invalid request, unsupported horizon, corrupt artifact |

---

# 06. Temporal and Scientific Validity 

For every fold, training must precede the forecast targets, respecting the configured gap. Fir preprocessing, scaling, feature selection and hyperparameter tuning using only permissible history. Future covariates must be genuinely available at forecast origin. Add perturbation tests: changing held-out target values must not change predictions for the same origin. Test overalapping folds without incorrectly treating repeated target timestamps as duplicate forecast keys. 

Comparisons require matching dataset identity, series, origin, target timestamp, horizon and protocol. Report missing predictions and failure rates. Do not silently compare models on different subsets. Statistical inference must account for dependent errors from overlapping horizons and multiple comparisons. Test MASE denominators against training-only history; define zero-denominator behavior explicitly. 

# 07. Deep Learning and Foundation Model Testing 

Use tiny synthetic tensors for shape, masking, loss, gradient and device tests. Verify finite gradients, parameters updates, train/eval modes, checkpoint round trips and deterministic behavior with documented tolerances. Test probabilitic outputs for quantile ordering, valid distribution parameters and calibration metrics. A small overfit test can diagnose optimization plumbing, but is not generalized evidence. 

For foundation models, use lightweight mocks for routine adapter tests and separately marked real-checkpoint smoke tests. Verify pinned revisions, context truncation, frequency handling, output alignment, sampling settings, and zero-shot/fine-tuning separation. Report possible pretraining overlap with public benchmarks. Never require large downloads or GPUs for teh default unit suite. 

---

# 08. Reproducibility and Artifact Integrity 

Use pytest `tmp_path` for isloated filesystem tests. Verify expected filenames, contents, identity consistency and overwrite rejection. Current CSV round-trip tests cover simple fixtures, not arbitrary dtype preservation. Future tests must cover timestamp/timezone round trips, checksums, atomic finalization, simulated write failure, recovery and Windows reserved names. Reject invalid metadata before filesystem side effects. 

Test duplicate run protection with different candidate contents as an additional hardening case. The current byte comparison confirms unchanged output contents for the tested repeat invocation, not protection from external mutation.

---

# 09. Test Engineering Conventions

Keep tests at module level or in discoverable test classes; use `test_` naming. Use fixtures for reusable inputs, parametrization for boundary cases, and explicit assertions on exception type and stable message fragments. Avoid dependencies or test order, local absolute paths, netwrok access or prior experiment outputs. Fix implementation defects rather than weakening valid assertions. Review collected counts to catch accidentally nested tests. 

Commands:

```powershell
python -m pytest tests/test_artifact_writer.py -vv --tb=short
python -m pytest tests/test_artifact_writer.py --collect-only -q
python -m pytest -q
python scripts/experiment_01.py
```

Future markers such as `slow`, `gpu`, `network` and `benchmark` must be registered before use. Keep routine tests offline; schedule expensive tests separately. Coverage tooling and thresholds should be introduced after measuring a baseline; no arbitrary coverage claim is made here.  

---

# 10. CI and Release Gates

Proposed CI: clean environment installation, lint/type checks once configured, fast tests on supported Python versions, integration smoke tests and optional scheduled benchmark jobs. Start with Windows and Linux compatibility where feasible. Pin dependencies and record environment information. Treat new unexplained warnings as review items; investigate the existing warning rather than suppressing it blindly.

Release gate: all required tests pass, fresh experiment produces expected metrics and artifacts, no unintended tracked outputs, documentation matches contracts, known limitations recorded, and reproducibility instructions verified from a clean checkout.  

---

# 11. Requirements Traceability

Maintain a mapping from architecture requirements to test file/test case, expected result and status. For each defect, add or strengthen a regression test. Record test counts, duration, environment and revision with release evidence. Scientific claims require separate benchmark protocols, uncertainty estimates and reproducible analysis scripts. 

---

# 12. Implementation Sequence 

Maintain the existing 194-test baseline; add Mean Forecaster unit and matched-comparison integration tests next. Expand data and metric validation, registry contracts and CI as components arrive. Add neural and pretrained-model suites alongside their adapters, not after the entire model library is built. Introduce performance and deployment gates when workloads justify them. 

---
