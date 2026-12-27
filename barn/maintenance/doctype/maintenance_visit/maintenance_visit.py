import frappe
from frappe.model.document import Document
from frappe.utils import today

from barn.maintenance.doctype.maintenance_schedule.maintenance_schedule import advance_next_due


class MaintenanceVisit(Document):
    def validate(self):
        if self.status == "Completed" and not self.work_order:
            schedule = frappe.get_doc("Maintenance Schedule", self.schedule)
            if schedule.auto_create_work_order:
                wo = frappe.get_doc({
                    "doctype": "Work Order",
                    "title": schedule.schedule_name,
                    "category": "Preventive Maintenance",
                    "road": schedule.road,
                    "crew": self.crew or schedule.crew,
                    "maintenance_visit": self.name,
                    "planned_start": self.date or today(),
                })
                wo.insert(ignore_permissions=True)
                self.work_order = wo.name

    def save(self, *args, **kwargs):
        before = self.get_doc_before_save()
        prev_status = before.status if before else None
        super().save(*args, **kwargs)
        if self.status == "Completed" and prev_status != "Completed":
            schedule = frappe.get_doc("Maintenance Schedule", self.schedule)
            if schedule.status == "Active":
                advance_next_due(schedule)
