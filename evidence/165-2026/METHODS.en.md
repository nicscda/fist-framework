# Methods

## Data source

The source is the public 165 anti-fraud dashboard published by the National Police Agency.
The case period is 3 January 2026 to 18 August 2026.
Case dates in this label file fall between those two dates.
The population contains 53,544 cases.
Raw titles were normalized into 61 case types. The mapping is in `title_map.csv`.

This evidence package stores only case ids, dates, case types, technique ids, and category labels.
Case-summary original text is not included and can be looked up by case id on the source site.

## Sampling

Labeling all 53,544 cases with the chosen method would take longer than the available working time.
A stratified subset was drawn, then weighted back to the population.

Sampling rules:

- Stratify by the 61 normalized case types.
- Types with fewer than 300 cases were taken in full. Other types were capped at 300.
- For a capped type, cases from the earlier 300-case prompt experiment were kept first, then the rest were filled at random.
- The random seed is 20261229.
- The subset contains 8,477 cases. 41 types were taken in full, and 20 types were capped at 300.

Weighting: each case weight equals the type population divided by the type subset count.

Formula:

- Type weight `w_t = N_t / n_t`
- `N_t` is the actual count of type `t` in the 53,544-case source
- `n_t` is the count of type `t` in the 8,477-case subset
- The weighted estimate for a category is `Σ w_t` over subset cases assigned to that category
- The weighted share is the weighted estimate divided by 53,544

Lookup classification is determined only by case type, so the lookup weighted count equals the population of the types mapped to that category.
Model classification can split one type across categories, so each case is multiplied by its type weight before summing.

The nine-category distribution reports both methods:

- Lookup: subset count, weighted estimated count, and weighted estimated share
- Model classification: subset count, weighted estimated count, and weighted estimated share

The subset cap is 300 per type, so unweighted subset shares are not population shares of the 53,544 cases.
Site category shares always use the weighted estimates and are labeled as estimates. Subset counts are supporting figures only.

Script coverage and stage technique appearance rates are within-type rates.
The denominator is that type's subset count, without weighting.

## Labeling

Technique labels were produced by the local model `nvidia/GLM-5.3-Flash-FP4-Local`.
Inference ran on a local vLLM server bound to `127.0.0.1`.
Temperature was 0, with structured JSON Schema output.

Four prompt methods were compared on a 300-case experiment set stratified by case type, with seed 20261228:

- A: one request with the full technique catalog and no extra reasoning tokens.
- B: two stages. First select parent techniques, then answer only within those parents and their children.
- C: method A plus a sentence-by-sentence evidence step and 3 synthetic examples. The examples are not real 165 cases.
- D: the same prompt as C, plus up to 150 reasoning tokens.

Method D was chosen. The full prompt template is in `programs/label_prompt.md`. The technique catalog is a placeholder.
The user message contains only the case summary, not the case-type name, so the type name cannot steer the model.
When a sub-technique applies, the sub-technique is labeled and the parent is not repeated.

Nine-category labels were produced by the same model on all 8,477 cases with the v3 definitions.
The classification prompt is in `programs/classify_prompt.md`. The definition text is in `programs/definitions_v3.md`.
Classification likewise omits the case-type name. Temperature was 0, with structured output for a primary category and an optional secondary category.

## Quality

Technique precision and recall were estimated by sample review of the first 60 experiment cases.
The sampling review was performed by another language model, not by humans. The sample size is 60.

Review method: techniques from the four methods were merged into an unlabeled list.
Each technique was judged for summary evidence, and obvious misses shared by all four methods were recorded.

- Precision = labeled techniques with evidence / all labels from that method
- Recall = labeled techniques with evidence / (merged labels with evidence + recorded misses)

Chosen method D: precision 85.9% (267/311), recall 65.9%.
Recall is relative to the union of the four methods plus reviewer-noted misses. There is no independent human gold standard.

Rerun consistency used another 40 cases with the same prompt:

- Exact technique-set match: 22.5%
- Mean Jaccard: 0.72

Even at temperature 0, batched inference can still differ numerically.
A single case label is unstable, so conclusions should rest on aggregates.

## Classification experiment

Lookup maps the 165 case type to a nine-category label. The mapping is in `b2_type_nine.csv`.
Model classification reads the summary against the definitions and decision order.

The v1 definitions were run on all 8,477 cases: 5,136 agreed with lookup, agreement 60.59%, Cohen's kappa 0.5144.
A 300-case rerun agreed on the primary category in 282/300 cases (94.00%).

Definition revision:

- 60 disagreement cases covering the twelve most common conflict pairs were drawn.
- That 60-case sampling review was also performed by another language model, not by humans.
- v1 agreed with the review judgment on 52/60 of those cases.
- The first revision became v2: fake police remain IMPERSONATION even when a card is requested; fake customer service and platform verification moved to IMPERSONATION; hijacked acquaintance accounts moved to IMPERSONATION; lottery tips moved to INVESTMENT; romance or escort cases that turn into investment use INVESTMENT as the primary category.
- v2 reran the same 1,000 cases: agreement with lookup 58.20%, kappa 0.4844. The same 60 cases still agreed with the review judgment on 52/60. v2 treated the word 「專員」 as impersonation too often.
- The second revision became v3: loan or subsidy 「專員」 is not impersonation; switched gold jewelry belongs to PRODUCT_AND_SERVICE.
- v3 reran the same 1,000 cases: 574/1,000 agreed with lookup (57.40%), kappa 0.4768. The same 60 cases agreed with the review judgment on 54/60.
- v3 was then run on all 8,477 cases: 4,975/8,477 agreed with lookup (58.69%), kappa 0.491. The public model distribution uses this full rerun.

Agreement with lookup did not rise after revision because lookup follows the type name, while most disagreements come from a mismatch between the type name and the summary.
The revised definitions follow the summary more closely, so agreement with lookup is not expected to increase.

## Limitations

- The data are victim-perspective report summaries. Back-end or intra-group behavior rarely appears.
- Technique recall is limited. "No evidence in this data" does not mean the technique does not exist.
- Case-type names and summary content often disagree. Lookup labels are not summary labels.
- The data cover only Taiwan cases from January to August 2026.
- Sampling review was performed by another language model, not by humans, and had no second independent reviewer.

## Data-use statement

Case-summary original text is not included.
This package does not contain report summaries, victim names, phone numbers, account numbers, or other identifying content.
To check an individual case, look up the case id on the 165 anti-fraud dashboard source site.

## Field descriptions

### `labels.jsonl`

One subset case per line.

- `id`: case id
- `date`: case date
- `techniques`: labeled technique ids
- `category`: primary category assigned by the model with the v3 definitions

### `subset_types.csv`

- `id`: case id
- `case_type`: normalized case type

### `title_map.csv`

- `raw_title`: original source title
- `normalized_title`: normalized case type
- `rule`: normalization rule
- `count`: population count of that raw title

### `b1_type_script_family.csv`

- `case_type`: case type
- `population`: actual count of that type in the 53,544-case source
- `script`: matching script name; empty when no script matches
- `family_zh`: Chinese family name; empty when no script matches
- `family_id`: family id; empty when no script matches

### `b2_type_nine.csv`

- `case_type`: case type
- `population`: type population
- `primary`: lookup primary category
- `secondary`: lookup secondary category; empty when none

### `b3_script_nine.csv`

- `script`: script name
- `family_id`: family id
- `family_zh`: Chinese family name
- `primary`: script primary category
- `secondary`: script secondary category
- `stages`: number of stages

### `b4_script_stage_techniques.csv`

- `script`: script name
- `stage_id`: stage id
- `stage_description`: stage text
- `tech_id`: technique id cited by the script
- `script_tech_name`: technique name used in the script
- `exists`: whether the current framework still has this id
- `revoked`: whether the id is revoked
- `issue`: revocation or replacement note

### `technique_counts.csv`

- `id`: technique id
- `name`: technique name
- `cases`: subset cases labeled with the technique
- `weighted`: estimated count after summing type weights

### `category_distribution.csv`

- `id`: nine-category id
- `lookup_cases`: lookup subset count
- `lookup_weighted`: lookup weighted estimated count
- `lookup_share`: lookup weighted estimated share, denominator 53,544
- `model_cases`: model subset count
- `model_weighted`: model weighted estimated count
- `model_share`: model weighted estimated share, denominator 53,544

### `family_category.csv`

- `family`: family id; 「無對應劇本」 when no script matches
- `category`: lookup primary category
- `cases`: subset count
- `weighted`: weighted estimated count

### `script_coverage.csv`

- `id`: script id
- `name`: Chinese script name
- `name_en`: English script name
- `subset_cases`: subset count of the matching case type
- `cases_with_any_cited_technique`: subset cases labeled with at least one technique cited by the script
- `coverage`: coverage rate, denominator `subset_cases`

### `script_stage_rates.csv`

- `script_id`: script id
- `stage_id`: stage id
- `technique_id`: technique id
- `appearances`: subset cases of that type labeled with the technique
- `subset_cases`: subset count of that type, also the appearance-rate denominator
- `rate`: appearance rate, without weighting

### `site.json`

Aggregates used by the Data and methods page and by category, script, and technique pages.
It contains the methods text, technique evidence, weighted nine-category estimates, family-category rows, script coverage, and stage appearance rates.

### `METHODS.md` and `METHODS.en.md`

Chinese and English methods text.

### `programs/`

Sampling, labeling, classification, and aggregation programs, plus the chosen prompts and v3 definitions. See `programs/README.md`.
