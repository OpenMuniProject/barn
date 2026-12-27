import frappe
from frappe.model.document import Document


class WorkRequest(Document):
    pass


@frappe.whitelist()
def convert_to_work_order(name):
    req = frappe.get_doc("Work Request", name)
    if req.work_order:
        frappe.throw(f"Work Order {req.work_order} already exists for this request")
    wo = frappe.get_doc({
        "doctype": "Work Order",
        "title": f"{req.category} - {req.location_desc or req.name}",
        "category": "Repair",
        "road": req.road,
        "segment": req.segment,
        "priority": req.priority,
        "work_request": req.name,
        "description": req.description,
    })
    wo.insert(ignore_permissions=True)
    req.db_set("work_order", wo.name)
    req.db_set("status", "Assigned")
    return wo.name
