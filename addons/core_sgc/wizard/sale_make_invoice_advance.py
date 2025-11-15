# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import _, api, fields, models, SUPERUSER_ID, Command
import logging

_logger = logging.getLogger(__name__)

PRICE_PRECISION = 2


class SaleAdvancePaymentInv(models.TransientModel):
    _inherit = 'sale.advance.payment.inv'

    # === BUSINESS METHODS ===#

    def _create_invoices(self, sale_orders):
        invoices = super(SaleAdvancePaymentInv, self)._create_invoices(sale_orders)

        for sale_order, invoice in zip(sale_orders, invoices):
            invoice.write({'sale_order_id': sale_order.id})

            # Tạo mapping để tối ưu việc tìm kiếm sale_order_line theo product_id
            product_to_sale_line = {line.product_id.id: line for line in sale_order.order_line}

            for invoice_line in invoice.invoice_line_ids:
                sale_order_line = product_to_sale_line.get(invoice_line.product_id.id)
                if sale_order_line and sale_order_line.order_id.have_frequency:
                    invoice_line.frequency = sale_order_line.frequency

            if sale_order.customer_discount and self.advance_payment_method == 'delivered':
                try:
                    # product_id = self.env.ref('biz_client_hsevn.product_product_customer_discount').id
                    # _logger.info(f"Product ID for customer discount: {product_id}")
                    #
                    # invoice.write({
                    #     'invoice_line_ids': [(0, 0, {
                    #         'display_type': 'discount',
                    #         'product_id': product_id,
                    #         'quantity': 1,
                    #         'frequency': 1,
                    #         'price_unit': -sale_order.customer_discount,
                    #     })]
                    # })
                    invoice.customer_discount = sale_order.customer_discount
                    invoice.amount_before_discount = sale_order.amount_before_discount
                except ValueError:
                    _logger.error("Customer discount product not found. Ensure the product exists in the system.")

        return invoices
