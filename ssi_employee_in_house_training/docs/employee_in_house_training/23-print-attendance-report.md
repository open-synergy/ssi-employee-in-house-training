# Print Attendance Report — Employee In-House Training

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
3. Click the **Print** menu, then select **Print Attendance Report**.

## Post-Condition

- A PDF is generated with the title, type, period, location, trainers and attendance
  threshold of the activity.
- A table lists each participant with the presence on every date, the attendance
  percentage, whether it reaches the threshold, and the pre-test, post-test and
  evaluation scores. A score is empty until the participant submits it.
- The last row shows the average of the activity.
