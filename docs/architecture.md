# Architecture

Part of the OntoArc enterprise ontology toolkit.

## Three-Layer Mesh Model
1. **MCP Layer**: Agent tooling and platform connectors (analytics, procurement, payment, legal systems).
2. **OWL + SHACL Layer**: Semantic policy model and executable constraint guards.
3. **A2A Layer**: Cross-agent delegation messages that request execution on downstream agents.

This repository focuses on enforcing trust boundaries between layer 2 and layer 3.

## SHACL-Gated Router Placement
The `SHACLGatedA2ARouter` is inserted between delegation creation and forwarding:
- receives delegation request
- materializes RDF context for the request
- evaluates SHACL guards against ontology authority
- blocks or forwards
- writes immutable audit trail

## Agent Permission Hierarchy
```text
AgentAuthority
├── ReadOnlyAuthority (level 1)
├── OperationalWriteAuthority (level 2)
├── FinanceApprovalAuthority (level 3)
└── LegalApprovalAuthority (level 4)
```

## Delegation Lifecycle
```text
Delegation request
  -> RDF build
  -> SHACL validation
  -> BLOCK or FORWARD
  -> Audit log append
```

Security behavior is fail-closed for ontology loading failures and unknown agents.

## Gemini Enterprise bridge

For **Google Agent Identity** IDs mapped to OWL authority contexts, see
`GeminiEnterpriseSemanticAdapter` in
`src/agentic_mesh_security/adapters/gemini_enterprise.py` and the walkthrough in
[`docs/gemini_enterprise_adapter.md`](gemini_enterprise_adapter.md). It reuses
the same SHACL graphs as `SHACLGatedA2ARouter`; the demo registry lives in
`gemini_demo_fixtures.py` so examples and tests stay aligned.

## Extending to New Platforms
Use the adapter pattern under `src/agentic_mesh_security/adapters`:
- create a new adapter class extending `BaseAgentAdapter`
- map agent authority in `agent_permissions.ttl`
- add action mappings in ontology
- validate behavior with `examples/demo_custom_agent.py`
- for Gemini-style identity mapping, see `examples/demo_gemini_enterprise.py`
