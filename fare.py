"""
fare.py  -  Member 3: Fare Calculation & Budget Validation

Calculates trip fare from total road distance (meters) using a base fare
and a per-kilometer rate, then checks whether the fare fits the user's budget.
"""

DEFAULT_BASE_FARE_EGP = 5.0
DEFAULT_PER_KM_RATE_EGP = 2.5


def calculate_fare(
    distance_m,
    base_fare=DEFAULT_BASE_FARE_EGP,
    per_km_rate=DEFAULT_PER_KM_RATE_EGP,
):
    """
    Calculate total fare in EGP from path distance in meters.

    Returns None if distance_m is None (no valid path).
    """
    if distance_m is None:
        return None
    distance_km = distance_m / 1000.0
    fare = base_fare + (distance_km * per_km_rate)
    return round(fare, 2)


def check_budget(fare, budget):
    """
    Check if the calculated fare is within the user's available budget.

    Returns a dict with:
        allowed    : bool
        status     : 'مسموح' or 'غير مسموح' (or 'غير متاح' if fare is None)
        fare       : float or None
        budget     : float
        difference : float (budget - fare, positive means remaining, negative means deficit)
    """
    if fare is None:
        return {
            "allowed": False,
            "status": "غير متاح",
            "fare": None,
            "budget": float(budget),
            "difference": None,
        }

    budget_val = float(budget)
    diff = round(budget_val - fare, 2)
    allowed = fare <= budget_val
    return {
        "allowed": allowed,
        "status": "مسموح" if allowed else "غير مسموح",
        "fare": fare,
        "budget": budget_val,
        "difference": diff,
    }


def evaluate_trip_fare(
    distance_m,
    budget,
    base_fare=DEFAULT_BASE_FARE_EGP,
    per_km_rate=DEFAULT_PER_KM_RATE_EGP,
):
    """Convenience helper combining fare calculation and budget validation."""
    fare = calculate_fare(distance_m, base_fare=base_fare, per_km_rate=per_km_rate)
    return check_budget(fare, budget)


if __name__ == "__main__":
    sample_distances_m = [1800, 4250, 7500]
    sample_budget = 15.0
    for d in sample_distances_m:
        res = evaluate_trip_fare(d, sample_budget)
        print(
            f"Distance: {d} m ({d/1000:.2f} km) -> "
            f"Fare: {res['fare']} EGP | Budget: {res['budget']} EGP | "
            f"Status: {res['status']} (diff: {res['difference']:+.2f} EGP)"
        )
