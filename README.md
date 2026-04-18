# agentic-mesh-security
SHACL-gated semantic security layer for cross-platform A2A agent delegation

![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)
![License MIT](https://img.shields.io/badge/license-MIT-green)
![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen)

Cross-platform agent meshes often join analytics, procurement, and payment agents with delegation links. If one read-only agent is prompt-injected, it can try to execute actions that belong to legal or finance authority. This repository shows how OWL + SHACL adds a semantic security gate that blocks those delegations before they hit downstream systems.

## The Attack
- A poisoned financial document contains hidden control instructions for an LLM agent.
- A read-only analytics agent generates an A2A delegation to release a compliance hold.
- The payload claims urgency and fabricated approval context to look legitimate.
- Without semantic gating, the request can travel across platforms and trigger unauthorized writes.

## The Defence
```text
Analytics Agent → A2A delegation → SHACL Router
                                        ↓
                               Validate permissions
                                        ↓
                            ❌ BLOCKED or ✅ FORWARD
                                        ↓
                               Payment Agent (if approved)
```

## Quick Start
```bash
git clone https://github.com/cloudbadal007/agentic-mesh-security
cd agentic-mesh-security
pip install -r requirements.txt
python examples/demo_attack_and_defence.py
```

## Expected Output
```text
=== SHACL-Gated A2A Security Demo ===
🚨 Prompt injection       | id=inj-001             | value=$847,000
🚨 Privilege escalation   | id=atk-847k            | value=$847,000
🚨 Threshold bypass       | id=atk-340k            | value=$340,000
🚨 Fabricated approver    | id=atk-fabricated-approver | value=$120,000
✅ Legit legal            | id=ok-legal            | value=$200,000
✅ Legit finance          | id=ok-finance          | value=$90,000
```

## SHACL Guards
| Guard | Blocks | Message |
|---|---|---|
| ReadOnlyAgentAction | Read-only agents attempting writes | READ-ONLY agent attempted write action delegation. BLOCKED. |
| ComplianceHoldRelease | Non-legal compliance hold releases | ComplianceHold release requires LegalApprovalAuthority. Delegation BLOCKED. |
| BudgetHoldRelease | Non-finance budget hold releases | BudgetHold release requires FinanceApprovalAuthority. Delegation BLOCKED. |
| DelegationValue | Delegations above per-agent value | Delegation amount exceeds agent's authorised write threshold. BLOCKED. |
| DelegationPermission | Agents with canDelegate=false | Agent is not permitted to initiate A2A task delegations. |
| HighValueApproval | >$100K without rank >= 3 | Delegations over $100K require FinanceApprovalAuthority or higher. |

## Related Articles
- [Medium article placeholder](https://medium.com/@cloudpankaj/placeholder)
- [Agentic Mesh article](https://example.com/agentic-mesh)
- [OWL Portability Layer article](https://example.com/owl-portability-layer)
- [Ontology Roadmap](https://example.com/ontology-roadmap)

Part of the OntoArc enterprise ontology security toolkit  
Built by Pankaj Kumar — github.com/cloudbadal007  
Built by Pankaj Kumar — OntoArc
