# Deactivate Employee In-House Training Evaluation Item

> **Module:** `ssi_employee_in_house_training`\
> **Model:** `employee_in_house_training_evaluation_item`\
> **Menu:** Human Resource > Configuration > Career > In-House Training Evaluation
> Items\
> **Actor:** user in group `Human Resource - Configurator / Employee In-House Training Evaluation Item`\
> **Active:** `true` → `false`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** The item is active.
- **Access:** User is in group _Human Resource - Configurator / Employee In-House
  Training Evaluation Item_.

## Flow

1. Open the **Human Resource > Configuration > Career > In-House Training Evaluation
   Items** menu.
2. Open the record to deactivate.
3. Click the **Edit** button.
4. Toggle the **Active** field off.
5. Click **Save**.

## Post-Condition

- The record is archived; an **Archived** ribbon appears on the form.
- The archived item is left out of the evaluation, so participants no longer see it and
  it does not count in the score.
