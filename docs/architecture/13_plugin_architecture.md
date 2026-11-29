# 01. Purpose

Enable independently developed forecasting models and extensions to participate in common experiments without changing the backtesting or evaluation engines for every new model. Extensibility must preserve scientific comparibility, temporal integrity and reproducibility. 

The initial implementation should use explicit Python factories and the existing model registry design (06). Dynamic third-party discovery is a later capability, not a prerequisite for adding models. 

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

