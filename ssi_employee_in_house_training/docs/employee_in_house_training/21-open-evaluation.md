# Open Evaluation — Employee In-House Training

> **Module:** `ssi_employee_in_house_training`\
> **Model:** `employee_in_house_training`\
> **Menu:** Human Resource > Career Management > In-House Training > In-House Trainings\
> **Actor:** user in group `Employee In-House Training / User`\
> **Requires:** `05-approve`

## Pre-Condition

- **Record:** Status is **On Progress**, and the evaluation is not open yet.
- **Config:** The evaluation master data (**Human Resource > Configuration > Career >
  In-House Training Evaluation Sections** and **Items**) has at least one active item.
- **Access:** User is in group _Employee In-House Training / User_.

## Flow

1. Open the **Human Resource > Career Management > In-House Training > In-House
   Trainings** menu.
2. Open the record.
3. Click the **Open Evaluation** button.

## Post-Condition

The **Evaluation Open** field is checked. The **Open Evaluation** button is replaced by
**Close Evaluation**. Participants see the **Fill Evaluation** button on their record of
**My In-House Trainings**.
