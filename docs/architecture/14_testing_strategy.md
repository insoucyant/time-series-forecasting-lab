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
