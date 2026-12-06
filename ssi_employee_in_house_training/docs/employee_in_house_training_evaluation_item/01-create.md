# Create Employee In-House Training Evaluation Item

> **Module:** `ssi_employee_in_house_training`\
> **Model:** `employee_in_house_training_evaluation_item`\
> **Menu:** Human Resource > Configuration > Career > In-House Training Evaluation
> Items\
> **Actor:** user in group `Human Resource - Configurator / Employee In-House Training Evaluation Item`

## Pre-Condition

- **Access:** User is in group _Human Resource - Configurator / Employee In-House
  Training Evaluation Item_.

## Flow

1. Open the **Human Resource > Configuration > Career > In-House Training Evaluation
   Items** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Name**: Enter the question that the participant answers.
   - **Code**: Enter a unique code, or fill with **/** to generate it later using the
     **Generate Code** button.
   - **Section**: Select the section of the item.
   - **Item Type**: Select **Rating** for an answer from 1 to 5, or **Text** for a free
     text answer.
   - **Sequence**: Enter the order of the item inside its section.
4. Click **Save**.

## Post-Condition

- A new item record is created and is part of the evaluation of every training activity
  while it is active.
