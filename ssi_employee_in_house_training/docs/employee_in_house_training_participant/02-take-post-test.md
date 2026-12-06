# Take Post-Test — Employee In-House Training Participant

> **Module:** `ssi_employee_in_house_training`\
> **Model:** `employee_in_house_training_participant`\
> **Menu:** Human Resource > Career Management > In-House Training > My In-House
> Trainings\
> **Actor:** internal user that is a participant of the training\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** The post-test of the training is open and the participant has not
  submitted it.
- **Data:** The user is linked to an employee that is a participant of the training.
- **Access:** User is in group _Internal User_.

## Flow

1. Open the **Human Resource > Career Management > In-House Training > My In-House
   Trainings** menu.
2. Open your record of the training.
3. Click the **Take Post-Test** button.
4. Choose one option for each question. Each choice is saved at once; the choice can be
   changed until the test is submitted.
5. Click the **Submit** button.
6. Click **OK** on the confirmation dialog.

## Post-Condition

The page shows **Your score**: the number of correct answers times 5, divided by the
number of questions, with 2 decimals and at least 1. The post-test is read-only from now
on and the **Take Post-Test** button disappears. A participant who never submits has no
post-test result when the test is closed.
