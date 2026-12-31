# Agent Registry

The Agent Registry owns the platform catalogue and version history of declarative agents.

- [REG-01 — Domain model and YAML contracts](REG-01-domain-model.md)
- [REG-02 — PostgreSQL persistence and migration](REG-02-persistence.md)
- [Agent definition reference](agent-definition-reference.md)

The developer-facing definition is YAML (`agent.yaml`). The API and persistence representation is validated Pydantic data serialized to PostgreSQL JSONB.
