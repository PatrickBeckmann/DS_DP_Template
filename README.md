# DS_DP_Template
A Data Product Template to experiment with Langdock and a central Data Governance Agent

## Data product: Customer Data Product

A small example product with a synthetic customer table and a read-only API. It exists to experiment with the data product standards and the Governance Agent, not for production use.

| Artifact | Standard | File |
| --- | --- | --- |
| Product definition | ODPS v0.9.0 | `contracts/odps.yaml` |
| Customer table | ODCS v3.0.1 | `contracts/odcs/customers.yaml` |
| Customer API | OpenAPI 3.0.3 | `contracts/openapi/customers-api.yaml` |

The sample data is generated, not stored in the repository. Create it with:

```
python src/logic/customers.py
```

This writes `local/sample_data/customers.csv` (200 rows, fixed seed).

## Checks and publishing

Two workflows in `.github/workflows/` connect this repository to the Governance Agent.

| Workflow | Runs on | What it does |
| --- | --- | --- |
| Validate contracts | every pull request | Validates each contract against its standard (ODPS v0.9.0 and ODCS v3.0.1 JSON Schemas, OpenAPI specification). Then checks that a changed contract has a new version number. |
| Publish to governance | push to `main` that changes `contracts/` | Validates again, publishes each contract as the active version in `DS_Governance_Agent`, and commits the result there. |

Rules that follow from this:

- **Bump the version when a contract changes.** A changed document that reuses a published version fails the pull request check.
- **Merging is the publish step.** Nothing reaches the governance repository from a branch that has not been merged.
- **Publishing needs the secret `GOVERNANCE_TOKEN`** in this repository. It must be a token with contents write access to `DS_Governance_Agent`.

The schemas are fetched from pinned release tags (`v0.9.0`, `v3.0.1`) in `src/logic/validate_contracts.py`. Move to a newer standard release deliberately, by changing those tags and the contract versions together.

## Scope

- Development and experimentation only. Production handover, CI/CD, deployment and monitoring are owned by the DKV AI & Insights team.
- Work happens in the assigned Azure ML development workspace.
- Request additional compute (GPU, larger instances, training clusters) from the DKV AI & Insights team.

## Project structure

```
DS_DP_Template/
├── .github/workflows/        # Contract validation and publishing
│   ├── validate-contracts.yml
│   └── publish-to-governance.yml
├── configs/                  # Conda environments and configurable parameters
│   ├── conda_train.yaml
│   ├── conda_inference.yaml
│   └── config.yaml
├── contracts/                # Data product documentation (ODPS, ODCS, OpenAPI)
│   ├── odps.yaml
│   ├── odcs/
│   │   └── customers.yaml
│   └── openapi/
│       └── customers-api.yaml
├── src/                      # All production-related code
│   ├── pipeline.py           # AML pipeline orchestration only
│   ├── logic/                # Reusable implementation (preprocessing, features, training)
│   │   ├── customers.py          # Sample customer data generator
│   │   ├── validate_contracts.py # Validates contracts against the standards
│   │   ├── preprocessing.py
│   │   ├── feature_engineering.py
│   │   └── training.py
│   └── components/           # One AML pipeline step per folder (thin wrappers)
│       ├── preprocess/
│       ├── train/
│       └── feature_engineering/
├── local/                    # Development-only artifacts, not used in pipelines
│   ├── notebooks/
│   ├── test_scripts/
│   ├── debug_runs/
│   ├── logs/
│   └── sample_data/
└── README.md
```

## Development guidelines

- **No hardcoded values.** Credentials, storage paths, environment settings and workspace information go into `configs/`, environment variables, or Azure Key Vault.
- **Keep code clean and documented.** Meaningful names, comments for complex logic, one clear responsibility per function.
- **Write modular code.** Put logic in `src/logic/`; keep `src/components/` and `src/pipeline.py` as lightweight wrappers.
- **Local artifacts stay local.** Do not commit large data files. Commit the scripts that acquire them instead.
- **Contracts change with the code.** When a schema, endpoint or quality rule changes, update the matching file in `contracts/` in the same pull request and bump its version.

## Getting started

1. Create the Conda environment from `configs/conda_train.yaml` (training) or `configs/conda_inference.yaml` (inference).
2. Set parameters in `configs/config.yaml`; provide secrets via environment variables or Key Vault.
3. Generate the sample data with `python src/logic/customers.py`.
4. Validate the contracts locally with `python src/logic/validate_contracts.py` (downloads the pinned schemas once).
5. Develop logic in `src/logic/`, test it locally from `local/test_scripts/`.
6. Wrap logic in a component under `src/components/<step>/` and wire it together in `src/pipeline.py`.

## Handover

When development is complete, the project is handed over to the DKV AI & Insights team for code review, CI/CD integration, testing, and deployment.
