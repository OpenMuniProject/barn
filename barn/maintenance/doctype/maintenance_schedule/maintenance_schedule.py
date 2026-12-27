import frappe
from frappe.model.document import Document
from frappe.utils import today, getdate
from dateutil.relativedelta import relativedelta

FREQUENCY_DELTA = {
    "Weekly": relativedelta(weeks=1),
    "Monthly": relativedelta(months=1),
    "Quarterly": relativedelta(months=3),
    "Semi-Annual": relativedelta(months=6),
    "Annual": relativedelta(years=1),
}


def advance_next_due(schedule):
    """Move next_due forward by one frequency step (catches up past dates one step per call)."""
    delta = FREQUENCY_DELTA.get(schedule.frequency, relativedelta(months=1))
    base = getdate(schedule.next_due) if schedule.next_due else getdate(today())
    new_due = base + delta
    schedule.db_set("next_due", new_due)


class MaintenanceSchedule(Document):
    pass
