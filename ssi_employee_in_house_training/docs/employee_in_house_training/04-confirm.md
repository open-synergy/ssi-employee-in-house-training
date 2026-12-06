# Confirm Employee In-House Training

> **Module:** `ssi_employee_in_house_training`\
> **Model:** `employee_in_house_training`\
> **Menu:** Human Resource > Career Management > In-House Training > In-House Trainings\
> **Actor:** user in group `Employee In-House Training / User`\
> **State:** `draft` → `confirm`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**.
- **Record:** At least one participant exists in the **Participants** tab.
- **Config:** An active `policy.template` for this model grants `confirm_ok` for state
  `draft` to the actor's group.
- **Config:** An active `approval.template` for this model matches the record, and its
  approvers are set.
- **Access:** User is in group _Employee In-House Training / User_.

## Flow

1. Open the **Human Resource > Career Management > In-House Training > In-House
   Trainings** menu.
2. Open the record to confirm.
3. Click the **Confirm** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Waiting for Approval**.
- One training day is generated for each date between **Start Date** and **End Date**,
  and one attendance line for each participant and day. Confirming again never
  duplicates them.
