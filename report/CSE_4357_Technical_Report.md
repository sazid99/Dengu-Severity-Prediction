# Machine Learning-Based Prediction of Dengue Disease Severity Using Clinical and Hematological Features

**Authors:** Md Mahmuduzzaman Sazid (ID: 23303400); Md Shoaibul Islam (ID: 23303377)

**Affiliation:** Dept. of CSE, IUBAT, Dhaka, Bangladesh

**Emails:** mahmuduzzamansazid@gmail.com; sashoaib777@gmail.com

## Abstract

Dengue fever imposes a substantial seasonal public-health burden in Dhaka, Bangladesh, where timely clinical triage is important for identifying patients who may develop severe hemorrhagic complications. Yet early stratification of severe dengue remains an unsolved challenge: initial symptoms overlap, severe cases are often underrepresented in available clinical cohorts, and routine hematological predictors may encode target-defining criteria, creating deterministic leakage. To address these limitations, this study develops a leakage-controlled, sensitivity-oriented machine-learning framework for estimating a study-defined severity proxy at initial presentation. Specifically, five domain-driven features—`Joint_Pain_Score`, `Symptom_Score`, `Serology_Index`, `Leukopenia_Flag`, and `Prolonged_Leukopenia`—were derived from 1,000 Dhaka records, whose patient-level provenance and presentation timing are undocumented, and evaluated with Logistic Regression, Random Forest, and Gradient Boosting using a stratified 80/20 split and five-fold stratified cross-validation, alongside a Dummy baseline. Separately, a 10:1 cost-sensitive Random Forest was assessed under threshold optimization. On the held-out sample, this separate model achieved 100% recall (27/27 proxy-positive records; zero false negatives) at a score threshold of 0.40, with 0.265 precision and 102/200 records flagged. These sample-specific results illustrate a sensitivity–alert-burden trade-off and motivate prospective clinical evaluation; they do not establish clinical benefit or mortality reduction.

**Index Terms—** Dengue severity, clinical triage, hematological biomarkers, class imbalance, threshold optimization, machine learning.

## I. INTRODUCTION

Dengue outbreaks place substantial pressure on clinical services in Dhaka, Bangladesh. Early recognition of patients at risk of deterioration is important because symptoms may overlap during initial assessment, while timely reassessment and escalation can be constrained by high patient volumes. Predictive models based on routinely recorded variables have been investigated for dengue diagnosis and severity assessment [1]–[3].

The present analysis addresses two methodological problems. First, the binary response is constructed deterministically from `Outcome`, `Platelet_Count`, and `Body_Temperature`; supplying any of these label-defining variables to a classifier would expose the target rule. Second, the positive class is a minority, so accuracy at a default threshold can conceal missed positive labels. A sensitivity-oriented evaluation must therefore report recall alongside precision, false-positive burden, and probability-ranking metrics.

The study makes three contributions: (1) it explicitly excludes target-defining fields and fits preprocessing only within training folds; (2) it compares baseline and supervised models under stratified cross-validation; and (3) it reports a separate cost-sensitive threshold analysis and controlled ablation. The severity response is a study-defined proxy, not clinician-adjudicated severe dengue. Accordingly, the reported results are exploratory model-performance estimates, not evidence of clinical benefit or a recommendation for autonomous triage.

## II. LITERATURE REVIEW

Huang et al. developed machine-learning models for severe-dengue prognosis using demographic variables and day-one clinical and laboratory measurements. In their 798-patient cohort, 138 cases were severe; an artificial neural network achieved a mean ROC-AUC of 0.8324 (standard deviation 0.0268). The work demonstrates the potential of early routinely collected variables, while its cohort-specific design and call for external validation limit transportability to other populations [1].

Ho et al. evaluated models for identifying laboratory-confirmed dengue among 4,894 emergency-department patients with dengue-like illness. Models using age, temperature, white blood cell count, and platelet count achieved ROC-AUC values of approximately 0.838–0.859. Their endpoint was dengue diagnosis rather than prognosis of severe dengue; these discrimination values therefore cannot be interpreted as severity-prediction performance [2].

A 2026 systematic review and meta-analysis synthesized 146 dengue prediction studies, including 109 studies of severity. It reported pooled severity sensitivity of 0.85 and an overall AUC of 0.93; machine-learning models had a slightly higher pooled AUC than regression models (0.93 versus 0.90). However, 112 of the 146 studies were classified as having high risk of bias, and external validation was scarce. The review therefore supports the importance of validation and bias assessment rather than unqualified deployment claims [3].

Across these studies, differences in endpoints, populations, predictors, and validation strategies prevent direct ranking of model performance. The present analysis addresses a narrower methodological gap: a rule-derived target creates direct leakage risk, and an imbalanced held-out set makes threshold-specific sensitivity and alert burden relevant. Precision–recall analysis is particularly informative when positive labels are uncommon [4]. The results below distinguish the cross-validated balanced Random Forest from a separate 10:1 cost-sensitive estimator used for threshold analysis.

## III. METHODOLOGY

The proposed analysis follows a reproducible sequence from tabular-record inspection to a study-defined severity label, leakage-aware feature construction, stratified model validation, and threshold-specific performance assessment. The source file does not document record provenance, patient uniqueness, collection dates, or sampling procedures; record counts are therefore not asserted to represent unique patients.

[[ARCHITECTURE_FIGURES]]

The architecture separates label construction from model inputs. `Outcome`, `Platelet_Count`, and `Body_Temperature` contribute to the target rule and are excluded from predictors. A stratified split is made before fold-fitted scaling and encoding. The sensitivity-threshold estimator is distinct from the cross-validated balanced Random Forest.

## IV. EXPERIMENT

### A. Dataset and Target Construction

The analyzed file, `data/dhaka_region_dataset.csv`, contains 1,000 records and 19 source attributes. Its external provenance, sampling frame, patient linkage, and collection protocol are not documented. The study-defined response is `Severity = 1` when `Outcome = 1`, `Platelet_Count < 80,000`, and `Body_Temperature ≥ 39.0 °C`; otherwise, `Severity = 0`.

This threshold-derived proxy is not an official clinical classification and has not been independently adjudicated. It labels 863 records (86.3%) non-severe and 137 (13.7%) severe.

| Class | Records | Share |
|---|---:|---:|
| Non-severe | 863 | 86.3% |
| Severe | 137 | 13.7% |
| Total | 1,000 | 100.0% |

`Outcome`, `Platelet_Count`, and `Body_Temperature` are excluded from model predictors because they define the response. `Joint_Pain` is represented through an ordinal score, and the high-cardinality `Area` field is excluded. The resulting design matrix contains 18 predictors.

### B. Data Preprocessing and Exploratory Analysis

All 20 columns present after target construction had zero missing values, and no exact duplicate rows were found. `District` was constant (`Dhaka`) and was removed because it contained no discriminatory information. Categorical validation found only the expected values for gender, area type, house type, and joint-pain severity.

Interquartile-range fences flagged 7 temperature values below the lower fence, 9 platelet-count values above the upper fence, and 19 WBC-count values above the upper fence. These are diagnostic flags, not automatic grounds for deletion. Clinically plausible low platelet and WBC values were retained because clipping or removing hematological extremes could discard relevant observations. The source file does not document measurement units for the count variables.

Severe-labeled records had lower WBC counts than non-severe records (median 3,600 versus 5,200). A WBC-based flag (`WBC_Count < 4,000`) was present in 59.1% of severe-labeled and 27.9% of non-severe records. Mean fever duration was 4.46 days in severe-labeled records and 3.12 days in non-severe records; records with WBC below 4,000 also had longer mean fever duration than records without the flag (4.04 versus 2.95 days). These descriptive associations motivate an interaction feature but do not establish causality or clinical validity.

### C. Feature Engineering and Validation Protocol

Five deterministic features were constructed:

- `Joint_Pain_Score` maps Absent, Moderate, and Severe to 0, 1, and 2, respectively.
- `Symptom_Score = Headache + Retro_Orbital_Pain + Myalgia + Rash`, with a range of 0–4.
- `Serology_Index = NS1 + IgG + IgM`, with a range of 0–3.
- `Leukopenia_Flag = 1` when `WBC_Count < 4,000`, and 0 otherwise.
- `Prolonged_Leukopenia = Fever_Duration × Leukopenia_Flag`.

An 80/20 stratified train–test split was made with `RANDOM_STATE = 42` before scaling or resampling. The training partition contained 800 records (690 non-severe, 110 severe); the test partition contained 200 records (173 non-severe, 27 severe). No resampling was used.

Numeric features were standardized with `StandardScaler`; categorical features were one-hot encoded with `handle_unknown="ignore"`. Both transformations were placed in a `ColumnTransformer` within a scikit-learn `Pipeline`, so they were fitted independently within each training fold [6]. Four estimators were tuned using ROC-AUC scoring and shuffled five-fold `StratifiedKFold`: a `DummyClassifier` (`strategy`: `prior`, `most_frequent`); balanced Logistic Regression (`C`: 0.1, 1.0, 10.0; `max_iter=5000`); balanced Random Forest (`n_estimators`: 200, 400; `max_depth`: `None`, 6; `min_samples_leaf`: 1, 3; `max_features`: `sqrt`); and Gradient Boosting (`n_estimators`: 100, 200; `learning_rate`: 0.03, 0.1; `max_depth`: 1, 2; `min_samples_leaf`: 2, 5). Class-weighted learning addresses unequal error costs without changing the held-out class distribution [5].

Evaluation included mean cross-validation ROC-AUC, held-out accuracy, precision, recall, F1-score, ROC-AUC, and PR-AUC. Because precision–recall analysis emphasizes positive-class performance under imbalance [4], the threshold analysis also reports flagged records and alert rate. Probabilities were not calibrated, and no calibration-performance assessment was conducted.

## V. RESULT ANALYSIS & DISCUSSION

The best mean cross-validation ROC-AUC was 0.803 for the balanced Random Forest. At the default 0.50 threshold, Gradient Boosting and the Dummy model each achieved 0.865 accuracy while predicting no positive records, illustrating why accuracy alone is inadequate. The 10:1 cost-sensitive Random Forest used for threshold analysis is a separate estimator and must not be conflated with the balanced pipeline.

[[WIDE_RESULTS_TABLES_START]]

| Model | CV ROC-AUC | Accuracy | Precision | Recall | F1-score | Test ROC-AUC | PR-AUC |
|---|---:|---:|---:|---:|---:|---:|---:|
| Random Forest | **0.803** | 0.700 | 0.246 | 0.593 | 0.348 | 0.775 | 0.263 |
| Gradient Boosting | 0.801 | **0.865** | 0.000 | 0.000 | 0.000 | **0.780** | 0.262 |
| Logistic Regression | 0.788 | 0.635 | 0.244 | **0.815** | **0.376** | 0.770 | 0.253 |
| Dummy | 0.500 | **0.865** | 0.000 | 0.000 | 0.000 | 0.500 | 0.135 |

| Threshold | Recall | Precision | F1-score | Flagged records | Alert rate |
|---:|---:|---:|---:|---:|---:|
| 0.50 | 0.852 | 0.261 | 0.400 | 88 | 44.0% |
| 0.40 | **1.000** | 0.265 | 0.419 | 102 | 51.0% |
| 0.35 | **1.000** | 0.265 | 0.419 | 102 | 51.0% |
| 0.30 | 1.000 | 0.262 | 0.415 | 103 | 51.5% |

| Ablation | Test ROC-AUC | Recall at 0.35 | Precision at 0.35 | F1 at 0.35 | Flagged records |
|---|---:|---:|---:|---:|---:|
| Raw, unweighted RF | 0.779 | 0.074 | 0.167 | 0.103 | 12 |
| Raw, cost-sensitive RF | **0.793** | 1.000 | 0.262 | 0.415 | 103 |
| Engineered, unweighted RF | 0.770 | 0.111 | 0.188 | 0.140 | 16 |
| Engineered, cost-sensitive RF | 0.769 | 1.000 | **0.265** | **0.419** | 102 |

[[WIDE_RESULTS_TABLES_END]]

The 10:1 cost-sensitive estimator attained 100% recall at 0.40 and 0.35, detecting all 27 positive labels in the held-out sample. At either threshold, 102 of 200 records were flagged: 27 true positives and 75 false positives, yielding 0.265 precision and a 51.0% alert rate. The resulting confusion matrix is 98 true negatives, 75 false positives, 0 false negatives, and 27 true positives. A zero-false-negative observation among 27 positive labels is sample-specific; it does not establish zero future misses or a mortality benefit.

[[RESULT_FIGURES]]

The ablation shows that the unweighted raw-feature model had recall 0.074 at 0.35, while both cost-sensitive models reached 1.000. The engineered cost-sensitive model had 0.265 precision and 0.419 F1, compared with 0.262 precision and 0.415 F1 for the raw cost-sensitive model. Its ROC-AUC was lower (0.769 versus 0.793). The results therefore associate the large recall change primarily with cost weighting; they do not establish that feature engineering alone caused the increase. The measured unweighted baseline is 0.074, not 0.037.

The top impurity-based importances were `NS1` (0.168110), `Serology_Index` (0.159073), and `WBC_Count` (0.139643), followed by `Symptom_Score` (0.079121) and age (0.072750). Since NS1 is also included in the serology index, these correlated predictors can divide importance; the ranking is model-specific and not causal.

The clinical error trade-off is consequential. False negatives could delay reassessment, but the available data contain no mortality endpoint and cannot quantify mortality risk. Conversely, 75 false-positive alerts among 173 non-severe test records may increase observation, referral, and staffing burden. Threshold selection would require prospective evaluation with local clinicians and service-capacity measures; maximizing recall on this small test set is not sufficient.

The dataset source does not document consent, de-identification, or data-governance procedures. Fine-grained locality variables can create re-identification risk, so any future use requires data minimization, access controls, secure storage, and a lawful governance basis. The records are Dhaka-specific; performance and fairness across local subgroups or other regions are unknown. The deterministic label, undocumented provenance, small number of positive test records, absence of external validation, and lack of probability calibration limit interpretation. The serialized balanced Random Forest is distinct from the 10:1 cost-sensitive estimator that produced the threshold results; an implementation must not attribute those results to the serialized artifact.

## VI. CONCLUSION

This analysis compared four model families using a leakage-controlled preprocessing pipeline, stratified cross-validation, and a held-out test partition. A separate 10:1 cost-sensitive Random Forest achieved 1.000 recall at thresholds 0.40 and 0.35 on 27 positive labels, with 0.265 precision and a 51.0% alert rate. These findings quantify a sample-specific sensitivity–burden trade-off, not clinical effectiveness or reduced mortality.

Future work should establish data provenance and label validity, evaluate calibration, and conduct temporal and multi-center prospective validation against clinician-adjudicated outcomes. Longitudinal biomarker measurements and subgroup performance should be assessed under a clinician-governed protocol before considering operational use.

## REFERENCES

1. S.-W. Huang, H.-P. Tsai, S.-J. Hung, W.-C. Ko, and J.-R. Wang, “Assessing the risk of dengue severity using demographic information and laboratory test results with machine learning,” *PLOS Neglected Tropical Diseases*, vol. 14, no. 12, e0008960, 2020, doi: 10.1371/journal.pntd.0008960.
2. T.-S. Ho et al., “Comparing machine learning with case-control models to identify confirmed dengue cases,” *PLOS Neglected Tropical Diseases*, vol. 14, no. 11, e0008843, 2020, doi: 10.1371/journal.pntd.0008843.
3. F. M. Delpino et al., “Global performance of predictive models for dengue severity, hospitalization and mortality: A systematic review and meta-analysis of 146 studies,” *International Journal of Infectious Diseases*, vol. 170, Art. no. 108879, 2026, doi: 10.1016/j.ijid.2026.108879.
4. T. Saito and M. Rehmsmeier, “The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets,” *PLOS ONE*, vol. 10, no. 3, e0118432, 2015, doi: 10.1371/journal.pone.0118432.
5. H. He and E. A. Garcia, “Learning from imbalanced data,” *IEEE Transactions on Knowledge and Data Engineering*, vol. 21, no. 9, pp. 1263–1284, 2009, doi: 10.1109/TKDE.2008.239.
6. F. Pedregosa et al., “Scikit-learn: Machine learning in Python,” *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, 2011.
