# -*- coding: utf-8 -*-
"""
@author: BSTEINHART, SLEVIN
"""

#%% load modules

import math
import pandas as pd 

#%% Model Inputs

### Baseline ED Flow

volume_baseline = 81_464 # excludes left before being seen
avg_ed_los = 311 # minutes

### Baseline Financial 

avg_revenue_per_visit = 1_698
operating_margin_rate = 0.058 ##  margin rate (e.g., 0.05 translates to 5 cents of margin (profit) for each dollar of revenue)

hospital_fixed_cost_portion = 0.7 ## proportion of initial hospital cost that is fixed
hospital_variable_cost_portion = 0.2 ## proportion of initial hospital cost that is variable, relating directly to patient care (e.g., supplies)
hospital_modifiable_cost_portion = 0.1 ## proportion of initial hospital cost that is modifiable (e.g., labor)

assert abs(hospital_fixed_cost_portion + hospital_variable_cost_portion + hospital_modifiable_cost_portion - 1.0) < 1e-6, \
    "Cost portions must sum to 1.0"

### Post-Intervention ED Flow Changes

percent_reduction_ed_los = 0.05 ## percent reduction in ED Length of stay (e.g., 0.05 -> ed los from 100 minutes pre to 95 minutes post)
percent_volume_change = 0.05 ## percent change in ED Length of stay (e.g., 0.05 ->   100k visits pre to 95k visits post)

#%% Model Output Baseline

###### Summary of Baseline Characteristics from Initial Inputs #####

### Baseline ED Flow
care_hours = volume_baseline * avg_ed_los / 60 # calculated from volume and average length of stay

### Baseline Financial
total_revenue_baseline = volume_baseline * avg_revenue_per_visit # average revenue multiplied by total volume
total_cost = total_revenue_baseline * (1 - operating_margin_rate) # total revenue multiplied by 1 minus margin rate
operating_margin_baseline = total_revenue_baseline - total_cost # total revenue minus total cost
hospital_fixed_cost = total_cost * hospital_fixed_cost_portion # total cost multiplied by fixed cost proportion
hospital_variable_cost = total_cost * hospital_variable_cost_portion # total cost multiplied by variable cost proportion
hospital_modifiable_cost = total_cost * hospital_modifiable_cost_portion # total cost multiplied by modifiable cost proportion


variable_cost_per_visit = hospital_variable_cost / volume_baseline # variable cost total divided by total volume
modifiable_cost_per_care_hour = hospital_modifiable_cost / care_hours # modifiable cost total divided by total care hours

#%% Model Output Post-Intervention

### Post-Intervention ED Flow
volume_post = math.ceil(volume_baseline * (1 + percent_volume_change)) # volume multiplied by 1 plus % change in volume
avg_ed_los_post = avg_ed_los * (1 - percent_reduction_ed_los) # average ed length of stay multiplied by 1 minus % reduction in ed los
care_hours_post = volume_post * avg_ed_los_post / 60 # calculated from volume and average length of stay

### Post-Intervention Financial
total_revenue_post = volume_post * avg_revenue_per_visit # average revenue multiplied by total volume

### Hospital Cost Perspective
fixed_cost_post = hospital_fixed_cost # fixed cost remains constant under the hospital perspective
variable_cost_post = volume_post * variable_cost_per_visit # volume multiplied by variable cost per visit
modifiable_cost_post = care_hours_post * modifiable_cost_per_care_hour # care hours multiplied by modifiable cost per care hour
total_cost_post_hospital = fixed_cost_post + variable_cost_post + modifiable_cost_post # fixed+ variable + modifiable

operating_margin_post_hospital = total_revenue_post - total_cost_post_hospital # total revenue minus total cost
operating_margin_difference_hospital = operating_margin_post_hospital - operating_margin_baseline # post margin minus pre margin
breakeven_per_visit_hospital = operating_margin_difference_hospital  / volume_post # margin difference divided by total post revenue for a breakeven point

### Public Policy Cost Perspective
total_cost_post_societal = total_revenue_post * (1 - operating_margin_rate) # total revenue multiplied by 1 minus margin rate
operating_margin_post_societal = total_revenue_post - total_cost_post_societal # total revenue minus total cost
operating_margin_difference_societal = operating_margin_post_societal  - operating_margin_baseline  # post margin minus pre margin
breakeven_per_visit_societal = operating_margin_difference_societal / volume_post # margin difference divided by total post revenue for a breakeven point

#%% Clean Table

def format_currency(x):
    return f"${x:,.0f}"

def format_number(x):
    return f"{x:,.2f}"

input_table = pd.DataFrame({
    "Model Inputs": [
        "Volume", 
        "Avg. ED Length of Stay (minutes)",
        "Avg. Revenue per Visit",
        "Operating Margin Rate",
        "Hospital Fixed Cost Portion",
        "Hospital Variable Cost Portion",
        "Hospital Modifiable Cost Portion",
        "% Reduction in ED LOS",
        "% Volume Change"
    ],
    "Value": [
        volume_baseline,
        avg_ed_los,
        avg_revenue_per_visit,
        operating_margin_rate,
        hospital_fixed_cost_portion,
        hospital_variable_cost_portion,
        hospital_modifiable_cost_portion,
        percent_reduction_ed_los,
        percent_volume_change
    ]
})

output_table = pd.DataFrame({
    "Model Output": [
        "Baseline Care Hours",
        "Baseline Revenue",
        "Baseline Cost",
        "Baseline Operating Margin",
        "Hospital Fixed Cost",
        "Hospital Variable Cost",
        "Hospital Variable Cost per Visit",
        "Hospital Modifiable Cost",
        "Modifiable Cost per Care Hour",
        "Post Volume",
        "Post Avg. ED LOS",
        "Post Care Hours",
        "Post Revenue",
        "Post Hospital Cost",
        "Post Fixed Cost",
        "Post Variable Cost",
        "Post Modifiable Cost",
        "Post Hospital Operating Margin",
        "Hospital Margin Difference",
        "Hospital Breakeven per Visit",
        "Post Public Policy Cost",
        "Post Public Policy Operating Margin",
        "Public Policy Margin Difference",
        "Public Policy Breakeven per Visit"
    ],
    "Value": [
        care_hours,
        total_revenue_baseline,
        total_cost,
        operating_margin_baseline,
        hospital_fixed_cost,
        hospital_variable_cost,
        variable_cost_per_visit,
        hospital_modifiable_cost,
        modifiable_cost_per_care_hour,
        volume_post,
        avg_ed_los_post,
        care_hours_post,
        total_revenue_post,
        total_cost_post_hospital,
        fixed_cost_post,
        variable_cost_post,
        modifiable_cost_post,
        operating_margin_post_hospital,
        operating_margin_difference_hospital,
        breakeven_per_visit_hospital,
        total_cost_post_societal,
        operating_margin_post_societal,
        operating_margin_difference_societal,
        breakeven_per_visit_societal
    ]
})

# Convert to object dtype before formatting
output_table["Value"] = output_table["Value"].astype(object)

# Format currency values
for row in output_table.index:
    if "Cost" in output_table.loc[row, "Model Output"] or "Revenue" in output_table.loc[row, "Model Output"] or "Margin" in output_table.loc[row, "Model Output"]:
        output_table.loc[row, "Value"] = format_currency(output_table.loc[row, "Value"])
    elif "Hours" in output_table.loc[row, "Model Output"]:
        output_table.loc[row, "Value"] = format_number(output_table.loc[row, "Value"])
    else:
        output_table.loc[row, "Value"] = format_number(output_table.loc[row, "Value"])
# Define section breaks
baseline_label = pd.DataFrame([{
    "Model Output": "Derived Baseline Output",
    "Value": ""
}])

post_label = pd.DataFrame([{
    "Model Output": "Post-Intervention Results",
    "Value": ""
}])

hospital_section_label = pd.DataFrame([{
    "Model Output": "Hospital Perspective",
    "Value": ""
}])

societal_section_label = pd.DataFrame([{
    "Model Output": "Public Policy Perspective",
    "Value": ""
}])

# Find insertion indices
baseline_idx = output_table[output_table["Model Output"] == "Baseline Care Hours"].index[0]
post_idx = output_table[output_table["Model Output"] == "Post Volume"].index[0]
hospital_idx = output_table[output_table["Model Output"] == "Post Hospital Cost"].index[0]
societal_idx = output_table[output_table["Model Output"] == "Post Public Policy Cost"].index[0]

# Insert labeled section headers
output_table = pd.concat([
    output_table.iloc[:baseline_idx],
    baseline_label,
    output_table.iloc[baseline_idx:post_idx],
    post_label,
    output_table.iloc[post_idx:hospital_idx],
    hospital_section_label,
    output_table.iloc[hospital_idx:societal_idx],
    societal_section_label,
    output_table.iloc[societal_idx:]
], ignore_index=True)

# Display both
print("\n--- Model Inputs ---")
print(input_table.to_string(index=False))

print("\n--- Model Output ---")
print(output_table.to_string(index=False))
