import frappe
from frappe.utils import today

from barn.maintenance.doctype.maintenance_schedule.maintenance_schedule import advance_next_due


def daily():
    generate_due_work_orders()


def generate_due_work_orders():
    """Create work orders for active maintenance schedules that are due."""
    due = frappe.get_all(
        "Maintenance Schedule",
        filters={"status": "Active", "next_due": ("<=", today()), "auto_create_work_order": 1},
        pluck="name",
    )
    created = []
    for name in due:
        schedule = frappe.get_doc("Maintenance Schedule", name)
        wo = frappe.get_doc({
            "doctype": "Work Order",
            "title": schedule.schedule_name,
            "category": "Preventive Maintenance",
            "road": schedule.road,
            "crew": schedule.crew,
            "planned_start": today(),
        })
        wo.insert(ignore_permissions=True)
        visit = frappe.get_doc({
            "doctype": "Maintenance Visit",
            "schedule": schedule.name,
            "date": today(),
            "crew": schedule.crew,
            "status": "Planned",
            "work_order": wo.name,
        })
        visit.insert(ignore_permissions=True)
        advance_next_due(schedule)
        created.append(wo.name)
    return created
