# Development and release checks

`orbit-ai` owns provider-neutral Pydantic contracts and structural protocols. Provider SDKs,
credentials, model execution, prompt management, and agent loops belong in separate packages.
Read [the architecture guide](architecture.md) before changing a public contract.

## Local setup

The package supports CPython 3.11 through 3.14. From the repository root, install the package and
development tools with:

```bash
python -m pip install -e '.[dev]'
```

Run the same quality checks used by CI:

```bash
python -m pytest -q
python -m ruff check src tests
python -m ruff format --check src tests
python -m mypy
python -m build
pip-audit --skip-editable --progress-spinner off
```

The default suite must use local deterministic inputs. Tests must not call a provider, download
model weights, require credentials, or incur paid-service cost. Provider interoperability belongs
in each adapter's separately documented opt-in checks.

## Contract changes

- Keep request/response models strict and bounded, and preserve the documented Pydantic v2
  dependency range.
- Treat tool-call names and arguments as untrusted model output. These types describe requests;
  they do not authorize or execute tools.
- Preserve cancellation and iterator cleanup expectations in streaming protocols. Keep provider
  response text and credential material out of normalized errors.
- Add a changelog entry and migration note for changes to public fields, enum values, validation,
  tool-call meaning, streaming order, or error categories. Review effects on provider adapters and
  downstream agent, RAG, and workflow packages.
- Keep vendor fields and SDK types out of shared contracts unless a cross-provider need is reviewed.

## Release readiness

This repository is in pre-alpha development. CI validates the source checkout on CPython 3.11–3.14,
builds wheel and source artifacts, and audits installed dependencies. The workflow does not install
the built artifacts or publish a package, so those checks alone do not establish artifact usability
or release provenance.

Before a release:

- Review the version and dated changelog entry, supported Python range, Pydantic dependency bounds,
  Apache-2.0 metadata, and the module contents of both wheel and source distribution.
- Require the hosted Python 3.11–3.14 matrix on the exact release commit, including tests, Ruff,
  strict mypy, package build, and dependency audit.
- Install each built artifact in a clean environment and inspect its metadata and contents. Verify
  the public models, protocols, and `py.typed` marker are included and that runtime installation
  does not add development tools or provider SDKs.
- Review schema and validation compatibility across all public contracts, including nested tool
  payloads, streaming sequence/finish behavior, and normalized error metadata. Confirm changes have
  migration guidance for independently versioned adapters and consumers.
- Keep provider calls and model downloads out of default release CI. Record adapter-specific live
  compatibility evidence separately; no core contract test proves provider behavior.
- Verify package ownership, release permissions, and a protected publishing workflow before
  publishing. Use artifact provenance and short-lived credentials where supported.

Until artifact installation and publishing controls are verified, do not publish from a local
checkout or present pre-alpha status as stable API support.
