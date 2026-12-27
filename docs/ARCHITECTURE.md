# OpenMuniProject — Architecture Plan

Status: scaffold stage. DocType schemas are proposed, not yet implemented.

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

### Open decisions

- DocType field-level schema, naming series, and permissions per role
  (highway supervisor, worker, clerk, finance)
- Which apps come next and the shared-entity design (municipality record)
- Calendar/scheduling UI vs. standard Frappe list views
