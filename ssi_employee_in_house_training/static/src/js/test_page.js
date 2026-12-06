/* Copyright 2026 OpenSynergy Indonesia
   Copyright 2026 PT. Simetri Sinergi Indonesia
   License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl). */
odoo.define("ssi_employee_in_house_training.TestPage", function (require) {
    "use strict";

    const AbstractAction = require("web.AbstractAction");
    const core = require("web.core");
    const Dialog = require("web.Dialog");

    const _t = core._t;
    const PARTICIPANT_MODEL = "employee_in_house_training_participant";

    /**
     * Client action that shows the pre-test or post-test of a participant.
     *
     * All questions are shown on one page. Every chosen option is saved at
     * once through ``save_answer``, and the whole test is submitted a single
     * time through ``submit_test``. A submitted test is shown in read mode.
     * The answer key never reaches this page.
     */
    const TestPage = AbstractAction.extend({
        template: "ssi_employee_in_house_training.TestPage",
        events: {
            "change input.o_eit_option": "_onSelectOption",
            "click .o_eit_submit": "_onClickSubmit",
        },

        /**
         * Read the participant and the test type from the action params.
         *
         * @override {web.AbstractAction}
         * @param {Widget} parent
         * @param {Object} action
         */
        init(parent, action) {
            this._super.apply(this, arguments);
            const params = (action && action.params) || {};
            this.participantId = params.participant_id;
            this.testType = params.test_type;
            this.data = {questions: [], answers: {}, submitted: false};
            // Saves run one after the other, so that the submit always
            // happens after the last chosen option is stored.
            this._saveQueue = Promise.resolve();
        },

        /**
         * Load the test data before the page is rendered.
         *
         * @override {web.AbstractAction}
         * @returns {Promise}
         */
        willStart() {
            return Promise.all([this._super.apply(this, arguments), this._loadData()]);
        },

        /**
         * Fetch the questions and the saved answers from the server.
         *
         * @private
         * @returns {Promise}
         */
        _loadData() {
            return this._rpc({
                model: PARTICIPANT_MODEL,
                method: "get_test_data",
                args: [[this.participantId], this.testType],
            }).then((data) => {
                this.data = data;
            });
        },

        /**
         * Tell whether an option is the saved answer of a question.
         *
         * @param {Number} questionId
         * @param {String} key
         * @returns {Boolean}
         */
        isChecked(questionId, key) {
            return this.data.answers[questionId] === key;
        },

        /**
         * Save the option that the participant just chose.
         *
         * @private
         * @param {Event} ev
         * @returns {Promise}
         */
        _onSelectOption(ev) {
            const input = ev.currentTarget;
            const questionId = parseInt(input.dataset.question, 10);
            this.data.answers[questionId] = input.value;
            this._saveQueue = this._saveQueue.then(() =>
                this._rpc({
                    model: PARTICIPANT_MODEL,
                    method: "save_answer",
                    args: [
                        [this.participantId],
                        this.testType,
                        questionId,
                        input.value,
                    ],
                })
            );
            return this._saveQueue;
        },

        /**
         * Ask for a confirmation, then submit the test.
         *
         * @private
         * @param {Event} ev
         */
        _onClickSubmit(ev) {
            ev.preventDefault();
            Dialog.confirm(
                this,
                _t("Submit the test? You cannot change your answers afterwards."),
                {
                    confirm_callback: () => this._submit(),
                }
            );
        },

        /**
         * Submit the test and show it again in read mode.
         *
         * @private
         * @returns {Promise}
         */
        _submit() {
            return this._saveQueue
                .then(() =>
                    this._rpc({
                        model: PARTICIPANT_MODEL,
                        method: "submit_test",
                        args: [[this.participantId], this.testType],
                    })
                )
                .then(() => this._loadData())
                .then(() => this.renderElement());
        },
    });

    core.action_registry.add("ssi_employee_in_house_training.test_page", TestPage);

    return TestPage;
});
