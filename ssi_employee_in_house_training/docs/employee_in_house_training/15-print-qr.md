# Print Attendance QR — Employee In-House Training

> **Module:** `ssi_employee_in_house_training`\
> **Model:** `employee_in_house_training`\
> **Menu:** Human Resource > Career Management > In-House Training > In-House Trainings\
> **Actor:** user in group `Employee In-House Training / Viewer`\
> **Requires:** `04-confirm`

## Pre-Condition

- **Record:** The record is confirmed, so its training days exist (status **On
  Progress** or later).
- **Access:** User is in group _Employee In-House Training / Viewer_.

## Flow

1. Open the **Human Resource > Career Management > In-House Training > In-House
   Trainings** menu.
2. Open the record.
3. Click the **Print** menu, then select **Print Attendance QR**.

## Post-Condition

- A PDF is generated with one page for each training day, showing the title, the date
  and the attendance QR code.
