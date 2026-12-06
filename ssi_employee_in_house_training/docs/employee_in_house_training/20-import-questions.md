# Import Questions — Employee In-House Training

> **Module:** `ssi_employee_in_house_training`\
> **Model:** `employee_in_house_training`\
> **Menu:** Human Resource > Career Management > In-House Training > In-House Trainings\
> **Actor:** user in group `Employee In-House Training / User`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft** or **On Progress**.
- **Data:** No participant has answered a question yet. An Excel file (.xlsx) exists:
  the first row is the title; column A holds the question, columns B to E hold options A
  to D, column F holds the optional option E and column G holds the correct answer (a to
  e).
- **Access:** User is in group _Employee In-House Training / User_.

## Flow

1. Open the **Human Resource > Career Management > In-House Training > In-House
   Trainings** menu.
2. Open the record that receives the questions.
3. Click the **Import Questions** button.
4. Optionally click **Download Template** to get the Excel template.
5. Select the file in the **Excel File** field.
6. Click **Import**.

## Post-Condition

Every valid row is added as a question after the existing ones, in the **Questions**
tab. When any row is invalid (empty question, empty option A to D, correct answer
outside a to e, or answer e without option E), an error lists the row numbers and
nothing is imported. When a participant already answered a question, the import is
refused.
