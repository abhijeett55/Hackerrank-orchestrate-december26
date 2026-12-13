import pandas as pd
import json
import os
import re
import math
import sqlite3
from evidence import get_evidence
from performance import calculate_cost_per_outcome, check_secondary_limit
from creative import analyze_creative_media, draft_rationale

def main():
    print("Starting Agent Pipeline...")
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    input_path = os.path.join(base_dir, "../dataset/marketing_requests.csv")
    output_path = os.path.join(base_dir, "../output.csv")
    traces_path = os.path.join(base_dir, "../traces.jsonl")
    limits_db_path = os.path.join(base_dir, "../dataset/ad_limits.sqlite")
    
    # Clear previous traces
    with open(traces_path, "w", encoding="utf-8") as f:
        f.write("")

    if not os.path.exists(input_path):
        print(f"Error: Could not find {input_path}")
        return
    df_requests = pd.read_csv(input_path)
    
    results = []
    
    for index, row in df_requests.iterrows():
        case_id = row['case_id']
        print(f"Processing {case_id}...")
        
        # Default state
        best_ad_id = "NONE"
        decision = "HOLD"
        total_spend = 0.0
        projected_outcomes = 0
        visual_analysis = "No visual analysis performed."
        rationale = "Insufficient evidence or failed constraints."
        
        # Output JSON trackers
        hold_reasons = []
        
        try:
            evidence = get_evidence(row)
            df_ev = evidence["evidence_df"]
            campaign_ads = evidence["campaign_ads"]
            
            if not df_ev.empty:
                # 1. Group by ad to get performance
                ad_performance = df_ev.groupby(['ad_id', 'ad_copy']).agg(
                    total_spend=('spend_usd', 'sum'),
                    total_outcomes=('outcomes', 'sum'),
                    avg_secondary=('secondary_rate', 'mean')
                ).reset_index()
                
                ad_performance['cpa'] = ad_performance.apply(
                    lambda x: calculate_cost_per_outcome(x['total_spend'], x['total_outcomes']), axis=1
                )
                
                # 2. Parse Constraints & Question Context
                budget = float(row['budget_usd'])
                objective = row.get('objective', 'cost_per_outcome')
                secondary_limit = float(row['secondary_limit_pct']) if pd.notna(row['secondary_limit_pct']) else 100.0
                question_text = str(row['question']).lower()
                
                min_outcomes_match = re.search(r'at least (\d+) confirmed outcomes', question_text)
                min_outcomes = int(min_outcomes_match.group(1)) if min_outcomes_match else 0
                
                is_block = "book at most one complete block" in question_text or "reservations are full-budget alternatives" in question_text
                
                # Parse specific dollar contribution per ad
                contrib_matches = re.findall(r'\$([0-9.]+)(?:\s*per\s*qualifying\s*unit)?\s*for\s*(ad_\d+)', question_text, re.IGNORECASE)
                contrib_dict = {ad_id: float(val) for val, ad_id in contrib_matches}
                
                # 3. Evaluate EVERY candidate ad
                valid_candidates = []
                
                for _, ad_row in ad_performance.iterrows():
                    ad_id = ad_row['ad_id']
                    cpa = ad_row['cpa']
                    
                    ad_spend = budget
                    ad_outcomes = 0
                    
                    if is_block:
                        try:
                            conn = sqlite3.connect(limits_db_path)
                            limits_df = pd.read_sql(f"SELECT * FROM ad_limits WHERE ad_id = '{ad_id}'", conn)
                            conn.close()
                            if not limits_df.empty:
                                block_budget = float(limits_df.iloc[0]['max_spend_usd'])
                                if block_budget > 0:
                                    ad_spend = block_budget
                                    if ad_row['total_spend'] > 0:
                                        ad_outcomes = math.floor((ad_spend / ad_row['total_spend']) * ad_row['total_outcomes'])
                            else:
                                continue
                        except:
                            continue
                    else:
                        if cpa > 0 and cpa != float('inf'):
                            ad_outcomes = math.floor(ad_spend / cpa)
                            
                    if ad_outcomes <= 0:
                        continue
                        
                    if ad_outcomes < min_outcomes:
                        continue 
                        
                    if not check_secondary_limit(ad_row['avg_secondary'], secondary_limit, row['secondary_operator']):
                        continue 
                        
                    # Calculate Score
                    ad_net_value = 0
                    is_profitable = True
                    
                    if objective == 'net_value':
                        contribution = contrib_dict.get(ad_id, float(row['outcome_value_usd']) if pd.notna(row['outcome_value_usd']) else 0.0)
                        incentive = float(row['incentive_cost_usd']) if pd.notna(row['incentive_cost_usd']) else 0.0
                        
                        total_cont = ad_outcomes * contribution
                        total_inc = ad_outcomes * incentive
                        ad_net_value = total_cont - total_inc - ad_spend
                        
                        if ad_net_value <= 0:
                            is_profitable = False
                            
                    if not is_profitable:
                        continue
                        
                    valid_candidates.append({
                        "ad_id": ad_id,
                        "spend": ad_spend,
                        "outcomes": ad_outcomes,
                        "cpa": cpa,
                        "secondary": ad_row['avg_secondary'],
                        "net_value": ad_net_value
                    })
                
                # 4. Make the Final Decision
                if valid_candidates:
                    if objective == 'net_value':
                        valid_candidates.sort(key=lambda x: x['net_value'], reverse=True)
                    else:
                        valid_candidates.sort(key=lambda x: x['cpa'])
                        
                    best = valid_candidates[0]
                    best_ad_id = best['ad_id']
                    total_spend = best['spend']
                    projected_outcomes = best['outcomes']
                    decision = "FUND"
                    
                    # VLM / LLM Integration
                    ad_row = campaign_ads[campaign_ads["ad_id"] == best_ad_id]
                    media_path = ad_row.iloc[0].get('media_path', '') if not ad_row.empty else ""
                    full_media_path = os.path.join(base_dir, "../dataset", media_path) if media_path else ""
                    
                    if full_media_path and os.path.exists(full_media_path):
                        print(f"  -> Analyzing creative for {best_ad_id}...")
                        visual_analysis = analyze_creative_media(full_media_path, row['question'])
                    
                    evidence_summary = f"Ad {best_ad_id} has CPA ${best['cpa']:.2f}, secondary rate {best['secondary']:.1f}%, projected outcomes {projected_outcomes}."
                    if objective == 'net_value':
                        evidence_summary += f" Net value is positive (${best['net_value']:.2f})."
                    
                    rationale = draft_rationale(evidence_summary, visual_analysis, row['question'])
                    
                else:
                    # Explain why we held
                    top_ad = ad_performance.sort_values('cpa').iloc[0]
                    if top_ad['total_outcomes'] == 0:
                        hold_reasons.append("Zero historical outcomes for available ads.")
                    else:
                        if not check_secondary_limit(top_ad['avg_secondary'], secondary_limit, row['secondary_operator']):
                            hold_reasons.append(f"Secondary metric ({top_ad['avg_secondary']:.1f}%) failed limit ({secondary_limit}%).")
                        if (budget / top_ad['cpa'] if top_ad['cpa'] > 0 else 0) < min_outcomes:
                            hold_reasons.append(f"Projected outcomes fall below minimum ({min_outcomes}).")
                        if objective == 'net_value':
                            hold_reasons.append("All candidates resulted in negative net value.")
                            
                    rationale = "HOLD: " + " ".join(hold_reasons)

        except Exception as e:
            print(f"  -> Error processing {case_id}: {e}")
            rationale = f"Agent error: {str(e)}"

        # --- FORMAT OUTPUT TO MATCH HACKERRANK EXACT SCHEMA ---
        
        # 1. allocations_json
        if decision == "FUND":
            allocations_json = json.dumps([{"ad_id": best_ad_id, "amount": total_spend}])
        else:
            allocations_json = "[]"
            
        # 2. unallocated_budget_usd
        unallocated_budget = float(row['budget_usd']) - total_spend
        
        # 3. decision_metrics_json
        metrics = {
            "objective": row.get('objective', 'cost_per_outcome'),
            "projected_outcomes": projected_outcomes
        }
        if decision == "HOLD":
            metrics["hold_reasons"] = hold_reasons
        decision_metrics_json = json.dumps(metrics)
        
        # 4. creative_recommendations_json
        if visual_analysis and visual_analysis != "No visual analysis performed." and "VLM Error" not in visual_analysis and "skipped" not in visual_analysis:
            creative_recs_json = json.dumps({"visual_analysis": visual_analysis[:300]}) # Truncate to keep CSV clean
        else:
            creative_recs_json = "null"
            
        # 5. comparisons_json (Null for now, set if needed later)
        comparisons_json = "null"
        
        # 6. evidence_refs_json
        evidence_refs_json = json.dumps(["delivery_report", "outcome_reports", "secondary_reports", "ads", "ad_limits"])

        # Append final row
        results.append({
            "case_id": case_id,
            "allocations_json": allocations_json,
            "unallocated_budget_usd": round(unallocated_budget, 2),
            "decision_metrics_json": decision_metrics_json,
            "creative_recommendations_json": creative_recs_json,
            "comparisons_json": comparisons_json,
            "evidence_refs_json": evidence_refs_json,
            "rationale": rationale
        })

        # Log trace for the transcript zip
        trace_entry = {
            "case_id": case_id,
            "decision": decision,
            "spend": total_spend,
            "rationale": rationale
        }
        with open(traces_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(trace_entry) + "\n")

    # Save to CSV with EXACT column order and strict LF formatting
    output_df = pd.DataFrame(results)
    
    required_cols = [
        "case_id", 
        "allocations_json", 
        "unallocated_budget_usd", 
        "decision_metrics_json", 
        "creative_recommendations_json", 
        "comparisons_json", 
        "evidence_refs_json", 
        "rationale"
    ]
    output_df = output_df[required_cols]
    
    output_df.to_csv(
        output_path, 
        index=False, 
        encoding='utf-8', 
        lineterminator='\n' 
    )
    
    print(f"\n✅ Agent complete! Processed {len(results)} cases.")
    print(f"✅ Saved to {output_path}")

if __name__ == "__main__":
    main()