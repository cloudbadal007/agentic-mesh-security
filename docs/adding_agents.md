# Adding Agents

Part of the OntoArc enterprise ontology toolkit.

## 1) Define a New Authority Class in OWL
Add a new authority class in `ontologies/agent_permissions.ttl` when needed:
```turtle
ap:RiskApprovalAuthority a owl:Class ;
  rdfs:subClassOf ap:AgentAuthority .
```

## 2) Register a New Agent Individual
Create a named individual with authority attributes:
```turtle
ap:risk_agent a owl:NamedIndividual, ap:RiskApprovalAuthority ;
  ap:maxWriteValue "150000"^^xsd:decimal ;
  ap:canDelegate "true"^^xsd:boolean ;
  ap:authorityLevel "3"^^xsd:integer .
```

## 3) Assign Action Permissions
Link each action class to required authority:
```turtle
ap:ReleaseRiskHold a owl:Class ;
  ap:requiredAuthority ap:RiskApprovalAuthority .
```

## 4) Add to Router Registry
Either reload ontology or register at runtime:
```python
router.registry.agents["risk_agent"] = {
    "authority": "RiskApprovalAuthority",
    "maxWriteValue": 150000.0,
    "canDelegate": True,
    "authorityLevel": 3,
}
```

## 5) Validate with Demo
Run:
```bash
python examples/demo_custom_agent.py
```
Then add a dedicated test case in `tests/test_router.py` or `tests/test_attack_scenarios.py`.

## Gemini Enterprise: map Agent Identity to OWL

When agents are identified by **Google Agent Identity** instead of ontology
individual IRIs, use `GeminiEnterpriseSemanticAdapter` and supply a
`dict[str, GeminiAgentContext]` (or call `register_agent()` at runtime). Fields
mirror the Turtle individuals: `owl_authority_class`, `max_write_value`,
`can_delegate`. See [`docs/gemini_enterprise_adapter.md`](gemini_enterprise_adapter.md)
and `src/agentic_mesh_security/adapters/gemini_demo_fixtures.py` for a sample
registry shared with `examples/demo_gemini_enterprise.py` and
`tests/test_gemini_enterprise_adapter.py`.
