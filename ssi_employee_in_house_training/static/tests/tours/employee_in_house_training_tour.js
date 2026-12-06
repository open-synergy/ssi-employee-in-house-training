// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_employee_in_house_training.employee_in_house_training_tour", function (
    require
) {
    "use strict";

    var tour = require("web_tour.tour");

    // Flow 1 of every training IK: "Open the Human Resource > Career
    // Management > In-House Training > In-House Trainings menu." Both
    // "Career Management" and "In-House Training" are grouping menuitems
    // without action, so Odoo 14.0 flattens the clickable child into the
    // Career Management dropdown: there is no separate step for the
    // In-House Training menu.
    function openTrainingList() {
        return [
            tour.stepUtils.showAppsMenuItem(),
            {
                content: "Open the Human Resource app",
                trigger: '.o_app[data-menu-xmlid="ssi_hr.menu_root_human_resource"]',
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
                // Gate: wait for the TARGET action, not just any list.
                content: "Employee In-House Trainings list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(Employee In-House Trainings)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },
        ];
    }

    // Selects an option from an open many2one autocomplete dropdown.
    function pickMany2one(fieldName, label) {
        return [
            {
                content: "Select the " + fieldName + " field value",
                trigger: ".o_field_many2one[name='" + fieldName + "'] input",
                run: "text " + label,
            },
            {
                content: "Pick " + label + " from the dropdown",
                trigger: ".ui-autocomplete .ui-menu-item a:contains(" + label + ")",
                in_modal: false,
            },
        ];
    }

    // Opens the record identified by the unique location shown on the
    // list row (used as the Pre-Condition test data marker).
    function openRecordByLocation(location) {
        return [
            {
                content: "Open the record",
                trigger: ".o_data_row:contains(" + location + ") .o_data_cell:first",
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

    // IK: docs/employee_in_house_training/01-create.md
    tour.register(
        "ssi_employee_in_house_training_employee_in_house_training_create",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the In-House Trainings menu.
            openTrainingList(),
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
            ],
            // Flow 3 -- Fill in the required fields. Trainers is optional
            // and the threshold keeps its default value.
            pickMany2one("type_id", "TOUR EIT Type"),
            [
                {
                    content: "Fill in the Location",
                    trigger: ".o_field_widget[name='location']",
                    extra_trigger: ".o_form_view.o_form_editable",
                    run: "text TOUR EIT LOC Created",
                },
                {
                    content: "Fill in the Start Date",
                    trigger: ".o_field_widget[name='date_start'] input",
                    run: "text 03/02/2026",
                },
                {
                    content: "Fill in the End Date",
                    trigger: ".o_field_widget[name='date_end'] input",
                    run: "text 03/04/2026",
                },

                // Flow 4 -- Click Save.
                {
                    content: "Save the record",
                    trigger: ".o_form_button_save",
                },

                // Post-Condition -- a new record is created in Draft.
                {
                    content: "Record is saved",
                    trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Status is Draft",
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='draft'].btn-primary",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/employee_in_house_training/04-confirm.md
    tour.register(
        "ssi_employee_in_house_training_employee_in_house_training_confirm",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the In-House Trainings menu.
            openTrainingList(),
            // Flow 2 -- Open the record.
            openRecordByLocation("TOUR EIT LOC Confirm"),
            [
                // Flow 3 -- Click the Confirm button.
                {
                    content: "Click the Confirm button",
                    trigger: ".o_statusbar_buttons button[name='action_confirm']",
                    extra_trigger: ".o_form_view",
                },
                // Flow 4 -- Click OK on the confirmation dialog.
                {
                    content: "Confirm the dialog",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },
                // Post-Condition -- status is Waiting for Approval.
                {
                    content: "Status is Waiting for Approval",
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='confirm'].btn-primary",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/employee_in_house_training/05-approve.md
    tour.register(
        "ssi_employee_in_house_training_employee_in_house_training_approve",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the In-House Trainings menu.
            openTrainingList(),
            // Flow 2 -- Open the record.
            openRecordByLocation("TOUR EIT LOC Approve"),
            [
                // Flow 3 -- Click the Approve button.
                {
                    content: "Click the Approve button",
                    trigger:
                        ".o_statusbar_buttons button[name='action_approve_approval']",
                    extra_trigger: ".o_form_view",
                },
                // Flow 4 -- Click OK on the confirmation dialog.
                {
                    content: "Confirm the dialog",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },
                // Post-Condition -- confirm -> open happens automatically once approved.
                {
                    content: "Status is On Progress",
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='open'].btn-primary",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/employee_in_house_training/09-finish.md
    tour.register(
        "ssi_employee_in_house_training_employee_in_house_training_finish",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the In-House Trainings menu.
            openTrainingList(),
            // Flow 2 -- Open the record.
            openRecordByLocation("TOUR EIT LOC Finish"),
            [
                // Flow 3 -- Click the Done button.
                {
                    content: "Click the Done button",
                    trigger: ".o_statusbar_buttons button[name='action_done']",
                    extra_trigger: ".o_form_view",
                },
                // Flow 4 -- Click OK on the confirmation dialog.
                {
                    content: "Confirm the dialog",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },
                // Post-Condition -- status is Done.
                {
                    content: "Status is Done",
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='done'].btn-primary",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/employee_in_house_training/10-cancel.md
    tour.register(
        "ssi_employee_in_house_training_employee_in_house_training_cancel",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the In-House Trainings menu.
            openTrainingList(),
            // Flow 2 -- Open the record.
            openRecordByLocation("TOUR EIT LOC Cancel"),
            [
                // Flow 3 -- Click the Cancel button (opens the reason
                // wizard; the rendered name is a numeric action id, so
                // match by label).
                {
                    content: "Click the Cancel button",
                    trigger: ".o_statusbar_buttons button:enabled:contains('Cancel')",
                    extra_trigger: ".o_form_view",
                },
                {
                    // 14.0: no `.modal` prefix, the trigger is searched
                    // inside the modal already.
                    content: "Wizard is open",
                    trigger: ".o_form_view",
                    run: function () {
                        // Assertion only.
                    },
                },

                // Flow 4 -- In the wizard, select the Reason.
                {
                    content: "Select the cancellation reason",
                    trigger:
                        ".o_field_widget[name='cancel_reason_id'] " +
                        ".o_radio_item:contains(TOUR EIT Cancel Reason) input",
                    run: "click",
                },

                // Flow 5 -- Click Confirm.
                {
                    content: "Confirm the wizard",
                    trigger: ".modal-footer button[name='action_confirm']",
                },

                // Flow 6 -- Click OK on the "Are you sure?" dialog that
                // the wizard button carries.
                {
                    content: "Confirm the Are you sure? dialog",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },

                // Post-Condition -- status is Cancelled.
                {
                    content: "Status is Cancelled",
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='cancel'].btn-primary",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/employee_in_house_training/16-open-pre-test.md
    tour.register(
        "ssi_employee_in_house_training_employee_in_house_training_open_pre_test",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the In-House Trainings menu.
            openTrainingList(),
            // Flow 2 -- Open the record.
            openRecordByLocation("TOUR EIT LOC OpenPre"),
            [
                // Flow 3 -- Click the Open Pre-Test button.
                {
                    content: "Click the Open Pre-Test button",
                    trigger: ".o_statusbar_buttons button[name='action_open_pre_test']",
                    extra_trigger: ".o_form_view",
                },
                // Post-Condition -- the opposite button replaces it and the
                // flag field follows the new state.
                {
                    content: "The Close Pre-Test button replaces it",
                    trigger:
                        ".o_statusbar_buttons button[name='action_close_pre_test']",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "The pre_test_open field is checked",
                    trigger: ".o_field_widget[name='pre_test_open'] input:checked",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/employee_in_house_training/17-close-pre-test.md
    tour.register(
        "ssi_employee_in_house_training_employee_in_house_training_close_pre_test",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the In-House Trainings menu.
            openTrainingList(),
            // Flow 2 -- Open the record.
            openRecordByLocation("TOUR EIT LOC ClosePre"),
            [
                // Flow 3 -- Click the Close Pre-Test button.
                {
                    content: "Click the Close Pre-Test button",
                    trigger:
                        ".o_statusbar_buttons button[name='action_close_pre_test']",
                    extra_trigger: ".o_form_view",
                },
                // Post-Condition -- the opposite button replaces it and the
                // flag field follows the new state.
                {
                    content: "The Open Pre-Test button replaces it",
                    trigger: ".o_statusbar_buttons button[name='action_open_pre_test']",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "The pre_test_open field is cleared",
                    trigger:
                        ".o_field_widget[name='pre_test_open'] input:not(:checked)",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/employee_in_house_training/18-open-post-test.md
    tour.register(
        "ssi_employee_in_house_training_employee_in_house_training_open_post_test",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the In-House Trainings menu.
            openTrainingList(),
            // Flow 2 -- Open the record.
            openRecordByLocation("TOUR EIT LOC OpenPost"),
            [
                // Flow 3 -- Click the Open Post-Test button.
                {
                    content: "Click the Open Post-Test button",
                    trigger:
                        ".o_statusbar_buttons button[name='action_open_post_test']",
                    extra_trigger: ".o_form_view",
                },
                // Post-Condition -- the opposite button replaces it and the
                // flag field follows the new state.
                {
                    content: "The Close Post-Test button replaces it",
                    trigger:
                        ".o_statusbar_buttons button[name='action_close_post_test']",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "The post_test_open field is checked",
                    trigger: ".o_field_widget[name='post_test_open'] input:checked",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/employee_in_house_training/20-import-questions.md
    // The wizard has a file upload, so the tour only proves that it opens
    // with its buttons and closes again; it does not upload a file.
    tour.register(
        "ssi_employee_in_house_training_employee_in_house_training_import_questions",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the In-House Trainings menu.
            openTrainingList(),
            // Flow 2 -- Open the record.
            openRecordByLocation("TOUR EIT LOC ImportQ"),
            [
                // Flow 3 -- Click the Import Questions button.
                {
                    content: "Click the Import Questions button",
                    trigger:
                        ".o_statusbar_buttons button:enabled:contains('Import Questions')",
                    extra_trigger: ".o_form_view",
                },
                // Flow 4 -- the wizard shows the template and import buttons.
                {
                    content: "Wizard has the Download Template button",
                    trigger: ".modal-footer button[name='action_download_template']",
                    in_modal: true,
                    run: function () {
                        // The download is not clicked: it has no DOM signal.
                    },
                },
                {
                    content: "Wizard has the Import button",
                    trigger: ".modal-footer button[name='action_import']",
                    in_modal: true,
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Close the wizard",
                    trigger: ".modal-footer button:contains(Cancel)",
                    in_modal: true,
                },
                // Post-Condition -- the record is still shown, unchanged.
                {
                    content: "The record form is shown again",
                    trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );
});
