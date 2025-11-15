/** @odoo-module **/

var { TaxTotalsComponent } = require("@account/components/tax_totals/tax_totals");
import { registry } from "@web/core/registry";
import { patch } from "@web/core/utils/patch";

import { formatFloat, formatMonetary } from "@web/views/fields/formatters";
import { parseFloat } from "@web/views/fields/parsers";
import { standardFieldProps } from "@web/views/fields/standard_field_props";
import { session } from "@web/session";

const { Component, onPatched, onWillUpdateProps, useRef, useState } = owl;

patch(TaxTotalsComponent.prototype, "biz_client_hsevn", {
    /**
     * @override
     */
    formatData(props) {
        let totals = props.value;
        if (totals){
            const currencyFmtOpts = { currencyId: props.record.data.currency_id && props.record.data.currency_id[0] };

            let amount_untaxed = totals.amount_untaxed;
            let amount_tax = 0;
            let subtotals = [];
            for (let subtotal_title of totals.subtotals_order) {
                let amount_total = amount_untaxed + amount_tax;
                subtotals.push({
                    'name': subtotal_title,
                    'amount': amount_total,
                    'formatted_amount': formatMonetary(amount_total, currencyFmtOpts),
                });
                let group = totals.groups_by_subtotal[subtotal_title];
                for (let i in group) {
                    amount_tax = amount_tax + group[i].tax_group_amount;
                }
            }
            totals.subtotals = subtotals;
            let amount_total = amount_untaxed + amount_tax;
            if (totals.price_after_discount){
                amount_total = totals.price_after_discount + amount_tax
            }
            totals.amount_total = amount_total;
            totals.formatted_amount_total = formatMonetary(amount_total, currencyFmtOpts);
            for (let group_name of Object.keys(totals.groups_by_subtotal)) {
                let group = totals.groups_by_subtotal[group_name];
                for (let key in group) {
                    group[key].formatted_tax_group_amount = formatMonetary(group[key].tax_group_amount, currencyFmtOpts);
                    group[key].formatted_tax_group_base_amount = formatMonetary(group[key].tax_group_base_amount, currencyFmtOpts);
                }
            }
        }
        this.totals = totals;
    }
});
export class TaxTotalsComponentCustom extends TaxTotalsComponent{};
// TaxTotalsComponentCustom = TaxTotalsComponent;
TaxTotalsComponentCustom.template = "biz_client_hsevn.TaxTotalsField";
TaxTotalsComponentCustom.components = TaxTotalsComponent.components;
TaxTotalsComponentCustom.props = TaxTotalsComponent.props;
registry.category("fields").add("account-tax-totals-field-custom", TaxTotalsComponentCustom);