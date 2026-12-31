# Agent Definition Reference

This document describes the YAML contract introduced in REG-01.

## Minimal example

```yaml
schema_version: "1.0"
id: sample-agent
name: Sample Agent
description: A sample agent definition used to illustrate the contract.
version: 1.0.0
category: productivity
status: draft
metadata:
  owner: platform-team
capabilities:
  - summarize
runtime:
  type: python
  entrypoint: sample:SampleAgent
permissions:
  required:
    - agent:invoke
  sensitive: false
```

## Lifecycle values

- `draft`: definition is being prepared and is not published.
- `published`: version is published and may be discoverable subject to authorization.
- `deprecated`: version remains identifiable but should no longer be selected for new use.
- `archived`: version is retained for history and should not be newly invoked.

REG-01 validates these values but does not implement lifecycle transitions.

## Runtime entrypoint

`runtime.entrypoint` is a reference such as `package.module:AgentClass`. It is metadata only. The Registry contract does not import or execute the referenced symbol.

## Hooks

A hook contains an event and a handler reference:

```yaml
hooks:
  - event: before_invoke
    handler: my_agent.hooks:validate_request
    description: Validate request context before invocation.
```

Supported events: `before_invoke`, `after_invoke`, `on_success`, `on_failure`.

## Knowledge sources

```yaml
knowledge:
  - id: engineering-standards
    type: document_collection
    description: Approved engineering standards collection.
    required: true
```

The source type is intentionally a string in REG-01 so that later knowledge integrations can extend the supported types without changing the core contract for every provider.
