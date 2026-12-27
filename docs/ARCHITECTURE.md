# OpenMuniProject — Barn Architecture

Status: implemented (v0.1). 20 DocTypes across 7 modules, migrate clean on
`barn.localhost`, demo data seeded, scheduler + conversion workflows tested.

## Organization

OpenMuniProject is a family of open-source Frappe apps for municipalities.
Each app covers one municipal domain (roads/highways, permits, utilities, ...)
and is maintained as its own repo under the org, but the apps are designed to
integrate with each other.

- **Bench:** `~/pilot/benches/openmuniproject` (pilot-managed, Frappe v16, MariaDB)
- **Site:** `barn.localhost` (development)
- **Note:** Frappe 16.68.0's `[dev]` extra currently fails to resolve
  (`pypika-stubs` requires the yanked `pypika 0.48.9`); the bench was
  initialized with `pilot init --no-dev`.

## Apps

| App    | Repo | Domain | Status |
|--------|------|--------|--------|
| Barn   | OpenMuniProject/barn | Highway department management | scaffold |
| (more) | — | permits, utilities, ... | planned |

## Integration conventions (org level)

- Every app is an independent Frappe app: own repo, own install, own DocTypes.
- Shared entities (e.g. a municipality) carry a stable external key so other
  apps can reference them without hard coupling.
- Inter-app communication goes through whitelisted APIs with per-app API keys,
  not direct DB access.
- Common baseline: Frappe version-16, MIT license, GitHub Actions CI per repo.

## Barn — highway department management

Tracks everything a town highway department needs:

### Proposed modules and DocTypes

1. **Roads**
   - `Road` — name, classification, surface type, length, responsible district
   - `Road Segment` — sub-sections of a road with condition scores
2. **Equipment**
   - `Equipment` — machinery/vehicles, make/model, serial, status, assignment
   - `Equipment Maintenance Log` — service history per equipment
3. **Assets**
   - `Asset` — general assets (signs, culverts, buildings, inventory),
     location link to roads/segments
4. **Workers**
   - `Highway Worker` — employee record, role, crew assignment
   - `Worker Schedule` — shifts/assignments per worker
5. **Maintenance**
   - `Maintenance Schedule` — recurring plans (e.g. mowing, winter salting)
   - `Maintenance Visit` — individual execution record tied to a schedule
6. **Work plans**
   - `Work Plan` — seasonal/annual plan grouping work orders
   - `Work Order` — concrete job: road, equipment, workers, dates, cost
7. **Finances**
   - `Purchase` — procurement items/orders
   - `Expense` — department expenses
   - `Grant` — funding sources and allocations

### Implemented (v0.1)

All DocTypes above exist with naming series, permissions and controllers:

- Roles: `Highway Supervisor` (full), `Highway Worker` (read ops; write
  requests/visits/fuel/service logs), `Highway Finance` (finances full,
  ops read).
- `WorkOrder` rolls up `Work Order Cost Entry` rows into labor/material/
  equipment/contractor and `total_cost` on validate.
- `Work Request` → `convert_to_work_order()` (whitelisted) creates the WO,
  links it and sets the request to Assigned.
- `Maintenance Schedule` + daily scheduler (`barn.tasks.daily`): due active
  schedules with `auto_create_work_order` produce a Planned `Maintenance
  Visit` + `Work Order`, then `next_due` advances one frequency step.
- Completing a `Maintenance Visit` auto-creates its WO if the schedule asks
  for one, and advances `next_due`.
- `Purchase` computes `total_amount` from quantity × unit cost.

### Market research inputs (Dec 2026)

Reviewed NovoGov, Cloudpermit, AssetIntel WorkX, Roadwurx, eWorkOrders,
Autori and DeciCore. Patterns adopted: condition scores on roads/segments
(PASER-style 1-10), work requests as the 311-style intake, inspections that
reference findings, per-WO labor/equipment/material cost capture, fuel logs
and service logs per equipment, crew scheduling, grant tracking. Patterns
deliberately deferred: GIS/map integration, mobile field app, materials
inventory, telematics.

### Open decisions

- Shared-entity design (municipality record) for org-level integration
- Dashboards/reports (cost per road, planned vs actual, grant burn-down)
- Which apps come next (permits, utilities)
