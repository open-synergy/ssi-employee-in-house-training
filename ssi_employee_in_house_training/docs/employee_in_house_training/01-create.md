# Create Employee In-House Training

> **Module:** `ssi_employee_in_house_training`\
> **Model:** `employee_in_house_training`\
> **Menu:** Human Resource > Career Management > In-House Training > In-House Trainings\
> **Actor:** user in group `Employee In-House Training / User`\
> **State:** `—` → `draft`

## Pre-Condition

- **Data:** An in-house training type exists and is active.
- **Access:** User is in group _Employee In-House Training / User_.

## Flow

1. Open the **Human Resource > Career Management > In-House Training > In-House
   Trainings** menu.
2. Click the **New** button. **(14.0: "Create")**
3. Fill in the required fields:
   - **Type**: Select the training type.
   - **Location**: Optional. Enter where the training takes place.
   - **Trainers**: Optional. Select one or more contacts. An internal trainer is
     selected through the contact of the employee.
   - **Start Date**: Enter the first day of the training.
   - **End Date**: Enter the last day of the training.
   - **Attendance Threshold (%)**: Defaults to 70. Change if needed.
4. Click **Save**.

## Post-Condition

- A new Employee In-House Training record is created in **Draft** status.
