import sqlite3
import pandas as pd
import os

def load_table(db_name, table_name, dataset_dir="../dataset"):
    db_path = os.path.join(dataset_dir, db_name)
    conn = sqlite3.connect(db_path)
    df = pd.read_sql(f"SELECT * FROM {table_name}", conn)
    conn.close()
    return df

def get_evidence(case_row, dataset_dir="../dataset"):
    case_id = case_row['case_id']
    campaign_id = case_row['campaign_id']
    as_of = case_row['as_of']
    success_event = case_row['success_event']
    secondary_metric = case_row['secondary_metric']

    # 1. Load all necessary tables
    scopes = load_table("case_scopes.sqlite", "case_scopes", dataset_dir)
    ads = load_table("ads.sqlite", "ads", dataset_dir)
    deliveries = load_table("delivery_report.sqlite", "delivery_report", dataset_dir)
    outcomes = load_table("outcome_reports.sqlite", "outcome_reports", dataset_dir)
    secondary = load_table("secondary_reports.sqlite", "secondary_reports", dataset_dir)

    # 2. Filter by case and as_of date
    case_scopes = scopes[scopes['case_id'] == case_id]
    
    # Get ads for this campaign
    campaign_ads = ads[ads['campaign_id'] == campaign_id]
    
    # Filter deliveries up to 'as_of'
    valid_deliveries = deliveries[deliveries['delivery_date'] <= as_of]
    
    # Merge deliveries with scopes and ads
    merged = valid_deliveries.merge(case_scopes, on='scope_id', how='inner')
    merged = merged.merge(campaign_ads, on='ad_id', how='inner')

    # Filter outcomes to only count the requested success event, settled by as_of
    valid_secondary = secondary[
        (secondary['metric'] == secondary_metric) & 
        (secondary['reported_on'] <= as_of)
    ].copy()
    
    # Filter outcomes to only count the requested success event, settled by as_of
    valid_outcomes = outcomes[
        (outcomes['event'] == success_event) & 
        (outcomes['reported_on'] <= as_of)
    ].copy()

    # 3. Aggregate data per delivery_id
    # Sum up the success outcomes
    outcome_agg = valid_outcomes.groupby('delivery_id')['count'].sum().reset_index()
    outcome_agg.rename(columns={'count': 'outcomes'}, inplace=True)
    
    # Calculate secondary rate (numerator / denominator)
    valid_secondary['secondary_rate'] = (valid_secondary['numerator'] / valid_secondary['denominator']) * 100
    secondary_agg = valid_secondary.groupby('delivery_id')['secondary_rate'].mean().reset_index()

    # 4. Build the final evidence dataframe
    evidence_df = merged.merge(outcome_agg, on='delivery_id', how='left')
    evidence_df = evidence_df.merge(secondary_agg, on='delivery_id', how='left')
    
    # Fill missing outcomes with 0
    evidence_df['outcomes'] = evidence_df['outcomes'].fillna(0)
    
    return {
        "campaign_ads": campaign_ads,
        "evidence_df": evidence_df,
    }