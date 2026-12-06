# Cancel Employee In-House Training

> **Module:** `ssi_employee_in_house_training`\
> **Model:** `employee_in_house_training`\
> **Menu:** Human Resource > Career Management > In-House Training > In-House Trainings\
> **Actor:** user in group `Employee In-House Training / Validator`\
> **State:** `draft`/`open`/`done`/`terminate` → `cancel`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft**, **On Progress**, **Done**, or **Terminated**.
- **Config:** An active `policy.template` for this model grants `cancel_ok` for state
  `draft/open/done/terminate` to the actor's group.
- **Access:** User is in group _Employee In-House Training / Validator_.

## Flow

1. Open the **Human Resource > Career Management > In-House Training > In-House
   Trainings** menu.
2. Open the record to cancel.
3. Click the **Cancel** button.
4. In the wizard that appears, select the **Reason**.
5. Click **Confirm**.
6. Click **OK** on the confirmation dialog.

## Post-Condition

- Status changes to **Cancelled**.
