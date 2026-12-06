# Terminate Employee In-House Training

> **Module:** `ssi_employee_in_house_training`\
> **Model:** `employee_in_house_training`\
> **Menu:** Human Resource > Career Management > In-House Training > In-House Trainings\
> **Actor:** user in group `Employee In-House Training / User`\
> **State:** `open` → `terminate`\
> **Requires:** `05-approve`

## Pre-Condition

- **Record:** Status is **On Progress**.
- **Config:** An active `policy.template` for this model grants `terminate_ok` for state
  `open` to the actor's group.
- **Access:** User is in group _Employee In-House Training / User_.

## Flow

1. Open the **Human Resource > Career Management > In-House Training > In-House
   Trainings** menu.
2. Open the record to terminate.
3. Click the **Terminate** button.
4. In the wizard that appears, select the **Reason**.
5. Click **Confirm**.
6. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Terminated**.
