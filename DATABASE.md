# ICDS 2.0 Database Schema & Relational Specifications

The ICDS 2.0 platform utilizes a normalized MySQL 8.x schema (with SQLite3 fallback support) structured across 20 distinct domain modules with foreign keys and composite indexes on frequently searched fields (`beneficiary_code`, `centre_code`, `mobile`, `date`, `status`).

---

## 1. Geographic & Centre Hierarchy

```
  State (WB, MH)
    └── District (WB-KOL, MH-PUN)
          └── Block (WB-KOL-BLK1)
                └── Sector (WB-KOL-SEC-A)
                      └── AnganwadiCentre (AWC-WB-KOL-001)
```

### Table: `centres_anganwadicentre`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | BIGINT | PRIMARY KEY | Auto-increment ID |
| `sector_id` | BIGINT | FOREIGN KEY | References `locations_sector(id)` |
| `centre_code` | VARCHAR(50) | UNIQUE, INDEX | Official identifier (e.g. AWC-WB-001) |
| `name` | VARCHAR(150) | INDEX | Centre name |
| `latitude` | DECIMAL(9,6) | NULLABLE | GPS latitude |
| `longitude` | DECIMAL(9,6) | NULLABLE | GPS longitude |
| `building_status`| VARCHAR(30)| DEFAULT 'GOVT_OWNED' | Government, Rented, Community |
| `water_available` | BOOLEAN | DEFAULT TRUE | Safe drinking water access |
| `electricity_available` | BOOLEAN | DEFAULT TRUE | Functional electricity supply |
| `toilet_available` | BOOLEAN | DEFAULT TRUE | Hygienic toilet facility |
| `kitchen_available` | BOOLEAN | DEFAULT TRUE | Dedicated cooking area |
| `capacity` | INT | DEFAULT 40 | Beneficiary capacity |
| `status` | VARCHAR(25) | INDEX | ACTIVE, INACTIVE, MAINTENANCE |

---

## 2. Beneficiaries & Clinical Tracking

### Table: `beneficiaries_beneficiary`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | BIGINT | PRIMARY KEY | Unique ID |
| `centre_id` | BIGINT | FOREIGN KEY | References `centres_anganwadicentre(id)` |
| `beneficiary_code` | VARCHAR(50) | UNIQUE, INDEX | Format: `ICDS-YYYY-ST-XXXXXX` |
| `category` | VARCHAR(25) | INDEX | CHILD, PREGNANT, LACTATING, ADOLESCENT |
| `first_name` | VARCHAR(100)| INDEX | First name |
| `last_name` | VARCHAR(100)| BLANK | Surname |
| `date_of_birth` | DATE | INDEX | Date of birth |
| `gender` | VARCHAR(1) | 'M', 'F', 'O' | Gender |
| `mobile` | VARCHAR(15) | INDEX | Contact mobile number |
| `aadhaar_hash` | VARCHAR(64) | INDEX | SHA-256 hash for deduplication |
| `bpl_status` | BOOLEAN | DEFAULT FALSE | Below Poverty Line flag |
| `status` | VARCHAR(25) | INDEX | ACTIVE, MIGRATED, GRADUATED |

---

## 3. WHO Growth Monitoring & Z-Scores

### Table: `growth_growthrecord`
| Column | Type | Description |
|---|---|---|
| `id` | BIGINT | Measurement ID |
| `child_id` | BIGINT | References `children_childprofile(id)` |
| `measurement_date` | DATE | Date of measurement (INDEX) |
| `weight_kg` | DECIMAL(5,2) | Body weight in kilograms |
| `height_cm` | DECIMAL(5,2) | Stature / recumbent length in cm |
| `muac_mm` | DECIMAL(5,1) | Mid-Upper Arm Circumference in mm |
| `bilateral_edema` | BOOLEAN | Nutritional emergency indicator |
| `wfa_zscore` | DECIMAL(5,2) | Weight-for-Age Z-Score (WHO LMS) |
| `hfa_zscore` | DECIMAL(5,2) | Height-for-Age Z-Score (Stunting) |
| `wfh_zscore` | DECIMAL(5,2) | Weight-for-Height Z-Score (Wasting/SAM) |
| `overall_status` | VARCHAR(30) | NORMAL, MAM, SAM, STUNTED, OVERWEIGHT |

---

## 4. Closed-Loop Case Management & Outcomes

### Table: `followups_followupcase`
| Column | Type | Description |
|---|---|---|
| `id` | BIGINT | Case ID |
| `case_code` | VARCHAR(50) | UNIQUE, INDEX (`FUP-YYYY-ST-XXXXXX`) |
| `alert_id` | BIGINT | References triggering `notifications_riskalert(id)` |
| `beneficiary_id`| BIGINT | References `beneficiaries_beneficiary(id)` |
| `centre_id` | BIGINT | References `centres_anganwadicentre(id)` |
| `priority` | VARCHAR(15) | CRITICAL, HIGH, MEDIUM, LOW |
| `reason` | TEXT | Clinical or operational trigger description |
| `target_date` | DATE | Deadline for field action / visit |
| `status` | VARCHAR(25) | PENDING_VISIT, VISIT_COMPLETED, VERIFIED_RESOLVED |
| `intervention_type`| VARCHAR(30)| COUNSELING, DOUBLE_THR, NRC_REFERRAL |
| `action_taken_summary`| TEXT | Notes of action conducted during visit |
| `visit_completed_at`| DATETIME | Timestamp of field visit completion |
| `verified_by_id`| BIGINT | References `accounts_user(id)` (Supervisor) |

### Table: `outcomes_outcomerecord`
| Column | Type | Description |
|---|---|---|
| `id` | BIGINT | Evaluation ID |
| `followup_case_id`| BIGINT | References `followups_followupcase(id)` |
| `beneficiary_id`| BIGINT | References `beneficiaries_beneficiary(id)` |
| `initial_condition`| TEXT | Baseline status at risk detection |
| `current_condition`| TEXT | Re-measurement after 30–60 days |
| `metric_delta` | DECIMAL(6,2)| Weight gain / anthropometric delta |
| `outcome_status`| VARCHAR(25) | RECOVERED_NORMAL, IMPROVED_MAM, UNCHANGED, DETERIORATED |
