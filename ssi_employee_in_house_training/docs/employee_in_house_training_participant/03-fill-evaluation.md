# Fill Evaluation — Employee In-House Training Participant

> **Module:** `ssi_employee_in_house_training`\
> **Model:** `employee_in_house_training_participant`\
> **Menu:** Human Resource > Career Management > In-House Training > My In-House
> Trainings\
> **Actor:** internal user that is a participant of the training\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** The evaluation of the training is open and the participant has not
  submitted it.
- **Data:** The user is linked to an employee that is a participant of the training.
- **Access:** User is in group _Internal User_.

## Flow

1. Open the **Human Resource > Career Management > In-House Training > My In-House
   Trainings** menu.
2. Open your record of the training.
3. Click the **Fill Evaluation** button.
4. Choose a rating from 1 to 5 for each rating item and write the answer of each text
   item. Each answer is saved at once; it can be changed until the evaluation is
   submitted.
5. Click the **Submit** button.
6. Click **OK** on the confirmation dialog.

## Post-Condition

The page shows **Your evaluation score**: the average of the average rating of each
section, with 2 decimals. Submitting is refused while an item is unanswered. The
evaluation is read-only from now on and the **Fill Evaluation** button disappears.
