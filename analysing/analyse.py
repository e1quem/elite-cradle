from matplotlib.ticker import MaxNLocator
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import statsmodels.api as sm
from statsmodels.stats.diagnostic import het_breuschpagan
from pathlib import Path
import geopandas as gpd
import pandas as pd
import numpy as np
import warnings
import sys
import os

warnings.filterwarnings('ignore')
base_path = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(base_path))
from utils import CATEGORY_COLORS

##### 1. DATA SOURCES #####

df = pd.read_csv(base_path / "scraping/merging/out/merged_clean.csv", sep=None, engine='python')

# Demographic and economic sources
df_city   = pd.read_csv(base_path / "analysing/processed/analysis_city.csv",       sep=None, engine='python')
df_dept   = pd.read_csv(base_path / "analysing/processed/analysis_department.csv", sep=None, engine='python')
df_region = pd.read_csv(base_path / "analysing/processed/analysis_region.csv",     sep=None, engine='python')


# Creating df_city_merged : summing all Paris personalities in the Paris line
paris_mask = df_city['pob'].str.match(r'^Paris \d+', na=False)
count_cols = ['global', 'politics', 'scholar', 'parliament', 'executive', 'minister', 'president', 'senat']
paris_arr_sum = df_city[paris_mask][count_cols].sum()
df_city_merged = df_city[~paris_mask].copy()
paris_idx = df_city_merged[df_city_merged['pob'] == 'Paris'].index
df_city_merged.loc[paris_idx, count_cols] += paris_arr_sum.values


df_arr = df_city[paris_mask].copy()

##### 2. VARIABLES #####

# Groups on which we iterate
GROUPS = ['global', 'politics', 'scholar', 'executive']


# BAR CHARTS
POLITICS_STACKS = ['parliament', 'senat', 'minister', 'president']
GLOBAL_STACKS = ['parliament', 'senat', 'minister', 'executive', 'scholar', 'president']
OUTPUT_DIR = base_path / "analysing/out"
REG_OUTPUT_DIR = os.path.join(OUTPUT_DIR, "regressions")
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'Arial']


# BUBBLE MAPS
MAP_CACHE = os.path.join(OUTPUT_DIR, "france_regions.geojson")
GROUP_COLORS = {"Global": "#e78114", "Political": "#92a0c5", "Collège de France": "#df3c3a", "Executives": "#eb6036"}
SCALE = 1.2 
MAX_BUBBLE_SIZE = 2000 
GLOBAL_MAX_POP = df.groupby(['lat', 'lon']).size().max()


# CHOROPLETH MAPS
GEO_URLS = {
    'region': "https://raw.githubusercontent.com/gregoiredavid/france-geojson/master/regions.geojson",
    'department': "https://raw.githubusercontent.com/gregoiredavid/france-geojson/master/departements.geojson",
    'city': "https://raw.githubusercontent.com/gregoiredavid/france-geojson/master/communes.geojson",
    'arrondissements': "https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/arrondissements/exports/geojson"}


# Regression variables
VAR_REGION = ['demo_index', 'TCRD_secondary_10k', 'manager_share']
VAR_DEPT = ['demo_index', 'assets_revenue_share', 'prepa_rate_10k', 'poverty_rate']
VAR_CITY = ['demo_index', 'all_HS_count', 'prepa_schools_100k', 'education_schools_100k']
VAR_ARR = ['demo_index', 'unemployment_revenue_share']

LABEL_DEPARTMENTS = [
    'Paris', 'Nord', 'Hauts-de-Seine', 'Moselle', 'Pas-de-Calais',
    'Allier', 'Doubs', 'Calvados', 'Tarn', 'Lot-et-Garonne',
    'Corse-du-Sud', 'Haute-Saône', 'Territoire de Belfort',
    'Hautes-Alpes', 'Aube', 'Ardèche', 'Orne', 'Lozère', 'Jura',
    'Alpes-de-Haute-Provence', 'Seine-Saint-Denis'
]

LABEL_CITIES = [
    'Paris', 'Marseille', 'Lyon', 'Neuilly-sur-Seine',
    'Boulogne-Billancourt', 'Châtillon-sur-Marne', 'La Tronche',
    'Saint-Mandé', 'Suresnes', 'Chambéry', 'Belfort', 'Bordeaux',
    'Lille', 'Nice', 'Toulouse', 'Le Havre', 'Villeurbanne',
    'Levallois-Perret', 'Colombes', 'Saint-Ouen-sur-Seine',
    'Paris 2', 'Paris 3', 'Paris 5', 'Paris 11', 'Paris 16', 'Paris 18', 'Paris 19', 'Paris 20',
    'Paris 8', 'Paris 7', 'Paris 6'
]



##### 3. FUNCTIONS #####

# Rankings and concentration
def print_ranking(df, id_col, level_name, groups, top_n=10, show_bottom = False):
    print(f"\n  \033[1mRANKING — {level_name.upper()}\033[0m")
    for g in groups:
        if g not in df.columns:
            continue
        sorted_df = df[[id_col, g]].dropna().sort_values(g, ascending=False)
        total = sorted_df[g].sum()
        print(f"\n  \033[1m{g}\033[0m : {int(total)}")
        for i, (_, row) in enumerate(sorted_df.head(top_n).iterrows(), 1):
            pct = row[g] / total * 100 if total > 0 else 0
            print(f"  {i:<5} {str(row[id_col]):<35} {int(row[g]):>6}  {pct:>7.1f}%")
        if show_bottom:
            print(f"  ...")
            bottom_df = sorted_df.tail(top_n)
            total_rows = len(sorted_df)
            for i, (_, row) in enumerate(bottom_df.iterrows(), 1):
                rank = total_rows - top_n + i
                pct = row[g] / total * 100 if total > 0 else 0
                print(f"  {rank:<5} {str(row[id_col]):<35} {int(row[g]):>6}  {pct:>7.1f}%")


def print_concentration(df, id_col, level_name, groups):
    print(f"\n  \033[1mCONCENTRATION — {level_name.upper()}\033[0m")
    for g in groups:
        if g not in df.columns:
            continue
        s = df[g].dropna().sort_values(ascending=False)
        total = s.sum()
        if total == 0:
            continue
        top1_pct  = s.iloc[0] / total * 100 if len(s) >= 1 else 0
        top3_pct  = s.iloc[:3].sum() / total * 100 if len(s) >= 3 else 0
        top5_pct  = s.iloc[:5].sum() / total * 100 if len(s) >= 5 else 0
        top10_pct = s.iloc[:10].sum() / total * 100 if len(s) >= 10 else 0

        print(f"\n  \033[1m{g}\033[0m  total={int(total)}, n entities={len(s)}")
        print(f"    Top 3  : {top3_pct:.1f}%")
        print(f"    Top 5  : {top5_pct:.1f}%")
        print(f"    Top 10 : {top10_pct:.1f}%")


def apply_d3_style(ax):
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.tick_params(axis='both', which='major', labelsize=9, colors='#444444')
    ax.tick_params(axis='x', labelsize=10)
    for label in ax.get_xticklabels():
        label.set_fontfamily('Arial')
        label.set_fontweight('normal') # label rankings


# Simple bar chart for scholar and executive
def plot_simple_bar(ax, df, id_col, group):
    top_df = df.dropna(subset=[group]).sort_values(group, ascending=False).head(10)
    x_labels = top_df[id_col].astype(str).tolist()
    
    # on limite les labels à 15 caractères
    x_labels = [label if len(label) <= 13 else f"{label[:12]}…" for label in x_labels]
    y_values = top_df[group].values
    x_pos = np.arange(len(x_labels))
    ax.bar(x_pos, y_values, color=CATEGORY_COLORS.get(group, 'steelblue'), width=0.95)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(x_labels, rotation=45, ha='right')
    ax.set_xlim(-0.5, len(x_labels) - 0.5)
    
    apply_d3_style(ax)


# Stacked bar chart for global and political since we need to display multiple categories at once
def plot_stacked_bar(ax, df, id_col, group_total, stack_cols):
    top_df = df.dropna(subset=[group_total]).sort_values(group_total, ascending=False).head(10)
    x_labels = top_df[id_col].astype(str).tolist()
    # on limite les labels à 15 caractères
    x_labels = [label if len(label) <= 15 else f"{label[:14]}…" for label in x_labels]
    x_pos = np.arange(len(x_labels))

    valid_cols = [c for c in stack_cols if c in df.columns]
    if not valid_cols:
        ax.bar(x_pos, top_df[group_total].values, color='#abdda4', width=0.95)
    else:
        bottom = np.zeros(len(top_df))
        for i, col in enumerate(valid_cols):
            values = top_df[col].fillna(0).values
            ax.bar(
                x_pos,
                values,
                bottom=bottom,
                label=col.capitalize(),
                color=CATEGORY_COLORS.get(col, '#999999'),
                width=0.95,
            )
            bottom += values

    ax.set_xticks(x_pos)
    ax.set_xticklabels(x_labels, rotation=45, ha='right')
    ax.set_xlim(-0.5, len(x_labels) - 0.5)
    apply_d3_style(ax)


def export_level_charts(levels):
    nrows = len(levels)
    fig, axes = plt.subplots(nrows, 4, figsize=(18, 3 * nrows), squeeze=False)
    fig.suptitle(
        "Figure 1: Rankings of personalities count by geographical scale",
        fontsize=26,
        fontweight='bold',
        fontfamily='Arial',
        x=0.012,
        ha='left',
        y=0.985,
    )
    row_labels = []
    scale_labels = {
        "Region": "A. Regional scale",
        "Department": "B. Departmental scale",
        "City": "C. City scale",
        "City_Merged": "D. City scale (merged)",
        "Arrondissements": "E. Arrondissement scale",
    }

    for row, (df, id_col, level_name) in enumerate(levels):
        display_name = level_name.replace('_', ' ')
        plot_stacked_bar(axes[row, 0], df, id_col, 'global', GLOBAL_STACKS)
        plot_stacked_bar(axes[row, 1], df, id_col, 'politics', POLITICS_STACKS)
        plot_simple_bar(axes[row, 2], df, id_col, 'scholar')
        plot_simple_bar(axes[row, 3], df, id_col, 'executive')
        row_labels.append(f"{scale_labels.get(level_name, display_name)} (n={len(df):,})")

    fig.tight_layout(rect=[0, 0, 1, 0.94], h_pad=5.0)
    top_header_y = axes[0, 0].get_position().y1 + 0.037
    top_gap = 0.018
    for ax in axes.flat:
        pos = ax.get_position()
        ax.set_position([pos.x0, pos.y0 - top_gap, pos.width, pos.height])

    # Laisse de la place pour les en-têtes de la ligne E
    for ax in axes[-1]:
        pos = ax.get_position()
        ax.set_position([pos.x0, pos.y0, pos.width, pos.height - 0.018])

    handles, legend_labels = axes[0, 0].get_legend_handles_labels() # gestion de la légende
    fig.legend(
        handles, legend_labels,
        loc='upper right',
        bbox_to_anchor=(0.995, 0.945 - top_gap),
        ncol=len(legend_labels),
        frameon=False,
        handlelength = 0.8, # largeur des rectangles
        handletextpad = 0.3, # écart entre le rectangle et le texte
        columnspacing = 1.2, # écart entre les colonnes de la légende
        prop={'family': 'Arial', 'size': 16, 'weight': 'normal'},
    )

    columns = [
        ('global', 'Global'),
        ('politics', 'Political'),
        ('scholar', 'Scholars'),
        ('executive', 'Executives'),
    ]

    def add_column_headers(df, row, y):
        for col, (key, title) in enumerate(columns):
            pos = axes[row, col].get_position()
            fig.text(
                (pos.x0 + pos.x1) / 2, y,
                f"{title} (n = {int(df[key].sum())})",
                ha='center', va='bottom', fontsize=16, color='#222222',
            )

    for row, label in enumerate(row_labels):
        y = axes[row, 0].get_position().y1 + 0.013
        fig.text(
            0.012, y, label,
            ha='left', va='bottom',
            fontsize=20, fontweight='bold', fontfamily='Arial', color='#222222',
        )
        if row == 0:
            add_column_headers(levels[0][0], row, top_header_y)
        if row == len(levels) - 1:
            add_column_headers(levels[-1][0], row, y + 0.024)

    filename = os.path.join(OUTPUT_DIR, "rankings.svg")
    fig.savefig(filename, format='svg', bbox_inches='tight', transparent=False, facecolor='white')
    plt.close(fig)


# Bubble map
def get_metropolitan_france():
    if not os.path.exists(MAP_CACHE):
        import requests
        url = "https://raw.githubusercontent.com/gregoiredavid/france-geojson/master/regions.geojson"
        r = requests.get(url)
        with open(MAP_CACHE, 'wb') as f: f.write(r.content)
    france = gpd.read_file(MAP_CACHE)
    # Need to figure out a clean render of DOMs (without Mayotte, not included in INSEE data)
    france = france[~france['nom'].isin(['Guadeloupe', 'Martinique', 'Guyane', 'La Réunion'])]
    return france


def prepare_bubble_data(df_subset):
    bubbles = df_subset.groupby(['lat', 'lon']).size().reset_index(name='population')
    # Filtering coordinates
    bubbles = bubbles[(bubbles['lon'] > -5.5) & (bubbles['lon'] < 10) & (bubbles['lat'] > 41) & (bubbles['lat'] < 52)]
    gdf = gpd.GeoDataFrame(bubbles, geometry=gpd.points_from_xy(bubbles.lon, bubbles.lat))
    return gdf.sort_values('population', ascending=False)


# CHOROPLETH MAP
def export_choropleths(df_data, id_col, level_name, geo_url):
    print(f"Generating choropleth map: {level_name}...")

    # Cache
    local_filename = os.path.join(OUTPUT_DIR, f"cache_{level_name.lower()}.geojson")

    if os.path.exists(local_filename):
        print(f"  Using cached file: {local_filename}")
        gdf_geo = gpd.read_file(local_filename)
    else:
        print(f"  Downloading from: {geo_url}")
        try:
            gdf_geo = gpd.read_file(geo_url)
            gdf_geo.to_file(local_filename, driver='GeoJSON')
        except Exception as e:
            print(f"  Error downloading: {e}")
            return
    
    # Adaptative size
    h = 5 if level_name == 'Arrondissements' else 7
    fig, axes = plt.subplots(1, 4, figsize=(18, h), facecolor='white')

    #gdf_geo = gpd.read_file(geo_url)
    
    if level_name == 'Region':
        geo_key = 'nom'
    elif level_name == 'Department':
        geo_key = 'code'
        gdf_geo['code'] = gdf_geo['code'].astype(str).str.zfill(2)
        df_data[id_col] = df_data[id_col].astype(str).str.zfill(2)
    elif level_name == 'City':
        geo_key = 'nom'
        if 'code' in gdf_geo.columns:
            gdf_geo = gdf_geo[~gdf_geo['code'].str.startswith('97', na=False)]
    elif level_name == 'Arrondissements':
        if 'c_ar' in gdf_geo.columns:
            gdf_geo['match_key'] = gdf_geo['c_ar'].apply(lambda x: f"Paris {str(x)[-2:]}")
        elif 'l_ar' in gdf_geo.columns:
            gdf_geo['match_key'] = gdf_geo['l_ar'].str.extract(r'(\d+)').astype(str).str.zfill(2).apply(lambda x: f"Paris {x}")
        geo_key = 'match_key'

    gdf_merged = gdf_geo.merge(df_data, left_on=geo_key, right_on=id_col, how='left')
    
    groups = [
        ('global', 'Global', '#e78114'),
        ('politics', 'Political', '#92a0c5'),
        ('scholar', 'Collège de France', '#df3c3a'),
        ('executive', 'Executives', '#eb6036')]
    
    for i, (col, title, base_color) in enumerate(groups):
        ax = axes[i]
        gdf_merged[col] = gdf_merged[col].fillna(0)

        render_col = f"{col}_log"
        # Log scale, otherwise Paris is too intense
        gdf_merged[render_col] = np.log1p(gdf_merged[col])
        cmap = mcolors.LinearSegmentedColormap.from_list("custom", ["#eeeeee", base_color])
        gdf_merged.plot(column=render_col, cmap=cmap, linewidth=0.1 if level_name == 'City' else 0.6, edgecolor='white',ax=ax)
        
        # Arrondissements zoom
        if level_name == 'Arrondissements':
                ax.set_xlim(2.22, 2.47)
                ax.set_ylim(48.81, 48.91)
        
        ax.axis('off')
        if level_name in ('Region', 'Arrondissements'):
            ax.set_anchor('N')
        #total_n = int(df_data[col].sum())
        #ax.set_title(f"{title} (n = {total_n})", loc='left', x=0.06, fontsize=12, fontweight='bold', color='#222222')

    section_title = {
        'Region': 'B. Regional choropleth',
        'Arrondissements': 'C. Parisian arrondissement choropleth',
    }.get(level_name)
    if section_title:
        fig.suptitle(
            section_title,
            fontsize=20,
            fontweight='bold',
            fontfamily='Arial',
            x=0.012,
            ha='left',
            y=0.985,
        )
        plt.tight_layout(rect=[0, 0.03, 1, 1])
        if level_name == 'Region':
            for ax in axes:
                pos = ax.get_position()
                width = pos.width * 1.15
                height = pos.height * 1.15
                ax.set_position([
                    pos.x0 - (width - pos.width) / 2,
                    pos.y1 - height,
                    width,
                    height,
                ])
    else:
        fig.suptitle(f"Choropleth Maps by {level_name}", fontsize=14, fontname='Arial', y=0.96)
        plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    
    filename = os.path.join(OUTPUT_DIR, f"choropleth_{level_name.lower()}.png")
    plt.savefig(filename, dpi=600, bbox_inches='tight')
    plt.close()


def run_regressions(df, id_col, level_name, groups, eco_vars, model_type='ols'):
    print(f"\n\033[1m  REGRESSIONS — {level_name.upper()}\033[0m")
    os.makedirs(REG_OUTPUT_DIR, exist_ok=True)
    for g in groups:
        if g not in df.columns:
            continue

        y_raw = pd.to_numeric(df[g], errors='coerce')
        available_eco = [v for v in eco_vars if v in df.columns]

        # Multivariate regression
        if len(available_eco) >= 2:
            eco_df = df[available_eco].apply(pd.to_numeric, errors='coerce')
            eco_df = np.log1p(eco_df)
            y = np.log(y_raw) if model_type == 'ols' else y_raw
            mask = y.notna() & np.isfinite(y) & eco_df.notna().all(axis=1)
            if mask.sum() >= len(available_eco) + 1:
                X = sm.add_constant(eco_df[mask])
                if model_type == 'nb2':
                    with warnings.catch_warnings():
                        warnings.simplefilter('ignore')
                        glm = sm.GLM(
                            y[mask],
                            X,
                            family=sm.families.NegativeBinomial(alpha=0.5),
                        ).fit(maxiter=100)
                        model = sm.NegativeBinomial(y[mask], X).fit(
                            start_params=np.r_[np.asarray(glm.params), 0.5],
                            method='bfgs',
                            maxiter=500,
                            disp=0,
                        )
                    label = (
                        f"NB2: {g} ~ "
                        + " + ".join([f"log1p({v})" for v in available_eco])
                    )
                elif model_type == 'ols':
                    model = sm.OLS(y[mask], X).fit()
                    label = (
                        f"log({g}) ~ "
                        + " + ".join([f"log1p({v})" for v in available_eco])
                    )
                else:
                    raise ValueError(f"Unknown model_type: {model_type}")

                summary_text = (
                    model.summary().tables[0].as_text()
                    + "\n"
                    + model.summary().tables[1].as_text()
                )
                summary_text = "\n".join(
                    line for line in summary_text.splitlines()
                    if not line.lstrip().startswith(("Date:", "Time:"))
                )
                if model_type == 'ols':
                    bp_lm, bp_p, _, _ = het_breuschpagan(model.resid, model.model.exog)
                    summary_text += (
                        "\n\nBreusch-Pagan heteroscedasticity test\n"
                        f"LM statistic: {bp_lm:.4f}\n"
                        f"p-value: {bp_p:.4g}"
                    )
                print(f"\n  \033[1m{level_name} - Multivariate: {label}  (n={mask.sum()})\033[0m")
                print(summary_text)

                # Save
                summary_path = os.path.join(REG_OUTPUT_DIR, f"summary_{level_name}_{g}.txt")
                with open(summary_path, 'w') as f:
                    f.write(summary_text)
                
                # Residuals, expected VS observed
                if model_type == 'nb2':
                    n_observed = y_raw[mask].to_numpy()
                    n_expected = np.asarray(model.predict(X))
                    resid_log = np.log1p(n_observed) - np.log1p(n_expected)
                else:
                    log_fitted = model.predict(X)
                    n_observed = np.exp(y[mask])
                    n_expected = np.exp(log_fitted)
                    resid_log = model.resid

                res_df = pd.DataFrame({
                    'id': df.loc[mask, id_col],
                    'obs': n_observed,
                    'exp': n_expected,
                    'resid_log': resid_log})

                print(f"\n  \033[1m{level_name} - {label} (n={mask.sum()})\033[0m")

                print(f"\n  \033[1mOverperformers ({g}):\033[0m")
                over = res_df.sort_values('resid_log', ascending=False).head(5)
                for _, row in over.iterrows():
                    diff_abs = row['obs'] - row['exp']
                    diff_pct = (diff_abs / row['exp'] * 100) if row['exp'] > 0 else 0
                    print(f"    {str(row['id']):<25}  Expected: {row['exp']:>2.1f}     Observed: {int(row['obs']):>2}     Diff: {diff_abs:>+2.1f} ({diff_pct:>+2.1f}%)")

                print(f"  \033[1mUnderperformers ({g}):\033[0m")
                under = res_df.sort_values('resid_log', ascending=True).head(5)
                for _, row in under.iterrows():
                    diff_abs = row['obs'] - row['exp']
                    diff_pct = (diff_abs / row['exp'] * 100) if row['exp'] > 0 else 0
                    print(f"    {str(row['id']):<25}  Expected: {row['exp']:>5.1f}     Observed: {int(row['obs']):>3}     Diff: {diff_abs:>+5.1f} ({diff_pct:>+6.1f}%)")


def plot_multivariate_results(
    df, x_cols, y_col, level_name, id_col, model_type='ols', figure_title=None,
    label_ids=None, jitter=0.0,
):

    plot_df = df[[id_col] + x_cols + [y_col]].copy()
    for col in x_cols + [y_col]:
        plot_df[f'num_{col}'] = pd.to_numeric(plot_df[col], errors='coerce')
    plot_df = plot_df.dropna(
        subset=[f'num_{col}' for col in x_cols + [y_col]]
    )

    X = sm.add_constant(
        np.log1p(plot_df[[f'num_{col}' for col in x_cols]])
    )
    y_raw = plot_df[f'num_{y_col}']

    if model_type == 'nb2':
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            glm = sm.GLM(
                y_raw,
                X,
                family=sm.families.NegativeBinomial(alpha=0.5),
            ).fit(maxiter=100)
            model = sm.NegativeBinomial(y_raw, X).fit(
                start_params=np.r_[np.asarray(glm.params), 0.5],
                method='bfgs',
                maxiter=500,
                disp=0,
            )
        predicted_count = np.asarray(model.predict(X))
    elif model_type == 'ols':
        model = sm.OLS(np.log(y_raw), X).fit()
        predicted_count = np.exp(model.predict(X))
    else:
        raise ValueError(f"Unknown model_type: {model_type}")

    plot_df['predicted'] = np.log1p(predicted_count)
    plot_df['observed'] = np.log1p(y_raw)
    plot_df['resid'] = plot_df['observed'] - plot_df['predicted']
    rng = np.random.default_rng(42)
    jitter_mask = (plot_df['observed'] < 2) & (plot_df['predicted'] < 2)
    plot_df['plot_x'] = plot_df['predicted']
    plot_df['plot_y'] = plot_df['observed']
    plot_df.loc[jitter_mask, 'plot_x'] += rng.uniform(-jitter, jitter, jitter_mask.sum())
    plot_df.loc[jitter_mask, 'plot_y'] += rng.uniform(-jitter, jitter, jitter_mask.sum())

    # Plot
    fig = plt.figure(figsize=(12, 8), facecolor='white')

    plt.scatter(plot_df['plot_x'], plot_df['plot_y'],
                facecolors='none', edgecolors='#2f6f9f', s=95,
                linewidths=0.7, alpha=0.8, zorder=2)
    mn = min(plot_df['predicted'].min(), plot_df['observed'].min())
    mx = max(plot_df['predicted'].max(), plot_df['observed'].max())
    plt.plot(
        [mn, mx],
        [mn, mx],
        color='#333333',
        linestyle='--',
        linewidth=1,
        alpha=0.6,
        zorder=1,
    )

    # Cosmetics
    ax = plt.gca()
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.tick_params(axis='both', labelsize=10)
    plt.xlabel(f'Predicted', fontsize=10)
    plt.ylabel(f'Observed', fontsize=10)
    if figure_title:
        fig.text(
            0.012,
            0.985,
            figure_title,
            fontsize=22,
            fontweight='bold',
            fontfamily='Arial',
            ha='left',
            va='top',
        )
    fig.tight_layout(rect=[0, 0, 1, 0.94])

    # Labels
    if label_ids:
        label_rows = plot_df[plot_df[id_col].astype(str).isin(set(label_ids))]
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
        ax_bbox = ax.get_window_extent(renderer)
        placed_bboxes = []
        offsets = [
            (0, 6, 'center', 'bottom'),
            (0, -6, 'center', 'top'),
            (6, 0, 'left', 'center'),
            (-6, 0, 'right', 'center'),
            (5, 5, 'left', 'bottom'),
            (-5, 5, 'right', 'bottom'),
            (5, -5, 'left', 'top'),
            (-5, -5, 'right', 'top'),
        ]
        for _, row in label_rows.sort_values('observed', ascending=False).iterrows():
            best = None
            best_score = float('inf')
            for scale in (1, 1.35, 1.8):
                for dx, dy, ha, va in offsets:
                    text = ax.annotate(
                        str(row[id_col]),
                        xy=(row['plot_x'], row['plot_y']),
                        xytext=(dx * scale, dy * scale),
                        textcoords='offset points',
                        fontsize=9,
                        ha=ha,
                        va=va,
                        zorder=4,
                    )
                    bbox = text.get_window_extent(renderer)
                    padded = bbox.expanded(1.05, 1.15)
                    overlaps = sum(padded.overlaps(used) for used in placed_bboxes)
                    outside = (
                        bbox.x0 < ax_bbox.x0 or bbox.x1 > ax_bbox.x1
                        or bbox.y0 < ax_bbox.y0 or bbox.y1 > ax_bbox.y1
                    )
                    score = overlaps * 10 + outside
                    if score < best_score:
                        if best is not None:
                            best[0].remove()
                        best = (text, bbox)
                        best_score = score
                    else:
                        text.remove()
                if best_score == 0:
                    break
            if best is not None:
                placed_bboxes.append(best[1])
    
    filename = os.path.join(
        OUTPUT_DIR,
        f"regression_multi_{level_name.lower().replace(' ', '_')}.png",
    )
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    plt.close()


##### 4. CALLS #####

print_ranking(df_region, id_col='region', level_name='Region',      groups=GROUPS, top_n=10, show_bottom = False)
print_ranking(df_dept,   id_col='dept',   level_name='Department', groups=GROUPS, top_n=10, show_bottom = True)
print_ranking(df_city,   id_col='pob',    level_name='City',       groups=GROUPS, top_n=10, show_bottom = False)
print_ranking(df_city_merged,   id_col='pob',    level_name='City - Paris merged', groups=GROUPS, top_n=10, show_bottom = False)
print_ranking(df_arr,   id_col='pob',    level_name='Arrondissements', groups=GROUPS, top_n=10, show_bottom = False)

print_concentration(df_region, 'region', 'Region',      GROUPS)
print_concentration(df_dept,   'dept',   'Department', GROUPS)
print_concentration(df_city,   'pob',    'City',       GROUPS)
print_concentration(df_city_merged, 'pob', 'City - Paris merged', GROUPS)
print_concentration(df_arr, 'pob', 'Arrondissements', GROUPS)

# Bar charts
levels_to_export = [
    (df_region,      'region', 'Region'),
    (df_dept,        'dept',   'Department'),
    (df_city,        'pob',    'City'),
    (df_city_merged, 'pob',    'City_Merged'),
    (df_arr,         'pob',    'Arrondissements')]

export_level_charts(levels_to_export)

# Bubble map
france_geo = get_metropolitan_france()

configs = [
    ("Global", df),
    ("Political", df[df['tag'].isin(['parliament', 'senat', 'president', 'minister'])]),
    ("Collège de France", df[df['tag'] == 'scholar']),
    ("Executives", df[df['tag'] == 'executive']),]

fig, axes = plt.subplots(1, 4, figsize=(18, 6), facecolor='white')


for i, (name, data_subset) in enumerate(configs):
    ax = axes[i]
    for spine in ax.spines.values(): spine.set_visible(False)
    france_geo.plot(ax=ax, color='#eeeeee', edgecolor='white', linewidth=0.7)
    gdf_bubbles = prepare_bubble_data(data_subset)
    #total_n = len(data_subset)
    
    if not gdf_bubbles.empty:
        ratios = (gdf_bubbles['population'] / GLOBAL_MAX_POP) ** SCALE
        sizes = ratios * MAX_BUBBLE_SIZE
        ax.scatter(gdf_bubbles.geometry.x, gdf_bubbles.geometry.y, s=sizes, color=GROUP_COLORS[name], alpha=0.5, edgecolors='white', linewidths=0.5, zorder=3)
    
    #ax.set_title(f"{name} (n = {total_n})", x=0.06, loc='left', pad=10, fontsize=12, color='#222222', fontweight='bold') # removing titles
    ax.set_xlim(-5.5, 10)
    ax.set_ylim(41, 51.5)
    ax.axis('off')

fig.text(
    0.012,
    0.985,
    "Figure 2: Geographical density at multiple scales",
    fontsize=26,
    fontweight='bold',
    fontfamily='Arial',
    ha='left',
    va='top',
)
fig.text(
    0.012,
    0.90,
    "A. National bubble map",
    fontsize=20,
    fontweight='bold',
    fontfamily='Arial',
    ha='left',
    va='top',
)
plt.tight_layout(rect=[0, 0.03, 1, 0.83])
for ax in axes:
    pos = ax.get_position()
    width = pos.width * 1.10
    height = pos.height * 1.10
    ax.set_position([
        pos.x0 - (width - pos.width) / 2,
        pos.y0 - (height - pos.height) / 2,
        width,
        height,
    ])
plt.savefig(os.path.join(OUTPUT_DIR, "bubble_map.png"), dpi=300, bbox_inches='tight')

# CHOROPLETH MAPS
export_choropleths(df_region, 'region', 'Region', GEO_URLS['region'])
export_choropleths(df_dept, 'dept_num', 'Department', GEO_URLS['department'])
export_choropleths(df_city_merged, 'pob', 'City', GEO_URLS['city'])
export_choropleths(df_arr, 'pob', 'Arrondissements', GEO_URLS['arrondissements'])

run_regressions(df_region, 'region', 'Region', ['global'], VAR_REGION)
run_regressions(df_dept, 'dept', 'Department', ['global'], VAR_DEPT)
run_regressions(df_city, 'pob', 'City', ['global'], VAR_CITY, model_type='nb2')
run_regressions(
    df_city_merged, 'pob', 'City - Paris merged', ['global'], VAR_CITY, model_type='nb2'
)
run_regressions(df_arr, 'pob', 'Arrondissements', ['global'], VAR_ARR)

plot_multivariate_results(df_region, VAR_REGION, 'global', 'Regions', 'region')
plot_multivariate_results(
    df_dept, VAR_DEPT, 'global', 'Departments', 'dept',
    figure_title="Figure 3: Parity plot, departmental scale",
    label_ids=LABEL_DEPARTMENTS,
)
plot_multivariate_results(
    df_city, VAR_CITY, 'global', 'City', 'pob', model_type='nb2',
    figure_title="Figure 4: Parity plot, city scale",
    label_ids=LABEL_CITIES, jitter=0.03,
)
plot_multivariate_results(
    df_city_merged, VAR_CITY, 'global', 'City - Paris merged', 'pob',
    model_type='nb2',
    figure_title="Figure 5: Parity plot, city scale (Paris merged)",
    label_ids=LABEL_CITIES,
)
plot_multivariate_results(
    df_arr, VAR_ARR, 'global', 'Arrondissements', 'pob',
    figure_title="Figure 6: Parity plot, arrondissement scale",
)
