# Open Pre-Test — Employee In-House Training

> **Module:** `ssi_employee_in_house_training`\
> **Model:** `employee_in_house_training`\
> **Menu:** Human Resource > Career Management > In-House Training > In-House Trainings\
> **Actor:** user in group `Employee In-House Training / User`\
> **Requires:** `05-approve`

## Pre-Condition

- **Record:** Status is **On Progress**, and the pre-test is not open yet.
- **Data:** The **Questions** tab has at least one question.
- **Access:** User is in group _Employee In-House Training / User_.

## Flow

1. Open the **Human Resource > Career Management > In-House Training > In-House
   Trainings** menu.
2. Open the record.
3. Click the **Open Pre-Test** button.

## Post-Condition

The **Pre-Test Open** field is checked. The **Open Pre-Test** button is replaced by
**Close Pre-Test**. Participants see the **Take Pre-Test** button on their record of
**My In-House Trainings**.
