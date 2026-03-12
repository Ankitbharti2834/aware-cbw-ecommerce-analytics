# Project 5 — E-Commerce Operations Analytics & Sales Performance Reporting

**Organization:** Aware Custom Biometric Wearables  
**Websites:** [awarecbw.com](https://awarecbw.com) · [awareindustrial.com](https://www.awareindustrial.com) · [awaredefense.us](https://awaredefense.us)  
**Domain:** E-Commerce Analytics | Business Intelligence | Marketing Analytics  
**Reported To:** CFO, COO, VPs of Sales and Operations  
**Confidentiality:** 🔒 Enterprise Internal Project — Defense-Adjacent Organization  
> *Production Shopify API credentials, Google Analytics property IDs, BigQuery datasets, and actual revenue figures are confidential. This repository demonstrates the integration architecture and analytical logic using synthetic order data modeled after the three Aware storefronts.*

---

## Business Problem

Aware Custom Biometric Wearables operates three distinct Shopify storefronts serving different customer segments: **awarecbw.com** (consumer biometric hearables and custom hearing protection), **awareindustrial.com** (industrial PPE and hearing protection for manufacturing, construction, and energy), and **awaredefense.us** (custom solutions for U.S. military, Army, Navy, and DoD-adjacent operators). Each storefront generated separate reports with no unified view, making cross-channel revenue analysis, fulfillment benchmarking, and customer lifetime value comparison impossible.

## Solution

Built a unified e-commerce analytics pipeline integrating Shopify API order data from all three storefronts with Google Analytics behavioral data and BigQuery event logs on Google Cloud Platform. A single Power BI reporting layer surfaced order trends, channel-level performance, customer cohort LTV, seasonal demand shifts, and fulfillment efficiency for leadership review. Power Automate workflows eliminated weekly manual data pulls from all three Shopify admin portals.

## Technical Architecture

```
awarecbw.com (Shopify) ─┐
awareindustrial.com    ──┤──► Shopify API ──► BigQuery (GCP) ──► Power BI Dashboard
awaredefense.us        ─┘                                             │
Google Analytics (GA4) ─────────────────────────────────────────────►┘
                                                             Power Automate
                                                          (Automated Reporting)
```

## Key Deliverables

- Unified revenue, units, and fulfillment reporting across three storefronts  
- Customer cohort LTV analysis by segment (Defense, Industrial, Healthcare, Sports)  
- Seasonal demand and MoM volatility detection per product  
- Conversion funnel analysis by acquisition source (organic, paid, referral, email)  
- Return rate and fulfillment speed benchmarks by channel  

## Impact

| Metric | Result |
|---|---|
| Manual reconciliation effort | **50% reduction** |
| Data sources unified | **4 → 1 reporting layer** |
| Recurring manual pulls eliminated | ✅ |
| Channel segments tracked | Defense · Industrial · Consumer · Healthcare |

## Repository Contents

```
Project_05_Ecommerce_Analytics/
├── python/
│   └── ecommerce_analysis.py    # Channel performance, cohort LTV, seasonality, funnel analysis
├── data/
│   ├── ecommerce_orders.csv     # Synthetic orders across all 3 storefronts (600 rows)
│   └── customer_cohorts.csv     # Synthetic customer LTV cohort data (300 rows)
└── README.md
```

## Running the Analysis

```bash
pip install pandas numpy
python python/ecommerce_analysis.py
# Outputs: data/channel_performance.csv
#          data/cohort_ltv.csv
```

## Tools & Technologies

Shopify API · Google Analytics (GA4) · BigQuery · GCP · Power BI · SQL · Advanced Excel · Power Automate

---
*For technical discussion, connect via [LinkedIn](https://linkedin.com/in/ankitbharti2834).*
