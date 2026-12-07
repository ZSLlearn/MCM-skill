# 数据源目录（浏览版）

> 由 `tools/data_sources/catalog.json` 生成（2026-11-08）。
> 检索/引用请用 `python tools/data_sources/scripts/lookup.py ...`；本表只用于快速浏览。
> `direct` = 无需登录/订阅/重格式即可直接下载；`account/subscription/heavy-format` 见访问提示。
> 许可/访问条款以源站当前说明为准。

## Academic repositories

| ID | 数据源 | 题型 | 领域 | 访问 | 访问摩擦 | 许可 |
|---|---|---|---|---|---|---|
| dryad | [Dryad](https://datadryad.org/) | A, C, E | biology, environment, science, data | web, api | direct | CC0 for many records; check per dataset |
| figshare | [Figshare](https://figshare.com/) | A, B, C, D, E, F | general, science, data, figures | web, api | direct | Per record; check DOI/license |
| harvard_dataverse | [Harvard Dataverse](https://dataverse.harvard.edu/) | A, B, C, D, E, F | general, social, science, data | web, api | direct | Per dataset; check terms/DOI |
| zenodo | [Zenodo](https://zenodo.org/) | A, B, C, D, E, F | general, science, data, code | web, api | direct | Per record; check DOI/license |

## Discovery

| ID | 数据源 | 题型 | 领域 | 访问 | 访问摩擦 | 许可 |
|---|---|---|---|---|---|---|
| google_dataset_search | [Google Dataset Search](https://datasetsearch.research.google.com/) | A, B, C, D, E, F | general, data discovery | web | direct | Discovery only; license per source |

## Energy & agriculture

| ID | 数据源 | 题型 | 领域 | 访问 | 访问摩擦 | 许可 |
|---|---|---|---|---|---|---|
| aquastat | [AQUASTAT](https://www.fao.org/aquastat/) | C, E, F | water, agriculture, environment | web, download | direct | FAO terms |
| faostat | [FAOSTAT](https://www.fao.org/faostat/) | C, E, F | agriculture, food, environment, trade, economics | web, api, bulk | direct | FAO terms; check dataset-specific license |
| iea | [International Energy Agency Data](https://www.iea.org/data-and-statistics) | C, E, F | energy, environment, policy | web, download | subscription | Some datasets free; many licensed |
| irena | [IRENA Renewable Energy Statistics](https://www.irena.org/Data) | C, E, F | energy, environment, policy | web, download | direct | IRENA terms; check attribution requirements |
| eia | [US Energy Information Administration](https://www.eia.gov/opendata/) | C, E, F | energy, environment, economics | web, api, bulk | direct | US federal public domain |

## Environment & climate

| ID | 数据源 | 题型 | 领域 | 访问 | 访问摩擦 | 许可 |
|---|---|---|---|---|---|---|
| copernicus_cds | [Copernicus Climate Data Store](https://cds.climate.copernicus.eu/) | A, C, E | climate, weather, environment | web, api | account, heavy-format | Copernicus license; free and open |
| global_forest_watch | [Global Forest Watch](https://www.globalforestwatch.org/) | C, E, F | forest, environment, land use, climate | web, api, download | direct | Check per dataset/source |
| google_earth_engine | [Google Earth Engine](https://earthengine.google.com/) | A, C, D, E | earth observation, environment, geospatial, climate | web, api | account, heavy-format | Google Earth Engine terms; dataset-specific licenses |
| nasa_earthdata | [NASA Earthdata](https://earthdata.nasa.gov/) | A, C, D, E | climate, earth observation, environment, geospatial | web, api, bulk | account, heavy-format | NASA open data; registration/API key may be required |
| noaa_ncei | [NOAA National Centers for Environmental Information](https://www.ncei.noaa.gov/) | A, C, E | climate, weather, ocean, environment | web, api, bulk | direct | US federal public domain |
| sentinel_hub | [Sentinel Hub / Copernicus Sentinel data](https://www.sentinel-hub.com/) | A, C, D, E | earth observation, environment, geospatial | web, api | account, heavy-format | Copernicus Sentinel data terms; service tiers vary |
| epa | [US Environmental Protection Agency Data](https://www.epa.gov/enviro/) | C, E, F | environment, health, policy, water, air | web, api, bulk | direct | US federal public domain |
| usgs_earthexplorer | [USGS EarthExplorer](https://earthexplorer.usgs.gov/) | A, C, D, E | geospatial, geology, land cover, water, environment | web, bulk | direct | US federal public domain |

## Geospatial & transport

| ID | 数据源 | 题型 | 领域 | 访问 | 访问摩擦 | 许可 |
|---|---|---|---|---|---|---|
| gadm | [GADM](https://gadm.org/) | D, E, F | geospatial, administrative boundaries | web, bulk | direct | Free for academic/non-commercial use; check current terms |
| natural_earth | [Natural Earth](https://www.naturalearthdata.com/) | D, E, F | geospatial, cartography, boundaries | web, bulk | direct | Public domain |
| nyc_tlc | [NYC Taxi & Limousine Commission Trip Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) | B, C, D | transport, urban, geospatial | web, download | direct | NYC Open Data terms |
| osm | [OpenStreetMap](https://www.openstreetmap.org/) | B, D, E, F | geospatial, transport, urban, networks | web, api, bulk | direct | ODbL 1.0; attribution and share-alike |
| transit_land | [Transitland / GTFS feeds](https://www.transit.land/) | B, D, E | transport, urban, geospatial | web, api, download | direct | Per agency/feed; check each feed |
| bts | [US Bureau of Transportation Statistics](https://www.transtats.bts.gov/) | B, C, D | transport, economics, safety | web, bulk | direct | US federal public domain |

## Government open data

| ID | 数据源 | 题型 | 领域 | 访问 | 访问摩擦 | 许可 |
|---|---|---|---|---|---|---|
| china_data_gov | [China Government Open Data (data.gov.cn)](https://www.data.gov.cn/) | C, D, E, F | general, economics, environment, transport, policy | web, bulk | direct | Per dataset; check terms |
| data_gov | [Data.gov](https://data.gov/) | C, D, E, F | general, economics, environment, health, transport, policy | web, api, bulk | direct | Mostly US public domain; check per dataset |
| data_gov_uk | [data.gov.uk](https://www.data.gov.uk/) | C, D, E, F | general, economics, environment, transport, policy | web, api, bulk | direct | Open Government Licence v3.0 unless noted |
| eu_open_data | [EU Open Data Portal](https://data.europa.eu/en) | C, D, E, F | general, economics, environment, transport, policy | web, api, bulk | direct | Mostly CC BY 4.0; check per dataset |
| china_nbs | [National Bureau of Statistics of China](https://data.stats.gov.cn/) | C, E, F | economics, social, population, environment | web, bulk | direct | Official statistics terms; check site |
| sec_edgar | [SEC EDGAR](https://www.sec.gov/edgar/searchedgar/companysearch) | C, F | finance, business, policy | web, api, bulk | direct | US federal public domain; SEC fair-access terms |
| us_bea | [US Bureau of Economic Analysis](https://www.bea.gov/data) | C, F | economics, trade, regional | web, api, bulk | direct | US federal public domain |
| us_bls | [US Bureau of Labor Statistics](https://www.bls.gov/data/) | C, F | labor, economics, social | web, api, bulk | direct | US federal public domain |
| us_census | [US Census Bureau Data](https://data.census.gov/) | C, D, E, F | population, economics, social, geospatial | web, api, bulk | direct | US federal public domain unless otherwise noted |

## Health

| ID | 数据源 | 题型 | 领域 | 访问 | 访问摩擦 | 许可 |
|---|---|---|---|---|---|---|
| cdc_wonder | [CDC WONDER](https://wonder.cdc.gov/) | C, E, F | health, population, social | web, api | direct | US federal public domain; privacy suppression applies |
| ihme_ghdx | [IHME Global Health Data Exchange](https://ghdx.healthdata.org/) | C, E, F | health, policy, population | web, download | account | Free for non-commercial use; registration/terms |
| who_gho | [WHO Global Health Observatory](https://www.who.int/data/gho) | C, E, F | health, social, policy | web, api, bulk | direct | WHO terms; many datasets CC BY-NC-SA 3.0 IGO |

## ML benchmarks

| ID | 数据源 | 题型 | 领域 | 访问 | 访问摩擦 | 许可 |
|---|---|---|---|---|---|---|
| huggingface_datasets | [Hugging Face Datasets](https://huggingface.co/datasets) | C | machine learning, NLP, vision, data | web, api, download | direct | Per dataset; check dataset card |
| kaggle | [Kaggle Datasets](https://www.kaggle.com/datasets) | C | machine learning, general, data | web, api, download | direct | Per dataset; verify license and provenance |
| openml | [OpenML](https://www.openml.org/) | C | machine learning, benchmark, data | web, api | direct | Per dataset; check license |
| uci | [UCI Machine Learning Repository](https://archive.ics.uci.edu/) | C | machine learning, benchmark, data | web, download | direct | Per dataset; often CC BY 4.0 |

## Networks & events

| ID | 数据源 | 题型 | 领域 | 访问 | 访问摩擦 | 许可 |
|---|---|---|---|---|---|---|
| acled | [ACLED](https://acleddata.com/) | C, D, F | conflict, events, policy, geospatial | web, api | account | Free for non-commercial use; registration/API key |
| gdelt | [GDELT Project](https://www.gdeltproject.org/) | C, D, F | events, media, social, policy, geospatial | web, api, bulk | direct | Free; cite GDELT |
| network_repository | [Network Repository](https://networkrepository.com/) | B, D | networks, graphs, complex systems | web, download | direct | Free for research; cite |
| snap | [Stanford Network Analysis Project (SNAP)](https://snap.stanford.edu/data/) | B, D | networks, social, graphs | web, download | direct | Free for research; cite dataset/source |

## Official statistics

| ID | 数据源 | 题型 | 领域 | 访问 | 访问摩擦 | 许可 |
|---|---|---|---|---|---|---|
| bis | [BIS Statistics](https://www.bis.org/statistics/) | C, F | finance, economics, policy | web, bulk | direct | BIS terms |
| eurostat | [Eurostat](https://ec.europa.eu/eurostat/web/main/data/database) | C, E, F | economics, social, environment, policy | web, api, bulk | direct | Free reuse with attribution; check dataset-specific terms |
| fred | [FRED (Federal Reserve Economic Data)](https://fred.stlouisfed.org/) | C, F | economics, finance, policy | web, api | direct | Free; FRED API terms; source-specific rights |
| imf | [IMF Data](https://data.imf.org/) | C, F | economics, finance, policy | web, api, bulk | direct | IMF terms; some datasets free |
| oecd | [OECD Data](https://data.oecd.org/) | C, E, F | economics, social, education, health, environment, policy | web, api, bulk | direct | OECD terms; some datasets free, some licensed |
| our_world_in_data | [Our World in Data](https://ourworldindata.org/) | C, E, F | economics, health, environment, energy, social | web, download, api | direct | CC BY 4.0 for most charts; check each chart/source |
| un_comtrade | [UN Comtrade](https://comtradeplus.un.org/) | C, F | trade, economics, policy | web, api | direct | UN terms; free basic access with limits |
| un_data | [UN Data](https://data.un.org/) | C, E, F | economics, social, development, environment, population | web, bulk | direct | UN terms; varies by source agency |
| unctadstat | [UNCTADstat](https://unctadstat.unctad.org/) | C, F | trade, development, economics | web, bulk | direct | UNCTAD terms |
| world_bank | [World Bank Open Data](https://data.worldbank.org/) | C, E, F | economics, development, social, health, environment | web, api, bulk | direct | CC BY 4.0 for most datasets; verify indicator metadata |

## Problem package

| ID | 数据源 | 题型 | 领域 | 访问 | 访问摩擦 | 许可 |
|---|---|---|---|---|---|---|
| comap_problem_package | [COMAP MCM/ICM problem package and attachments](https://www.contest.comap.org/undergraduate/contests/mcm/) | A, B, C, D, E, F | general | web, download | direct | COMAP contest terms |

## Social surveys

| ID | 数据源 | 题型 | 领域 | 访问 | 访问摩擦 | 许可 |
|---|---|---|---|---|---|---|
| ess | [European Social Survey](https://www.europeansocialsurvey.org/) | C, E, F | social, values, policy, survey | web, download | account | Free for research; registration/terms |
| gss | [General Social Survey](https://gss.norc.org/) | C, E, F | social, values, survey, policy | web, download | account | Free; registration may be required |
| icpsr | [ICPSR](https://www.icpsr.umich.edu/) | C, E, F | social, economics, health, policy | web, download | subscription, account | Some datasets restricted to member institutions |
| ipums | [IPUMS](https://www.ipums.org/) | C, E, F | population, social, economics, health | web, api | account | Free with registration; terms apply |
| pisa | [OECD PISA](https://www.oecd.org/pisa/) | C, E, F | education, social, policy | web, download | account, heavy-format | OECD terms; registration may be required |
| vdem | [V-Dem](https://www.v-dem.net/) | C, E, F | democracy, policy, social, governance | web, download | direct | Free; check current terms/license |
| wid | [World Inequality Database](https://wid.world/) | C, E, F | inequality, economics, policy | web, download | direct | Free with attribution; check terms |
| wvs | [World Values Survey](https://www.worldvaluessurvey.org/) | C, E, F | social, values, policy, survey | web, download | account | Free for research; registration/terms |
