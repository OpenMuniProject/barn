import frappe
from frappe.model.document import Document


class Purchase(Document):
    def validate(self):
        self.total_amount = (self.quantity or 0) * (self.unit_cost or 0)
