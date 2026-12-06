# Open Post-Test — Employee In-House Training

> **Module:** `ssi_employee_in_house_training`\
> **Model:** `employee_in_house_training`\
> **Menu:** Human Resource > Career Management > In-House Training > In-House Trainings\
> **Actor:** user in group `Employee In-House Training / User`\
> **Requires:** `05-approve`

## Pre-Condition

- **Record:** Status is **On Progress**, and the post-test is not open yet.
- **Data:** The **Questions** tab has at least one question.
- **Access:** User is in group _Employee In-House Training / User_.

## Flow

1. Open the **Human Resource > Career Management > In-House Training > In-House
   Trainings** menu.
2. Open the record.
3. Click the **Open Post-Test** button.

## Post-Condition

The **Post-Test Open** field is checked. The **Open Post-Test** button is replaced by
**Close Post-Test**. Participants see the **Take Post-Test** button on their record of
**My In-House Trainings**.
