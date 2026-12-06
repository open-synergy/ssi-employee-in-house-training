// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define(
    "ssi_employee_in_house_training.employee_in_house_training_evaluation_tour",
    function (require) {
        "use strict";

        var tour = require("web_tour.tour");

        // Flow 1 of the master data IK: the grouping menu "Career" has no
        // action, so Odoo 14.0 renders it as a dropdown header inside the
        // Configuration dropdown and the master menu is a direct entry.
        function openMasterList(menuTrigger, title) {
            return [
                tour.stepUtils.showAppsMenuItem(),
                {
                    content: "Open the Human Resource app",
                    trigger:
                        '.o_app[data-menu-xmlid="ssi_hr.menu_root_human_resource"]',
                },
                {
                    content: "Open the Configuration menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_hr.menu_human_resource_configuration"]',
                },
                {
                    content: "Open the " + title + " menu",
                    trigger: menuTrigger,
                },
                {
                    // Gate: wait for the TARGET action, not just any list.
                    content: title + " list is displayed",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(" +
                        title +
                        ")",
                    extra_trigger: ".o_list_view",
                    run: function () {
                        // Assertion only.
                    },
                },
            ];
        }

        // Flow 1 of the training IK (see employee_in_house_training_tour.js).
        function openTrainingList() {
            return [
                tour.stepUtils.showAppsMenuItem(),
                {
                    content: "Open the Human Resource app",
                    trigger:
                        '.o_app[data-menu-xmlid="ssi_hr.menu_root_human_resource"]',
                },
                {
                    content: "Open the Career Management menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_hr.hr_career_management_menu"]',
                },
                {
                    content: "Open the In-House Trainings menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_employee_in_house_training.employee_in_house_training_menu"]',
                },
                {
                    content: "Employee In-House Trainings list is displayed",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(Employee In-House Trainings)",
                    extra_trigger: ".o_list_view",
                    run: function () {
                        // Assertion only.
                    },
                },
            ];
        }

        function openTraining(location) {
            return [
                {
                    content: "Open the record",
                    trigger:
                        ".o_data_row:contains(" + location + ") .o_data_cell:first",
                    extra_trigger: ".o_list_view",
                },
                {
                    content: "Form is open",
                    trigger: ".o_form_view",
                    run: function () {
                        // Assertion only.
                    },
                },
            ];
        }

        // IK: docs/employee_in_house_training_evaluation_section/01-create.md
        tour.register(
            "ssi_employee_in_house_training_evaluation_section_create",
            {
                test: true,
                url: "/web",
            },
            [].concat(
                // Flow 1 -- Open the Evaluation Sections menu.
                openMasterList(
                    '.o_menu_sections [data-menu-xmlid="ssi_employee_in_house_training.employee_in_house_training_evaluation_section_menu"]',
                    "Employee In-House Training Evaluation Sections"
                ),
                [
                    // Flow 2 -- Click the New button.
                    {
                        content: "Click New",
                        trigger: ".o_list_button_add",
                        extra_trigger: ".o_list_view",
                    },
                    {
                        content: "Form is open in edit mode",
                        trigger: ".o_form_view.o_form_editable",
                        run: function () {
                            // Assertion only.
                        },
                    },
                    // Flow 3 -- Fill in the required fields.
                    {
                        content: "Fill in the Name",
                        trigger: ".o_field_widget[name='name']",
                        extra_trigger: ".o_form_view.o_form_editable",
                        run: "text TOUR EVAL Section Create",
                    },
                    {
                        content: "Fill in the Code",
                        trigger: ".o_field_widget[name='code']",
                        run: "text /",
                    },
                    {
                        content: "Fill in the Sequence",
                        trigger: ".o_field_widget[name='sequence']",
                        run: "text 50",
                    },
                    // Flow 4 -- Click Save.
                    {
                        content: "Save the record",
                        trigger: ".o_form_button_save",
                    },
                    // Post-Condition -- the record is created.
                    {
                        content: "Record is saved",
                        trigger: ".o_form_view.o_form_readonly",
                        run: function () {
                            // Assertion only.
                        },
                    },
                ]
            )
        );

        // IK: docs/employee_in_house_training_evaluation_item/01-create.md
        tour.register(
            "ssi_employee_in_house_training_evaluation_item_create",
            {
                test: true,
                url: "/web",
            },
            [].concat(
                // Flow 1 -- Open the Evaluation Items menu.
                openMasterList(
                    '.o_menu_sections [data-menu-xmlid="ssi_employee_in_house_training.employee_in_house_training_evaluation_item_menu"]',
                    "Employee In-House Training Evaluation Items"
                ),
                [
                    // Flow 2 -- Click the New button.
                    {
                        content: "Click New",
                        trigger: ".o_list_button_add",
                        extra_trigger: ".o_list_view",
                    },
                    {
                        content: "Form is open in edit mode",
                        trigger: ".o_form_view.o_form_editable",
                        run: function () {
                            // Assertion only.
                        },
                    },
                    // Flow 3 -- Fill in the required fields.
                    {
                        content: "Fill in the Name",
                        trigger: ".o_field_widget[name='name']",
                        extra_trigger: ".o_form_view.o_form_editable",
                        run: "text TOUR EVAL Item Create",
                    },
                    {
                        content: "Fill in the Code",
                        trigger: ".o_field_widget[name='code']",
                        run: "text /",
                    },
                    {
                        content: "Select the Section",
                        trigger: ".o_field_many2one[name='section_id'] input",
                        run: "text TOUR EVAL Section Fixture",
                    },
                    {
                        content: "Pick the section from the dropdown",
                        trigger:
                            ".ui-autocomplete .ui-menu-item a:contains(TOUR EVAL Section Fixture)",
                        in_modal: false,
                    },
                    // Flow 4 -- Click Save.
                    {
                        content: "Save the record",
                        trigger: ".o_form_button_save",
                    },
                    // Post-Condition -- the record is created.
                    {
                        content: "Record is saved",
                        trigger: ".o_form_view.o_form_readonly",
                        run: function () {
                            // Assertion only.
                        },
                    },
                ]
            )
        );

        // IK: docs/employee_in_house_training/21-open-evaluation.md
        tour.register(
            "ssi_employee_in_house_training_employee_in_house_training_open_evaluation",
            {
                test: true,
                url: "/web",
            },
            [].concat(
                // Flow 1 -- Open the In-House Trainings menu.
                openTrainingList(),
                // Flow 2 -- Open the record.
                openTraining("TOUR EVAL LOC Open"),
                [
                    // Flow 3 -- Click the Open Evaluation button.
                    {
                        content: "Click the Open Evaluation button",
                        trigger:
                            ".o_statusbar_buttons button[name='action_open_evaluation']",
                        extra_trigger: ".o_form_view",
                    },
                    // Post-Condition -- the opposite button replaces it and
                    // the flag field follows the new state.
                    {
                        content: "The Close Evaluation button replaces it",
                        trigger:
                            ".o_statusbar_buttons button[name='action_close_evaluation']",
                        run: function () {
                            // Assertion only.
                        },
                    },
                    {
                        content: "The evaluation_open field is checked",
                        trigger:
                            ".o_field_widget[name='evaluation_open'] input:checked",
                        run: function () {
                            // Assertion only.
                        },
                    },
                ]
            )
        );

        // IK: docs/employee_in_house_training/22-close-evaluation.md
        tour.register(
            "ssi_employee_in_house_training_employee_in_house_training_close_evaluation",
            {
                test: true,
                url: "/web",
            },
            [].concat(
                // Flow 1 -- Open the In-House Trainings menu.
                openTrainingList(),
                // Flow 2 -- Open the record.
                openTraining("TOUR EVAL LOC Close"),
                [
                    // Flow 3 -- Click the Close Evaluation button.
                    {
                        content: "Click the Close Evaluation button",
                        trigger:
                            ".o_statusbar_buttons button[name='action_close_evaluation']",
                        extra_trigger: ".o_form_view",
                    },
                    // Post-Condition -- the opposite button replaces it and
                    // the flag field follows the new state.
                    {
                        content: "The Open Evaluation button replaces it",
                        trigger:
                            ".o_statusbar_buttons button[name='action_open_evaluation']",
                        run: function () {
                            // Assertion only.
                        },
                    },
                    {
                        content: "The evaluation_open field is cleared",
                        trigger:
                            ".o_field_widget[name='evaluation_open'] input:not(:checked)",
                        run: function () {
                            // Assertion only.
                        },
                    },
                ]
            )
        );

        // IK: docs/employee_in_house_training_participant/03-fill-evaluation.md
        tour.register(
            "ssi_employee_in_house_training_employee_in_house_training_participant_fill_evaluation",
            {
                test: true,
                url: "/web",
            },
            [].concat(tour.stepUtils.showAppsMenuItem(), [
                // Flow 1 -- Open the My In-House Trainings menu.
                {
                    content: "Open the Human Resource app",
                    trigger:
                        '.o_app[data-menu-xmlid="ssi_hr.menu_root_human_resource"]',
                },
                {
                    content: "Open the Career Management menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_hr.hr_career_management_menu"]',
                },
                {
                    content: "Open the My In-House Trainings menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_employee_in_house_training.employee_in_house_training_my_menu"]',
                },
                {
                    content: "My In-House Trainings list is displayed",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(My In-House Trainings)",
                    extra_trigger: ".o_list_view",
                    run: function () {
                        // Assertion only.
                    },
                },
                // Flow 2 -- Open your record of the training.
                {
                    content: "Open the record",
                    trigger:
                        ".o_data_row:contains(TOUR EVAL Fill Employee) .o_data_cell:first",
                    extra_trigger: ".o_list_view",
                },
                // Flow 3 -- Click the Fill Evaluation button.
                {
                    content: "Click the Fill Evaluation button",
                    trigger:
                        ".o_statusbar_buttons button[name='action_start_evaluation']",
                    extra_trigger: ".o_form_view",
                },
                {
                    content: "The evaluation page shows the items",
                    trigger: ".o_eit_eval_page .o_eit_eval_item",
                    run: function () {
                        // Assertion only.
                    },
                },
                // Flow 4 -- Answer every item.
                {
                    content: "Rate the first item",
                    trigger:
                        ".o_eit_eval_item:eq(0) input.o_eit_eval_rating[value='4']",
                    run: "click",
                },
                {
                    content: "Write the answer of the text item",
                    trigger: ".o_eit_eval_item:eq(1) textarea.o_eit_eval_text",
                    run: "text TOUR EVAL comment",
                },
                // Flow 5 -- Click Submit.
                {
                    content: "Click Submit",
                    trigger: ".o_eit_eval_page .o_eit_eval_submit",
                },
                // Flow 6 -- Click OK on the confirmation dialog.
                {
                    content: "Confirm the dialog",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },
                // Post-Condition -- the score is shown and the page is
                // read-only.
                {
                    content: "The score is shown",
                    trigger: ".o_eit_eval_page .o_eit_eval_score",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "The Submit button is gone",
                    trigger: ".o_eit_eval_page:not(:has(.o_eit_eval_submit))",
                    run: function () {
                        // Assertion only.
                    },
                },
            ])
        );
    }
);
