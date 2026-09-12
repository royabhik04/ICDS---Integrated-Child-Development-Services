# ICDS 2.0 REST API Documentation (`/api/v1/`)

The ICDS 2.0 platform exposes a RESTful API version 1 (`/api/v1/`) built with Django REST Framework (DRF), providing integration hooks for mobile apps, frontline worker hand-held devices, and state dashboard aggregators.

---

## 1. Authentication

The API supports Session Authentication and HTTP Basic Authentication. Tokens / JWT headers can be attached to the `Authorization` header:

```http
Authorization: Bearer <jwt-token>
```

---

## 2. API Endpoints Reference

All endpoints return JSON responses with standard cursor pagination (`count`, `next`, `previous`, `results`):

| Endpoint | Methods | Description | Access Scope |
|---|---|---|---|
| `/api/v1/centres/` | `GET` | List Anganwadi Centres | Jurisdiction-scoped |
| `/api/v1/centres/{id}/` | `GET` | Centre infrastructure details | Jurisdiction-scoped |
| `/api/v1/beneficiaries/` | `GET`, `POST` | List & register beneficiaries | Jurisdiction-scoped |
| `/api/v1/beneficiaries/{id}/` | `GET`, `PUT` | Beneficiary detail & update | Jurisdiction-scoped |
| `/api/v1/children/` | `GET`, `POST` | Child profiles & health metrics | Jurisdiction-scoped |
| `/api/v1/growth/` | `GET`, `POST` | Growth measurement logs & Z-scores | Jurisdiction-scoped |
| `/api/v1/immunization/` | `GET`, `POST` | Vaccine tracking & administered doses | Jurisdiction-scoped |
| `/api/v1/maternal/` | `GET`, `POST` | Pregnancy records & ANC milestones | Jurisdiction-scoped |
| `/api/v1/nutrition/` | `GET`, `POST` | Supplementary nutrition (SNP) logs | Jurisdiction-scoped |
| `/api/v1/attendance/` | `GET`, `POST` | Daily beneficiary attendance | Jurisdiction-scoped |
| `/api/v1/inventory/` | `GET`, `POST` | Centre inventory stock ledger | Jurisdiction-scoped |
| `/api/v1/alerts/` | `GET`, `PATCH` | Prioritized risk alerts | Jurisdiction-scoped |
| `/api/v1/followups/` | `GET`, `POST`, `PATCH` | Closed-loop follow-up cases | Jurisdiction-scoped |
| `/api/v1/outcomes/` | `GET`, `POST` | Clinical outcome evaluation records | Jurisdiction-scoped |
| `/api/v1/foods/` | `GET` | Public verified nutritional food items | Public Access |
| `/api/v1/recipes/` | `GET` | Public healthy regional recipes | Public Access |
| `/gis/api/centres.geojson` | `GET` | GeoJSON FeatureCollection of mapped centres | Public Access |

---

## 3. Sample Requests & Responses

### 3.1. Fetch Beneficiaries (`GET /api/v1/beneficiaries/`)

#### Response:
```json
{
  "count": 3,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "beneficiary_code": "ICDS-2026-WB-000001",
      "category": "CHILD",
      "category_display": "Child (0 to 6 Years)",
      "first_name": "Aarav",
      "last_name": "Roy",
      "date_of_birth": "2024-09-22",
      "gender": "M",
      "father_name": "Subhash Roy",
      "mother_name": "Kalyani Roy",
      "mobile": "9831001122",
      "centre": 1,
      "centre_name": "Park Circus Model Anganwadi Centre #1",
      "status": "ACTIVE"
    }
  ]
}
```

### 3.2. Public Verified Food Search (`GET /api/v1/foods/?name=Ragi`)

#### Response:
```json
{
  "count": 1,
  "results": [
    {
      "id": 1,
      "name": "Finger Millet (Ragi / Mandua)",
      "category_name": "Cereals & Millets",
      "regional_names": "Ragi, Nachni, Mandua",
      "serving_unit": "100g (Raw/Edible Portion)",
      "calories_kcal": "328.0",
      "protein_g": "7.30",
      "carbohydrates_g": "72.00",
      "fiber_g": "3.60",
      "calcium_mg": "344.0",
      "iron_mg": "3.90",
      "source_name": "Indian Food Composition Tables (IFCT) - ICMR-NIN"
    }
  ]
}
```
