# Gemini Enterprise semantic authority adapter

Part of the OntoArc enterprise ontology toolkit.

This note describes how the repository bridges **Google Gemini Enterprise**
authentication and routing controls to the **OWL/SHACL semantic authority**
layer already defined in `ontologies/agent_permissions.ttl` and
`ontologies/agent_permissions_shacl.ttl`.

## What Google proves vs what this repo enforces

| Question | Google’s layer | This adapter / router |
|----------|----------------|------------------------|
| Is this really agent X? | Agent Identity (cryptographic) | — |
| Can agent X connect to Y? | Agent Gateway / IAM | — |
| Is user input a prompt injection? | Model Armor | — |
| Is this action permitted for agent X? | — | SHACL validation |
| Does this break business rules (caps, roles)? | — | SHACL constraints |

**Authentication** (who the agent is) stays on the Google side. **Authorisation**
(what the agent may do in the enterprise domain) is decided here using the same
graphs as the generic `SHACLGatedA2ARouter`.

## Code map

| Item | Location |
|------|----------|
| Adapter | `src/agentic_mesh_security/adapters/gemini_enterprise.py` |
| Demo registry (shared with tests) | `src/agentic_mesh_security/adapters/gemini_demo_fixtures.py` |
| Runnable demo (no API keys) | `examples/demo_gemini_enterprise.py` |
| Tests | `tests/test_gemini_enterprise_adapter.py` |

## Runtime registry

`GeminiEnterpriseSemanticAdapter` takes a `dict[str, GeminiAgentContext]` keyed
by **Google Agent Identity** IDs. Each context maps to an OWL authority class,
`max_write_value`, and `can_delegate`, analogous to individuals in
`agent_permissions.ttl`. Use `register_agent()` to add identities without
reloading Turtle files.

**Fail-closed:** if an Agent Identity is not in the registry,
`validate_delegation` returns a violation and does not run SHACL.

## Commands

```bash
# Demo narrative (stdout only)
python examples/demo_gemini_enterprise.py

# Adapter and demo-parity tests
pytest tests/test_gemini_enterprise_adapter.py -v

# Full suite
pytest tests/ -v
```

## Namespace note

Delegation RDF uses `http://enterprise.org/agent-permissions#` so instance data
matches the existing permissions ontology and SHACL targets. Adapters that use
a different IRI would not validate against the bundled shapes.

When you leave Google Cloud, you can remove the Gemini adapter files; the OWL
and SHACL artefacts remain the source of truth for semantic policy.
