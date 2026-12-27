import frappe
from frappe.utils import today, add_days


ROLES = ["Highway Supervisor", "Highway Worker", "Highway Finance"]


def ensure_roles():
    for role in ROLES:
        if not frappe.db.exists("Role", role):
            frappe.get_doc({"doctype": "Role", "role_name": role, "desk_access": 1}).insert()


def _get_or_create(doctype, filters, values):
    name = frappe.db.get_value(doctype, filters, "name")
    if name:
        return frappe.get_doc(doctype, name)
    return frappe.get_doc({"doctype": doctype, **values}).insert(ignore_permissions=True)


def seed():
    """Idempotent demo data for a fresh Barn site."""
    ensure_roles()

    roads = {}
    for name, classification, surface, length in [
        ("Main Street", "Town Primary", "Asphalt", 1.2),
        ("Oak Avenue", "Town Secondary", "Asphalt", 0.8),
        ("River Road", "Town Residential", "Gravel", 2.4),
    ]:
        roads[name] = _get_or_create("Road", {"road_name": name}, {
            "road_name": name, "classification": classification,
            "surface_type": surface, "length_miles": length, "condition_score": 7,
        })

    for seg_name, frm, to, score in [
        ("Main St: depot to bridge", "0.0", "0.6", 6),
        ("Main St: bridge to town line", "0.6", "1.2", 8),
    ]:
        _get_or_create("Road Segment", {"segment_name": seg_name}, {
            "road": roads["Main Street"].name, "segment_name": seg_name,
            "from_marker": frm, "to_marker": to, "length_miles": 0.6,
            "surface_type": "Asphalt", "condition_score": score,
        })

    for asset_name, category, road, loc, rating in [
        ("Stop sign - Main/Oak", "Sign", "Main Street", "Intersection Main St & Oak Ave", 8),
        ("Catch basin - Main St 123", "Catch Basin", "Main Street", "Main St at driveway 123", 5),
        ("Street light - Oak Ave 45", "Street Light", "Oak Avenue", "Oak Ave at 45", 9),
    ]:
        _get_or_create("Asset", {"asset_name": asset_name}, {
            "asset_name": asset_name, "category": category,
            "road": roads[road].name, "location_desc": loc, "condition_rating": rating,
        })

    workers = {}
    for name, designation, rate in [
        ("Riley Chen", "Foreman", 32.0),
        ("Jake Torres", "Equipment Operator", 30.0),
        ("Sam Patel", "Laborer", 24.0),
    ]:
        workers[name] = _get_or_create("Highway Worker", {"worker_name": name}, {
            "worker_name": name, "designation": designation,
            "hourly_rate": rate, "hire_date": "2022-04-01",
        })

    crew = _get_or_create("Crew", {"crew_name": "Crew A"}, {
        "crew_name": "Crew A", "supervisor": workers["Riley Chen"].name,
        "members": [
            {"worker": workers["Riley Chen"].name, "role_in_crew": "Foreman"},
            {"worker": workers["Jake Torres"].name, "role_in_crew": "Operator"},
            {"worker": workers["Sam Patel"].name, "role_in_crew": "Laborer"},
        ],
    })
    for w in workers.values():
        if not w.crew:
            w.db_set("crew", crew.name)

    _get_or_create("Worker Schedule", {"worker": workers["Jake Torres"].name, "date": add_days(today(), 1)}, {
        "worker": workers["Jake Torres"].name, "crew": crew.name,
        "date": add_days(today(), 1), "shift": "Day",
        "start_time": "07:00:00", "end_time": "15:30:00",
    })

    for eq_name, eq_type, make, model, year, rate in [
        ("Plow Truck 3", "Plow Truck", "Ford", "F-550", 2019, 65.0),
        ("Backhoe 1", "Loader", "CAT", "428F", 2015, 70.0),
        ("Mower 12", "Mower", "Exmark", "Turf Pro", 2021, 25.0),
    ]:
        _get_or_create("Equipment", {"equipment_name": eq_name}, {
            "equipment_name": eq_name, "type": eq_type, "make": make, "model": model,
            "year": year, "hourly_rate": rate,
        })

    _get_or_create("Maintenance Schedule", {"schedule_name": "Summer mowing - town roads"}, {
        "schedule_name": "Summer mowing - town roads", "maintenance_type": "Mowing",
        "frequency": "Monthly", "crew": crew.name,
        "next_due": today(), "auto_create_work_order": 1,
    })
    _get_or_create("Maintenance Schedule", {"schedule_name": "Culvert cleaning - River Road"}, {
        "schedule_name": "Culvert cleaning - River Road", "maintenance_type": "Culvert Cleaning",
        "frequency": "Semi-Annual", "crew": crew.name,
        "road": roads["River Road"].name, "next_due": add_days(today(), 30),
    })

    _get_or_create("Work Plan", {"plan_title": "FY2027 Highway Annual Plan"}, {
        "plan_title": "FY2027 Highway Annual Plan", "fiscal_year": "FY2027",
        "season": "Annual", "status": "Draft", "budget": 250000,
        "description": "Patching, mowing cycles, culvert cleanings and winter prep.",
    })

    _get_or_create("Work Request", {"category": "Pothole"}, {
        "source": "Citizen Call", "requester_name": "Resident",
        "road": roads["Main Street"].name, "location_desc": "Main St near 123",
        "category": "Pothole", "priority": "High",
        "description": "Pothole worsening after rain.",
    })

    wo_name = frappe.db.get_value("Work Order", {"title": "Patch potholes - Main Street"}, "name")
    if not wo_name:
        wo = frappe.get_doc({
            "doctype": "Work Order", "title": "Patch potholes - Main Street",
            "category": "Repair", "status": "In Progress", "priority": "High",
            "road": roads["Main Street"].name, "crew": crew.name, "planned_start": today(),
            "cost_entries": [
                {"entry_type": "Labor", "description": "2 workers x 4h", "quantity": 8, "rate": 28.0},
                {"entry_type": "Material", "description": "Cold patch mix", "quantity": 1, "rate": 150.0},
                {"entry_type": "Equipment", "description": "Mower 12 support", "quantity": 2, "rate": 25.0},
            ],
        })
        wo.insert(ignore_permissions=True)
        wo_name = wo.name

    _get_or_create("Grant", {"grant_name": "State Aid Highway Grant"}, {
        "grant_name": "State Aid Highway Grant", "funding_agency": "State DOT",
        "award_amount": 50000, "period_start": today(), "period_end": add_days(today(), 365),
    })
    _get_or_create("Expense", {"description": "Cold patch mix"}, {
        "category": "Materials", "vendor": "Supplier Co", "amount": 150.0,
        "expense_date": today(), "description": "Cold patch mix", "work_order": wo_name,
    })

    return "seeded"
