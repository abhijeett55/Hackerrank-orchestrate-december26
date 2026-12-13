import math

def calculate_cost_per_outcome(spend, outcomes):
    return spend / outcomes if outcomes > 0 else float('inf')

def check_secondary_limit(rate, limit, operator="<="):
    if operator == "<=":
        return rate <= limit
    elif operator == ">=":
        return rate >= limit
    return False

def calculate_net_value(outcomes, contribution, incentive, spend):
    # Gross - Incentives - Cost
    return (outcomes * contribution) - (outcomes * incentive) - spend