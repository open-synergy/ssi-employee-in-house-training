// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define(
    "ssi_employee_in_house_training.employee_in_house_training_participant_tour",
    function (require) {
        "use strict";

        var tour = require("web_tour.tour");

        // Flow 1 of every participant IK: "Open the Human Resource > Career
        // Management > In-House Training > My In-House Trainings menu." The
        // grouping menus have no action, so the clickable child is flattened
        // into the Career Management dropdown.
        function openMyTrainings() {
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
                    content: "Open the My In-House Trainings menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_employee_in_house_training.employee_in_house_training_my_menu"]',
                },
                {
                    // Gate: wait for the TARGET action, not just any list.
                    content: "My In-House Trainings list is displayed",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(My In-House Trainings)",
                    extra_trigger: ".o_list_view",
                    run: function () {
                        // Assertion only.
                    },
                },
            ];
        }

        // IK: docs/employee_in_house_training_participant/01-take-pre-test.md
        tour.register(
            "ssi_employee_in_house_training_employee_in_house_training_participant_take_pre_test",
            {
                test: true,
                url: "/web",
            },
            [].concat(
                // Flow 1 -- Open the My In-House Trainings menu.
                openMyTrainings(),
                [
                    // Flow 2 -- Open your record of the training.
                    {
                        content: "Open the record",
                        trigger:
                            ".o_data_row:contains(TOUR EIT Take Employee) .o_data_cell:first",
                        extra_trigger: ".o_list_view",
                    },
                    // Flow 3 -- Click the Take Pre-Test button.
                    {
                        content: "Click the Take Pre-Test button",
                        trigger:
                            ".o_statusbar_buttons button[name='action_start_pre_test']",
                        extra_trigger: ".o_form_view",
                    },
                    {
                        content: "The test page shows the questions",
                        trigger: ".o_eit_test_page .o_eit_question",
                        run: function () {
                            // Assertion only.
                        },
                    },
                    // Flow 4 -- Choose one option for each question.
                    {
                        content: "Choose an option of the first question",
                        trigger: ".o_eit_question:eq(0) input.o_eit_option[value='a']",
                        run: "click",
                    },
                    {
                        content: "Choose an option of the second question",
                        trigger: ".o_eit_question:eq(1) input.o_eit_option[value='b']",
                        run: "click",
                    },
                    // Flow 5 -- Click Submit.
                    {
                        content: "Click Submit",
                        trigger: ".o_eit_test_page .o_eit_submit",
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
                        trigger: ".o_eit_test_page .o_eit_test_score",
                        run: function () {
                            // Assertion only.
                        },
                    },
                    {
                        content: "The Submit button is gone",
                        trigger: ".o_eit_test_page:not(:has(.o_eit_submit))",
                        run: function () {
                            // Assertion only.
                        },
                    },
                ]
            )
        );
    }
);
