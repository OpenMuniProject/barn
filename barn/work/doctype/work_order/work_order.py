import frappe
from frappe.model.document import Document

TYPE_FIELD = {"Labor": "labor_cost", "Material": "material_cost",
              "Equipment": "equipment_cost", "Contractor": "contractor_cost"}


class WorkOrder(Document):
    def validate(self):
        totals = {k: 0.0 for k in TYPE_FIELD.values()}
        for row in self.cost_entries:
            row.amount = (row.quantity or 0) * (row.rate or 0)
            totals[TYPE_FIELD[row.entry_type]] += row.amount
        for field, value in totals.items():
            self.set(field, value)
        self.total_cost = sum(totals.values())
