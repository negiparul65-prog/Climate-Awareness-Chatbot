import streamlit as st


st.set_page_config(
    page_title="Carbon Footprint Calculator",
    page_icon=":bar_chart:",
    layout="wide",
)


EMISSION_FACTORS = {
    "electricity": 0.82,
    "petrol_car": 0.192,
    "diesel_car": 0.171,
    "bus": 0.089,
    "train": 0.041,
    "flight": 0.255,
    "vegetarian_diet_monthly": 120,
    "mixed_diet_monthly": 180,
    "high_meat_diet_monthly": 260,
}


def get_diet_emissions(diet_type: str) -> float:
    diet_map = {
        "Vegetarian": EMISSION_FACTORS["vegetarian_diet_monthly"],
        "Mixed diet": EMISSION_FACTORS["mixed_diet_monthly"],
        "High meat diet": EMISSION_FACTORS["high_meat_diet_monthly"],
    }
    return diet_map[diet_type]


def build_recommendations(
    total_emissions: float,
    electricity_kwh: float,
    car_km: float,
    flight_km: float,
) -> list[str]:
    recommendations = []

    if electricity_kwh > 150:
        recommendations.append("Reduce electricity use by switching to LED lights and turning off unused devices.")

    if car_km > 200:
        recommendations.append("Use public transport, carpooling, cycling, or walking for short trips.")

    if flight_km > 0:
        recommendations.append("Limit short flights where possible and choose trains for regional travel.")

    if total_emissions > 500:
        recommendations.append("Set a monthly reduction goal and track your highest-emission activity first.")

    if not recommendations:
        recommendations.append("Your estimated footprint is moderate. Keep using low-carbon choices consistently.")

    recommendations.append("Support climate action by saving energy, reducing waste, and choosing sustainable products.")
    return recommendations


st.title("Carbon Footprint Calculator")
st.write(
    "Estimate your approximate monthly carbon footprint and receive practical sustainability recommendations."
)

st.info(
    "These calculations use approximate emission factors for educational purposes. "
    "Actual values may vary by country, energy source, vehicle type, and lifestyle."
)

with st.form("carbon_calculator_form"):
    st.subheader("Monthly Activity Inputs")

    col1, col2 = st.columns(2)

    with col1:
        electricity_kwh = st.number_input(
            "Electricity usage per month (kWh)",
            min_value=0.0,
            value=120.0,
            step=10.0,
        )

        transport_mode = st.selectbox(
            "Main transport mode",
            ["Petrol car", "Diesel car", "Bus", "Train"],
        )

        transport_km = st.number_input(
            "Monthly transport distance (km)",
            min_value=0.0,
            value=250.0,
            step=10.0,
        )

    with col2:
        flight_km = st.number_input(
            "Monthly flight distance (km)",
            min_value=0.0,
            value=0.0,
            step=100.0,
        )

        diet_type = st.selectbox(
            "Diet type",
            ["Vegetarian", "Mixed diet", "High meat diet"],
        )

        household_size = st.number_input(
            "Household size",
            min_value=1,
            value=1,
            step=1,
        )

    submitted = st.form_submit_button("Calculate footprint", use_container_width=True)


if submitted:
    transport_factor_key = {
        "Petrol car": "petrol_car",
        "Diesel car": "diesel_car",
        "Bus": "bus",
        "Train": "train",
    }[transport_mode]

    electricity_emissions = electricity_kwh * EMISSION_FACTORS["electricity"] / household_size
    transport_emissions = transport_km * EMISSION_FACTORS[transport_factor_key]
    flight_emissions = flight_km * EMISSION_FACTORS["flight"]
    diet_emissions = get_diet_emissions(diet_type)

    total_emissions = electricity_emissions + transport_emissions + flight_emissions + diet_emissions

    st.divider()
    st.subheader("Estimated Monthly Footprint")

    metric_col1, metric_col2, metric_col3 = st.columns(3)
    metric_col1.metric("Total emissions", f"{total_emissions:.1f} kg CO2e")
    metric_col2.metric("Yearly estimate", f"{total_emissions * 12:.1f} kg CO2e")
    metric_col3.metric("Main transport", transport_mode)

    st.subheader("Breakdown")
    breakdown = {
        "Electricity": electricity_emissions,
        "Transport": transport_emissions,
        "Flights": flight_emissions,
        "Diet": diet_emissions,
    }
    st.bar_chart(breakdown)

    st.subheader("Sustainability Recommendations")
    for recommendation in build_recommendations(
        total_emissions=total_emissions,
        electricity_kwh=electricity_kwh,
        car_km=transport_km if "car" in transport_mode.lower() else 0,
        flight_km=flight_km,
    ):
        st.success(recommendation)
else:
    st.caption("Fill in the form and select Calculate footprint to see your estimate.")
