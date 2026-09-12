# ICDS 2.0 System Architecture & Engineering Design

This document details the architectural principles, domain decomposition, service isolation, and data flows governing the **ICDS Integrated Monitoring, Nutrition & Awareness Platform**.

---

## 1. High-Level System Architecture

```
                                  ICDS PLATFORM (ICDS 2.0)
                                             │
                   ┌─────────────────────────┴─────────────────────────┐
                   │                                                   │
                   ▼                                                   ▼
       ┌───────────────────────┐                           ┌───────────────────────┐
       │     PUBLIC PORTAL     │                           │   MANAGEMENT PORTAL   │
       └───────────┬───────────┘                           └───────────┬───────────┘
                   │                                                   │
     ┌─────────────┼─────────────┐                       ┌─────────────┼─────────────┐
     ▼             ▼             ▼                       ▼             ▼             ▼
Nutrition &   Balanced Meal   GIS Anganwadi         Jurisdiction   Operational   Intelligence
 Awareness       Builder        Locator                 RBAC        Workflows       Layer
 (Foods,        (Carbs +       (Leaflet.js +        (7 Roles:       (Growth,     (Risk Engine,
 Recipes,       Protein +      OpenStreetMap)       AWW to State)  Vaccines,     Follow-ups,
 Comparison,    Veggies +                                         Nutrition,    Outcomes, CPI,
 CMS Articles)  Micronutrients)                                    Stock, Att.)  Data Quality)
```

---

## 2. Decoupled Service Layer Pattern

All domain business logic is strictly encapsulated within the `services/` package, isolating compute logic from views, forms, and API handlers:

| Service Module | Responsibilities & Computational Logic |
|---|---|
| `services/jurisdiction.py` | Transparent row-level queryset filtering based on 7-tier user jurisdiction (`get_user_jurisdiction_q`, `scope_queryset_by_centre`). |
| `services/growth_engine.py` | WHO Growth Standard LMS calculation: $Z = \frac{(Y/M)^L - 1}{L \times S}$. Evaluates WFA, HFA, WFH, MUAC, and nutritional bilateral edema. |
| `services/risk_engine.py` | Anomaly processing engine creating prioritized `RiskAlert` records and triggering `FollowUpCase` instances upon detecting SAM, MAM, high-risk pregnancies, or low stock. |
| `services/data_quality.py` | Evaluates completeness (25%), growth timeliness (25%), immunization freshness (20%), GIS accuracy (10%), duplicate index (10%), and activity regularity (10%). |
| `services/cpi_calculator.py` | Dynamic 8-dimension Centre Performance Index (CPI) scoring with configurable weights, mapping centres into Grades A, B, C, and D. |
| `services/meal_builder.py` | Aggregates nutritional composition across 4 plate components and evaluates dietary adequacy against Recommended Dietary Allowances (RDA). |
| `services/export_service.py` | OpenPyXL Excel streaming and ReportLab vector PDF generation for official Anganwadi scorecards. |

---

## 3. Closed-Loop Anomaly & Case Lifecycle

```
  [AUTOMATED DETECTION]
  • SAM / MAM Growth Faltering
  • Overdue Vaccine (>14 Days)
  • High-Risk Pregnancy (Hb < 7.0 g/dL)
  • Low Inventory / Stock-out
          │
          ▼
  [STEP 1: PRIORITIZED RISK ALERT]
  Alert created with Severity (Critical / High / Medium / Low)
          │
          ▼
  [STEP 2: FOLLOW-UP CASE GENERATION]
  FollowUpCase assigned to Supervisor / AWW with target visit deadline
          │
          ▼
  [STEP 3: ACTION TAKEN (FIELD VISIT)]
  Field counseling, double THR distribution, or PHC/NRC medical referral
          │
          ▼
  [STEP 4: SUPERVISOR INSPECTION & SIGN-OFF]
  Supervisor verifies field visit notes and signs off
          │
          ▼
  [STEP 5: OUTCOME EVALUATION]
  OutcomeRecord computes quantitative delta improvement (e.g. +1.15 kg weight gain)
          │
          ▼
  [STEP 6: CASE RESOLUTION & AUDIT]
  Official closure and immutable logging in AuditLog
```

---

## 4. 7-Tier Jurisdiction Enforcement Model

```
  Super Admin (National Level - Global Access)
      │
      ▼
  State Administrator (State-wide Scope)
      │
      ▼
  District Program Officer (District-wide Scope)
      │
      ▼
  Child Development Project Officer (Block / Project-wide Scope)
      │
      ▼
  Sector Supervisor (Cluster of 20–30 Centres)
      │
      ▼
  Anganwadi Worker (Assigned Centre Only)
      │
      ▼
  Anganwadi Helper (Assigned Centre Support View)
```

Enforcement is applied transparently in Django querysets:
```python
def scope_queryset_by_centre(queryset, user, centre_path='centre'):
    if not user.is_authenticated:
        return queryset.none()
    if user.is_super_admin:
        return queryset
    if user.role in [user.ROLE_AWW, user.ROLE_AWH]:
        return queryset.filter(**{f"{centre_path}_id": user.centre_id})
    if user.role == user.ROLE_SUPERVISOR:
        return queryset.filter(**{f"{centre_path}__sector_id": user.sector_id})
    if user.role == user.ROLE_CDPO:
        return queryset.filter(**{f"{centre_path}__sector__block_id": user.block_id})
    if user.role == user.ROLE_DISTRICT_OFFICER:
        return queryset.filter(**{f"{centre_path}__sector__block__district_id": user.district_id})
    if user.role == user.ROLE_STATE_ADMIN:
        return queryset.filter(**{f"{centre_path}__sector__block__district__state_id": user.state_id})
    return queryset.none()
```
