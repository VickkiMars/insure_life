# Nigerian Health Insurance (HMO) Synthetic Dataset & Day-0 Risk Engine — Comprehensive Technical Documentation

**Repository**: `insure_life` (`wise-hopper` workspace)  
**Domain**: Nigerian Health Maintenance Organisation (HMO) Operations, Clinical Claims, Actuarial Analytics & Day-0 Underwriting  
**Database Engine**: SQLite (`nigerian_hmo.db`, ~280 MB) & CSV Exports (`data/*.csv`, ~220 MB)  
**Total Verified Records**: **1,852,220 rows** across **16 relational tables**  
**Currency**: Nigerian Naira (`NGN` / `₦`)  
**Simulation Horizon**: January 1, 2023 – December 31, 2025 (36 months)

---

## Table of Contents

1. [Executive Overview](#1-executive-overview)
2. [Repository & Modular Codebase Architecture](#2-repository--modular-codebase-architecture)
3. [Nigerian Demographic, Geographic & Epidemiological Realism](#3-nigerian-demographic-geographic--epidemiological-realism)
4. [Database Architecture & Entity-Relationship Model](#4-database-architecture--entity-relationship-model)
5. [Complete Table-by-Table Data Dictionary (16 Tables)](#5-complete-table-by-table-data-dictionary-16-tables)
   - [5.1 Core Entities](#51-core-entities)
     - [`brokers`](#511-brokers-120-rows)
     - [`plans`](#512-plans-5-rows)
     - [`groups`](#513-groups-500-rows)
     - [`providers`](#514-providers-1500-rows)
     - [`enrollees`](#515-enrollees-100000-rows)
   - [5.2 Reference Tables](#52-reference-tables)
     - [`tariff_schedule`](#521-tariff_schedule-189-rows)
     - [`drug_formulary`](#522-drug_formulary-23-rows)
     - [`icd10_subset`](#523-icd10_subset-16-rows)
   - [5.3 Financial & Clinical Transactions](#53-financial--clinical-transactions)
     - [`premium_invoices`](#531-premium_invoices-18000-rows)
     - [`capitation_payments`](#532-capitation_payments-50040-rows)
     - [`preauthorizations`](#533-preauthorizations-21899-rows)
     - [`claims`](#534-claims-260000-rows)
     - [`claim_lines`](#535-claim_lines-964923-rows)
     - [`referrals`](#536-referrals-57604-rows)
   - [5.4 Operations, Quality & Risk Control](#54-operations-quality--risk-control)
     - [`complaints_tickets`](#541-complaints_tickets-18000-rows)
     - [`audit_flags`](#542-audit_flags-22000-rows)
6. [Data Generation, Persistence & Adversarial Verification](#6-data-generation-persistence--adversarial-verification)
7. [Day-0 Enrollee Risk Prediction Engine](#7-day-0-enrollee-risk-prediction-engine)
   - [7.1 Architectural Overview & 3-Day Phased Rollout](#71-architectural-overview--3-day-phased-rollout)
   - [7.2 Mathematical Formulation](#72-mathematical-formulation)
   - [7.3 31-Feature Day-0 Intake Specification](#73-31-feature-day-0-intake-specification)
   - [7.4 Holdout Evaluation & Decile Lift Results](#74-holdout-evaluation--decile-lift-results)
   - [7.5 Underwriting Policy Rule Engine](#75-underwriting-policy-rule-engine)
8. [Potential Use Cases & Analytical Recipes](#8-potential-use-cases--analytical-recipes)
   - [8.1 Day-0 New Enrollee Intake Underwriting](#81-day-0-new-enrollee-intake-underwriting)
   - [8.2 Actuarial Pricing & Medical Loss Ratio (MLR) Analysis](#82-actuarial-pricing--medical-loss-ratio-mlr-analysis)
   - [8.3 Fraud, Waste & Abuse (FWA / SIU) Detection](#83-fraud-waste--abuse-fwa--siu-detection)
   - [8.4 Epidemiological & Seasonal Public Health Analytics](#84-epidemiological--seasonal-public-health-analytics)
   - [8.5 Provider Network, Capitation & Referral Optimization](#85-provider-network-capitation--referral-optimization)
   - [8.6 Revenue Cycle, Arrears & Cash-Flow Delinquency](#86-revenue-cycle-arrears--cash-flow-delinquency)
   - [8.7 Data Engineering, dbt & Warehouse Benchmarking](#87-data-engineering-dbt--warehouse-benchmarking)
   - [8.8 Enrollee Experience & Provider SLA Monitoring](#88-enrollee-experience--provider-sla-monitoring)
9. [Operational Runbook & CLI Reference](#9-operational-runbook--cli-reference)

---

## 1. Executive Overview

This project implements a complete, privacy-safe, production-scale synthetic data ecosystem and predictive underwriting engine modeled specifically on the **Nigerian Health Maintenance Organisation (HMO)** industry. Unlike generic Western health insurance datasets, every entity, naming convention, geographic weight, clinical diagnosis, tariff tier, payment channel, and operational friction in this repository is calibrated to Nigerian healthcare and insurance realities.

### What Has Been Built So Far

1. **Synthetic Data Generation Suite (`generate.py` & `src/`)**:
   - Generates **1,852,220 interconnected records** across **16 relational tables** in ~98 seconds (~18,780 rows/second).
   - Outputs both an indexed SQLite database (`nigerian_hmo.db`) and 16 normalized CSV files (`data/*.csv`).
   - Supports `--scale full` (1.85M+ rows) and `--scale sample` / `--scale test` (~110k rows) for rapid prototyping.

2. **Adversarial Verification & Quality Suite (`verify_data.py` & `tests/test_generator.py`)**:
   - Validates zero orphaned foreign keys across all entity and transaction tables.
   - Verifies Nigerian geographic concentration (Lagos, FCT Abuja, Rivers, Oyo, Kano), household dependency structures (`PRINCIPAL`, `SPOUSE`, `CHILD`), rainy-season malaria surges, heavy-tailed claims spend in NGN, and process friction (rejection rates, payment lags, SIU audit flags).

3. **Modular Day-0 Enrollee Risk Prediction Engine (`src/risk_engine/`, `train_risk_model.py`, `predict_risk.py`)**:
   - Implemented across a structured 3-day modular sprint (Wednesday–Friday).
   - Trains a pure NumPy/SciPy **Log-Link Generalized Linear Model (`ActuarialSpendGLM`)** for expected Year-1 spend and a **Regularized Logistic Classifier (`CatastrophicRiskClassifier`)** for high-cost claim probability ($\ge ₦150,000$).
   - Applies a **10-Decile Calibrator (`RiskDecileCalibrator`)** and an **Underwriting Policy Rule Engine (`UnderwritingPolicyEngine`)** to output real-time risk dossiers at enrollee onboarding—when zero prior claims history exists.

---

## 2. Repository & Modular Codebase Architecture

The codebase follows strict Separation of Concerns (SRP) and modular design principles:

```text
wise-hopper/
├── .gitignore                        # Excludes *.db, *.sqlite*, data/, *.csv*, __pycache__, .venv
├── README.md                         # Project overview, schema summary, and CLI quickstart
├── DOCUMENTATION.md                  # This comprehensive technical reference
├── generate.py                       # Main CLI entrypoint for 1.5M+ row dataset generation
├── verify_data.py                    # Post-generation adversarial audit & integrity verifier
├── train_risk_model.py               # CLI trainer & holdout evaluator for Day-0 risk models
├── predict_risk.py                   # Real-time Day-0 enrollee intake scoring CLI (text & JSON)
├── nigerian_hmo.db                   # Generated SQLite database (gitignored, 258 MB)
├── data/                             # Generated CSV exports for all 16 tables (gitignored, 183 MB)
├── models/
│   └── risk_model_weights.json       # Serialized Day-0 GLM/classifier weights & decile cutoffs
├── src/
│   ├── config.py                     # Nigerian states/LGAs, ethnic names, plans, ICD-10, tariffs, drugs
│   ├── reference_data.py             # Builders for geography/ICD-10, inflation-adjusted tariffs, formulary
│   ├── entities.py                   # Generators for brokers, plans, groups, providers, enrollees
│   ├── transactions.py               # Generators for invoices, capitation, preauths, claims, lines, referrals
│   ├── operations.py                 # Generators for complaints tickets and SIU audit flags
│   ├── database.py                   # SQLite DDL (16 tables, 7 indexes), batch insert, CSV export
│   └── risk_engine/
│       ├── __init__.py               # Public package exports
│       ├── contracts.py              # Immutable dataclasses: EnrolleeIntake, RiskScoreResult, UnderwritingAction
│       ├── extractor.py              # SQL extractor joining Day-0 intake attributes to Year-1 claims
│       ├── features.py               # 31-feature engineering pipeline & reproducible train/val/test split
│       ├── models.py                 # ActuarialSpendGLM, CatastrophicRiskClassifier, RiskDecileCalibrator
│       ├── evaluator.py              # Normalized Gini, ROC-AUC, MAE, RMSE, and 10-decile lift tables
│       ├── policy_rules.py           # UnderwritingPolicyEngine (risk tiers, surcharges, waiting periods)
│       └── pipeline.py               # Day0RiskPredictor orchestrator (load weights, single & batch score)
└── tests/
    ├── test_generator.py             # Unit tests for reference data, households, billing, end-to-end generation
    └── test_risk_engine.py           # Unit tests for Phases 1, 2, and 3 of the Day-0 risk engine
```

---

## 3. Nigerian Demographic, Geographic & Epidemiological Realism

The synthetic generator in `src/config.py`, `src/entities.py`, and `src/transactions.py` encodes specific domain levers so analytical models trained on this data behave realistically for Nigerian healthcare markets.

### 3.1 Ethnolinguistic Naming & Household Structure
Enrollees are sampled across five major Nigerian ethnolinguistic groups with realistic weighting:

| Ethnolinguistic Group | Portfolio Weight | Sample Male First Names | Sample Female First Names | Sample Surnames |
| :--- | :---: | :--- | :--- | :--- |
| **Yoruba** (South-West) | 35% | Babatunde, Olumide, Adebayo, Oluwaseun, Folarin | Folashade, Adesua, Bolanle, Titilayo, Simisola | Balogun, Ogundipe, Adeleke, Fashola, Adeniyi |
| **Igbo** (South-East) | 25% | Chukwuma, Chidiebere, Nnamdi, Emeka, Ifeanyi | Ngozi, Chiamaka, Chinwe, Chioma, Adaeze | Okonkwo, Nwosu, Eze, Okafor, Anyanwu |
| **Hausa / Fulani** (North) | 20% | Ibrahim, Aminu, Abubakar, Usman, Aliyu | Fatima, Zainab, Aisha, Halima, Maryam | Dantata, Balarabe, Katsina, Bayero, Shekarau |
| **South-South** (Niger Delta) | 12% | Victor, Osaro, Efosa, Edidiong, Godswill | Ebiere, Osas, Enobong, Oghogho, Iniabasi | Henshaw, Duke, Briggs, Amadi, Igbinedion |
| **Middle Belt** (North-Central) | 8% | Terver, Gyang, Pam, Bitrus, Yakubu | Dooshima, Simi, Mwuese, Hembadoon, Talatu | Gowon, Tarka, Lar, Dariye, Akume |

- **Household Dependency Pyramid**: Principals (ages 23–60) are paired with a spouse (70% probability) and 0–4 biological/adopted dependants (`[0.15, 0.25, 0.35, 0.18, 0.07]` weights), mirroring standard Nigerian corporate `"1+5"` / `"1+3"` family HMO packages.
- **Verified Full-Scale Household Breakdown**:
  - `PRINCIPAL`: **28,813**
  - `SPOUSE`: **20,126**
  - `CHILD`: **51,061**

### 3.2 Geographic Concentration (States & LGAs)
Enrollment and provider density reflect Nigeria's commercial HMO footprint—heavily concentrated in urban economic hubs with thinner rural coverage:

| State | Geopolitical Zone | Configured Weight | Verified Enrollees (`100,000`) | Sample LGAs Included |
| :--- | :--- | :---: | :---: | :--- |
| **Lagos** | South West | 42.0% | 41,695 (41.7%) | Ikeja, Eti-Osa, Alimosho, Surulere, Kosofe, Ikorodu, Apapa |
| **FCT Abuja** | North Central | 18.0% | 17,720 (17.7%) | AMAC, Bwari, Gwagwalada, Kuje, Abaji, Kwali |
| **Rivers** | South South | 10.0% | 9,719 (9.7%) | Port Harcourt, Obio-Akpor, Eleme, Ikwerre, Bonny |
| **Oyo** | South West | 6.0% | 5,734 (5.7%) | Ibadan North, Ibadan South-West, Ogbomosho North |
| **Kano** | North West | 5.0% | 5,084 (5.1%) | Kano Municipal, Nassarawa, Fagge, Dala, Tarauni |
| **Delta, Edo, Kaduna, Anambra, Enugu, Ogun, Plateau, Akwa Ibom, Imo** | Multi-Zone | 19.0% | 20,048 (20.0%) | Warri South, Oredo, Chikun, Awka South, Enugu North, Uyo, etc. |

### 3.3 Scheme Types & Plan Tiers
- **Scheme Types**:
  - Corporate (`88%` of households): split between `Formal Sector Private` and `Formal Sector Public`.
  - Individual / Government Equity (`12%` of households): `Informal / Voluntary Retail`, `State-Sponsored Equity`, and `BHCPF` (Basic Health Care Provision Fund).
- **Plan Tiers**:
  - `PLN-BRZ-01` (`Bronze / Vital`): ₦45,000/head, ₦750,000 annual limit, 10% co-pay, 60-day waiting period.
  - `PLN-SLV-02` (`Silver / Standard`): ₦85,000/head, ₦1,800,000 annual limit, 5% co-pay, 30-day waiting period.
  - `PLN-GLD-03` (`Gold / Comprehensive`): ₦165,000/head, ₦4,500,000 annual limit, 0% co-pay, 14-day waiting period.
  - `PLN-PLT-04` (`Platinum / Executive`): ₦320,000/head, ₦12,000,000 annual limit, 0% co-pay, 0-day waiting period.
  - `PLN-ST-EQ-05` (`State Equity / BHCPF`): ₦15,000/head, ₦300,000 annual limit, 0% co-pay, 0-day waiting period.

### 3.4 Epidemiological Mix & West African Seasonality
Clinical encounters in `claims` respect age constraints, sex constraints, and West African seasonal disease dynamics:
- **Rainy Season Surge (May–October)**: `Plasmodium falciparum` malaria (`B50.9`), Typhoid fever (`A01.0`), and Gastroenteritis (`A09`) receive a `1.6x` multiplier in shoulder rainy months and a `2.1x` multiplier in peak rainy months (June, July, September).
  - *Verified Malaria Seasonality*: **78,821** malaria claims in Rainy Season vs. **55,218** in Dry Season.
- **Harmattan Surge (December–February)**: Acute Upper Respiratory Infections (`J06.9`) receive a `1.8x` multiplier during dry, dusty Harmattan months.
- **Verified Top 5 Diagnoses (out of 320,000 claims)**:
  1. `B50.9` (*Plasmodium falciparum* malaria): **134,039** (41.9%)
  2. `J06.9` (Acute upper respiratory infection): **48,670** (15.2%)
  3. `A01.0` (Typhoid fever): **39,547** (12.4%)
  4. `A09` (Infectious gastroenteritis and colitis): **32,569** (10.2%)
  5. `I10` (Essential primary hypertension): **22,140** (6.9%)
- **High-Acuity & Specialized Slices**: Maternal deliveries (`O80`, `O82`, `Z34.9`), Type 2 Diabetes (`E11.9`), Sickle Cell Crisis (`D57.0`), Road Traffic Accidents (`V89.2`), HIV (`B20`), Peptic Ulcer (`K27.9`), UTI (`N39.0`), Cataracts (`H25.9`), and Benign Prostatic Hyperplasia (`N40`).

### 3.5 Financial Dynamics, Inflation & Process Friction
- **Multi-Year Medical Inflation**: `tariff_schedule` prices scale upward across 2023 (`1.00x`), 2024 (`1.18x`, +18%), and 2025 (`1.44x`, +44% cumulative vs. 2023). Monthly capitation rates also scale from ₦1,250/head (2023) to ₦1,437.50 (2024) and ₦1,625.00 (2025).
- **Heavy-Tailed Claims Distribution**:
  - Minimum billed claim: **₦3,100.00**
  - Mean billed claim: **₦47,564.51**
  - Maximum catastrophic claim: **₦2,654,900.00**
  - Top 5% of claims account for **46.7%** of total billed spend.
- **Actuarial Balance & IBNR**:
  - Portfolio Medical Loss Ratio (MLR): **75.95%** (Claims Paid `₦13.78B` + Capitation `₦4.76B` vs. Premiums Collected `₦24.40B`).
  - Mature Cohort Year-1 Spend/Head: **₦64,092.74** across 89,906 enrollees (`enrolment_date <= 2024-10-31`).
  - IBNR Reserve as of `2025-12-31`: **₦730.14M** actual unreported vs. **₦722.45M** Chain-Ladder estimate.
- **Operational Friction**:
  - Claims are submitted in monthly provider batches (`BAT-{provider_id}-YYYYMM`) with a **15–45 day** reporting lag after discharge.
  - Adjudication takes **14–30 days** post-submission; payment settlement takes **30–90 days** post-submission.
  - Adjudication outcomes: **84.0% Approved** (268,843), **8.0% Partially Approved** (25,594), **8.0% Rejected** (25,563).
- **Controlled Messiness**:
  - ~3% surname spelling variations (e.g., `u` → `o` or trailing `h`).
  - ~5% missing NINs on principals, `NULL` NINs on children, ~4% missing phone numbers, and `NULL` secondary ICD-10 codes on ~85% of claims.

---

## 4. Database Architecture & Entity-Relationship Model

All 16 tables in `nigerian_hmo.db` share normalized primary and foreign keys so analytical queries join cleanly with zero orphaned records.

```mermaid
erDiagram
    BROKERS ||--o{ GROUPS : "places (broker_id)"
    GROUPS ||--o{ ENROLLEES : "sponsors (group_id)"
    GROUPS ||--o{ PREMIUM_INVOICES : "billed via (group_id)"
    PLANS ||--o{ ENROLLEES : "covers (plan_id)"
    PROVIDERS ||--o{ ENROLLEES : "assigned PCP (primary_care_provider_id)"
    PROVIDERS ||--o{ CAPITATION_PAYMENTS : "receives (provider_id)"
    PROVIDERS ||--o{ PREAUTHORIZATIONS : "requests (provider_id)"
    PROVIDERS ||--o{ CLAIMS : "submits (provider_id)"
    PROVIDERS ||--o{ REFERRALS : "from/to (from_provider_id, to_provider_id)"
    PROVIDERS ||--o{ COMPLAINTS_TICKETS : "implicated in (provider_id)"
    ENROLLEES ||--o{ ENROLLEES : "principal-to-dependant (principal_id)"
    ENROLLEES ||--o{ PREAUTHORIZATIONS : "subject of (enrollee_id)"
    ENROLLEES ||--o{ CLAIMS : "incurs (enrollee_id)"
    ENROLLEES ||--o{ REFERRALS : "referred (enrollee_id)"
    ENROLLEES ||--o{ COMPLAINTS_TICKETS : "files (enrollee_id)"
    ICD10_SUBSET ||--o{ CLAIMS : "primary diagnosis (primary_icd10)"
    ICD10_SUBSET ||--o{ PREAUTHORIZATIONS : "diagnosis (icd10_code)"
    CLAIMS ||--|{ CLAIM_LINES : "itemized in (claim_id)"
    CLAIMS ||--o{ AUDIT_FLAGS : "flagged by SIU (claim_id)"
    TARIFF_SCHEDULE ||--o{ CLAIM_LINES : "prices (service_code)"
    DRUG_FORMULARY ||--o{ CLAIM_LINES : "dispenses (service_code -> drug_id)"
```

### Database Indexes Created (`src/database.py`)
To ensure fast analytical joins across 1.5M+ rows, `init_db()` builds seven B-tree indexes:
1. `idx_enrollees_group` on `enrollees (group_id)`
2. `idx_enrollees_pcp` on `enrollees (primary_care_provider_id)`
3. `idx_claims_enrollee` on `claims (enrollee_id)`
4. `idx_claims_provider` on `claims (provider_id)`
5. `idx_claims_date` on `claims (admission_date)`
6. `idx_claim_lines_claim` on `claim_lines (claim_id)`
7. `idx_audit_flags_claim` on `audit_flags (claim_id)`

---

## 5. Complete Table-by-Table Data Dictionary (16 Tables)

Below is the exhaustive schema, column specification, business meaning, and verified row count for every table in `nigerian_hmo.db` and `data/*.csv`.

### 5.1 Core Entities

#### 5.1.1 `brokers` (120 rows)
Licensed Nigerian insurance brokers (regulated by NAICOM) who intermediate corporate group health plans.

| Column | SQLite Type | Constraints / Key | Description & Realistic Values |
| :--- | :--- | :--- | :--- |
| `broker_id` | `TEXT` | `PRIMARY KEY` | Unique broker ID (`BRK-0001` to `BRK-0120`). |
| `name` | `TEXT` | `NOT NULL` | Broker firm name (e.g., *Hogg Robinson Nigeria Partners - #1*, *SCIB Insurance Brokers Advisors*). |
| `commission_rate` | `REAL` | `NOT NULL` | Negotiated brokerage commission percentage (`7.50%` to `12.50%`). |
| `license_number` | `TEXT` | `NOT NULL` | NAICOM registration format (`NAICOM/RB/{year}/{id}`). |
| `state` | `TEXT` | `NOT NULL` | Hub state (`Lagos` 55%, `FCT Abuja` 25%, `Rivers` 10%, `Oyo` 5%, `Kano` 5%). |

---

#### 5.1.2 `plans` (5 rows)
Standardized HMO benefit plan tiers defining annual limits, co-pays, waiting periods, and gatekeeping rules.

| Column | SQLite Type | Constraints / Key | Description & Realistic Values |
| :--- | :--- | :--- | :--- |
| `plan_id` | `TEXT` | `PRIMARY KEY` | Plan identifier (`PLN-BRZ-01`, `PLN-SLV-02`, `PLN-GLD-03`, `PLN-PLT-04`, `PLN-ST-EQ-05`). |
| `tier` | `TEXT` | `NOT NULL` | Human-readable tier (`Bronze / Vital`, `Silver / Standard`, `Gold / Comprehensive`, `Platinum / Executive`, `State Equity / BHCPF`). |
| `premium_per_head` | `REAL` | `NOT NULL` | Standard annual retail/list premium in NGN (`₦15,000` to `₦320,000`). |
| `annual_limit` | `REAL` | `NOT NULL` | Maximum annual benefit cap in NGN (`₦300,000` to `₦12,000,000`). |
| `co_pay_pct` | `REAL` | `NOT NULL` | Out-of-pocket co-payment percentage (`0.0`, `5.0`, or `10.0`). |
| `waiting_periods` | `INTEGER` | `NOT NULL` | Waiting period in days before non-emergency benefits activate (`0`, `14`, `30`, or `60`). |
| `exclusions` | `TEXT` | `NOT NULL` | Explicit benefit exclusions (e.g., cosmetic surgery, renal dialysis, experimental therapy). |
| `referral_rules` | `TEXT` | `NOT NULL` | Gatekeeping policy (e.g., strict PCP referral vs. open specialist network). |

---

#### 5.1.3 `groups` (500 rows)
Corporate, SME, and public-sector employer groups sponsoring employee and family health insurance.

| Column | SQLite Type | Constraints / Key | Description & Realistic Values |
| :--- | :--- | :--- | :--- |
| `group_id` | `TEXT` | `PRIMARY KEY` | Unique group ID (`GRP-0001` to `GRP-0500`). |
| `name` | `TEXT` | `NOT NULL` | Employer name modeled on major Nigerian corporates/ministries (e.g., *Dangote*, *Zenith*, *MTN Nigeria*, *Lagos State Civil Service*). |
| `sector` | `TEXT` | `NOT NULL` | Industry sector (`Banking & Financial Services`, `Oil & Gas / Energy`, `FMCG`, `Telecommunications & Tech`, `Federal Civil Service / Parastatal`, etc.). |
| `headcount` | `INTEGER` | `NOT NULL` | Covered workforce headcount (`20` to `12,000`, log-normally distributed). |
| `contract_start` | `TEXT` | `NOT NULL` | ISO date (`YYYY-MM-DD`) of policy inception. |
| `contract_renewal` | `TEXT` | `NOT NULL` | ISO date (`YYYY-MM-DD`) 365 days after `contract_start`. |
| `broker_id` | `TEXT` | `FOREIGN KEY` → `brokers(broker_id)` | Placing broker (75% brokered, 25% `NULL` direct corporate sales). |
| `negotiated_premium_head` | `REAL` | `NOT NULL` | Annual negotiated premium per head in NGN (`₦55,000` to `₦280,000`). |

---

#### 5.1.4 `providers` (1,500 rows)
Accredited Nigerian healthcare facilities across Primary, Secondary, and Tertiary tiers.

| Column | SQLite Type | Constraints / Key | Description & Realistic Values |
| :--- | :--- | :--- | :--- |
| `provider_id` | `TEXT` | `PRIMARY KEY` | Unique provider ID (`PRV-00001` to `PRV-01500`). |
| `name` | `TEXT` | `NOT NULL` | Facility name (e.g., *St. Nicholas Primary Health Centre & Clinic (Ikeja)*, *Lagoon Specialist Hospital (Lagos)*). |
| `level` | `TEXT` | `NOT NULL` | Care tier: `Primary` (60%), `Secondary` (32%), `Tertiary` (8%). |
| `ownership` | `TEXT` | `NOT NULL` | Facility ownership: `Private` (65%), `Public` (25%), `Faith-based` (10%). |
| `state` | `TEXT` | `NOT NULL` | Nigerian state where facility operates. |
| `lga` | `TEXT` | `NOT NULL` | Local Government Area within `state`. |
| `specialties` | `TEXT` | `NOT NULL` | Comma-separated clinical capabilities mapped to `level`. |
| `accreditation_status` | `TEXT` | `NOT NULL` | `Accredited - Grade A` (50%), `Accredited - Grade B` (40%), `Provisional` (10%). |
| `contract_type` | `TEXT` | `NOT NULL` | `Capitation` (Primary), `Capitation & Fee-For-Service` (Secondary), `Fee-For-Service` (Tertiary). |

---

#### 5.1.5 `enrollees` (100,000 rows)
Individual insured members (principals, spouses, and children) linked to households, plans, groups, and primary care gatekeepers.

| Column | SQLite Type | Constraints / Key | Description & Realistic Values |
| :--- | :--- | :--- | :--- |
| `enrollee_id` | `TEXT` | `PRIMARY KEY` | Unique member ID (`ENR-0000001` to `ENR-0100000`). |
| `principal_flag` | `INTEGER` | `NOT NULL` | `1` for household head/principal, `0` for dependant. |
| `principal_id` | `TEXT` | `FOREIGN KEY` → `enrollees(enrollee_id)` | Points to household `principal_id`; `NULL` when `principal_flag = 1`. |
| `relationship` | `TEXT` | `NOT NULL` | `PRINCIPAL` (28,797), `SPOUSE` (20,258), `CHILD` (50,945). |
| `dob` | `TEXT` | `NOT NULL` | Date of birth (`YYYY-MM-DD`). |
| `sex` | `TEXT` | `NOT NULL` | Biological sex (`M` or `F`). |
| `state` | `TEXT` | `NOT NULL` | State of residence (Lagos 41.4%, FCT Abuja 17.8%, Rivers 9.8%, etc.). |
| `lga` | `TEXT` | `NOT NULL` | Local Government Area of residence. |
| `scheme_type` | `TEXT` | `NOT NULL` | `Formal Sector Private`, `Formal Sector Public`, `Informal / Voluntary Retail`, `State-Sponsored Equity`, or `BHCPF`. |
| `group_id` | `TEXT` | `FOREIGN KEY` → `groups(group_id)` | Sponsoring employer (`NULL` for retail/equity enrollees). |
| `plan_id` | `TEXT` | `FOREIGN KEY` → `plans(plan_id)` | Enrolled benefit plan tier. |
| `primary_care_provider_id` | `TEXT` | `FOREIGN KEY` → `providers(provider_id)` | Assigned Primary Care Provider (PCP) in the enrollee's state. |
| `enrolment_date` | `TEXT` | `NOT NULL` | Policy start date (`YYYY-MM-DD`). |
| `status` | `TEXT` | `NOT NULL` | `Active` (92%), `Suspended` (5%), `Terminated` (3%). |
| `nin` | `TEXT` | Nullable | 11-digit National Identity Number (~5% missing on principals, `NULL` on children). |
| `phone_number` | `TEXT` | Nullable | Nigerian mobile format `+234-803-xxxxxxx` (~4% missing). |

---

### 5.2 Reference Tables

#### 5.2.1 `tariff_schedule` (189 rows)
Standardized medical service price book across 21 clinical services × 3 facility levels (`Primary`, `Secondary`, `Tertiary`) × 3 tariff years (`2023`, `2024`, `2025`).

| Column | SQLite Type | Constraints / Key | Description & Realistic Values |
| :--- | :--- | :--- | :--- |
| `tariff_id` | `TEXT` | `PRIMARY KEY` | Unique tariff entry ID (`TAR-000001` to `TAR-000189`). |
| `service_code` | `TEXT` | `NOT NULL` | Standard code (e.g., `CONS-GP-01`, `LAB-MP-01`, `IMG-CT-03`, `BED-ICU-03`, `PROC-CS-02`). |
| `service_type` | `TEXT` | `NOT NULL` | `consultation`, `lab`, `imaging`, `bed-day`, or `procedure`. |
| `description` | `TEXT` | `NOT NULL` | Clinical service name (e.g., *Emergency / Elective Caesarean Section (CS)*). |
| `facility_level` | `TEXT` | `NOT NULL` | `Primary`, `Secondary`, or `Tertiary`. |
| `tariff_year` | `INTEGER` | `NOT NULL` | Effective year (`2023`, `2024`, or `2025`). |
| `price_ngn` | `REAL` | `NOT NULL` | Agreed tariff in NGN rounded to nearest ₦100, reflecting +18% (2024) and +44% (2025) inflation drift. |
| `effective_date` | `TEXT` | `NOT NULL` | `2023-01-01`, `2024-01-01`, or `2025-01-01`. |

---

#### 5.2.2 `drug_formulary` (23 rows)
Essential medicines formulary reflecting common Nigerian outpatient and inpatient prescriptions.

| Column | SQLite Type | Constraints / Key | Description & Realistic Values |
| :--- | :--- | :--- | :--- |
| `drug_id` | `TEXT` | `PRIMARY KEY` | Unique drug code (`DRG-0001` to `DRG-0023`). |
| `brand_or_label` | `TEXT` | `NOT NULL` | Label & strength (e.g., *Artemether-Lumefantrine 80/480mg*, *Injectable Artesunate 60mg/120mg*, *Hydroxyurea 500mg*). |
| `generic_name` | `TEXT` | `NOT NULL` | Active pharmaceutical ingredient. |
| `dosage_form` | `TEXT` | `NOT NULL` | `Tablet`, `Injection`, `Capsule`, `Inhaler`, `Infusion`, `Sachet/Tab`. |
| `unit_price_ngn` | `REAL` | `NOT NULL` | Formulary unit price in NGN (`₦600` for Paracetamol to `₦6,500` for Hydroxyurea). |
| `is_covered` | `INTEGER` | `NOT NULL` | `1` if covered on standard formulary, `0` otherwise. |
| `requires_preauth` | `INTEGER` | `NOT NULL` | `1` if `unit_price_ngn >= 4000`, else `0`. |

---

#### 5.2.3 `icd10_subset` (16 rows)
Curated ICD-10 diagnostic reference reflecting the Nigerian clinical burden of disease, demographic eligibility, and seasonality.

| Column | SQLite Type | Constraints / Key | Description & Realistic Values |
| :--- | :--- | :--- | :--- |
| `icd10_code` | `TEXT` | `PRIMARY KEY` | ICD-10 code (e.g., `B50.9`, `J06.9`, `A01.0`, `I10`, `A09`, `O80`, `O82`, `Z34.9`, `E11.9`, `D57.0`, `V89.2`, `B20`, `N40`). |
| `description` | `TEXT` | `NOT NULL` | Clinical diagnosis description. |
| `category` | `TEXT` | `NOT NULL` | Disease group (`Infectious`, `Respiratory`, `Cardiovascular`, `Gastrointestinal`, `Maternal`, `Endocrine`, `Hematology`, `Trauma`, `Urology`, `Ophthalmology`). |
| `base_weight` | `REAL` | `NOT NULL` | Baseline epidemiological selection weight (`0.01` to `0.35`). |
| `sex_restriction` | `TEXT` | `NOT NULL` | `ANY`, `F` (Maternal codes `O80`, `O82`, `Z34.9`), or `M` (BPH `N40`). |
| `min_age` | `INTEGER` | `NOT NULL` | Minimum valid patient age (e.g., `28` for Hypertension, `48` for BPH, `50` for Senile Cataract). |
| `max_age` | `INTEGER` | `NOT NULL` | Maximum valid patient age (e.g., `48` for Maternal codes, `120` otherwise). |
| `severity` | `TEXT` | `NOT NULL` | `Low`, `Low-Moderate`, `Moderate`, or `High`. |
| `is_rainy_seasonal` | `INTEGER` | `NOT NULL` | `1` for Malaria (`B50.9`), Typhoid (`A01.0`), and Gastroenteritis (`A09`); `0` otherwise. |

---

### 5.3 Financial & Clinical Transactions

#### 5.3.1 `premium_invoices` (18,000 rows)
Monthly corporate billing cycles (500 groups × 36 months from `2023-01` to `2025-12`) tracking billed premiums, collections, and arrears.

| Column | SQLite Type | Constraints / Key | Description & Realistic Values |
| :--- | :--- | :--- | :--- |
| `invoice_id` | `TEXT` | `PRIMARY KEY` | Unique invoice ID (`INV-0000001` to `INV-0018000`). |
| `group_id` | `TEXT` | `FOREIGN KEY` → `groups(group_id)` | Billed corporate/public client. |
| `period` | `TEXT` | `NOT NULL` | Billing month (`YYYY-MM`). |
| `amount_billed` | `REAL` | `NOT NULL` | Monthly invoice amount: `(headcount * negotiated_premium_head) / 12.0`. |
| `amount_paid` | `REAL` | `NOT NULL` | Cash collected (`100%` for Fully Paid, `40%–85%` for Partial, `0.0` for Overdue). |
| `payment_date` | `TEXT` | Nullable | Settlement date (`5–25 days` on-time, `30–60 days` partial, `NULL` if overdue). |
| `arrears` | `REAL` | `NOT NULL` | Unpaid balance (`amount_billed - amount_paid`). |
| `payment_channel` | `TEXT` | `NOT NULL` | `NIBSS Instant Payment (NIP)` (45%), `Remita e-Payment` (30%), `Direct Bank Debit` (15%), `Corporate Bank Transfer` (8%), `Bank Draft / Cheque` (2%). |
| `status` | `TEXT` | `NOT NULL` | `Fully Paid` (85%), `Partially Paid` (10%), `Overdue / Arrears` (5%). |

---

#### 5.3.2 `capitation_payments` (50,040 rows)
Monthly prospective capitation disbursements to Primary and Secondary providers contracted under capitation agreements.

| Column | SQLite Type | Constraints / Key | Description & Realistic Values |
| :--- | :--- | :--- | :--- |
| `capitation_id` | `TEXT` | `PRIMARY KEY` | Unique disbursement ID (`CAP-0000001` to `CAP-0050040`). |
| `provider_id` | `TEXT` | `FOREIGN KEY` → `providers(provider_id)` | Capitated facility receiving payment. |
| `month` | `TEXT` | `NOT NULL` | Disbursement month (`2023-01` to `2025-12`). |
| `enrollees_assigned` | `INTEGER` | `NOT NULL` | Count of active enrollees registered to this PCP. |
| `rate_per_head` | `REAL` | `NOT NULL` | Monthly capitation rate in NGN (`₦1,250.00` in 2023, `₦1,437.50` in 2024, `₦1,625.00` in 2025). |
| `total_amount` | `REAL` | `NOT NULL` | `enrollees_assigned * rate_per_head`. |
| `payment_date` | `TEXT` | `NOT NULL` | Disbursed on the 2nd of each month. |
| `status` | `TEXT` | `NOT NULL` | `Disbursed`. |

---

#### 5.3.3 `preauthorizations` (21,899 rows)
Prior-authorization requests submitted by hospitals before high-cost inpatient admissions, surgeries (e.g., Caesarean sections), or tertiary encounters.

| Column | SQLite Type | Constraints / Key | Description & Realistic Values |
| :--- | :--- | :--- | :--- |
| `auth_id` | `TEXT` | `PRIMARY KEY` | Unique authorization code (`ATH-0000001` to `ATH-0021899`). |
| `enrollee_id` | `TEXT` | `FOREIGN KEY` → `enrollees(enrollee_id)` | Patient requiring authorization. |
| `provider_id` | `TEXT` | `FOREIGN KEY` → `providers(provider_id)` | Requesting hospital. |
| `requested_service` | `TEXT` | `NOT NULL` | Service description tied to `icd10_code`. |
| `icd10_code` | `TEXT` | `FOREIGN KEY` → `icd10_subset(icd10_code)` | Primary clinical indication. |
| `requested_amount` | `REAL` | `NOT NULL` | Estimated procedure/admission cost (`₦75,000` to `₦450,000`). |
| `approved_amount` | `REAL` | `NOT NULL` | Authorized ceiling (`100%` if Approved, `75%` if Modified, `0.0` if Denied). |
| `status` | `TEXT` | `NOT NULL` | `Approved` (82%), `Denied` (10%), `Modified` (8%). |
| `turnaround_hours` | `INTEGER` | `NOT NULL` | HMO medical call-center response time (`1` to `18` hours). |
| `denial_reason` | `TEXT` | Nullable | Populated on denials (`Non-covered indication under plan tier`). |
| `request_date` | `TEXT` | `NOT NULL` | ISO date 1–5 days prior to admission. |
| `decision_date` | `TEXT` | `NOT NULL` | ISO date/time of authorization decision. |

---

#### 5.3.4 `claims` (260,000 rows)
Clinical encounter headers representing Outpatient, Inpatient, Emergency, and Maternity visits submitted by network providers.

| Column | SQLite Type | Constraints / Key | Description & Realistic Values |
| :--- | :--- | :--- | :--- |
| `claim_id` | `TEXT` | `PRIMARY KEY` | Unique claim ID (`CLM-00000001` to `CLM-00260000`). |
| `enrollee_id` | `TEXT` | `FOREIGN KEY` → `enrollees(enrollee_id)` | Patient (drawn with Pareto skew: 15% high utilizers drive 70% of claims). |
| `provider_id` | `TEXT` | `FOREIGN KEY` → `providers(provider_id)` | Treating facility (PCP or referred Secondary/Tertiary hospital). |
| `encounter_type` | `TEXT` | `NOT NULL` | `Outpatient`, `Inpatient`, `Emergency`, or `Maternity`. |
| `admission_date` | `TEXT` | `NOT NULL` | Encounter start date (`2023-01-01` to `2025-12-31`). |
| `discharge_date` | `TEXT` | `NOT NULL` | Same day for OPD; `2–7 days` for Inpatient; `2` days (SVD) or `4` days (CS) for Maternity. |
| `primary_icd10` | `TEXT` | `FOREIGN KEY` → `icd10_subset(icd10_code)` | Principal diagnosis code. |
| `secondary_icd10` | `TEXT` | Nullable | Co-morbidity diagnosis code (populated in ~15% of claims). |
| `submission_date` | `TEXT` | `NOT NULL` | Date hospital submitted claim (`15–45 days` post-discharge). |
| `batch_id` | `TEXT` | `NOT NULL` | Monthly provider batch identifier (`BAT-{provider_id}-YYYYMM`). |
| `total_billed` | `REAL` | `NOT NULL` | Sum of itemized `claim_lines.billed_amount` (`₦3,100` to `₦2,494,850`). |
| `total_approved` | `REAL` | `NOT NULL` | Adjudicated approved amount (`<= total_billed`). |
| `total_paid` | `REAL` | `NOT NULL` | Final NGN amount settled to provider (`0.0` if Rejected). |
| `status` | `TEXT` | `NOT NULL` | `Approved` (84.1%), `Partially Approved` (7.9%), `Rejected` (7.9%). |
| `rejection_reason` | `TEXT` | Nullable | Specific denial/deduction reason (e.g., *Service requires prior authorization but none found*, *Benefit limit exceeded for plan tier*, *Duplicate claim submission*). |
| `adjudication_date` | `TEXT` | `NOT NULL` | Date claims team adjudicated (`14–30 days` post-submission). |
| `payment_date` | `TEXT` | Nullable | Settlement date (`30–90 days` post-submission; `NULL` if Rejected). |

---

#### 5.3.5 `claim_lines` (964,923 rows)
Granular itemized service and medication line items belonging to each claim header.

| Column | SQLite Type | Constraints / Key | Description & Realistic Values |
| :--- | :--- | :--- | :--- |
| `line_id` | `TEXT` | `PRIMARY KEY` | Unique line ID (`LIN-000000001` to `LIN-000964923`). |
| `claim_id` | `TEXT` | `FOREIGN KEY` → `claims(claim_id)` | Parent claim header. |
| `line_type` | `TEXT` | `NOT NULL` | `consultation`, `lab`, `imaging`, `drug`, `procedure`, or `bed-day`. |
| `service_code` | `TEXT` | `NOT NULL` | Links to `tariff_schedule.service_code` or `drug_formulary.drug_id`. |
| `description` | `TEXT` | `NOT NULL` | Itemized service or medication name. |
| `quantity` | `INTEGER` | `NOT NULL` | Units billed (e.g., `1` procedure, `1–2` drug packs, `2–7` bed days). |
| `unit_price` | `REAL` | `NOT NULL` | Unit price in NGN from facility-tier/year tariff or drug formulary. |
| `billed_amount` | `REAL` | `NOT NULL` | `quantity * unit_price`. |
| `approved_amount` | `REAL` | `NOT NULL` | Approved NGN line amount (`<= billed_amount`). |

---

#### 5.3.6 `referrals` (57,604 rows)
Formal gatekeeper referral letters issued by Primary Care Providers transferring patients to Secondary or Tertiary specialists.

| Column | SQLite Type | Constraints / Key | Description & Realistic Values |
| :--- | :--- | :--- | :--- |
| `referral_id` | `TEXT` | `PRIMARY KEY` | Unique referral ID (`REF-0000001` to `REF-0057604`). |
| `enrollee_id` | `TEXT` | `FOREIGN KEY` → `enrollees(enrollee_id)` | Referred patient. |
| `from_provider_id` | `TEXT` | `FOREIGN KEY` → `providers(provider_id)` | Originating PCP facility. |
| `to_provider_id` | `TEXT` | `FOREIGN KEY` → `providers(provider_id)` | Receiving Secondary/Tertiary facility. |
| `reason` | `TEXT` | `NOT NULL` | Clinical indication (e.g., *Secondary care referral for Single delivery by caesarean section*). |
| `referral_date` | `TEXT` | `NOT NULL` | Issue date (`1–7 days` before specialist encounter). |
| `status` | `TEXT` | `NOT NULL` | `Completed`. |

---

### 5.4 Operations, Quality & Risk Control

#### 5.4.1 `complaints_tickets` (18,000 rows)
Enrollee customer service and quality-assurance grievance tickets.

| Column | SQLite Type | Constraints / Key | Description & Realistic Values |
| :--- | :--- | :--- | :--- |
| `ticket_id` | `TEXT` | `PRIMARY KEY` | Unique ticket ID (`TCK-0000001` to `TCK-0018000`). |
| `enrollee_id` | `TEXT` | `FOREIGN KEY` → `enrollees(enrollee_id)` | Complainant enrollee. |
| `provider_id` | `TEXT` | `FOREIGN KEY` → `providers(provider_id)` | Implicated healthcare provider. |
| `category` | `TEXT` | `NOT NULL` | `Provider Demanded Out-of-Pocket Payment` (30%), `Provider Refusal to Dispense Prescribed Drugs` (25%), `Delay in Secondary Pre-Authorization Approval` (18%), `Delay in Physical HMO Card Delivery` (12%), `Wrong Primary Care Provider Assigned` (8%), `Hospital Staff Unprofessional Conduct` (7%). |
| `status` | `TEXT` | `NOT NULL` | `Resolved` (88%), or `In Progress` / `Escalated to Medical Director` / `Awaiting Provider Response` (12%). |
| `priority` | `TEXT` | `NOT NULL` | `Medium` (55%), `High` (25%), `Critical` (12%), `Low` (8%). |
| `opened_date` | `TEXT` | `NOT NULL` | Date ticket was logged. |
| `resolved_date` | `TEXT` | Nullable | Resolution date (`1–14 days` post-opening; `NULL` if open). |
| `resolution_notes` | `TEXT` | Nullable | QA investigation summary. |

---

#### 5.4.2 `audit_flags` (22,000 rows)
Special Investigation Unit (SIU) fraud, waste, and abuse forensic alerts attached to suspicious claims.

| Column | SQLite Type | Constraints / Key | Description & Realistic Values |
| :--- | :--- | :--- | :--- |
| `flag_id` | `TEXT` | `PRIMARY KEY` | Unique alert ID (`FLG-0000001` to `FLG-0022000`). |
| `claim_id` | `TEXT` | `FOREIGN KEY` → `claims(claim_id)` | Flagged claim header. |
| `flag_type` | `TEXT` | `NOT NULL` | `Upcoding and Level Inflation` (7,675), `Duplicate Claim Submission` (5,473), `Unbundled Lab Panels` (3,407), `Impossible Sex-Diagnosis` (3,288), `Post-Discharge Encounter Date` (2,157). |
| `severity` | `TEXT` | `NOT NULL` | `Critical`, `High`, or `Medium`. |
| `detection_rule` | `TEXT` | `NOT NULL` | Specific SIU rule triggered (`Rule-101` through `Rule-501`). |
| `amount_at_risk` | `REAL` | `NOT NULL` | NGN exposure (`35%–100%` of `claims.total_billed`). |
| `investigation_outcome` | `TEXT` | `NOT NULL` | `Amount Fully Recovered / Deducted` (50%), `Provider Sanctioned & Warning Issued` (20%), `Justified Clinical Exception (False Positive)` (20%), `Under Active Investigation` (10%). |
| `flagged_date` | `TEXT` | `NOT NULL` | Date SIU flagged the claim (`2–20 days` post-submission). |

---

## 6. Data Generation, Persistence & Adversarial Verification

### 6.1 High-Throughput Generation (`generate.py` & `src/database.py`)
To generate **1.51 million rows** in ~83.5 seconds without external ORM overhead:
- `init_db()` configures SQLite with `PRAGMA synchronous = OFF`, `PRAGMA journal_mode = MEMORY`, `PRAGMA temp_store = MEMORY`, and a 128 MB page cache (`PRAGMA cache_size = -128000`).
- `insert_batch()` executes parameterized `executemany()` bulk inserts per table inside explicit transactions.
- `export_table_to_csv()` streams rows in 10,000-row chunks via `cursor.fetchmany(10000)` to `data/<table>.csv`.

### 6.2 Adversarial Verification Results (`verify_data.py`)
Every generated database is audited by `verify_data.py` across six validation gates:
1. **Row Count Threshold**: Verified **1,852,220 rows** ($\ge 1,000,000$ requirement).
2. **Relational Integrity**: Verified **0 orphaned records** across all 7 critical foreign key relationships (`enrollees → groups`, `enrollees → plans`, `enrollees → providers`, `dependants → principals`, `claims → enrollees`, `claims → providers`, `claim_lines → claims`).
3. **Demographic & Geographic Realism**: Verified Lagos leads (41.7%), followed by FCT Abuja (17.7%) and Rivers (9.7%), with an authentic child-heavy household dependency pyramid.
4. **Epidemiological & Seasonal Validity**: Verified *Plasmodium falciparum* malaria (`B50.9`) leads at 41.9% and exhibits a statistically significant rainy-season surge (78,821 vs. 55,218 dry-season claims).
5. **Financial Sanity**: Verified 0 instances where `total_approved > total_billed` and confirmed heavy-tailed NGN spend (₦3,100 min, ₦47,564.51 mean, ₦2,654,900 max).
6. **Process Friction & SIU Flags**: Verified realistic approval/partial/rejection splits and all 5 SIU audit flag categories.
7. **Actuarial MLR & IBNR**: Verified **0** pre-enrolment claims, **75.95%** portfolio MLR, **₦64,092.74** mature Year-1 billed/head, and Chain-Ladder IBNR reserve (`₦722.45M` estimated vs. `₦730.14M` actual post-cutoff run-out).

### 6.3 Automated Unit Tests (`tests/test_generator.py` & `tests/test_risk_engine.py`)
All **11 unit tests** across both suites pass cleanly (`python3 -m unittest discover -s tests -v`), covering reference data inflation, household linkages, claim line sums, end-to-end sample generation, Day-0 feature engineering, Two-Part Hurdle GLM/classifier convergence, IBNR development triangles, underwriting policy rules, and real-time inference.

---

## 7. Day-0 Enrollee Risk Prediction Engine

When a new enrollee signs up, the insurer has **zero prior claims history** for that individual. The `src/risk_engine/` package solves this cold-start underwriting problem by learning from historical enrollees' Day-0 onboarding attributes and their subsequent first-year (365-day) claims outcomes.

### 7.1 Architectural Overview & 3-Day Phased Rollout

The Day-0 Risk Engine was engineered modularly across three phases (committed sequentially from Wednesday to Friday):

1. **Phase 1 — Wednesday (`commit 84ee497`)**:
   - `src/risk_engine/contracts.py`: Immutable dataclasses (`EnrolleeIntake`, `UnderwritingAction`, `RiskScoreResult`) and `RiskTier` enum.
   - `src/risk_engine/extractor.py`: SQLite extraction query joining `enrollees`, `groups`, `plans`, `providers`, and 365-day post-enrolment `claims`.
   - `src/risk_engine/features.py`: `FeaturePipeline` transforming raw intake records into 31-dimensional NumPy feature vectors plus reproducible 70% / 15% / 15% train/validation/test splits.

2. **Phase 2 — Thursday (`commit 247f9a5`)**:
   - `src/risk_engine/models.py`: `ActuarialSpendGLM`, `CatastrophicRiskClassifier`, and `RiskDecileCalibrator` implemented natively in NumPy and SciPy (`L-BFGS-B`).
   - `src/risk_engine/evaluator.py`: Computes normalized Gini coefficient, Mann-Whitney ROC-AUC, MAE, RMSE, and 10-decile lift tables.
   - `train_risk_model.py`: Trains on 70,000 enrollees, evaluates on 15,000 holdout enrollees, and persists weights to `models/risk_model_weights.json`.

3. **Phase 3 — Friday (`commit 95101e9`)**:
   - `src/risk_engine/policy_rules.py`: `UnderwritingPolicyEngine` mapping predicted spend, catastrophic probability, decile, and scheme type into concrete underwriting actions.
   - `src/risk_engine/pipeline.py`: `Day0RiskPredictor` loading serialized JSON weights for single and batch inference.
   - `predict_risk.py`: Production CLI scoring tool outputting formatted underwriting dossiers or raw JSON.

### 7.2 Mathematical Formulation

#### A. Continuous Year-1 Claims Spend (`ActuarialSpendGLM`)
Because healthcare spend is strictly non-negative, zero-inflated, and right-skewed, OLS regression is unsuitable. We model expected spend using a **Log-Link Generalized Linear Model** with target scaling ($s = 1000.0$ NGN) and $L_2$ regularization ($\lambda = 10^{-3}$):

$$\mathbb{E}[Y_i \mid X_i] = \mu_i = s \cdot \exp(\text{clip}(X_i \beta, -10, 12))$$

The optimizer minimizes the regularized Poisson/Gamma log-link deviance:

$$\mathcal{L}(\beta) = \frac{1}{N} \sum_{i=1}^{N} \left( \exp(X_i \beta) - \frac{Y_i}{s} (X_i \beta) \right) + \frac{\lambda}{2} \sum_{j=1}^{D-1} \beta_j^2$$

#### B. Catastrophic Risk Classifier (`CatastrophicRiskClassifier`)
Predicts the probability that an onboarding enrollee will incur $\ge ₦150,000$ in Year-1 claims:

$$P(\text{HighRisk}_i = 1 \mid X_i) = \sigma(X_i \theta) = \frac{1}{1 + \exp(-\text{clip}(X_i \theta, -15, 15))}$$

Optimized via regularized binary cross-entropy using `scipy.optimize.minimize(..., method="L-BFGS-B")`.

### 7.3 31-Feature Day-0 Intake Specification

`FeaturePipeline.FEATURE_NAMES` extracts strictly Day-0 attributes (zero lookahead leakage):

| Index | Feature Name | Encoding / Business Signal |
| :---: | :--- | :--- |
| `0` | `intercept` | Constant `1.0` bias term |
| `1–2` | `age_norm`, `age_sq` | Standardized age `(age - 29.5) / 16.0` and quadratic curvature |
| `3–4` | `is_pediatric`, `is_senior` | Binary flags for `age < 5` and `age >= 50` |
| `5–6` | `is_female`, `is_maternal_age_female` | Female indicator and reproductive age (`18 <= age <= 45`) |
| `7–9` | `rel_principal`, `rel_spouse`, `rel_child` | One-hot household role |
| `10–15` | `geo_lagos`, `geo_abuja`, `geo_rivers`, `geo_oyo`, `geo_kano`, `geo_other` | Nigerian commercial hub vs. regional indicator |
| `16–19` | `scheme_formal_private`, `scheme_formal_public`, `scheme_retail`, `scheme_equity` | Scheme adverse-selection indicators |
| `20–24` | `tier_bronze`, `tier_silver`, `tier_gold`, `tier_platinum`, `tier_equity` | Moral-hazard / benefit richness indicators |
| `25` | `co_pay_norm` | Plan co-pay percentage divided by `10.0` |
| `26–28` | `pcp_primary`, `pcp_secondary`, `pcp_tertiary` | Gateway provider facility level |
| `29–30` | `sector_high_risk`, `sector_retail` | High-risk industry (`Industry`, `Oil & Gas`, `Logistics`) and retail flag |

### 7.4 Holdout Evaluation & Decile Lift Results

Evaluated on **13,082 holdout test enrollees** (mature cohort `enrolment_date <= 2024-10-31`, `status != 'Terminated'`; trained on 61,043 enrollees; Two-Part Hurdle GLM converged in **0.97s**, classifier in **0.77s**):

- **Normalized Gini Coefficient**: `0.7487`
- **Catastrophic Risk ROC-AUC ($\ge ₦150,000$)**: `0.8815`
- **Mean Absolute Error (MAE)**: `₦60,302.99`
- **Top Decile Spend Capture**: `43.6%` of total portfolio spend
- **Top Decile Lift Factor**: `4.36x` portfolio average

| Decile | Predicted Mean Spend | Actual Mean Spend | Spend Share | Cumulative Share | Lift vs. Portfolio |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 1 (Lowest Risk) | ₦4,306 | ₦6,593 | 1.0% | 1.0% | 0.10x |
| 2 | ₦7,597 | ₦9,042 | 1.4% | 2.4% | 0.14x |
| 3 | ₦11,453 | ₦12,180 | 1.9% | 4.3% | 0.19x |
| 4 | ₦17,201 | ₦14,543 | 2.2% | 6.5% | 0.22x |
| 5 | ₦27,544 | ₦22,870 | 3.5% | 10.1% | 0.35x |
| 6 | ₦40,669 | ₦41,361 | 6.4% | 16.4% | 0.64x |
| 7 | ₦57,048 | ₦56,601 | 8.7% | 25.2% | 0.87x |
| 8 | ₦79,753 | ₦80,839 | 12.5% | 37.7% | 1.25x |
| 9 | ₦120,914 | ₦121,040 | 18.7% | 56.4% | 1.87x |
| 10 (Highest Risk) | ₦284,540 | ₦282,334 | 43.6% | 100.0% | 4.36x |

### 7.5 Underwriting Policy Rule Engine

`UnderwritingPolicyEngine.evaluate()` converts model outputs into deterministic business actions:

| Assigned Risk Tier | Trigger Condition | Retail Surcharge | Waiting Period | Proactive Care Mgmt | Recommended Gateway Clinic |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **`TIER_1_LOW`** | Spend $< ₦20,000$, Cat. Prob $< 6\%$, Decile $\le 3$ | `0.0%` | `0` days (Corporate) / `14` days (Retail) | `No` | Primary Care Clinic / PHC |
| **`TIER_2_MODERATE`** | Spend $< ₦45,000$, Cat. Prob $< 14\%$, Decile $\le 7$ | `5.0%` (Retail) / `0.0%` (Corp) | `30` days | `No` | Standard Primary Care Center |
| **`TIER_3_HIGH`** | Spend $< ₦90,000$ or Cat. Prob $< 25\%$ or Decile $\le 9$ | `20.0%` (Retail) / `0.0%` (Corp) | `60` days | `Yes` | Secondary Specialist Hospital Annex |
| **`TIER_4_CRITICAL`** | Exceeds Tier 3 thresholds | `35.0%` (Retail) / `0.0%` (Corp) | `90` days | `Yes` | Specialist Tertiary / Multi-specialist Center |

---

## 8. Potential Use Cases & Analytical Recipes

Below are concrete analytical, machine learning, and engineering use cases supported directly by `nigerian_hmo.db` and `data/*.csv`, complete with ready-to-run SQL queries.

### 8.1 Day-0 New Enrollee Intake Underwriting
- **Objective**: Price retail/voluntary policies accurately at signup, set surgical waiting periods, and allocate IBNR reserves before claims arrive.
- **How**: Use `Day0RiskPredictor` (`predict_risk.py`) or expand `src/risk_engine/models.py` with gradient-boosted trees (LightGBM/XGBoost) or Tweedie regression using `extract_day0_dataset()`.

### 8.2 Actuarial Pricing & Medical Loss Ratio (MLR) Analysis
- **Objective**: Identify unprofitable corporate groups, plan tiers, or industry sectors where claims + capitation exceed collected premiums.
- **SQL Recipe — Corporate Group Medical Loss Ratio (MLR)**:
```sql
WITH group_premiums AS (
    SELECT group_id, SUM(amount_billed) AS total_billed_prem, SUM(amount_paid) AS total_collected_prem
    FROM premium_invoices
    GROUP BY group_id
),
group_claims AS (
    SELECT e.group_id, COUNT(c.claim_id) AS claim_count, SUM(c.total_paid) AS total_claims_paid
    FROM enrollees e
    JOIN claims c ON e.enrollee_id = c.enrollee_id
    WHERE e.group_id IS NOT NULL
    GROUP BY e.group_id
)
SELECT
    g.group_id,
    g.name,
    g.sector,
    g.headcount,
    ROUND(gp.total_collected_prem, 2) AS premiums_collected_ngn,
    ROUND(COALESCE(gc.total_claims_paid, 0), 2) AS claims_paid_ngn,
    ROUND(COALESCE(gc.total_claims_paid, 0) * 100.0 / NULLIF(gp.total_collected_prem, 0), 2) AS mlr_pct
FROM groups g
JOIN group_premiums gp ON g.group_id = gp.group_id
LEFT JOIN group_claims gc ON g.group_id = gc.group_id
ORDER BY mlr_pct DESC
LIMIT 20;
```

### 8.3 Fraud, Waste & Abuse (FWA / SIU) Detection
- **Objective**: Train supervised classifiers or rule-based auditors to detect upcoding, duplicate billing, impossible sex-diagnosis combinations, and post-discharge billing.
- **SQL Recipe — High-Risk Providers by SIU Audit Exposure**:
```sql
SELECT
    p.provider_id,
    p.name,
    p.level,
    p.state,
    COUNT(af.flag_id) AS total_flags,
    SUM(CASE WHEN af.severity = 'Critical' THEN 1 ELSE 0 END) AS critical_flags,
    ROUND(SUM(af.amount_at_risk), 2) AS total_ngn_at_risk
FROM audit_flags af
JOIN claims c ON af.claim_id = c.claim_id
JOIN providers p ON c.provider_id = p.provider_id
GROUP BY p.provider_id
ORDER BY total_ngn_at_risk DESC
LIMIT 15;
```

### 8.4 Epidemiological & Seasonal Public Health Analytics
- **Objective**: Forecast seasonal hospital utilization spikes (malaria during May–October rains; URTI during December–February Harmattan) to pre-position antimalarial stocks and capitation reserves.
- **SQL Recipe — Monthly Malaria vs. URTI Claim Volume**:
```sql
SELECT
    strftime('%Y-%m', admission_date) AS year_month,
    SUM(CASE WHEN primary_icd10 = 'B50.9' THEN 1 ELSE 0 END) AS malaria_claims,
    SUM(CASE WHEN primary_icd10 = 'J06.9' THEN 1 ELSE 0 END) AS urti_claims,
    SUM(CASE WHEN primary_icd10 = 'A01.0' THEN 1 ELSE 0 END) AS typhoid_claims,
    COUNT(*) AS total_claims
FROM claims
GROUP BY year_month
ORDER BY year_month ASC;
```

### 8.5 Provider Network, Capitation & Referral Optimization
- **Objective**: Measure whether capitated Primary Care Providers are inappropriately dumping routine primary cases onto expensive Secondary/Tertiary hospitals via excessive referrals.
- **SQL Recipe — PCP Referral Rate vs. Assigned Panel Size**:
```sql
WITH pcp_panels AS (
    SELECT primary_care_provider_id AS provider_id, COUNT(*) AS active_enrollees
    FROM enrollees
    WHERE status = 'Active'
    GROUP BY primary_care_provider_id
),
pcp_referrals AS (
    SELECT from_provider_id AS provider_id, COUNT(*) AS referrals_issued
    FROM referrals
    GROUP BY from_provider_id
)
SELECT
    p.provider_id,
    p.name,
    p.state,
    pp.active_enrollees,
    COALESCE(pr.referrals_issued, 0) AS referrals_issued,
    ROUND(COALESCE(pr.referrals_issued, 0) * 100.0 / pp.active_enrollees, 2) AS referral_rate_pct
FROM providers p
JOIN pcp_panels pp ON p.provider_id = pp.provider_id
LEFT JOIN pcp_referrals pr ON p.provider_id = pr.provider_id
ORDER BY referral_rate_pct DESC
LIMIT 20;
```

### 8.6 Revenue Cycle, Arrears & Cash-Flow Delinquency
- **Objective**: Predict corporate premium default risk and measure float between premium collection and provider claim settlement (30–90 day lag).
- **SQL Recipe — Arrears Exposure by Industry Sector & Payment Channel**:
```sql
SELECT
    g.sector,
    pi.payment_channel,
    COUNT(*) AS invoice_count,
    ROUND(SUM(pi.amount_billed), 2) AS total_billed_ngn,
    ROUND(SUM(pi.arrears), 2) AS total_arrears_ngn,
    ROUND(SUM(pi.arrears) * 100.0 / NULLIF(SUM(pi.amount_billed), 0), 2) AS arrears_rate_pct
FROM premium_invoices pi
JOIN groups g ON pi.group_id = g.group_id
GROUP BY g.sector, pi.payment_channel
ORDER BY total_arrears_ngn DESC;
```

### 8.7 Data Engineering, dbt & Warehouse Benchmarking
- **Objective**: Benchmark ingestion, partitioning, clustering, and incremental dbt models across **1.51M+ relational records** in DuckDB, PostgreSQL, Snowflake, or BigQuery.
- **Recommended Dimensional Star Schema**:
  - **Fact Tables**: `fct_claims` (260k), `fct_claim_lines` (965k), `fct_premium_invoices` (18k), `fct_capitation_payments` (50k), `fct_preauthorizations` (22k).
  - **Dimension Tables**: `dim_enrollees` (100k), `dim_providers` (1.5k), `dim_groups` (500), `dim_plans` (5), `dim_brokers` (120), `dim_icd10` (16), `dim_tariffs` (189), `dim_drugs` (23).

### 8.8 Enrollee Experience & Provider SLA Monitoring
- **Objective**: Correlate enrollee complaints (out-of-pocket demands, drug stockouts, pre-auth delays) with specific hospitals and plan tiers to drive provider accreditation renewals.
- **SQL Recipe — Provider Quality Scorecard (Complaints & Turnaround)**:
```sql
SELECT
    p.provider_id,
    p.name,
    p.accreditation_status,
    COUNT(ct.ticket_id) AS total_complaints,
    SUM(CASE WHEN ct.category = 'Provider Demanded Out-of-Pocket Payment' THEN 1 ELSE 0 END) AS oop_demands,
    ROUND(AVG(julianday(ct.resolved_date) - julianday(ct.opened_date)), 1) AS avg_resolution_days
FROM complaints_tickets ct
JOIN providers p ON ct.provider_id = p.provider_id
WHERE ct.resolved_date IS NOT NULL
GROUP BY p.provider_id
ORDER BY total_complaints DESC
LIMIT 15;
```

---

## 9. Operational Runbook & CLI Reference

### 9.1 Regenerate the Full Dataset (1.51M+ Rows)
```bash
python3 generate.py --scale full --seed 42 --db-path nigerian_hmo.db --csv-dir data
```

### 9.2 Generate a Fast Development Sample (~108k Rows)
```bash
python3 generate.py --scale sample --seed 42 --db-path sample_hmo.db --csv-dir sample_data
```

### 9.3 Run Adversarial Data Verification
```bash
python3 verify_data.py --db-path nigerian_hmo.db
```

### 9.4 Train & Evaluate the Day-0 Risk Engine
```bash
python3 train_risk_model.py --db-path nigerian_hmo.db --out-weights models/risk_model_weights.json
```

### 9.5 Score a New Enrollee at Onboarding
```bash
# Human-readable underwriting dossier
python3 predict_risk.py --age 28 --sex F --state Lagos --relationship PRINCIPAL --tier "Gold / Comprehensive"

# Machine-readable JSON output for API services
python3 predict_risk.py --age 55 --sex M --state Rivers --relationship PRINCIPAL --scheme "Informal / Voluntary Retail" --json
```

### 9.6 Run the Full Automated Test Suite
```bash
python3 -m unittest discover -s tests -v
```

---

## 10. Complete Reference Catalogues

This section documents the exact Nigerian reference catalogues embedded in `src/config.py` and materialized into `tariff_schedule`, `drug_formulary`, `icd10_subset`, and `enrollees`/`providers`.

### 10.1 Nigerian States, Geopolitical Zones & LGA Coverage (14 States)

| State | Geopolitical Zone | Weight | Configured Local Government Areas (LGAs) |
| :--- | :--- | :---: | :--- |
| **Lagos** | South West | `0.420` | `Ikeja`, `Eti-Osa`, `Alimosho`, `Surulere`, `Kosofe`, `Ikorodu`, `Lagos Island`, `Oshodi-Isolo`, `Apapa`, `Shomolu`, `Agege`, `Mushin` |
| **FCT Abuja** | North Central | `0.180` | `AMAC`, `Bwari`, `Gwagwalada`, `Kuje`, `Abaji`, `Kwali` |
| **Rivers** | South South | `0.100` | `Port Harcourt`, `Obio-Akpor`, `Eleme`, `Ikwerre`, `Oyigbo`, `Bonny`, `Okrika` |
| **Oyo** | South West | `0.060` | `Ibadan North`, `Ibadan South-West`, `Ibadan North-East`, `Ogbomosho North`, `Oyo East` |
| **Kano** | North West | `0.050` | `Kano Municipal`, `Nassarawa`, `Fagge`, `Dala`, `Gwale`, `Tarauni` |
| **Delta** | South South | `0.030` | `Warri South`, `Uvwie`, `Oshimili South`, `Sapele`, `Ughelli North` |
| **Edo** | South South | `0.030` | `Oredo`, `Ikpoba-Okha`, `Egor`, `Uhunmwonde` |
| **Kaduna** | North West | `0.030` | `Kaduna North`, `Kaduna South`, `Chikun`, `Zaria`, `Sabon Gari` |
| **Anambra** | South East | `0.025` | `Awka South`, `Onitsha North`, `Onitsha South`, `Nnewi North`, `Idemili North` |
| **Enugu** | South East | `0.025` | `Enugu North`, `Enugu South`, `Enugu East`, `Nsukka`, `Udi` |
| **Ogun** | South West | `0.025` | `Abeokuta South`, `Abeokuta North`, `Ado-Odo/Ota`, `Sagamu`, `Ijebu Ode` |
| **Plateau** | North Central | `0.015` | `Jos North`, `Jos South`, `Jos East`, `Barkin Ladi` |
| **Akwa Ibom** | South South | `0.015` | `Uyo`, `Ikot Ekpene`, `Eket`, `Oron` |
| **Imo** | South East | `0.010` | `Owerri Municipal`, `Owerri North`, `Owerri West`, `Orlu` |

---

### 10.2 Medical Tariff Schedule Base Pricing (2023 NGN) & Inflation Multipliers

Base prices in `2023` are multiplied by `1.18` in `2024` and `1.44` in `2025` (rounded to nearest `₦100`) to simulate local medical inflation.

| Service Code | Service Type | Description | Primary (2023 ₦) | Secondary (2023 ₦) | Tertiary (2023 ₦) |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `CONS-GP-01` | `consultation` | General Outpatient Consultation | ₦2,500 | ₦4,500 | ₦8,000 |
| `CONS-SP-02` | `consultation` | Specialist Consultation (Cardiology/OBGYN/Pediatrics) | ₦6,000 | ₦12,000 | ₦22,000 |
| `LAB-MP-01` | `lab` | Malaria Parasite Microscopic Examination / RDT | ₦1,200 | ₦2,500 | ₦4,500 |
| `LAB-FBC-02` | `lab` | Full Blood Count (FBC / CBC) with Differential | ₦2,500 | ₦5,000 | ₦8,500 |
| `LAB-WID-03` | `lab` | Typhoid Widal Slide Agglutination / Typhidot | ₦1,800 | ₦3,500 | ₦6,000 |
| `LAB-EUC-04` | `lab` | Electrolytes, Urea, and Creatinine (E/U/Cr) | ₦4,000 | ₦8,500 | ₦15,000 |
| `LAB-FBS-05` | `lab` | Fasting Blood Sugar / Lipid Profile | ₦2,000 | ₦4,500 | ₦8,000 |
| `LAB-URIN-06` | `lab` | Urinalysis and Urine Microscopy / C&S | ₦1,500 | ₦3,500 | ₦6,500 |
| `IMG-XR-01` | `imaging` | Chest X-Ray (PA View) | ₦4,000 | ₦9,000 | ₦16,000 |
| `IMG-USS-02` | `imaging` | Abdominopelvic / Obstetric Ultrasound Scan | ₦3,500 | ₦8,000 | ₦15,000 |
| `IMG-CT-03` | `imaging` | Computed Tomography (CT) Brain / Abdomen | ₦35,000 | ₦75,000 | ₦140,000 |
| `IMG-MRI-04` | `imaging` | Magnetic Resonance Imaging (MRI) | ₦60,000 | ₦130,000 | ₦240,000 |
| `BED-GEN-01` | `bed-day` | General Inpatient Bed Ward (Per Day) | ₦5,000 | ₦12,000 | ₦25,000 |
| `BED-PVT-02` | `bed-day` | Private Room Inpatient Bed (Per Day) | ₦12,000 | ₦30,000 | ₦65,000 |
| `BED-ICU-03` | `bed-day` | Intensive Care Unit (ICU) Bed (Per Day) | ₦35,000 | ₦95,000 | ₦190,000 |
| `PROC-NVD-01` | `procedure` | Normal Spontaneous Vaginal Delivery (SVD) Package | ₦25,000 | ₦65,000 | ₦130,000 |
| `PROC-CS-02` | `procedure` | Emergency / Elective Caesarean Section (CS) | ₦95,000 | ₦260,000 | ₦550,000 |
| `PROC-APP-03` | `procedure` | Appendectomy (Open / Laparoscopic) | ₦80,000 | ₦220,000 | ₦480,000 |
| `PROC-HER-04` | `procedure` | Herniorrhaphy (Inguinal Hernia Repair) | ₦65,000 | ₦175,000 | ₦380,000 |
| `PROC-CAT-05` | `procedure` | Cataract Extraction with Intraocular Lens | ₦50,000 | ₦140,000 | ₦300,000 |
| `PROC-WND-06` | `procedure` | Minor Surgical Wound Debridement & Suturing | ₦6,000 | ₦15,000 | ₦32,000 |

---

### 10.3 Essential Drug Formulary (23 Medications)

| Drug ID | Brand / Label | Generic Name | Dosage Form | Unit Price (₦) | Pre-Auth Required |
| :--- | :--- | :--- | :--- | :---: | :---: |
| `DRG-0001` | Artemether-Lumefantrine 80/480mg | Artemether + Lumefantrine | Tablet | ₦2,200 | No |
| `DRG-0002` | Dihydroartemisinin-Piperaquine 40/320mg | Dihydroartemisinin + Piperaquine | Tablet | ₦3,100 | No |
| `DRG-0003` | Injectable Artesunate 60mg/120mg | Artesunate | Injection | ₦4,800 | Yes |
| `DRG-0004` | Amoxicillin-Clavulanic Acid 625mg/1g | Amoxicillin + Clavulanate | Tablet | ₦4,500 | Yes |
| `DRG-0005` | Ciprofloxacin 500mg | Ciprofloxacin | Tablet | ₦1,800 | No |
| `DRG-0006` | Azithromycin 500mg | Azithromycin | Tablet | ₦3,200 | No |
| `DRG-0007` | Ceftriaxone 1g IV | Ceftriaxone | Injection | ₦3,500 | No |
| `DRG-0008` | Paracetamol 500mg / IV Infusion | Paracetamol | Tablet/Infusion | ₦600 | No |
| `DRG-0009` | Ibuprofen 400mg | Ibuprofen | Tablet | ₦750 | No |
| `DRG-0010` | Diclofenac Potassium 50mg / 75mg Inj | Diclofenac | Tablet/Inj | ₦1,200 | No |
| `DRG-0011` | Tramadol 50mg Inj/Cap | Tramadol | Capsule/Inj | ₦1,800 | No |
| `DRG-0012` | Amlodipine 5mg / 10mg | Amlodipine | Tablet | ₦1,600 | No |
| `DRG-0013` | Lisinopril 5mg / 10mg | Lisinopril | Tablet | ₦2,100 | No |
| `DRG-0014` | Hydrochlorothiazide 25mg | Hydrochlorothiazide | Tablet | ₦900 | No |
| `DRG-0015` | Metformin 500mg / 850mg | Metformin | Tablet | ₦1,800 | No |
| `DRG-0016` | Glibenclamide 5mg | Glibenclamide | Tablet | ₦1,100 | No |
| `DRG-0017` | Omeprazole 20mg / 40mg | Omeprazole | Capsule | ₦1,500 | No |
| `DRG-0018` | Oral Rehydration Salts + Zinc Sulfate | ORS + Zinc | Sachet/Tab | ₦850 | No |
| `DRG-0019` | Metronidazole 400mg / IV Infusion | Metronidazole | Tablet/Infusion | ₦1,100 | No |
| `DRG-0020` | Folic Acid 5mg + Ferrous Sulfate | Iron + Folic Acid | Tablet | ₦700 | No |
| `DRG-0021` | Hydroxyurea 500mg | Hydroxyurea | Capsule | ₦6,500 | Yes |
| `DRG-0022` | Salbutamol Inhaler 100mcg | Salbutamol | Inhaler | ₦3,800 | No |
| `DRG-0023` | Dextrose 5% / Normal Saline 0.9% IV 500ml | IV Fluid | Infusion | ₦1,400 | No |

---

### 10.4 ICD-10 Clinical Subset (16 Diagnoses)

| ICD-10 | Description | Category | Base Weight | Sex | Age Range | Severity | Rainy Seasonal |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `B50.9` | Plasmodium falciparum malaria, unspecified | Infectious | `0.350` | `ANY` | `0–120` | Low-Moderate | Yes |
| `J06.9` | Acute upper respiratory infection, unspecified | Respiratory | `0.140` | `ANY` | `0–120` | Low | No (Harmattan) |
| `A01.0` | Typhoid fever, unspecified | Infectious | `0.110` | `ANY` | `0–120` | Moderate | Yes |
| `I10` | Essential (primary) hypertension | Cardiovascular | `0.090` | `ANY` | `28–120` | Moderate | No |
| `A09` | Infectious gastroenteritis and colitis, unspecified | Gastrointestinal | `0.080` | `ANY` | `0–120` | Low-Moderate | Yes |
| `O80` | Single spontaneous delivery (Normal Delivery) | Maternal | `0.040` | `F` | `16–48` | Moderate | No |
| `O82` | Single delivery by caesarean section | Maternal | `0.025` | `F` | `16–48` | High | No |
| `Z34.9` | Antenatal screening, unspecified trimester | Maternal | `0.035` | `F` | `16–48` | Low | No |
| `E11.9` | Type 2 diabetes mellitus without complications | Endocrine | `0.040` | `ANY` | `30–120` | Moderate | No |
| `D57.0` | Hb-SS disease with crisis (Sickle Cell Crisis) | Hematology | `0.025` | `ANY` | `0–120` | High | No |
| `V89.2` | Person injured in road traffic accident, unspecified | Trauma | `0.025` | `ANY` | `0–120` | High | No |
| `B20` | Human immunodeficiency virus [HIV] disease | Infectious | `0.015` | `ANY` | `15–120` | High | No |
| `K27.9` | Peptic ulcer, unspecified as acute or chronic | Gastrointestinal | `0.015` | `ANY` | `20–120` | Moderate | No |
| `N39.0` | Urinary tract infection, site not specified | Urology | `0.015` | `ANY` | `0–120` | Low-Moderate | No |
| `H25.9` | Senile cataract, unspecified | Ophthalmology | `0.010` | `ANY` | `50–120` | Moderate | No |
| `N40` | Benign prostatic hyperplasia | Urology | `0.010` | `M` | `48–120` | Moderate | No |

---

## 11. Python API Integration Examples

Beyond the CLI scripts, the modular `src/risk_engine/` package can be embedded directly into onboarding APIs, batch actuarial pipelines, or Jupyter notebooks.

### 11.1 Batch Scoring New Enrollees in Python

```python
from src.risk_engine.contracts import EnrolleeIntake
from src.risk_engine.pipeline import Day0RiskPredictor

predictor = Day0RiskPredictor.load("models/risk_model_weights.json")

new_cohort = [
    EnrolleeIntake(
        enrollee_id="ENR-ONB-1001",
        age=29,
        sex="F",
        relationship="PRINCIPAL",
        state="Lagos",
        lga="Eti-Osa",
        scheme_type="Formal Sector Private",
        sector="Banking & Financial Services",
        plan_tier="Gold / Comprehensive",
        co_pay_pct=0.0,
        pcp_level="Secondary",
    ),
    EnrolleeIntake(
        enrollee_id="ENR-ONB-1002",
        age=54,
        sex="M",
        relationship="PRINCIPAL",
        state="Rivers",
        lga="Port Harcourt",
        scheme_type="Informal / Voluntary Retail",
        sector="Retail / Individual",
        plan_tier="Bronze / Vital",
        co_pay_pct=10.0,
        pcp_level="Primary",
    ),
]

results = predictor.predict_batch(new_cohort)
for res in results:
    print(
        res.enrollee_id,
        f"Spend=₦{res.expected_annual_spend_ngn:,.2f}",
        f"CatProb={res.catastrophic_risk_prob:.2%}",
        f"Tier={res.risk_tier.value}",
        f"Surcharge={res.underwriting.retail_premium_surcharge_pct}%",
    )
```

### 11.2 Extracting Custom Training Cohorts for External ML Frameworks

If you install `lightgbm`, `xgboost`, or `scikit-learn` in a dedicated virtual environment, `extract_day0_dataset()` and `FeaturePipeline` can feed directly into gradient-boosted Tweedie or survival models:

```python
from src.risk_engine.extractor import extract_day0_dataset
from src.risk_engine.features import FeaturePipeline

records = extract_day0_dataset("nigerian_hmo.db")
train_recs, val_recs, test_recs = FeaturePipeline.split_dataset(records, seed=42)

pipe = FeaturePipeline()
X_train = pipe.transform(train_recs)
y_spend_train, y_hr_train = pipe.extract_targets(train_recs)

X_test = pipe.transform(test_recs)
y_spend_test, y_hr_test = pipe.extract_targets(test_recs)
```

---

## 12. Git History & Milestone Log

The repository history on `main` (`git@github.com:VickkiMars/insure_life.git`) tracks the complete progression from initial setup to the 1.5M+ row dataset suite and the 3-day modular Day-0 Risk Engine:

| Commit | Date | Milestone Description |
| :--- | :--- | :--- |
| `0c3f7b8` | `2026-11-11` | Initial repository commit. |
| `2dd41c2` | `2026-11-11` | Implemented realistic Nigerian HMO synthetic dataset generator (1.51M+ rows across 16 tables), `verify_data.py`, and `tests/test_generator.py`. |
| `b5a7764` | `2026-11-10` | Updated `.gitignore` to exclude generated `.db`/`.csv` artifacts and expanded `README.md` with schema & data dictionary. |
| `84ee497` | `2026-11-11` | **Phase 1 (Wednesday)**: Implemented Day-0 data contracts (`contracts.py`), SQL extractor (`extractor.py`), and demographic feature pipeline (`features.py`). |
| `247f9a5` | `2026-11-12` | **Phase 2 (Thursday)**: Implemented `ActuarialSpendGLM`, `CatastrophicRiskClassifier`, `RiskDecileCalibrator`, `evaluator.py`, and `train_risk_model.py`. |
| `95101e9` | `2026-11-13` | **Phase 3 (Friday)**: Implemented `UnderwritingPolicyEngine`, `Day0RiskPredictor`, `predict_risk.py` CLI, and `tests/test_risk_engine.py`. |
