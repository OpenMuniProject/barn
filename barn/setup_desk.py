import json
import pathlib

import frappe

# (workspace label, module def, workspace icon, [(doctype, link icon)])
# Icon names are verified against frappe/public/icons (module-icons.svg,
# lucide.svg); plain names, no "-soft" suffix, which only some icons carry.
# "Fleet" workspace maps to the Equipment module (workspace label can't
# collide with DocType routes).
WORKSPACES = [
    ("Roads", "Roads", "route", [("Road", "route"), ("Road Segment", "signpost")]),
    ("Assets", "Assets", "package", [("Asset", "package")]),
    ("Fleet", "Equipment", "truck", [
        ("Equipment", "truck"), ("Equipment Service Log", "wrench"), ("Fuel Log", "fuel"),
    ]),
    ("Workers", "Workers", "users", [
        ("Highway Worker", "user"), ("Crew", "users"), ("Worker Schedule", "calendar-days"),
    ]),
    ("Maintenance", "Maintenance", "wrench", [
        ("Maintenance Schedule", "calendar-clock"), ("Maintenance Visit", "calendar-check"),
        ("Inspection", "clipboard-check"),
    ]),
    ("Work", "Work", "clipboard-list", [
        ("Work Request", "inbox"), ("Work Order", "clipboard-list"), ("Work Plan", "calendar-range"),
    ]),
    ("Finances", "Finances", "dollar-sign", [
        ("Grant", "badge-dollar-sign"), ("Purchase", "shopping-cart"), ("Expense", "receipt"),
    ]),
]


def setup_desk():
    """Create Barn workspaces + dock so the modules appear in the desk."""
    # stale scaffold module from before modules.txt was rewritten
    if frappe.db.exists("Module Def", "Barn") and not frappe.db.exists("Workspace", "Barn"):
        frappe.delete_doc("Module Def", "Barn", ignore_permissions=True, force=True)

    for label, module, icon, links in WORKSPACES:
        if frappe.db.exists("Workspace", label):
            frappe.delete_doc("Workspace", label, ignore_permissions=True, force=True)
        frappe.get_doc({
            "doctype": "Workspace", "label": label, "title": label, "module": module,
            "icon": icon, "standard": 1,
            "links": [{"link_type": "DocType", "link_to": d, "label": d, "icon": i}
                      for d, i in links],
        }).insert(ignore_permissions=True)

    dock_items = [
        {"link_type": "Workspace", "link_to": label, "icon": icon, "title": label}
        for label, _module, icon, _links in WORKSPACES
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
