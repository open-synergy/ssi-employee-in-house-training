# Close Post-Test — Employee In-House Training

> **Module:** `ssi_employee_in_house_training`\
> **Model:** `employee_in_house_training`\
> **Menu:** Human Resource > Career Management > In-House Training > In-House Trainings\
> **Actor:** user in group `Employee In-House Training / User`\
> **Requires:** `18-open-post-test`

## Pre-Condition

- **Record:** Status is **On Progress**, and the post-test is open.
- **Access:** User is in group _Employee In-House Training / User_.

## Flow

1. Open the **Human Resource > Career Management > In-House Training > In-House
   Trainings** menu.
2. Open the record.
3. Click the **Close Post-Test** button.

## Post-Condition

The **Post-Test Open** field is cleared. Participants who did not submit keep an empty
post-test result; the answers they gave are kept but cannot be changed anymore. The test
also closes by itself when the activity is done, cancelled or terminated.
