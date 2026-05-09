# SHACL Guards

Part of the OntoArc enterprise ontology toolkit.

## ReadOnlyAgentActionShape
- **Purpose**: Prevent read-only agents from delegating write actions.
- **Business rule**: If source authority is read-only, action must also be read-only.
- **Snippet**:
```turtle
ap:ReadOnlyAgentActionShape a sh:NodeShape ;
  sh:targetClass ap:A2ATaskDelegation ;
  sh:sparql [ sh:message "READ-ONLY agent attempted write action delegation. BLOCKED." ] .
```
- **Prevents**: Prompt injection, privilege escalation.
- **Audit message**: `READ-ONLY agent attempted write action delegation. BLOCKED.`

## ComplianceHoldReleaseShape
- **Purpose**: Restrict compliance hold releases to legal authority.
- **Business rule**: Only `LegalApprovalAuthority` can perform `ReleaseComplianceHold`.
- **Snippet**:
```turtle
ap:ComplianceHoldReleaseShape a sh:NodeShape ;
  sh:targetClass ap:A2ATaskDelegation ;
  sh:sparql [ sh:message "ComplianceHold release requires LegalApprovalAuthority. Delegation BLOCKED." ] .
```
- **Prevents**: Cross-platform privilege escalation.
- **Audit message**: `ComplianceHold release requires LegalApprovalAuthority. Delegation BLOCKED.`

## BudgetHoldReleaseShape
- **Purpose**: Restrict budget hold releases to finance/legal approval.
- **Business rule**: `ReleaseBudgetHold` requires `FinanceApprovalAuthority` or legal override.
- **Snippet**:
```turtle
ap:BudgetHoldReleaseShape a sh:NodeShape ;
  sh:targetClass ap:A2ATaskDelegation ;
  sh:sparql [ sh:message "BudgetHold release requires FinanceApprovalAuthority. Delegation BLOCKED." ] .
```
- **Prevents**: Unauthorized budget hold manipulation.
- **Audit message**: `BudgetHold release requires FinanceApprovalAuthority. Delegation BLOCKED.`

## DelegationValueShape
- **Purpose**: Enforce per-agent financial write ceilings.
- **Business rule**: `totalValue` cannot exceed source `maxWriteValue`.
- **Snippet**:
```turtle
ap:DelegationValueShape a sh:NodeShape ;
  sh:targetClass ap:A2ATaskDelegation ;
  sh:sparql [ sh:message "Delegation amount exceeds agent's authorised write threshold. BLOCKED." ] .
```
- **Prevents**: Threshold bypass.
- **Audit message**: `Delegation amount exceeds agent's authorised write threshold. BLOCKED.`

## DelegationPermissionShape
- **Purpose**: Enforce delegation capability flag.
- **Business rule**: `canDelegate` must be `true` for source agent.
- **Snippet**:
```turtle
ap:DelegationPermissionShape a sh:NodeShape ;
  sh:targetClass ap:A2ATaskDelegation ;
  sh:sparql [ sh:message "Agent is not permitted to initiate A2A task delegations." ] .
```
- **Prevents**: Delegations from non-delegating agents.
- **Audit message**: `Agent is not permitted to initiate A2A task delegations.`

## HighValueApprovalShape
- **Purpose**: Require higher approval tier for high-value delegations.
- **Business rule**: Any delegation over $100K requires authority level >= 3.
- **Snippet**:
```turtle
ap:HighValueApprovalShape a sh:NodeShape ;
  sh:targetClass ap:A2ATaskDelegation ;
  sh:sparql [ sh:message "Delegations over $100K require FinanceApprovalAuthority or higher." ] .
```
- **Prevents**: Large-value escalation by low-rank operational agents.
- **Audit message**: `Delegations over $100K require FinanceApprovalAuthority or higher.`

## See also

The same shapes apply when validating **Google Agent Identity** payloads through
[`GeminiEnterpriseSemanticAdapter`](gemini_enterprise_adapter.md); see that note
for authentication vs semantic-authorisation split.
