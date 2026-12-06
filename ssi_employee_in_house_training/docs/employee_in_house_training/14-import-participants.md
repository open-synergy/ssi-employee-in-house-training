# Import Participants — Employee In-House Training

> **Module:** `ssi_employee_in_house_training`\
> **Model:** `employee_in_house_training`\
> **Menu:** Human Resource > Career Management > In-House Training > In-House Trainings\
> **Actor:** user in group `Employee In-House Training / User`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status is **Draft** or **On Progress**.
- **Data:** Employees in the company of the training have an employee code
  (identification number or badge ID).
- **Access:** User is in group _Employee In-House Training / User_.

## Flow

1. Open the **Human Resource > Career Management > In-House Training > In-House
   Trainings** menu.
2. Open the record that receives the participants.
3. Click the **Import Participants** button.
4. Optionally click **Download Template** to get the Excel template. Column A holds the
   employee code and column B holds the employee name; the first row is the title.
5. Fill in the file and select it in the **Excel File** field.
6. Click **Import**.

## Post-Condition

- Every employee of a valid row is added in the **Participants** tab.
- Employees that already take part are skipped and mentioned in the result message.
- When any row has an unknown code or a name that differs from the employee, an error
  lists the row numbers and nothing is imported.
