# Orbit AI

Provider-neutral AI contracts and shared Pydantic types.

## Install

The package is not currently published to PyPI. From the Orbit workspace root, install it in
editable mode:

```bash
python -m pip install -e ./orbit-ai
```

This package defines contracts only; install a provider adapter separately to make model requests.

## Scope

Define model, request, response, tool, streaming, capability, configuration, and error contracts. Keep provider SDKs and execution engines out of the core package.

## Architecture

See [the architecture guide](docs/architecture.md) for ownership, contracts, security boundaries, and integration points. The initial release implements immutable Pydantic models for chat requests, responses, tool calls, model capabilities, token usage, and streaming events, plus structural provider protocols and normalized errors. This package follows Orbit's plugin-first design: contracts stay provider-neutral, optional implementations remain replaceable, and provider credentials are never embedded in source or examples.

## Status

This repository is in pre-alpha development. Text chat, tool-call, JSON-mode, and streaming contracts are implemented. Multimodal content and agent execution are outside the current contract version. Release notes and tests identify the behavior available in each version.

## Quick contract example

```python
from orbit_ai import AIMessage, ChatRequest, MessageRole

request = ChatRequest(
    model_id="provider-model-id",
    messages=(AIMessage(role=MessageRole.USER, content="Summarize this report."),),
)
```

The request is provider-neutral. Install a provider adapter separately, then pass the request to its `ChatModel`. The package targets Python 3.11 through 3.14 and Pydantic v2.

## Development

Read [CONTRIBUTING.md](CONTRIBUTING.md) before making changes. The [development and release
guide](docs/development.md) lists the local quality gates and contract compatibility requirements.
Use deterministic local tests by default. Provider calls, model downloads, paid APIs, and external
services must remain opt-in.

## Security and license

Report vulnerabilities using [SECURITY.md](SECURITY.md). This project is licensed under Apache-2.0; see [LICENSE](LICENSE).
