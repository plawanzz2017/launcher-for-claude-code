---
name: access-control-design
group: ai-governance-enterprise-security
description: "Design role- and attribute-based access models for AI and enterprise systems: roles, permission matrix, deny-by-default checks, tenant isolation, review cycle. Use when defining who may access what."
keywords_th: ["ออกแบบสิทธิ์การเข้าถึง", "กำหนดบทบาทผู้ใช้", "ตารางสิทธิ์", "RBAC", "แยกหน้าที่", "สิทธิ์ขั้นต่ำ"]
keywords_en: ["RBAC", "ABAC", "permission matrix", "least privilege", "separation of duties", "authorization model"]
related: ["identity-access-management", "authentication-design", "zero-trust-design", "agent-permission-management"]
---
# access-control-design

## When to use
- Defining roles and a permission matrix for a new internal AI assistant that reads company documents.
- Adding document-level access filtering to a RAG system so users only retrieve what they may read.
- Fixing horizontal privilege problems (IDOR) or multi-tenant data leakage found in a review.

## When NOT to use
- Login, MFA, and session design: use `authentication-design`.
- Permissions for autonomous AI agents and their tools: use `agent-permission-management`.

## Procedure
1. Confirm scope, system owner, and compliance drivers (PDPA, ISO/IEC 27001 Annex A access controls if used by the organization).
2. Inventory resources, actions (read, create, update, delete, export, approve), and actor types, including service accounts.
3. Pick the model: RBAC for stable job functions, ABAC where attributes such as department, data classification, or tenant matter, and combine them if needed.
4. Write the access matrix as role x resource x action, defaulting to deny. Mark pairs that violate separation of duties (for example, creator and approver).
5. Define where enforcement happens: server-side at every request and at the data layer (row-level filters or retrieval-time ACL filtering), never only in the UI.
6. Specify tenant isolation, break-glass access with time limits and alerts, and the joiner-mover-leaver process.
7. Write negative tests: each role attempting each forbidden action, plus direct object ID manipulation.
8. Set a recurring access review owner and cadence; confirm the cadence with the data owner.

## Output
An access control design document with the role catalog, permission matrix, enforcement points, test cases, review schedule, and the list of logged access events.

## Verify
- Every forbidden cell in the matrix has a failing test that returns a denial, not an empty success.
- A user from tenant A cannot fetch tenant B objects by changing IDs.
- No role holds a permission that is unused or unjustified in the matrix.
