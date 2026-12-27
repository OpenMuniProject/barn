import json
import pathlib

import frappe

# (workspace label, module def, icon, doctype links)
# "Fleet" workspace maps to the Equipment module (workspace label can't
# collide with DocType routes).
WORKSPACES = [
    ("Roads", "Roads", "map", ["Road", "Road Segment"]),
    ("Assets", "Assets", "package", ["Asset"]),
    ("Fleet", "Equipment", "truck", ["Equipment", "Equipment Service Log", "Fuel Log"]),
    ("Workers", "Workers", "users", ["Highway Worker", "Crew", "Worker Schedule"]),
    ("Maintenance", "Maintenance", "wrench", ["Maintenance Schedule", "Maintenance Visit", "Inspection"]),
    ("Work", "Work", "clipboard-list", ["Work Request", "Work Order", "Work Plan"]),
    ("Finances", "Finances", "dollar-sign", ["Grant", "Purchase", "Expense"]),
]


def setup_desk():
    """Create Barn workspaces + dock so the modules appear in the desk."""
    # stale scaffold module from before modules.txt was rewritten
    if frappe.db.exists("Module Def", "Barn") and not frappe.db.exists("Workspace", "Barn"):
        frappe.delete_doc("Module Def", "Barn", ignore_permissions=True, force=True)

    for label, module, icon, doctypes in WORKSPACES:
        if not frappe.db.exists("Workspace", label):
            frappe.get_doc({
                "doctype": "Workspace", "label": label, "title": label, "module": module,
                "icon": icon, "standard": 1,
                "links": [{"link_type": "DocType", "link_to": d, "label": d} for d in doctypes],
            }).insert(ignore_permissions=True)

    dock_items = [
        {"link_type": "Workspace", "link_to": label, "icon": icon + "-soft", "title": label}
        for label, _module, icon, _dts in WORKSPACES
    ]
    if frappe.db.exists("Dock", "barn"):
        frappe.delete_doc("Dock", "barn", ignore_permissions=True, force=True)
    frappe.get_doc({
        "doctype": "Dock", "app": "barn", "standard": 1, "items": dock_items,
    }).insert(ignore_permissions=True)

    # git-carried export (Manage Dock -> Export to App equivalent)
    dock = frappe.get_doc("Dock", "barn").as_dict()
    out = pathlib.Path(frappe.get_app_path("barn")) / "dock" / "barn" / "barn.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    keys = ("app", "creation", "docstatus", "doctype", "idx", "items",
            "modified", "modified_by", "name", "owner", "standard", "user")
    out.write_text(json.dumps({k: dock[k] for k in keys if k in dock}, indent=1, default=str))

    return {
        "workspaces": frappe.get_all(
            "Workspace", filters={"module": ("in", [w[1] for w in WORKSPACES])}, pluck="name"
        ),
        "dock_items": len(frappe.get_doc("Dock", "barn").items),
    }
