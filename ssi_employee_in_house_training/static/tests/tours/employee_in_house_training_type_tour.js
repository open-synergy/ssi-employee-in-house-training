// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define(
    "ssi_employee_in_house_training.employee_in_house_training_type_tour",
    function (require) {
        "use strict";

        var tour = require("web_tour.tour");

        // Flow 1 of every training type IK: "Open the Human Resource >
        // Configuration > Career > In-House Training Types menu." "Career" is
        // a grouping menuitem without action (ssi_hr
        // menu_career_configuration), so Odoo 14.0 renders it as a plain
        // dropdown header inside the Configuration dropdown; the type menu is
        // a direct clickable entry of that same dropdown. The window action
        // (and so the breadcrumb) is titled "Employee In-House Training
        // Types".
        function openTypeList() {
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
                    content: "Open the In-House Training Types menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_employee_in_house_training.employee_in_house_training_type_menu"]',
                },
                {
                    // Gate: wait for the TARGET action, not just any list.
                    content: "Employee In-House Training Types list is displayed",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(Employee In-House Training Types)",
                    extra_trigger: ".o_list_view",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
            ];
        }

        // IK: docs/employee_in_house_training_type/01-create.md
        tour.register(
            "ssi_employee_in_house_training_employee_in_house_training_type_create",
            {
                test: true,
                url: "/web",
            },
            [].concat(
                // Flow 1 -- Open the In-House Training Types menu.
                openTypeList(),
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

                    // Flow 3 -- Fill in the required fields: Name, Code.
                    {
                        content: "Fill in the Name",
                        trigger: ".o_field_widget[name='name']",
                        extra_trigger: ".o_form_view.o_form_editable",
                        run: "text TOUR EITT Create",
                    },
                    {
                        content: "Fill in the Code",
                        trigger: ".o_field_widget[name='code']",
                        run: "text /",
                    },

                    // Flow 4 -- Click Save.
                    {
                        content: "Save the record",
                        trigger: ".o_form_button_save",
                    },

                    // Post-Condition -- the record is created and available
                    // as a type of an in-house training (the selection itself
                    // is exercised by the training create tour).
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
    }
);
