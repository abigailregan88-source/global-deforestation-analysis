# -*- coding: utf-8 -*-
"""

Abby Regan, Julia Shall, Shu-Ya Sia

DS2001 - Global Deforestation Rates

"""

 

import pandas as pd
import matplotlib.pyplot as plt
import geopandas as gpd

def load_forest_data(filepath):
    df = pd.read_csv(filepath)
    forest_data = []
    for i in range(len(df)):
        row = df.loc[i]
        try:
            country = row['Country and Area']
            forest_2000 = float(row['Forest Area, 2000'])
            forest_2020 = float(row['Forest Area, 2020'])
            land_2020 = float(row['Total Land Area, 2020'])
            pct_change = ((forest_2020 - forest_2000) / land_2020) * 100
            forest_data.append([country, pct_change])
        except:
            continue
    return forest_data
 
def clean_deforestation_sheet(sheet):
    sheet = sheet[2:]
    cleaned = []
    for i in range(len(sheet)):
        row = sheet.iloc[i]
        try:
            year = int(row[5])
            outside = float(row[6])
            inside = float(row[7])
            cleaned.append([year, outside, inside])
        except:
            continue
    return cleaned

def average_deforestation_by_year(deforestation_data):
    years = {}
    for entry in deforestation_data:
        year = entry[0]
        outside = entry[1]
        inside = entry[2]
        if year not in years:
            years[year] = {'outside_total': 0, 'inside_total': 0, 'count': 0}
        years[year]['outside_total'] += outside
        years[year]['inside_total'] += inside
        years[year]['count'] += 1

    avg_years = []
    outside_means = []
    inside_means = []
 
    for y in sorted(years):
        avg_years.append(y)
        outside_means.append(years[y]['outside_total'] / years[y]['count'])
        inside_means.append(years[y]['inside_total'] / years[y]['count'])

    return avg_years, outside_means, inside_means

def plot_line_chart(years, outside, inside):
    plt.figure(figsize=(10, 6))
    plt.plot(years, outside, label='Outside Parks', color='orange')
    plt.plot(years, inside, label='Inside Parks', color='green')
    plt.title('Average Deforestation Rates (2001–2012)')
    plt.xlabel('Year')
    plt.ylabel('Rate')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()

def top_n_changes(data, n=10, gain=True):
    selected = []
    for row in data:
        if len(selected) < n:
            selected.append(row)
        else:
            index_to_replace = 0
            for i in range(1, n):
                if (gain and selected[i][1] < selected[index_to_replace][1]) or \
                   (not gain and selected[i][1] > selected[index_to_replace][1]):
                    index_to_replace = i
            if (gain and row[1] > selected[index_to_replace][1]) or \
               (not gain and row[1] < selected[index_to_replace][1]):
                selected[index_to_replace] = row
    return selected

def plot_bar_chart(data, title, color):
    countries = [row[0] for row in data]
    changes = [row[1] for row in data]
    plt.figure(figsize=(10, 6))
    plt.barh(countries, changes, color=color)
    plt.title(title)
    plt.xlabel('% Change in Forest Cover')
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.show()

def create_regional_heatmap(sheet, region_name, shapefile_path):
    df = sheet[2:]
    cleaned = pd.DataFrame()
    cleaned["country"] = df["Unnamed: 1"]
    cleaned["year"] = pd.to_numeric(df["Unnamed: 5"], errors="coerce")
    cleaned["outside_deforestation"] = pd.to_numeric(df["Unnamed: 6"], errors=\
                                                     "coerce")
    cleaned = cleaned.dropna()
    
    country_avg = {}

    for i in range(len(cleaned)):
        row = cleaned.iloc[i]
        country = row["country"]
        rate = row["outside_deforestation"]
        if country not in country_avg:
            country_avg[country] = {"total": 0, "count": 0}
        country_avg[country]["total"] += rate
        country_avg[country]["count"] += 1

    averages = []
    for country in country_avg:
        avg = country_avg[country]["total"] / country_avg[country]["count"]
        averages.append({"country": country, "avg_outside_deforestation": avg})
    avg_df = pd.DataFrame(averages)

    world = gpd.read_file(shapefile_path)
    world["geometry"] = world["geometry"].apply(lambda x: x)
    world = world.rename(columns={"NAME": "country"}) 
    
    merged = world.merge(avg_df, on="country", how="left")

    fig, ax = plt.subplots(figsize=(12, 6))
    merged.plot(column="avg_outside_deforestation", cmap="YlOrRd", legend=True,
                legend_kwds={'label': "Avg Outside Deforestation Rate"},
                edgecolor="black", ax=ax)
    ax.set_title(f"Avg Outside Deforestation Rate by Country ({region_name})")
    ax.axis("off")
    plt.tight_layout()
    plt.show()

def create_geopandas_heatmap(deforestation_csv_path):
    df = pd.read_csv(deforestation_csv_path, encoding="latin1", skiprows=2)
    df.columns = [
        "region", "country", "iso3", "wdpa_id", "park_name", "year",
        "outside_deforestation", "inside_deforestation", "col8", "col9", "col10"
    ]
    df = df[["country", "year", "outside_deforestation"]].dropna()
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df["outside_deforestation"] = pd.to_numeric(df["outside_deforestation"], \
                                                errors="coerce")
    country_avg = {}
    for i in range(len(df)):
        row = df.iloc[i]
        country = row["country"]
        rate = row["outside_deforestation"]
        if country not in country_avg:
            country_avg[country] = {"total": 0, "count": 0}
        country_avg[country]["total"] += rate
        country_avg[country]["count"] += 1

    averages = []
    for country in country_avg:
        avg = country_avg[country]["total"] / country_avg[country]["count"]
        averages.append({"country": country, "avg_outside_deforestation": avg})
    avg_df = pd.DataFrame(averages)

    world = gpd.read_file("ne_110m_admin_0_countries.zip")
    world["geometry"] = world["geometry"].apply(lambda x: x)
    world = world.rename(columns={"NAME": "country"})

    merged = world.merge(avg_df, on="country", how="left")

    fig, ax = plt.subplots(figsize=(12, 6))
    merged.plot(column="avg_outside_deforestation", cmap="YlOrRd", legend=True,
                legend_kwds={'label': "Avg Outside Deforestation Rate"},
                edgecolor="black", ax=ax)
    ax.set_title("Avg Outside Deforestation Rate by Country (Latin America & \
                 Caribbean)")
    ax.axis("off")
    plt.tight_layout()
    plt.show()

def main():
    forest_data = load_forest_data("global_forest_cover_1990-2020.csv")
    deforestation_excel = pd.read_excel("deforestation-1_0.xlsx", \
                                        sheet_name=None)
    shapefile_path = "ne_110m_admin_0_countries.zip"
 
    africa = clean_deforestation_sheet(deforestation_excel\
                                       ['Sub-Saharan Africa'])
    asia = clean_deforestation_sheet(deforestation_excel['Asia'])
    latam = clean_deforestation_sheet(deforestation_excel\
                                      ['Latin America and Caribbean '])
    all_deforestation = africa + asia + latam

    years, outside_means, inside_means = average_deforestation_by_year\
        (all_deforestation)
    plot_line_chart(years, outside_means, inside_means)

    top_loss = top_n_changes(forest_data, gain=False)
    plot_bar_chart(top_loss, 'Top 10 Countries with Greatest Forest Loss \
                   (2000–2020)', 'red')

    top_gain = top_n_changes(forest_data, gain=True)
    plot_bar_chart(top_gain, 'Top 10 Countries with Greatest Forest Gain \
                   (2000–2020)', 'darkgreen')

    # Generate regional heatmaps for Latin America, Asia, and Africa
    create_geopandas_heatmap("deforestation-LatinAmerica_Caribean.csv")
    create_regional_heatmap(deforestation_excel['Asia'], "Asia", shapefile_path)
    create_regional_heatmap(deforestation_excel['Sub-Saharan Africa'], \
                            "Sub-Saharan Africa", shapefile_path)

main()