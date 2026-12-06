# Reject Employee In-House Training

> **Module:** `ssi_employee_in_house_training`\
> **Model:** `employee_in_house_training`\
> **Menu:** Human Resource > Career Management > In-House Training > In-House Trainings\
> **Actor:** user in group `approval.template approvers`\
> **State:** `confirm` → `reject`\
> **Requires:** `04-confirm`

## Pre-Condition

- **Record:** Status is **Waiting for Approval**.
- **Config:** An active `approval.template` for this model matches the record.
- **Config:** An active `policy.template` for this model grants `reject_ok` for state
  `confirm` to the actor's group.
- **Access:** User is registered as an approver on the active approval template.

## Flow

1. Open the **Human Resource > Career Management > In-House Training > In-House
   Trainings** menu.
2. Open the record to reject.
3. Click the **Reject** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Rejected**.
