# Web-scraped birthplaces of prominent French figures

## Abstract

This project scrapes and analyses the places of birth of prominent political, corporate and academic figures of the French Fifth Republic. Our approach cross-references a web-scraped database of 6,500 individuals' places of birth with demographic and socio-economic factors. At the city scale, our regressions on elite birth counts highlight classic outliers such as Neuilly-sur-Seine and Boulogne-Billancourt. These well-known phenomena surface clearly despite the messy nature of a dataset subject to Wikipedia selection and notability biases.


## Introduction

Based on the well-known role of social origin¹ and education² in the making of elites in French sociology, we seek to find out if web-scraped data of elites' places of birth reproduces those results and if demographic, economic and social factors are associated with these geographical patterns. This project was first conceived as an automated internet scraping exercise: we use those techniques to build a dataset referencing the place of birth of numerous public figures based on web sources. We focus on three categories of individuals: politicians (including presidents, ministers, deputies and senators), scholars (Collège de France chair-holders and relevant professors) and top executives (CEOs, administrators and board members of large companies). To preserve data availability and to remain broadly in line with the contemporary picture, we limit the scope of our study to individuals that became prominent during the Fifth Republic (1958-). We geographically focus on mainland France and overseas territories except for Mayotte: this choice stems from INSEE's data availability constraints. 


## I. Data

### 1. Web-scraping

The scraping folder is dedicated to data acquisition. Each category presented challenges that had to be overcome with dedicated methods, but share a similar src/interim/out directory structure. utils.py shares heuristics for Wikipedia scraping, geolocation and arrondissement finding. Whenever Wikipedia searches are automated, we use a list of category-specific keywords to avoid homonyms.

#### A. scraping/parliament

No database of all Parliament Members of the Fifth Republic is publicly available³. We begin the construction of our own dataset by fetching parliament members IDs from the official [National Assembly Sycomore](https://www2.assemblee-nationale.fr/sycomore/recherche). We work around its broken search engine pagination by iterating a department-by-department query based on their encoding so as to never exceed the 500-result per query limitation of the website. From those IDs, we scrape the 4,539 biographical profiles available on the National Assembly website. Scraping is made easy by the highly standardised URLs and web-content, giving us a rich *{City ({Department} - {Country})}* format. We enrich the latter with additional geographical data using [geo.api.gouv.fr](https://geo.api.gouv.fr). For Parisian deputies, arrondissement isn't given by their webpage: we use a Wikipedia scraping system to find their arrondissement of birth, achieving a 68.4% recovery rate. Those for which no given arrondissement can be found are kept as Paris-born. After manual cleaning, this dataset contains the place of birth of 4,539 National Assembly members, a 100% coverage (out/an_clean.csv).


#### B. scraping/senators

We use the [General Information on Senators](https://data.senat.fr/les-senateurs/) database published by the French Senate to obtain a list of 1,943 names used as a starting point for Wikipedia scraping. For Wikipedia, we try various thematic URL suffixes (_(homme_politique), _(femme_politique), _(personnalité_publique)) and different arrangements of names to ensure high match rates. The BRÉF database is less extensive than our web-scraping approach as it contains 1,740 senator names that all overlap with our public Senate list, and is enriched with only 54 places of birth. BRÉF still provides us with 2 missing places of birth that we couldn't find online. After arrondissement checking and geographical enrichment, out/sn_clean.csv contains a dataset of 1,478 senators: 465 profiles weren't available on Wikipedia.


#### C. scraping/ministers

We rely on this [unofficial but unified list of all ministers of the Fifth Republic](http://www.histoire-france-web.fr/Documents/ministres.htm). The alternative option of navigating within the tree structure of Wikipedia's [List of French Governments](https://fr.wikipedia.org/wiki/Liste_des_gouvernements_de_la_France) was evaluated as more complex and less exhaustive. out/mn_clean.csv contains a dataset of 430 ministers for which a place of birth could be extracted from their Wikipedia page, a 77.5% coverage of the 555 distinct Fifth Republic ministers.


#### D. scraping/scholars

Our first source is the [Historical List of Chairs at the Collège de France](https://www.college-de-france.fr/fr/actualites/liste-historique-des-chaires-du-college-de-france) maintained by the Collège de France itself, from which we extract names of professors for chairs that were ongoing during the Fifth Republic. From their Wikipedia pages, we observe that many of those professors were born abroad, only finding 182 scholars' place of birth through this channel. To counter this relative lack of individuals, we scrape Wikipedia's [French Scholars](https://fr.wikipedia.org/wiki/Cat%C3%A9gorie:Universitaire_fran%C3%A7ais_du_XXe_si%C3%A8cle) category as a secondary source to further enrich our dataset, raising the total number of scholars to 589. 


#### E. scraping/executives

There isn't any official list of CEOs and top executives of CAC40 companies. We first use this [amateur historical list](https://www.bnains.org/archives/histocac/histocac.php) of companies that were in the CAC40. From there on, our scraper extracts the names of administrators, board members and top executives of these firms from their respective [Pappers](https://www.pappers.fr) page. We find 1,340 names with this method, for which we find biographical data through their Wikipedia pages. Since those individuals aren't public figures like those in previous categories, most of them do not have well-documented pages. Out of the 406 that do, our method has a low success rate when accounting for those born abroad, giving a dataset of only 232 individuals. To further populate this category, we scrape Wikipedia's [French CEOs](https://fr.wikipedia.org/wiki/Cat%C3%A9gorie:Chef_d%27entreprise_fran%C3%A7ais) and [French Business Personalities](https://fr.wikipedia.org/wiki/Cat%C3%A9gorie:Personnalit%C3%A9_fran%C3%A7aise_du_monde_des_affaires_du_XXIe_si%C3%A8cle) categories, raising the total of corporate public figures to 603.

#### F. scraping/merging

Those datasets then need to be merged. Some individuals are present in multiple categories at once, and we handle those cases by applying the following career progression hierarchy: *president* > *minister* > *scholar* > *executive* > *senator* > *député*. Our raw merged file interim/merged_raw.csv contains 7,745 rows. A manual cleaning step follows, in which we delete individuals born before 1870, delete those born in foreign cities with French homonyms, and update names of municipalities that have since ceased to exist. We are left with a clean dataset of 6,500 individuals structured in the following way:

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

³ *This [data.gouv.fr dataset](https://www.data.gouv.fr/datasets/fichier-historique-des-deputes-et-de-leurs-mandats) produced by the National Assembly only goes back to 1997.  We don't use the [BRÉF database](https://zenodo.org/records/14628510) : it only has data for 1,517 National Assembly Members.*


### 2. Statistical data

Our analysis requires demographic, economic and social data alongside the web-scraped places of birth. For demographic data, we use INSEE's [History of municipal populations - 1876 - 2023 population censuses](https://www.insee.fr/fr/statistiques/3698339Historique) dataset (src/base-pop-historiques-1876-2023.xlsx). These historical censuses are not conducted at regular intervals: we standardize them by aggregating them into decade averages from the beginning of the 20th century until 2009. When a decade has no census, we "backcast" its value from the most recent available census, assuming a 5% population growth per decade (e.g. if the 1960s have no census, we assume it is equal to 0.95 times the 1970s census average): a blunt approximation. The 1940s, which have no census, are estimated as the mean of the 1930s and 1950s. To avoid comparing a 1940 birth to 2023 population figures, we create a demographic exposure index weighted per average population for each geographical entity:

$$\text{DI}_g = \sum_d \bar{P}_{g,d}(\frac{n_d}{6,500})$$

where $DI_g$ is the demographic index for entity $g$, $\bar{P}_{g,d}$ is the mean of population censuses in birth decade $d$ of entity $g$ , $n_d$ is the number of figures born in decade $d$ and $6,500$ is the total number of figures.

For economic, social and educational data, such panel data isn't available across the full study period at every geographic scales. We hence use the most recent datasets as contemporary proxies. For economic data at the departmental and regional scale, we obtain median income and poverty rate from INSEE's [Standard of living and poverty by region](https://www.insee.fr/fr/statistiques/7941411?sommaire=7941491) dataset (src/RPM2024-F21.xlsx) and DREES's [2023 Statistical Overview](https://data.drees.solidarites-sante.gouv.fr/explore/dataset/panorama-statistique-toutes-thematiques/information/) (Panorama_statistique_2024.xlsx). For municipalities, we obtain the median income from Geoptis's 2021 [Income of the French at the municipal scale](https://www.data.gouv.fr/datasets/revenu-des-francais-a-la-commune) dataset. For various social data at each scale (e.g. population density, share of diploma holders), we rely on the [Territory Observatory database](https://www.observatoire-des-territoires.gouv.fr/outils/cartographie-interactive/#bbox=-211484,6329234,794317,830849&c=indicator&selcodgeo=95176&view=map76). For educational data at the departmental and regional scale, we use INSEE's [Secondary schools at the start of the 2024 academic year](https://www.insee.fr/fr/statistiques/2012787#tableau-TCRD_061_tab1_regions2016) list. For municipal level count, we use the [2024 Ministry of Higher Education enrolment figures for higher education](https://data.enseignementsup-recherche.gouv.fr/explore/assets/fr-esr-atlas_regional-effectifs-d-etudiants-inscrits/). For preparatory classes, we rely on the [Ministry of Higher Education count of students enrolled in preparatory classes](https://data.enseignementsup-recherche.gouv.fr/explore/assets/fr-esr-atlas_regional-effectifs-d-etudiants-inscrits-detail_etablissements/export/) dataset.  We use cross_sourcing.py to aggregate the biographical dataset by place of birth and combine it with demographic, educational and socio-economic data at the city, departmental and regional level. Homonymous cities are distinguished using their department number. We use a RapidFuzz match with an 85% similarity threshold to allow matches despite minor differences with the official INSEE nomenclature. 


## II. Analysis

We describe and analyse our dataset using maps, rankings and regressions.

### 1. Descriptive rankings and maps

Maps and rankings give us a quick overview of our dataset. At the regional scale, elite count mostly reflects demographic rank: there is for example a clear predominance of Île-de-France, which is also the most populated French region, counting [1.5 times more inhabitants than the second most populous region in 2025](https://www.insee.fr/fr/statistiques/8290644?sommaire=8290669). Across all categories, the first three and five leading regions respectively account for 42.2% and 59.9% of figures. Paris has a salient lead in the departmental ranking, while the first 10 departments (out of a hundred) account for 35.5% of figures. The city ranking further highlights Paris' lead, with the top ranking cities (Paris, Lyon and Marseille) also being the three major cities of the country. It is however surprising to observe that Neuilly-sur-Seine ([59,200 inhabitants](https://www.insee.fr/fr/statistiques/2011101?geo=COM-92051)) ranks fourth on the global ranking, followed by Boulogne-Billancourt ([120 205 inhabitants](https://www.insee.fr/fr/statistiques/2011101?geo=COM-92012)) and the 16th arrondissement of Paris, in front of Toulouse, the [fourth largest city of the country](https://www.insee.fr/fr/statistiques/2011101?geo=COM-31555). This is noticeable for scholars and executives, where Neuilly-sur-Seine and Boulogne-Billancourt produce more individuals than cities like Marseille and Lyon. This over-representation of affluent western Parisian suburbs questions the role played by the geographical concentration of economic capital in elite birthplaces. We note that out of 34,878 cities, only 2,231 are places of origin of at least one individual. Merging all arrondissements as "Paris" further highlights the high ranking of the capital, [a well studied historical case](https://books.openedition.org/psorbonne/868#anchor-resume). Within the arrondissements themselves, over half (51.1%) of global personalities come from the same five Parisian arrondissements (out of twenty).

<a id="figure-1"></a>

![Rankings](analysing/out/rankings.svg)

These descriptive rankings (<a href="#figure-1">Figure 1</a>) underline the peculiar cases of Neuilly-sur-Seine and Boulogne-Billancourt and justify the use of socio-economic variables for a thorough analysis and explanation of these observations.

<a href="#figure-2">Figure 2</a> gives us a geographical perspective of our dataset. We notice a high concentration around Paris and its peripheral municipalities, while the Nord department distinguishes itself by having multiple mid-size clusters. The weight of major cities is clearly distinguishable, as well as a significant concentration along the south-east coastline. The weight of Île-de-France is particularly evident on regional choropleths across all categories (<a href="#figure-7">Figure 7</a>). Plotting a map per Parisian arrondissement underlines the high count of elites coming from the West of Paris whereas the North-East is less represented in our dataset.

<a id="figure-2"></a>

![Bubble map](analysing/out/bubble_map.png)

<a id="figure-7"></a>

![Regional choropleth](analysing/out/choropleth_region.png)

<a id="figure-arrondissements"></a>

![Arrondissements choropleth](analysing/out/choropleth_arrondissements.png)

<br>

### 2. Statistical analysis

To move beyond a purely descriptive and visual analysis, we use socio-economic data to try to understand which characteristics are associated with variations in geographical elite counts. For example, our rankings — and our intuition — point towards a role played by a demographic proxy: if the probability of elite birth was constant across the country, our measured count would be linearly correlated with population censuses, give-or-take measurement errors. But our previous results also highlighted that other unobserved variables might be at stake, since this linear relationship doesn't always hold in our rankings. To choose socio-economic variables, we first conduct an exploratory screen by verifying the R², p-value and coefficients obtained when regressing each individual variable against personality count. At this stage however, variables explained in absolute quantities might only be a proxy of demography. For example, the count of universities in a department might contain information regarding local wealth and academic development, but remains conditional on population. We hence once again test those variables in a multivariate regression, using the demographic index as the initial variable to isolate the contribution of the tested variable when population effect is already taken into account. 

From this initial screening, we can choose variables that will then be used in log-log OLS regressions, modeling the observed count of personalities by place of birth at each geographical scale. To avoid building a model for each geographical scale and category (15 combinations), we solely focus on global count to ensure high sample sizes. Demographic index remains the shared initial variable among all models.  For our first model, at the regional level, we use the count of secondary schools per 10k inhabitants and the share of managers in the population (<a href="#table-1">Table 1</a>), in a 3-variable parsimonious model to match the small sample size (17 entities). We obtain a high R² (0.979), significant coefficients, and the Breusch-Pagan test does not reject homoscedasiticy, although its power is limited with such a small sample size.

<a id="table-1"></a>
**Table 1: Multivariate regression results, regional scale**
```
==============================================================================
Dep. Variable:                 global   R-squared:                       0.979
Model:                            OLS   Adj. R-squared:                  0.975
Method:                 Least Squares   F-statistic:                     206.0
No. Observations:                  17   AIC:                            -4.379
Df Residuals:                      13   BIC:                            -1.046
Df Model:                           3   Covariance Type:             nonrobust                                                                      
======================================================================================
                         coef    std err          t      P>|t|      [0.025      0.975]
--------------------------------------------------------------------------------------
const                 -3.8609      0.865     -4.464      0.001      -5.730      -1.992
demo_index             0.6620      0.044     15.148      0.000       0.568       0.756
TCRD_secondary_10k    -1.4838      0.534     -2.781      0.016      -2.636      -0.331
manager_share          0.6906      0.236      2.926      0.012       0.181       1.200
========================================================================================
Breusch-Pagan:    LM statistic: 6.4741    p-value: 0.09069
```

At the department scale, data availability led us to ignore Guyane and Guadeloupe, explaining the 98 department sample. Our variables include the share of income from assets in the total income (diversified income and asset ownership being a proxy of wealth), the rate of preparatory school students per ten thousand inhabitants, and the general poverty rate (<a href="#table-2">Table 2</a>). Our model obtains a high R² (0.862), significant coefficients and shows no heteroscedasticity. The positive coefficient of the poverty rate is paradoxical: it implies that the higher the rate of poverty of a department is, the higher the count of individuals is. This could nevertheless arise from this metric being a proxy of urbanization, since areas of wealth production (Paris, Lyon) are also those that attract or create high levels of poverty, leading to a certain degree of social polarisation.

<a id="table-2"></a>
**Table 2: Multivariate regression results, departmental scale**
```
==============================================================================
Dep. Variable:                 global   R-squared:                       0.862
Model:                            OLS   Adj. R-squared:                  0.857
Method:                 Least Squares   F-statistic:                     145.8
No. Observations:                  98   AIC:                             9.091
Df Residuals:                      93   BIC:                             22.02
Df Model:                           4   Covariance Type:             nonrobust                                         
========================================================================================
                           coef    std err          t      P>|t|      [0.025      0.975]
----------------------------------------------------------------------------------------
const                   -8.9188      0.844    -10.563      0.000     -10.595      -7.242
demo_index               0.7774      0.053     14.637      0.000       0.672       0.883
assets_revenue_share     0.6806      0.127      5.341      0.000       0.428       0.934
prepa_rate_10k           0.1438      0.030      4.775      0.000       0.084       0.204
poverty_rate             0.3955      0.122      3.244      0.002       0.153       0.638
========================================================================================
Breusch-Pagan :     LM statistic: 4.3151    p-value: 0.365
```

At the city scale, we previously mentioned that 32,647 out of 34,878 municipalities produced no individuals: our dataset is dominated by zeros, and a simple multivariate regression would violate OLS assumptions. We hence use a negative binomial regression (NB2), a model particularly suited for highly dispersed count data such as ours, that can accommodate the large number of zero observations. Despite the large sample size, BIC and AIC selection led us towards choosing a simple 4-variables model: we use the count of high schools, the count of preparatory schools per 100,000 inhabitants, and the count of higher education and research establishment per 100,000 inhabitants (<a href="#table-3">Table 3</a>). Those variables are mostly linked to education because those tackling economic aspects (revenue, poverty) were available for only five thousand cities. The dispersion parameter of the model ($\alpha = 0.429$) supports the choice of the negative binomial as it underlines that the amount of individuals varies much more between cities than what a basic count model would allow. Here, the demographic index is the strongest driver, and the presence of educational institutions brings a modest but significant explanatory power when city size is already accounted for. The same model is used for cities when all Parisian arrondissements are merged as "Paris", and results are similar. 

<a id="table-3"></a>
**Table 3: Negative binomial regression results, city scale**
```
==============================================================================
Dep. Variable:                 global   No. Observations:                34878
Model:               NegativeBinomial   Df Residuals:                    34873
Method:                           MLE   Df Model:                            4
converged:                       True   LL-Null:                       -11780.
Covariance Type:            nonrobust   LLR p-value:                     0.000
==========================================================================================
                             coef    std err          z      P>|z|      [0.025      0.975]
------------------------------------------------------------------------------------------
const                    -10.3987      0.146    -71.051      0.000     -10.686     -10.112
demo_index                 1.1251      0.020     56.322      0.000       1.086       1.164
all_HS_count               0.1127      0.049      2.317      0.020       0.017       0.208
prepa_schools_100k         0.1029      0.048      2.146      0.032       0.009       0.197
education_schools_100k     0.1280      0.024      5.294      0.000       0.081       0.175
alpha                      0.4289      0.040     10.807      0.000       0.351       0.507
==========================================================================================
```

Finally, for Paris' twenty arrondissements, we only consider the demographic index and a proxy of wealth given by the share of unemployment subsidies in income, in an OLS log-log regression (<a href="#table-4">Table 4</a>). We obtain a high R² (0.719) and significant p-values, with a negative coefficient for the unemployment proxy: the more unemployed people, the fewer individuals we count at the arrondissement level, which is opposite to the effect observed at the department level.

<a id="table-4"></a>
**Table 4: Multivariate regression results, arrondissement scale**
```
==============================================================================
Dep. Variable:                 global   R-squared:                       0.719
Model:                            OLS   Adj. R-squared:                  0.686
Method:                 Least Squares   F-statistic:                     21.73
No. Observations:                  20   AIC:                             37.43
Df Residuals:                      17   BIC:                             40.41
Df Model:                           2   Covariance Type:             nonrobust                                                                  
==============================================================================================
                                 coef    std err          t      P>|t|      [0.025      0.975]
----------------------------------------------------------------------------------------------
const                        -12.5498      2.971     -4.223      0.001     -18.819      -6.281
demo_index                     1.6058      0.267      6.004      0.000       1.041       2.170
unemployment_revenue_share    -2.5053      0.549     -4.560      0.000      -3.664      -1.346
==============================================================================================
Breusch-Pagan:     LM statistic: 2.8211     p-value: 0.244
```

We can now compare the values our models predict against those observed in our dataset. Such parity plots are highly informative with larger sample sizes, as they allow us to visualize the idiosyncrasies in residuals that our model fails to identify. We here use log-scaling, as the varying range of absolute amounts would blur results. At the departmental scale (<a href="#figure-3">Figure 3</a>), the Hauts-de-Seine department is the most striking overperformer: even when our models account for wealth and educational proxies, this affluent area west of Paris stands out. It shows the largest positive deviation from model prediction, with 306 observed individuals against 143.4 predicted, a 162.6 individuals difference (+113%) that no other positive outliers match (other observed/predicted differences range from +8.8 to +21.3 individuals). Negative outliers include Ardèche, Orne, Aube and Moselle, most being rather isolated parts of the territory. It is interesting to note that Seine-Saint-Denis, the Eastern neighbor of Hauts-de-Seine, is part of the underperformers: 87.3 individuals expected against 65 observed.

<a id="figure-3"></a>

![Parity Plot Departments](analysing/out/regression_multi_departments.png)

At the city scale (<a href="#figure-4">Figure 4</a>), results are more striking. Major cities — Paris, Lyon, Marseille, Lille, Bordeaux — tend to underperform when accounting for the demographic and educational-related variables of our model. Within Paris arrondissements, we note a clear dichotomy between underperformers (Paris 3, Paris 5, Paris 20, Paris 18, Paris 19) and those that perform as expected (Paris 7, Paris 8, Paris 6, Paris 16). Saint-Ouen-sur-Seine is a striking underperforming city, with 9.8 individuals expected but 0 observed: it is part of the Seine-Saint-Denis department. Neuilly-sur-Seine is our strongest overperformer, with 15 individuals expected and 106 observed, an excess of +605.4% over the predicted value. Boulogne-Billancourt follows a similar trend, with 18.5 expected individuals and 87 observed (+370%), both cities being part of the Hauts-de-Seine department.

<a id="figure-4"></a>

![Parity Plot Cities](analysing/out/regression_multi_city.png)


## Conclusion

### Results

Our descriptive study confirms that while France is an ["indivisible, secular, democratic and social Republic"](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000019240997/2022-01-22), our measurement-prone web-based approach underlines the expected finding of geographically concentrated elite origins. It is clear that prominent figures, those for which we could assess a place of birth from government websites and Wikipedia data, often come from urban and economically dense areas, in a relationship that doesn't only reflect the expected role played by the demographic factor. We observe a strong overrepresentation of affluent Paris suburbs such as the Hauts-de-Seine department, and more specifically cities such as Neuilly-sur-Seine and Boulogne-Billancourt, which clashes with the neighboring Seine-Saint-Denis department and negative outliers such as Saint-Ouen-sur-Seine.

The result of prominent figures originating from Paris and its Western suburbs falls in line with the extensive literature of elites sociology that highlights the role played by geographical and social factors such as the concentration of *Grandes Écoles*, political institutions, [symbolic, social and cultural capital](https://books.openedition.org/psorbonne/868) in Paris leading to those results. None of this is new under the sun: the sociology of elites has long described this concentration with far more depth and eloquence than this project can. What we find striking is that those phenomenons surface so clearly despite our messy, web-scraped data coming from heterogenous web pages riddled with missing profiles.



### Limitations

Our approach has a number of limitations.

First, Wikipedia provides a large part of our dataset. 12.1% of initially selected names (presidents, scholars, CEOs) directly come from the website, while 44.8% of places of birth are fetched on the platform. The first case depends entirely on Wikipedia coverage. In the second one, names come from official sources, only the place-of-birth lookup depends on Wikipedia, where we lose the least Wikipedia-documented individuals. For senators for example, we start with 1,943 official names, then rely on Wikipedia to find the place of birth of those names, leaving us with 1,478 results. Those 465 lost in the process illustrate the selection and notability bias inherent to Wikipedia biographical data, extensively documented by [Laouénan et al. (2022)](https://www.nature.com/articles/s41597-022-01369-4). We might assume that the geographical distribution of those missing individual is random to counter this argument, but we cannot analyse data we don't have access to: the reason why we don't have access to might be insightful itself, in a clear display of "dark data" described by David J. Hand. Instead of being an exhaustive sweep of the category we want to analyse, relying on a community-based website induces a significant prominence effect: we do not focus on elites in the broadest sense, but rather on those having a digital footprint. This doesn't undermine our results: it is still interesting to note that the trends we describe hold for those famous, renowned individuals.

Secondly, due to our imperfect scraping methods, our dataset is missing a significant number of individuals. We are for example missing 465 senators and 125 ministers, as well as many scholars and executives since the latter do not follow exhaustive lists: this missing data may bias our results.

Third, studying the *place of birth* is a fragile proxy that is biased by administrative and infrastructure constraints: the presence of hospitals and maternity wards strongly skew our dataset, as mothers most often give birth in city hospitals and rarely at home. But the place of birth remains a clear and recorded set of administrative information that is easy to analyse and we accept the potential measurement error towards large cities induced by this proxy. Moreover, identifying the exact childhood city of those individuals would be almost impossible, or would further reinforce the notoriety bias by retaining only extremely popular individuals whose biographical background is clearly documented.

Last, our results show correlations, not causality. For example, if the presence of elites is positively correlated with preparatory classes, the causality could be reversed, with preparatory classes being created there because of elites' presence. The limited scope of our study (the Fifth Republic) doesn't allow us to investigate the historical roots of such elements. Future work would need to use panel data to identify causal effects, for example in a DiD design, but we don't have access to such data yet.
