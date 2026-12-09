"""Actuarial IBNR (Incurred But Not Reported) development triangle and reserve estimator."""

import sqlite3
import datetime
from typing import Dict, Any, List
import numpy as np

def compute_ibnr_report(db_path: str = "nigerian_hmo.db", valuation_date: str = "2025-12-31") -> Dict[str, Any]:
    """
    Computes an actuarial monthly Incurred-to-Reported (IBNR) development triangle
    as of `valuation_date` and compares Chain-Ladder IBNR reserve estimates against
    actual post-cutoff claim run-out present in the database.
    """
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.execute("""
        SELECT
            strftime('%Y-%m', admission_date) AS inc_month,
            submission_date,
            admission_date,
            total_billed,
            total_approved
        FROM claims
        WHERE admission_date <= ?
    """, (valuation_date,))

    val_dt = datetime.date.fromisoformat(valuation_date)

    # Accumulate incremental incurred->reported matrix by lag month (0, 1, 2, 3+)
    # Lag month = (sub_year - inc_year)*12 + (sub_month - inc_month)
    triangle_inc: Dict[str, List[float]] = {}
    observed_as_of_val = 0.0
    actual_unreported_ibnr = 0.0
    total_ultimate_incurred = 0.0

    for inc_month, sub_date_str, adm_date_str, billed, approved in cur.fetchall():
        sub_dt = datetime.date.fromisoformat(sub_date_str)
        adm_dt = datetime.date.fromisoformat(adm_date_str)
        lag_months = (sub_dt.year - adm_dt.year) * 12 + (sub_dt.month - adm_dt.month)
        lag_idx = max(0, min(3, lag_months))

        total_ultimate_incurred += billed

        if sub_dt <= val_dt:
            observed_as_of_val += billed
            if inc_month not in triangle_inc:
                triangle_inc[inc_month] = [0.0, 0.0, 0.0, 0.0]
            triangle_inc[inc_month][lag_idx] += billed
        else:
            actual_unreported_ibnr += billed

    conn.close()

    # Build cumulative triangle for months with sufficient maturity
    sorted_months = sorted(triangle_inc.keys())
    val_ym = valuation_date[:7]

    # Compute Chain-Ladder age-to-age factors f_0->1, f_1->2, f_2->3
    # Exclude the latest month(s) from factor estimation where that lag hasn't been reached
    def months_between(ym1: str, ym2: str) -> int:
        y1, m1 = map(int, ym1.split("-"))
        y2, m2 = map(int, ym2.split("-"))
        return (y2 - y1) * 12 + (m2 - m1)

    cum_rows = {}
    for ym in sorted_months:
        inc = triangle_inc[ym]
        cum_rows[ym] = [inc[0], inc[0] + inc[1], inc[0] + inc[1] + inc[2], sum(inc)]

    age_factors = []
    for k in range(3):
        num = 0.0
        den = 0.0
        for ym in sorted_months:
            maturity = months_between(ym, val_ym)
            if maturity >= k + 1 and cum_rows[ym][k] > 0:
                den += cum_rows[ym][k]
                num += cum_rows[ym][k + 1]
        f_k = (num / den) if den > 0 else 1.0
        age_factors.append(max(1.0, f_k))

    # Cumulative development factors (CDF) from lag k to ultimate (lag 3)
    cdf = [1.0, 1.0, 1.0, 1.0]
    cdf[2] = age_factors[2]
    cdf[1] = age_factors[1] * cdf[2]
    cdf[0] = age_factors[0] * cdf[1]

    # Estimate IBNR for immature months as of valuation_date
    estimated_ibnr = 0.0
    immature_months = []
    for ym in sorted_months:
        maturity = min(3, months_between(ym, val_ym))
        if maturity < 3:
            reported_so_far = cum_rows[ym][maturity]
            est_ultimate = reported_so_far * cdf[maturity]
            est_ibnr_month = max(0.0, est_ultimate - reported_so_far)
            estimated_ibnr += est_ibnr_month
            immature_months.append({
                "incurred_month": ym,
                "maturity_lag_months": maturity,
                "reported_billed_ngn": round(reported_so_far, 2),
                "completion_factor": round(1.0 / cdf[maturity], 4),
                "estimated_ibnr_ngn": round(est_ibnr_month, 2),
            })

    return {
        "valuation_date": valuation_date,
        "observed_reported_billed_ngn": round(observed_as_of_val, 2),
        "actual_post_cutoff_ibnr_ngn": round(actual_unreported_ibnr, 2),
        "chain_ladder_estimated_ibnr_ngn": round(estimated_ibnr, 2),
        "total_ultimate_incurred_ngn": round(total_ultimate_incurred, 2),
        "age_to_age_factors": [round(f, 4) for f in age_factors],
        "immature_months": immature_months,
    }
