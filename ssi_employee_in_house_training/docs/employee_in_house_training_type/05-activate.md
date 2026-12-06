# Activate Employee In-House Training Type

> **Module:** `ssi_employee_in_house_training`\
> **Model:** `employee_in_house_training_type`\
> **Menu:** Human Resource > Configuration > Career > In-House Training Types\
> **Actor:** user in group `Human Resource - Configurator / Employee In-House Training Type`\
> **Active:** `false` → `true`\
> **Requires:** `04-deactivate`

## Pre-Condition

- **Record:** The type is archived.
- **Access:** User is in group _Human Resource - Configurator / Employee In-House
  Training Type_.

## Flow

1. Open the **Human Resource > Configuration > Career > In-House Training Types** menu.
2. Click the filter dropdown in the search bar and select **Archived**.
3. Open the record to activate.
4. Click the **Edit** button.
5. Toggle the **Active** field on.
6. Click **Save**.

## Post-Condition

- The record is active again and appears in the default list view.
