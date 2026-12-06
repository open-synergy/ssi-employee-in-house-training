/* Copyright 2026 OpenSynergy Indonesia
   Copyright 2026 PT. Simetri Sinergi Indonesia
   License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl). */
odoo.define("ssi_employee_in_house_training.EvaluationPage", function (require) {
    "use strict";

    const AbstractAction = require("web.AbstractAction");
    const core = require("web.core");
    const Dialog = require("web.Dialog");

    const _t = core._t;
    const PARTICIPANT_MODEL = "employee_in_house_training_participant";

    /**
     * Client action that shows the evaluation of a participant.
     *
     * All sections are shown on one page. Every rating and every text is
     * saved at once through ``save_evaluation_answer``, and the whole
     * evaluation is submitted a single time through ``submit_evaluation``.
     * A submitted evaluation is shown in read mode.
     */
    const EvaluationPage = AbstractAction.extend({
        template: "ssi_employee_in_house_training.EvaluationPage",
        events: {
            "change input.o_eit_eval_rating": "_onChangeRating",
            "change textarea.o_eit_eval_text": "_onChangeText",
            "click .o_eit_eval_submit": "_onClickSubmit",
        },

        /**
         * Read the participant from the action params.
         *
         * @override {web.AbstractAction}
         * @param {Widget} parent
         * @param {Object} action
         */
        init(parent, action) {
            this._super.apply(this, arguments);
            const params = (action && action.params) || {};
            this.participantId = params.participant_id;
            this.data = {sections: [], submitted: false};
            // Saves run one after the other, so that the submit always
            // happens after the last answer is stored.
            this._saveQueue = Promise.resolve();
        },

        /**
         * Load the evaluation data before the page is rendered.
         *
         * @override {web.AbstractAction}
         * @returns {Promise}
         */
        willStart() {
            return Promise.all([this._super.apply(this, arguments), this._loadData()]);
        },

        /**
         * Fetch the sections, items and saved answers from the server.
         *
         * @private
         * @returns {Promise}
         */
        _loadData() {
            return this._rpc({
                model: PARTICIPANT_MODEL,
                method: "get_evaluation_data",
                args: [[this.participantId]],
            }).then((data) => {
                this.data = data;
            });
        },

        /**
         * Send the answer of one item to the server.
         *
         * @private
         * @param {Number} itemId
         * @param {Number} rating
         * @param {String} text
         * @returns {Promise}
         */
        _saveAnswer(itemId, rating, text) {
            this._saveQueue = this._saveQueue.then(() =>
                this._rpc({
                    model: PARTICIPANT_MODEL,
                    method: "save_evaluation_answer",
                    args: [[this.participantId], itemId, rating, text],
                })
            );
            return this._saveQueue;
        },

        /**
         * Save the rating that the participant just chose.
         *
         * @private
         * @param {Event} ev
         * @returns {Promise}
         */
        _onChangeRating(ev) {
            const input = ev.currentTarget;
            const itemId = parseInt(input.dataset.item, 10);
            return this._saveAnswer(itemId, parseInt(input.value, 10), false);
        },

        /**
         * Save the text that the participant just typed.
         *
         * @private
         * @param {Event} ev
         * @returns {Promise}
         */
        _onChangeText(ev) {
            const area = ev.currentTarget;
            const itemId = parseInt(area.dataset.item, 10);
            return this._saveAnswer(itemId, 0, area.value);
        },

        /**
         * Ask for a confirmation, then submit the evaluation.
         *
         * @private
         * @param {Event} ev
         */
        _onClickSubmit(ev) {
            ev.preventDefault();
            Dialog.confirm(
                this,
                _t("Submit the evaluation? You cannot change your answers afterwards."),
                {
                    confirm_callback: () => this._submit(),
                }
            );
        },

        /**
         * Submit the evaluation and show it again in read mode.
         *
         * @private
         * @returns {Promise}
         */
        _submit() {
            return this._saveQueue
                .then(() =>
                    this._rpc({
                        model: PARTICIPANT_MODEL,
                        method: "submit_evaluation",
                        args: [[this.participantId]],
                    })
                )
                .then(() => this._loadData())
                .then(() => this.renderElement());
        },
    });

    core.action_registry.add(
        "ssi_employee_in_house_training.evaluation_page",
        EvaluationPage
    );

    return EvaluationPage;
});
