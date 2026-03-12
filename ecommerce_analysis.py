"""
Project 5: E-Commerce Operations Analytics & Sales Performance Reporting
Aware Custom Biometric Wearables — Enterprise Internal (Confidential)

Demonstrates the unified analytics pipeline built across awarecbw.com,
awareindustrial.com, and awaredefense.us — integrating Shopify API order data,
Google Analytics behavioral data, and BigQuery event logs into a single
reporting layer surfaced in Power BI.
"""

import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings("ignore")

ORDER_PATH  = "data/ecommerce_orders.csv"
COHORT_PATH = "data/customer_cohorts.csv"
OUTPUT_PATH = "data/"


CHANNEL_MAP = {
    "awarecbw.com":        "Consumer / Biometric Hearables",
    "awareindustrial.com": "Industrial / PPE",
    "awaredefense.us":     "Defense / Military",
    "Amazon":              "Marketplace",
    "Direct B2B":          "Enterprise B2B"
}


# ═══════════════════════════════════════════════════════════════════════════
# 1. LOAD & ENRICH
# ═══════════════════════════════════════════════════════════════════════════

def load_orders(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["date"])
    df["channel_category"] = df["channel"].map(CHANNEL_MAP).fillna("Other")
    df["month"] = df["date"].dt.to_period("M").astype(str)
    df["return_flag"] = df["return_flag"] == "Y"
    return df


# ═══════════════════════════════════════════════════════════════════════════
# 2. CHANNEL PERFORMANCE SUMMARY
# ═══════════════════════════════════════════════════════════════════════════

def channel_performance(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregates revenue, units, fulfillment speed, and return rate by channel.
    In production this feeds the executive-facing Power BI dashboard.
    """
    summary = (
        df.groupby(["channel","channel_category"])
        .agg(
            total_orders       = ("order_id",          "count"),
            total_units        = ("units",              "sum"),
            total_revenue_usd  = ("revenue",            "sum"),
            avg_fulfillment_days=("fulfillment_days",   "mean"),
            return_rate_pct    = ("return_flag",        lambda x: round(x.mean()*100, 2))
        )
        .reset_index()
        .sort_values("total_revenue_usd", ascending=False)
    )
    summary["total_revenue_usd"] = summary["total_revenue_usd"].round(2)
    summary["avg_fulfillment_days"] = summary["avg_fulfillment_days"].round(1)
    return summary


# ═══════════════════════════════════════════════════════════════════════════
# 3. PRODUCT PERFORMANCE & SEASONAL DEMAND ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════

def product_seasonality(df: pd.DataFrame) -> pd.DataFrame:
    """
    Identifies seasonal demand shifts by product using month-over-month
    revenue growth rate. Products with >25% MoM volatility are flagged for
    supply chain review.
    """
    monthly = (
        df.groupby(["month","product"])
        ["revenue"].sum()
        .reset_index()
        .sort_values(["product","month"])
    )
    monthly["mom_growth_pct"] = (
        monthly.groupby("product")["revenue"]
        .pct_change() * 100
    ).round(2)
    monthly["volatility_flag"] = monthly["mom_growth_pct"].abs().apply(
        lambda x: "⚠️ HIGH VOLATILITY" if x > 25 else "STABLE"
    )
    return monthly


# ═══════════════════════════════════════════════════════════════════════════
# 4. CUSTOMER COHORT & LTV ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════

def cohort_ltv_analysis(path: str) -> pd.DataFrame:
    """
    Analyses customer lifetime value by acquisition cohort month and segment.
    Identifies highest-value segments (Defense, Healthcare) for retention focus.
    """
    df = pd.read_csv(path, parse_dates=["first_purchase_date"])
    summary = (
        df.groupby(["cohort_month","segment","acquisition_channel"])
        .agg(
            customers        = ("customer_id",       "count"),
            avg_ltv_usd      = ("lifetime_value",    "mean"),
            median_ltv_usd   = ("lifetime_value",    "median"),
            avg_total_orders = ("total_orders",      "mean")
        )
        .reset_index()
    )
    summary["avg_ltv_usd"]    = summary["avg_ltv_usd"].round(2)
    summary["median_ltv_usd"] = summary["median_ltv_usd"].round(2)
    return summary.sort_values("avg_ltv_usd", ascending=False)


# ═══════════════════════════════════════════════════════════════════════════
# 5. CONVERSION FUNNEL ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════

def conversion_funnel(df: pd.DataFrame) -> pd.DataFrame:
    """
    Maps Google Analytics conversion events to revenue outcomes.
    Helps identify acquisition sources with highest checkout-to-purchase rate.
    """
    funnel = (
        df.groupby(["ga_session_source","conversion_event"])
        .agg(
            sessions = ("order_id", "count"),
            revenue  = ("revenue",  "sum")
        )
        .reset_index()
    )
    purchases = funnel[funnel["conversion_event"] == "purchase"].copy()
    starts    = funnel[funnel["conversion_event"] == "checkout_start"][["ga_session_source","sessions"]].rename(columns={"sessions":"checkout_starts"})
    merged = purchases.merge(starts, on="ga_session_source", how="left")
    merged["checkout_conv_pct"] = (
        merged["sessions"] / merged["checkout_starts"].replace(0, np.nan) * 100
    ).round(2)
    return merged.sort_values("revenue", ascending=False)


# ═══════════════════════════════════════════════════════════════════════════
# MAIN RUNNER
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("\n" + "="*60)
    print("Aware CBW — E-Commerce Analytics Pipeline")
    print("Channels: awarecbw.com | awareindustrial.com | awaredefense.us")
    print("="*60)

    df = load_orders(ORDER_PATH)

    print("\n[1] Channel Performance Summary:")
    ch = channel_performance(df)
    print(ch.to_string(index=False))

    print("\n[2] Seasonal Demand — Top 20 High-Volatility Rows:")
    seas = product_seasonality(df)
    print(seas[seas["volatility_flag"] != "STABLE"].head(20).to_string(index=False))

    print("\n[3] Customer LTV by Cohort & Segment (Top 10):")
    ltv = cohort_ltv_analysis(COHORT_PATH)
    print(ltv.head(10).to_string(index=False))

    print("\n[4] Conversion Funnel by Acquisition Source:")
    funnel = conversion_funnel(df)
    print(funnel.to_string(index=False))

    ch.to_csv(f"{OUTPUT_PATH}channel_performance.csv", index=False)
    ltv.to_csv(f"{OUTPUT_PATH}cohort_ltv.csv", index=False)
    print("\n✅ E-commerce analytics complete. Outputs saved to data/")
