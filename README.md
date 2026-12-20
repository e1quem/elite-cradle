# A Geographical Study of French Elites Origins

## Abstract

This project analyses the place of birth of prominent political, corporate and academic figures throughout the French Fifth Republic. Our approach cross-references demographic and socio-economic factors with a web-scraped database of 6,500 individuals's place of birth. At the city scale, our regressions on elites' geographical origins highlight a Parisian dominance and underlines classical outliers such as Neuilly-sur-Seine and Boulogne-Billancourt.

<br>

## Introduction

Based on the well-known role of social origin¹ and education² in the making of elites in French sociology, we seek to find out if web-scraped data of elites' places of birth reproduces those results and if demographic, economic and social factors explain this result from a geographical perspective. 

This project was first conceived as an automated internet scraping exercise. We use those techniques to build a dataset referencing the place of birth of numerous public figures based on web sources. We focus on three categories of individuals : elected politicians (including presidents, ministers, Parliament members and senators), scholars (professors of the Collège de France and relevant professors) top executives (CEOs, administrators and board members of large companies). To preserve data availability and to remain broadly in line with the contemporary picture, we limit the scope of our study to individuals that became notorious during the Fifth Republic (1958-). We gepgraphically focus on mainland France and overseas territories except for Mayotte: this choice stems from INSEE's data availability constraints. 

<br>


## I. Data

### 1. Web-scraping

The scraping folder is dedicated to data acquisition. Each category presented challenges that had to be overcome with dedicated methods, but share a similar src, interim and out pipeline. utils.py shares heuristics for Wikipedia scraping, geolocation and arrondissement finding. Whenever Wikipedia searches are automated, we use a list of category-specific keywords to avoid homonyms.

#### A. scraping/parliament

No database of all Parliament Members of the Fifth Republic is publicly available³. We begin the construction of our own dataset by fetching parliament members IDs from the official [National Assembly Sycomore](https://www2.assemblee-nationale.fr/sycomore/recherche). We work around its broken search engine pagination by iterating a department-by-department query based on their encoding so as to never exceed the 500-result per query limitation of the website. From those IDs, we scrape the 4,539 biographical profiles available on the National Assembly website. Scraping is made easy by the highly standardised URLs and web-content, giving us a rich *{City ({Department} - {Country})}* format. We enrich the latter with additional geographical data using [geo.api.gouv.fr](https://geo.api.gouv.fr). For Parisian Parliament members, arrondissement isn't given by their webpage: we use a Wikipedia scraping system to find their arrondissement of birth, achieving a 68.4% recovery rate. Those for which no given arrondissement can be found are kept as Paris-born. After manual cleaning, this dataset contains the place of birth of 4,539 National Assembly members (out/an_clean.csv).


#### B. scraping/senators

We use the [General Information on Senators](https://data.senat.fr/les-senateurs/) database published by the French Senate to obtain a list of 1,943 names used as a starting point for Wikipedia scraping. For Wikipedia, we try various thematic URL suffixes (_(homme_politique), _(femme_politique), _(personnalité_publique)) and different arrangements of names to ensure high match rates. The BRÈF database is less extensive than our web-scraping approach as it contains 1,740 senator names that all overlap with our public Senate list, and is enriched with only 54 places of birth. It still allows us to find 2 missing places of birth that we couldn't find online. After arrondissement checking and geographical enrichment, out/sn_clean.csv contains a dataset of 1,478 senators.


#### C. scraping/ministers

We directly use this [unofficial but unified list of all ministers of the Fifth Republic](http://www.histoire-france-web.fr/Documents/ministres.htm). The alternative option of navigating within the tree structure of Wikipedia's [List of French Governments](https://fr.wikipedia.org/wiki/Liste_des_gouvernements_de_la_France) was evaluated as more complex and less exhaustive. out/mn_clean.csv contains a dataset of 430 ministers for which a place of birth could be extracted from their Wikipedia page.


#### D. scraping/scholars

Our first source is the [Historical List of Chairs at the Collège de France](https://www.college-de-france.fr/fr/actualites/liste-historique-des-chaires-du-college-de-france) maintained by the Collège de France itself, from which we extract names of professors for chairs that were ongoing during the Fifth Republic. From their Wikipedia pages, we observe that many of those professors were born abroad, only finding 182 scholars place of birth through this channel. To counter this relative lack of individuals, we scrape Wikipedia's [French Scholars](https://fr.wikipedia.org/wiki/Cat%C3%A9gorie:Universitaire_fran%C3%A7ais_du_XXe_si%C3%A8cle) category as a secondary source to further enrich our dataset, raising the total amount of scholars to 589. 


#### E. scraping/executives

There isn't any official list of CEOs and top executives of CAC40 companies. We first use this [amateur historical list](https://www.bnains.org/archives/histocac/histocac.php) of companies that were in the CAC40. From there on, our scraper extracts the names of administrators, board members and top executives of these firms, given on their respective [Pappers](https://www.pappers.fr) page. From those 1,340 names, we find biographical data through their wikipedia pages. Since those individuals aren't public figures like those in the previous categories, most of them do not have Wikipedia pages. Out of the 406 that do, our method has a low success rate when accounting for those born abroad, giving a dataset of only 232 individuals. To further populate this category, we scrape Wikipedia's [French CEOs](https://fr.wikipedia.org/wiki/Cat%C3%A9gorie:Chef_d%27entreprise_fran%C3%A7ais) and [French Business Personalities](https://fr.wikipedia.org/wiki/Cat%C3%A9gorie:Personnalit%C3%A9_fran%C3%A7aise_du_monde_des_affaires_du_XXIe_si%C3%A8cle) categories, raising the total of coporate public figures to 603.

#### F. scraping/merging

Those datasets then need to be merged. Some individuals are present in multiple categories at once, and we handle those case by applying the following career progression hierarchy: *president* > *minister* > *scholar* > *executive* > *senator* > *depute*. Our raw merged file interim/merged_raw.csv) contains 7,745 rows. Follows a manual cleaning step, in which we delete individuals born before 1870, delete those born in foreign cities with french homonyms, and update names of municipalities that have since ceased to exist. We are left with a clean dataset of 6,500 individuals structured in the following way:

| Category    | Type             | #          | %              | Name source                     | *Pob* source                    |
| ----------- | ---------------- | ---------- | -------------- | ---------------------------- | ---------------------------- |
| *Political* | parliament | 3,590      | 55.2%          | Sycomore                     | Sycomore                     |
| *Political* | senat      | 1,280      | 19.7%          | Senate                       | Wikipedia                    |
| *Political* | ministers  | 430        | 6.6%           | Other.                       | Wikipedia                    |
| *Political* | president  | 8          | 0.1%           | Wikipedia                    | Wikipedia                    |
| *Academic*  | scholar    | 589        | 9.0%           | Collège de FR, Wikipedia | Wikipedia                    |
| *Corporate* | executive  | 603        | 9.3%           | Pappers, Wikipedia           | Wikipedia                    |
| **Total**  |                  | **6,500**  | **100%**        |                              |                              |


¹ *Benveniste, S. (2026). Noble Lineage and Inequalities in Access to Elite Education. ; Benveniste, S., & Pavie, A. (2025). Elites: Origin, education, destination. ; Birnbaum, P., Barucq, C., Bellaiche, M., & Marié, A. (1978). La Classe dirigeante française: Dissociation, interpénétration, intégration. ; Bourdieu, P. (2002). La noblesse d’état: Grandes écoles et esprit de corps. ; Gavras, J. (2017). Les Bonnes Conditions.* 

² *Bourdieu, P., & Passeron, J.-C. (1994). Les héritiers: Les étudiants et la culture. ; Bourdieu, P., & Passeron, J.-C. (2005). La reproduction: Éléments pour une théorie du système d’enseignement.*

³ *This [data.gouv.fr dataset](https://www.data.gouv.fr/datasets/fichier-historique-des-deputes-et-de-leurs-mandats) produced by the National Assembly only goes back to 1997.  We don't use the [BRÉF database](https://zenodo.org/records/14628510) : it only has data for 1,517 National Assembly Members. while it contains data for 1,740 senate members, it only has data for 1,517 National Assembly Members.*

<br>

### 2. Statistical data

Our analysis requires demographic, economic and social data alongside the web-scraped places of birth.

For demographic data, we use INSEE's [History of municipal populations - 1876 - 2023 population censuses](https://www.insee.fr/fr/statistiques/3698339Historique) dataset (src/base-pop-historiques-1876-2023.xlsx). These historical censuses are not conducted at regular intervals: we standardize them by aggregating them into decade averages from the beginning of the 20th century until 2009. When a decade has no census, we "backcast" its value from the most recent available census, assuming a 5% population growth per decade (e.g. if the 1960s have no census, we assume it is equal to 0.95 times the 1970s census average). The 1940s, which have no census, are estimated as the mean of the 1930s and 1950s. To avoid comparing a 1940 birth to 2023 population figures, we create a demographic exposure index weighted per average population for each geographical entity:


$$\text{expo}\_\text{demog}_g = \sum \bar{P}_{g,d}(\frac{n_d}{6,500})$$

where $\bar{P}_{g,d}$ is the mean of population censuses in birth decade $d$ of entity $g$ , $n_d$ is the number of figures born in decade $d$ and $6,500$ is the notal number of figures.

For economic, social and educational data, such panel data isn't available across the full study period and at all the geographic scales. We hence use the most recent datasets as contemporary proxies. For economic data at the departmental and regional scale, we obtain median income and poverty rate from INSEE's [Standard of living and poverty by region](https://www.insee.fr/fr/statistiques/7941411?sommaire=7941491) dataset (src/RPM2024-F21.xlsx) and DREES's [2023 Statistical Overview](https://data.drees.solidarites-sante.gouv.fr/explore/dataset/panorama-statistique-toutes-thematiques/information/) (Panorama_statistique_2024.xlsx). For municipalities, we obtain the median income from Geoptis's 2021 [Income of the French at the municipal scale](https://www.data.gouv.fr/datasets/revenu-des-francais-a-la-commune) dataset. For various social data at each scale (i.e. population density, share of diploma holders), we rely on the [Territory Observatory database](https://www.observatoire-des-territoires.gouv.fr/outils/cartographie-interactive/#bbox=-211484,6329234,794317,830849&c=indicator&selcodgeo=95176&view=map76). For educational data at the departmental and regional scale, we use INSEE's [Secondary schools at the start of the 2024 academic year](https://www.insee.fr/fr/statistiques/2012787#tableau-TCRD_061_tab1_regions2016) list. For municipal count, we use the [2024 Ministry of Higher Education enrolment figures for higher education](https://data.enseignementsup-recherche.gouv.fr/explore/assets/fr-esr-atlas_regional-effectifs-d-etudiants-inscrits/). For preparatory classes, we rely on the [Ministry of Higher Education count of students enrolled in preparatory classes](https://data.enseignementsup-recherche.gouv.fr/explore/assets/fr-esr-atlas_regional-effectifs-d-etudiants-inscrits-detail_etablissements/export/) dataset.  We use cross_sourcing.py to aggregate the biographical dataset by place of birth and combine it with demographic, educational and socio-economic data et the city, departmental and regional lebel. Homonymous cities are distinguished using their department number. We use a RapidFuzz match with an 85% similarity threshold to allow matches despite minor differences with the official INSEE nomenclature. 

<br>

## II. Analysis

We describe and analyze our dataset using maps, rankings and regressions.

### 1. Descriptive rankings and maps

Maps and rankings give us a quick overview of our dataset. At the regional scale, elite count mostly reflects demographic rank: there is for example a clear predominance of Île-de-France, which is also the most populated French region, counting [1.5 times more inhabitants than the second most populous region in 2025](https://www.insee.fr/fr/statistiques/8290644?sommaire=8290669). Across all categories, the first three and five regions respectively account for 42.2% and 59.9% of figures. Paris has a salient lead in the departmental ranking, while the first 10 departments (out of a hundred) account for 35.5% of figures. The city ranking further highlights Paris' lead, with the top ranking cities (Paris, Lyon and Marseille) also being the three major cities of the country. It is however surprising to observe that Neuilly-sur-Seine ([59 200 inhabitants](https://www.insee.fr/fr/statistiques/2011101?geo=COM-92051)) ranks fourth on the global ranking, followed by Boulogne-Billancourt ([120 205 inhabitants](https://www.insee.fr/fr/statistiques/2011101?geo=COM-92012)) and the 16th arrondissement of Paris, in front of Toulouse, the [fourth largest city of the country](https://www.insee.fr/fr/statistiques/2011101?geo=COM-31555). This is salient for scholars and executives, where Neuilly-sur-Seine and Boulogne-Billancourt produce more individuals than cities like Marseille and Lyon. This over-representation of affluent western Parisian suburbs questions the role played by the geographical concentration of economic capital in elite production. We note that out of 34,858 cities, only 2,232 are places of origin our at least one individual. Merging all arrondissements as "Paris" further hihglights the high ranking of the capital, [a well studied historical case](https://books.openedition.org/psorbonne/868#anchor-resume). Within the arrondissements themselves, over half (51.1%) of global personalities come from the same five Parisian arrondissements (out of twenty).

![Rankins](analyzing/out/rankings.svg)

These descriptive rankings underline the peculiar cases of Neuilly-sur-Seine and Boulogne-Billancourt and justify the use of socio-economic variables for a thorough analysis and explanation of these observations. 

Figure 2 gives us a geographical perspective of our dataset. We notice a high concentration around Paris and its peripheral municipalities, while the Nord department distinguishes itself by having multiple mid-size clusters. The weight of major cities is clearly distinguishable, as well as a significant concentration along the south-east coastline. The weight of Île-de-France is particularly evident on regional choropleths across all categories (Figure 7). Plotting a map per Parisian arrondissement underlines the high count of elites coming from the West of Paris whereas the North-East is less represented in our dataset.

![Bubble map](analyzing/out/bubble_map.png)
![Regional choropleth](analyzing/out/choropleth_region.png)
![Arrondissements choropleth](analyzing/out/choropleth_arrondissements.png)

<br>

### 2. Statistical analysis

To move beyond a purely descriptive and visual analysis, we use socio-economic data to try and understand what characteristics are associated with variation in geographical elite counts. For example, our rankings — and our intuition — point towards a role played by a demographic proxy: if the probability of elite birth was constant across the country, our measured count would be linearly correlated with population censuses, give-or-take measurement errors. But our previous results also highlighted that other, unobserved variables, might bat at stake, since the linear relationship is broken at the departmental and city scale.


{expliquer le choix des variables explicatives}

To go beyond a basic visual analysis, we use multivariate linear regressions to examine the role of demographic and socio-economic factors in the origins of elites. 

On a regional scale **[Figure 11]**, most categories of figures are highly positively correlated together, and poverty rate shows a negative correlation across all variables. This negative effect of the poverty rate is significantly reduced at the departmental scale, albeit the correlation remains neutral or slightly negative. Between the city dataset and the paris merged dataset **[Figure 12]**, correlations are similar across all categories. For Paris arrondissements **[Figure 13]**, our demographic exposure index is negatively correlated to the median income: we expect the median incomoe to decrease as the population increases. 

**Figure 11: Correlation matrix heatmaps for variables at the regional and departmental scale**
<p align="center">
  <img src=analyzing/out/correlation_region.png width="400">
  <img src=analyzing/out/correlation_department.png width="400">
</p>

**Figure 12: Correlation matrix heatmaps for variables at the city and city - Paris merged scale**
<p align="center">
  <img src=analyzing/out/correlation_city.png width="400">
  <img src=analyzing/out/correlation_city_-_paris_merged.png width="400">
</p>

**Figure 13: Correlation matrix heatmap for variables per Parisian arrondissement**
<p align="center">
  <img src=analyzing/out/correlation_arrondissements.png width="500">
</p>
<br><br>

### Regressions

We run log-linear multivariate regressions modeling the observed count of elite individuals by place of birth.

On a regional scale and for the global cohort **[Appendix 1]**, we use two explanatory variables for this small quantity of observations (17):  our demographic exposition metric and the rate of preparatory classes per ten thousand inhabitants. We obtain significant results ($***$ and $*$) and a high R-squared value (0.961) - which might indicate overfit given the small sample size. An increase of 1% in our demographic exposure index is correlated with a 0.83% increase in elite individuals count. The presence of preparatory classes is associated with a much larger increase of 2.64% in elite count. According to this model, Île-de-France (1,405 observed, 1,192.8 expected), Occitanie (563 observed, 486.6 expected) and Nouvelle-Aquitaine (606 observed, 531.3 expected) are among the overperforming regions **[Figure 14]**. Pays de la Loire (277 observed, 355 expected), Normandie (262 observed, 330.3 expected) and La Réunion (60 observed, 74.5 expected) are among the underperformers.

**Figure 14: Regional plot of observed values, global cohort**
<p align="center">
  <img src=analyzing/out/regression_multi_regions.png width="600">
</p>

The departmental scale, with its 100 observations, allows us to use more variables in our model. We keep these two previous variables, and add the rate of managers and intellectual professions among the **population as well as the poverty rate as supplementary variables. Our model obtains a 0.838 R-squared, with significant results ($***$ and $*$) **[Appendix 2]**. The demographic index and the rate of preparatory classes maintain a strong coefficient, respectively 0.77 and 2.06. The rate of managers and poverty are less decisive, with respective coefficients of 0.25 each. The positive coefficient of the poverty rate is a paradoxical result: the more elites come from a department the higher rate of managers, but also the higher the poverty rate. This could arise from high inequalities in richer departments, since areas of wealth production (Paris, Lyon) are also those that attract or create high levels of poverty, leading to a certain degree of social polarisation. 

On a global basis **[Figure 15]**, overperforming departments include Hauts-de-Seine (305 observed, 148.9 expected), Corse-du-Sud and Haute-Corse (36 and 31 observed, 15.7 and 19.1 expected) and Meurthe-et-Moselle (112 observed, 72.1 expected). The close-knit power network of Corse and the rich industrial legacy of Meurthe-et-Moselle help contextualize these results. The fact that Paris is not among the overperformers highlights that this department's elite production is consistent with what our explanatory variables predict. Underperformers include Seine-Saint-Denis (64 observed, 110.4 expected), Orne (18 observed, 33.4 expected), Essonne, Aube and Seine-et-Marne. For the executives model, Hauts-de-Seine is an especially pronounced outlier: 100 executives were observed, when our model was only expecting 14.7 individuals.

**Figure 15: Departmental plot of observed values, global cohort**
<p align="center">
  <img src=analyzing/out/regression_multi_departments.png width="600">
</p>

At the city scale, analysing 34,868 French cities at once proves to be challenging: they share highly different socio-economic situations, and uneven elite production. There is a huge number of small municipalities that have no secondary schools, no preparatory classes, and few managers and intellectual professions. In fact, only 2,232 cities produced an elite, and only a hundred of them produced more than 10. These highly concentrated origins mask the statistical relationships that we observed at the departmental level. To ensure that socio-economic variables are meaningful along elite production, we must therefore compare like with like. Hence, we begin by analysing the first decile of cities in terms of our demographic index.

For this D1 set of 3,468 cities  **[Appendix 3]**, we use our demographic exposure index, the rate of tertiary employment, the number of high schools (general path), and the number of preparatory classes. We obtain a 0.619 R-squared, with meaningful variables ($***$ and $*$). The coefficient of demographic exposure is only 0.43, that of tertiary is 0.08, that of high schools is 0.26 and that of preparatory classes is 0.18. Overperforming cities **[Figure 16]** include Boulogne-Billancourt (87 observed, 10.6 expected) and Neuilly-sur-Seine (105 observed, 13.3 expected). We observed highly similar results when using the *Paris merged* dataset. 

**Figure 16: Departmental plot of observed values, global cohort**
<p align="center">
  <img src=analyzing/out/regression_multi_city.png width="600">
</p>

For the remaining cities of the dataset, regardless of how we arrange our explanatory variables, our model never explains more than 20% of the observations. This is significant in itself: it seems that in small towns, the emergence of a leader is unexplained by our variables, or is linked to factors not captured by INSEE’s socio-economic metrics, such as a particular family or an exceptional teacher. The statistical laws governing geographical wealth and educational infrastructure only apply once a certain critical mass is reached, as shown with our Q1 model.
<br><br>

## Conclusion

### Results

Our descriptive study confirms that while France is an ["indivisible, secular, democratic and social Republic"](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000019240997/2022-01-22), the origin of its elites is geographically concentrated. The distribution of publicly visible French elites is amassed in urban and economically dense areas. Prominent figures originating from Paris highlight the significance of geographical and social factors such as the concentration of *Grandes Écoles*, political institutions, [symbolic, social and cultural capital](https://books.openedition.org/psorbonne/868) of the capital. We observe a strong overrepresentation of affluent Paris suburbs such as the Hauts-de-Seine department, and more specifically cities such as Neuilly-sur-Seine and Boulogne-Billancourt. Underperforming departments include Seine-Saint-Denis, Essonne and Orne among others. This concentration of elites origin is largely explained by demographic dynamics and educational infrastructure at macro territorial levels, but become weakly predictable for municipalities producing few elites, suggesting the presence of non-structural or idiosyncratic mechanisms in elite production for smaller localities.
<br><br>

### Limits
Our study has a number of limitations. First, 44.7% of the biographical data we analyse (all categories except for Parliament members) is fetched from Wikipedia. This part of the dataset is by definition subject to a strong selection bias: instead of reflecting pure elite origins, it induces a significant notoriety effect. We do not focus on elites in the broadest sense, but rather on elites having a visible digital footprint. Hence, our research question might be closer to "*What is the geographical origin of French elites referenced on Wikipedia?*" for almost half of the individuals we study. 

Secondly, due to our imperfect scraping methods, our dataset is likely missing a significant number of individuals. We are for example missing the place of birth of over a thousand National Assembly members that were hence not included in our analysis, we acknowledge that this missing data may bias meaningful results. 

Third, studying the *place of birth* is a fragile proxy that reflects administrative and infrastructural constraints biased towards major cities and urban areas: the presence of maternity wards and hospitals. The data we analyse is influenced by infrastructures and administrative geography. However, the place of birth remains a clear and recorded set of administrative information that is easy to analyse. It would be almost impossible to identify the exact city in which these individuals were born, or would further reinforce the notoriety bias by retaining only extremely popular individuals whose biographical background is clearly documented.

Last, the links we underline, notably the presence of elites positively correlated with preparatory classes, could be reverse causality: preparatory classes may be established because elites are already present. Future work could use panel data and historical discontinuities (e.g., the creation of preparatory classes) to identify causal effects.
<br><br>

## Appendix

**Appendix 1: Regional linear regression | log(global) ~ log(expo_demog) + log(prepa_rate)**
```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                 global   R-squared:                       0.966
Model:                            OLS   Adj. R-squared:                  0.962
Method:                 Least Squares   F-statistic:                     201.1
Date:                Thu, 02 Apr 2026   Prob (F-statistic):           4.88e-11
Time:                        12:23:52   Log-Likelihood:                 2.1800
No. Observations:                  17   AIC:                             1.640
Df Residuals:                      14   BIC:                             4.140
Df Model:                           2                                         
Covariance Type:            nonrobust                                         
==============================================================================
                 coef    std err          t      P>|t|      [0.025      0.975]
------------------------------------------------------------------------------
const         -6.6146      0.720     -9.187      0.000      -8.159      -5.070
expo_demog     0.8324      0.046     18.117      0.000       0.734       0.931
prepa_rate     2.6457      1.067      2.479      0.026       0.357       4.934
==============================================================================
Omnibus:                        2.801   Durbin-Watson:                   1.599
Prob(Omnibus):                  0.247   Jarque-Bera (JB):                1.136
Skew:                           0.579   Prob(JB):                        0.567
Kurtosis:                       3.511   Cond. No.                         298.
==============================================================================

Notes:
[1] Standard Errors assume that the covariance matrix of the errors is correctly specified.
```

**Appendix 2: Departmental linear regression | log(global) ~ log(expo_demog) + log(prepa_rate) + log(cadres_and_pro) + log(poverty_rate)**
```                            OLS Regression Results                            
==============================================================================
Dep. Variable:                 global   R-squared:                       0.838
Model:                            OLS   Adj. R-squared:                  0.831
Method:                 Least Squares   F-statistic:                     122.6
Date:                Thu, 02 Apr 2026   Prob (F-statistic):           1.27e-36
Time:                        12:23:52   Log-Likelihood:                -5.9039
No. Observations:                 100   AIC:                             21.81
Df Residuals:                      95   BIC:                             34.83
Df Model:                           4                                         
Covariance Type:            nonrobust                                         
==================================================================================
                     coef    std err          t      P>|t|      [0.025      0.975]
----------------------------------------------------------------------------------
const             -7.4193      0.790     -9.391      0.000      -8.988      -5.851
expo_demog         0.7798      0.047     16.568      0.000       0.686       0.873
prepa_rate         2.0663      0.484      4.273      0.000       1.106       3.026
cadres_and_pro     0.2504      0.081      3.103      0.003       0.090       0.411
poverty_rate       0.2547      0.115      2.207      0.030       0.026       0.484
==============================================================================
Omnibus:                        3.209   Durbin-Watson:                   2.266
Prob(Omnibus):                  0.201   Jarque-Bera (JB):                3.262
Skew:                           0.091   Prob(JB):                        0.196
Kurtosis:                       3.866   Cond. No.                         425.
==============================================================================

Notes:
[1] Standard Errors assume that the covariance matrix of the errors is correctly specified.
```

**Appendix 3: City linear regression | log(global) ~ log(expo_demog) + log(tertiaire) + log(lycees_gt) + log(prepa_count)**
```
                            OLS Regression Results                            
==============================================================================
Dep. Variable:                 global   R-squared:                       0.619
Model:                            OLS   Adj. R-squared:                  0.619
Method:                 Least Squares   F-statistic:                     1409.
Date:                Thu, 02 Apr 2026   Prob (F-statistic):               0.00
Time:                        12:23:53   Log-Likelihood:                -2030.6
No. Observations:                3468   AIC:                             4071.
Df Residuals:                    3463   BIC:                             4102.
Df Model:                           4                                         
Covariance Type:            nonrobust                                         
===============================================================================
                  coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------
const          -3.6789      0.179    -20.588      0.000      -4.029      -3.329
expo_demog      0.4371      0.013     33.444      0.000       0.411       0.463
tertiaire       0.0859      0.040      2.148      0.032       0.008       0.164
lycees_gt       0.2665      0.022     11.919      0.000       0.223       0.310
prepa_count     0.1881      0.017     10.968      0.000       0.154       0.222
==============================================================================
Omnibus:                      243.106   Durbin-Watson:                   1.946
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              428.287
Skew:                           0.517   Prob(JB):                     9.97e-94
Kurtosis:                       4.376   Cond. No.                         234.
==============================================================================

Notes:
[1] Standard Errors assume that the covariance matrix of the errors is correctly specified.
```