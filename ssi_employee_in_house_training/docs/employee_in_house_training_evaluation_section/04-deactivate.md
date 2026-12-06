# Deactivate Employee In-House Training Evaluation Section

> **Module:** `ssi_employee_in_house_training`\
> **Model:** `employee_in_house_training_evaluation_section`\
> **Menu:** Human Resource > Configuration > Career > In-House Training Evaluation
> Sections\
> **Actor:** user in group `Human Resource - Configurator / Employee In-House Training Evaluation Section`\
> **Active:** `true` → `false`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** The section is active.
- **Access:** User is in group _Human Resource - Configurator / Employee In-House
  Training Evaluation Section_.

## Flow

1. Open the **Human Resource > Configuration > Career > In-House Training Evaluation
   Sections** menu.
2. Open the record to deactivate.
3. Click the **Edit** button.
4. Toggle the **Active** field off.
5. Click **Save**.

## Post-Condition

- The record is archived; an **Archived** ribbon appears on the form.
- The archived section and all its items are left out of new evaluations.
