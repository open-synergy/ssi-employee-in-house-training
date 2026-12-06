# Create Employee In-House Training

> **Module:** `ssi_employee_in_house_training_operating_unit`\
> **Extends:** `ssi_employee_in_house_training` — model `employee_in_house_training`, aksi
> `01-create`

## Additional Fields

When this module is installed, the create form gains one optional field, visible only
for users in the `operating_unit.group_multi_operating_unit` group:

- **Operating Unit**: The operating unit that organizes this training. Optional — not
  required to Save. Users in the _Operating Unit_ data ownership group only see the
  trainings of the operating units they are assigned to, together with the days,
  participants, attendance, questions, answers and evaluation answers of those
  trainings. Participants still see the trainings they take part in, whatever the
  operating unit is.
