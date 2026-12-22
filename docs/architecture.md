# Architecture

`orbit-ai` defines the provider-neutral Python contracts shared by Orbit AI packages. It is not a
model client, agent runtime, prompt manager, workflow engine, or model-serving system. Those
capabilities are owned by separate packages and depend on these contracts.

```text
application
├── orbit-ai (Pydantic contracts and structural protocols)
├── orbit-ai-providers (SDK and API adapters)
├── orbit-ai-rag / orbit-ai-agents / orbit-ai-workflows (optional capabilities)
└── Orbit storage, secrets, observability, and runtime integrations (optional)
```

## Public contract

The public contract currently consists of:

- `AIMessage`, with system, user, assistant, and tool roles;
- `ChatRequest`, with bounded message count, model identifier, generation options, JSON mode, and
  declared function tools;
- `ChatResponse`, with assistant text or tool-call requests, normalized finish reason, optional
  token usage, and optional timestamp;
- `ChatStreamEvent`, with ordered text deltas and a final normalized finish reason;
- `AIModel` and `ModelCapability`, so adapters declare supported behavior instead of guessing;
- `ChatModel`, `StreamingChatModel`, and `ModelProvider` structural protocols; and
- `AIErrorInfo` and `AIError`, for bounded, provider-neutral failures.

Public payload models use Pydantic v2 with strict field validation, forbidden extra fields, and
frozen model attributes. The models are immutable at the Pydantic model level. Callers must still
treat nested JSON dictionaries in tool definitions and calls as read-only; they are data payloads,
not executable authorization.

## Tool safety

A model-generated `AIToolCall` describes what a model requests. It does not authorize or execute the
operation. Applications or `orbit-ai-agents` must match calls to declared tools, apply policy and
user permissions, validate arguments, and execute the implementation. Never execute model-provided
names or arguments directly.

## Streaming

Each stream event has a response identifier and a non-negative sequence number. Text deltas carry
content; the final event carries a normalized finish reason. The provider adapter owns upstream
stream cleanup. Cancellation must propagate, and closing the returned async iterator must release
provider resources.

## Errors

`AIErrorCode` defines stable categories such as authentication, rate limiting, timeout, unavailable,
content rejection, and invalid response. Provider adapters must map errors to bounded messages and
must not retain raw provider response text in exception chains. Retryability is metadata, not a
request to retry automatically.

## Compatibility

The package is pre-alpha. Public models and enum values are versioned contracts. Additive fields
require defaults; changing field meaning, enum values, tool-call semantics, or error categories is a
compatibility change and needs a changelog entry and migration note. Provider-specific extensions
must not add vendor fields to the shared models without a reviewed cross-provider need.

## Deliberate exclusions

The initial contract is text-first. Image, audio, video, embeddings, provider-managed conversation
state, and vendor-native tool objects are not normalized yet. Agent planning, prompt templates,
retrieval policy, retry loops, budgets, and persistence belong to higher-level packages. Add these
only through explicit contracts with representative provider and security review.
