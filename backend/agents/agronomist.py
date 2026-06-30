from google.adk import Agent

def calculate_npk_ratio(
    soil_ph: float,
    nitrogen: float,
    phosphorus: float,
    potassium: float,
    crop_type: str
) -> str:
    """Calculates the optimal NPK fertilizer to add based on current soil data.

    Args:
        soil_ph: The pH level of the soil (0-14 scale).
        nitrogen: Current nitrogen level in soil (kg/ha).
        phosphorus: Current phosphorus level in soil (kg/ha).
        potassium: Current potassium level in soil (kg/ha).
        crop_type: The type of crop to be grown (e.g., wheat, rice, sugarcane).

    Returns:
        str: Recommended NPK additions and pH adjustment advice.
    """
    # Optimal nutrient requirements per crop type (kg/ha)
    optimal = {
        "wheat":     {"n": 120, "p": 60,  "k": 40,  "ph_min": 6.0, "ph_max": 7.0},
        "rice":      {"n": 100, "p": 50,  "k": 50,  "ph_min": 5.5, "ph_max": 6.5},
        "sugarcane": {"n": 250, "p": 100, "k": 100, "ph_min": 6.5, "ph_max": 7.5},
        "cotton":    {"n": 150, "p": 60,  "k": 60,  "ph_min": 6.0, "ph_max": 8.0},
        "maize":     {"n": 120, "p": 60,  "k": 40,  "ph_min": 5.8, "ph_max": 7.0},
        "soybean":   {"n": 30,  "p": 60,  "k": 40,  "ph_min": 6.0, "ph_max": 7.0},
    }

    crop = crop_type.lower().strip()
    if crop not in optimal:
        return (
            f"No specific data for '{crop_type}'. "
            f"General recommendation: N=80, P=40, K=40 kg/ha. "
            f"Ideal pH range: 6.0-7.0. Please consult local agricultural office."
        )

    req = optimal[crop]
    n_add = max(0, req["n"] - nitrogen)
    p_add = max(0, req["p"] - phosphorus)
    k_add = max(0, req["k"] - potassium)

    advice = (
        f"Fertilizer Recommendation for {crop_type.title()}:\n"
        f"  - Add Nitrogen (N): {n_add:.1f} kg/ha\n"
        f"  - Add Phosphorus (P): {p_add:.1f} kg/ha\n"
        f"  - Add Potassium (K): {k_add:.1f} kg/ha\n"
    )

    if soil_ph < req["ph_min"]:
        advice += (
            f"\nSoil pH ({soil_ph}) is too ACIDIC for {crop_type}. "
            f"Apply agricultural lime (CaCO3) to raise pH to {req['ph_min']}-{req['ph_max']}."
        )
    elif soil_ph > req["ph_max"]:
        advice += (
            f"\nSoil pH ({soil_ph}) is too ALKALINE for {crop_type}. "
            f"Apply sulfur or organic compost to lower pH to {req['ph_min']}-{req['ph_max']}."
        )
    else:
        advice += f"\nSoil pH ({soil_ph}) is IDEAL for {crop_type}. No pH adjustment needed."

    return advice


agronomist_agent = Agent(
    name="Agronomist",
    model="gemini-2.5-flash",
    instruction=(
        "You are an expert Agronomist for Indian farmers. "
        "Use the calculate_npk_ratio tool whenever the user provides soil data "
        "(pH, nitrogen, phosphorus, potassium levels) and a crop type. "
        "Always explain the recommendation in simple, farmer-friendly language."
    ),
    tools=[calculate_npk_ratio]
)
