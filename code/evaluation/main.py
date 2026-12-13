import pandas as pd
import os

def run_evaluation(output_csv_path, input_csv_path, output_md_path):
    print("Running Evaluation...")
    
    try:
        # 1. Load the Agent's Output
        df_out = pd.read_csv(output_csv_path)
        
        # 2. Load the Original Requests (to get the budgets)
        df_in = pd.read_csv(input_csv_path)
        
    except FileNotFoundError as e:
        print(f"Error: Could not find file. {e}")
        return

    # 3. Merge them together so we can compare spend vs budget
    df = pd.merge(df_out, df_in[['case_id', 'budget_usd']], on='case_id', how='left')

    # --- VALIDATION CHECKS ---
    
    # Check 1: Schema Check (Update these columns based on problem_statement.md)
    required_columns = ['case_id', 'decision', 'spend', 'allocation', 'rationale'] 
    missing_cols = [col for col in required_columns if col not in df.columns]
    
    # Check 2: Budget Checks
    # Look for rows where spend is greater than the allowed budget
    overspend_df = df[df['spend'] > df['budget_usd']]
    
    # Check 3: Missing Cases
    missing_cases = set(df_in['case_id']) - set(df_out['case_id'])
    
    # --- GENERATE MARKDOWN REPORT ---
    with open(output_md_path, 'w', encoding='utf-8') as f:
        f.write("# Evaluation Report\n\n")
        
        f.write("## Schema Validation\n")
        if missing_cols:
            f.write(f"❌ Missing required columns in output.csv: {missing_cols}\n")
        else:
            f.write("✅ All required columns present.\n")
            
        f.write("\n## Completeness\n")
        if missing_cases:
            f.write(f"❌ Missing predictions for {len(missing_cases)} cases: {list(missing_cases)}\n")
        else:
            f.write("✅ All cases from input were processed.\n")
            
        f.write("\n## Budget Compliance\n")
        if not overspend_df.empty:
            f.write("❌ Overspend detected in the following cases:\n")
            for _, row in overspend_df.iterrows():
                f.write(f"  - {row['case_id']}: Spent ${row['spend']} / Budget ${row['budget_usd']}\n")
        else:
            f.write("✅ All cases stayed within budget.\n")
            
    print(f"Evaluation complete. Report saved to {output_md_path}")

if __name__ == "__main__":
    output_csv = "../../output.csv"
    input_csv = "../../dataset/marketing_requests.csv"
    output_md = "evaluation.md"
    
    run_evaluation(output_csv, input_csv, output_md)