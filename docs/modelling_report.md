# \# Modelling report

# 

# \## Part B

## Task 1:



\###Customer segments



Customer table: 1048 customers, standardised orders\_last\_90d, avg\_order\_value\_inr and customer\_tenure\_days.



&#x20;   K   inertia   silhouette

&#x20;   2   1473.63   0.5337

&#x20;   3    465.91   0.7000

&#x20;   4    362.45   0.5825

&#x20;   5    305.30   0.5770

&#x20;   6    260.36   0.4918



I chose K = 3. The silhouette score is highest at K = 3 (0.7000) and falls for every larger K. Inertia drops by about 68% from K = 2 to     K = 3 but only 15 to 22% at each later step, so the elbow is at K = 3. Three clear segments are also easy for the care team to act on.



\### Segment profile (K = 3)



&#x20;   segment  customers  orders\_last\_90d  avg\_order\_value\_inr  customer\_tenure\_days  order\_refund\_rate\_pct

&#x20;   0        366        2.22             325.95               60.99                 11.41

&#x20;   1        412        14.00            278.58               704.57                9.90

&#x20;   2        270        5.12             740.00               510.99                12.78



Segment names:

\- Segment 0, New occasional customers: few orders, very short tenure.

\- Segment 1, Loyal regulars: frequent orders, long tenure, small baskets.

\- Segment 2, Big-basket customers: highest order value, moderate frequency.



Big-basket customers have the highest refund rate (12.78%) and loyal regulars the lowest (9.90%), against 10.675% overall.





## Tasks 2 and 3:

Split and baseline



\### Split (80/20, random\_state=42, stratified on refund\_requested)



| part | rows | no refund (0) | refund (1) |

| train | 3200 | 2858 | 342 |

| test | 800 | 715 | 85 |



The refund rate (10.675%) is preserved in both parts.



\### Always predict "no refund"



Test accuracy: 0.8938



Accuracy is a poor measure here because only about 11% of orders end in a refund, so a model that never predicts a refund is already about 89% accurate while catching none of the refunds the care team wants to prevent. We need precision, recall, F1 and ROC AUC, which measure how well the rare refund class is found.



\### Logistic regression (scaler fitted on the training part only)



| metric | value |

| precision | 0.9 |

| recall | 0.2118 |

| F1 | 0.3429 |

| ROC AUC | 0.7908 |



Confusion matrix (test set, threshold 0.5):



| predicted no refund | predicted refund |

| actual no refund | 713 | 2 |

| actual refund | 67 | 18 |



At the default 0.5 threshold the model is very cautious. It is right 90% of the times it predicts a refund, but it catches only 18 of the 85 real refunds. This is why the threshold is tuned later with a cost.





## Task 4: Ensembles and cross-validation

|model|precision|recall|F1|test ROC AUC|CV mean AUC|CV std|train AUC|train minus CV|
|-|-|-|-|-|-|-|-|-|
|logistic regression|0.9|0.2118|0.3429|0.7908|0.765|0.0299|0.791|0.026|
|random forest|0.9444|0.2|0.3301|0.7298|0.7372|0.019|1.0|0.2628|
|xgboost|0.6786|0.2235|0.3363|0.7195|0.7271|0.0166|0.9934|0.2663|

Random forest out-of-bag score (accuracy): 0.9056



Overfitting check (training AUC minus 5-fold CV mean AUC):

\- Logistic regression: 0.791 vs 0.765, a gap of 0.026, so there is no meaningful overfitting.

\- Random forest: 1.0 vs 0.7372, a gap of 0.2628, so it overfits strongly (it fits the training rows almost perfectly).

\- XGBoost: 0.9934 vs 0.7271, a gap of 0.2663, so it also overfits strongly.



Logistic regression has the best test ROC AUC (0.7908) and CV mean AUC (0.765), so the more complex models do not yet beat the simple one. Tuning in the next task should reduce the overfitting of the two ensembles.



\### Confusion matrices at threshold 0.5 (test set, task 4 models)



| model | TN | FP | FN | TP |

|---|---|---|---|---|

| logistic regression | 713 | 2 | 67 | 18 |

| random forest | 714 | 1 | 68 | 17 |

| xgboost | 706 | 9 | 66 | 19 |



## Task 5: Tuning



| model | search | combinations evaluated | best CV AUC | test precision | test recall | test F1 | test ROC AUC |

| random forest | GridSearchCV | 9 | 0.7631 | 1.0 | 0.1765 | 0.3 | 0.7814 |

| xgboost | RandomizedSearchCV | 12 | 0.7759 | 0.9474 | 0.2118 | 0.3462 | 0.7896 |



best\_params\_ for random forest: {'max\_depth': 8, 'min\_samples\_leaf': 20}



best\_params\_ for xgboost: {'subsample': 0.7, 'n\_estimators': 100, 'min\_child\_weight': 1, 'max\_depth': 2, 'learning\_rate': 0.05}



XGBoost search space size: 324 combinations



Champion by cross-validated AUC: xgboost



Scoring metric: ROC AUC. It does not depend on one threshold and is not fooled by the 89/11 class imbalance, unlike accuracy.



GridSearchCV tried every combination (9). RandomizedSearchCV tried only 12 random picks out of 324 possible combinations, which keeps the XGBoost search fast.



The champion was chosen by cross-validated AUC, not by test score: XGBoost (0.7759) beat the random forest (0.7631). The best untuned baseline, logistic regression (CV AUC 0.765), is saved as model\_v1.pkl and the champion as model\_v2.pkl.









## Task 6: Decision threshold with a cost

|threshold|TN|FP|FN|TP|precision|recall|F1|total cost INR|
|-|-|-|-|-|-|-|-|-|
|0.2|654|61|46|39|0.39|0.4588|0.4216|6435|
|0.3|695|20|58|27|0.5745|0.3176|0.4091|7260|
|0.4|708|7|61|24|0.7742|0.2824|0.4138|7425|
|0.5|714|1|67|18|0.9474|0.2118|0.3462|8055|

Cheapest threshold: 0.2 with total cost INR 6435



Cost model: each false positive costs INR 15 and each false negative costs INR 120. The threshold with the lowest total cost is recorded as RISK\_THRESHOLD in src/predict.py.



Limitation: This threshold was chosen on the test set, which is one of the two exceptions the brief allows, so the cost figures are slightly optimistic.







## Task 7: Regularization and interpretation

### L2 versus L1 logistic regression (solver: saga, C = 0.1)

|penalty|coefficients|exactly zero|test ROC AUC|
|-|-|-|-|
|L2|41|0|0.7923|
|L1|41|25|0.7979|

Features removed by L1: order\_value\_inr, delivery\_distance\_km, promised\_eta\_min, customer\_age, customer\_tenure\_days, is\_high\_value\_order, order\_month, order\_dayofweek, is\_weekend, delay\_ratio, value\_per\_item, membership\_level\_code, city\_tier\_Metro, city\_tier\_Tier-2, cuisine\_category\_North Indian, cuisine\_category\_South Indian, payment\_mode\_Card, payment\_mode\_Cash on Delivery, payment\_mode\_Wallet, weather\_Clear, weather\_Rain, segment\_0, segment\_1, segment\_2, distance\_band\_2-4 km

### Random forest (tuned settings)

Out-of-bag score: 0.9028

|feature|impurity importance|permutation importance (AUC drop)|
|-|-|-|
|delay\_min|0.2516|0.0338|
|delay\_ratio|0.2138|0.0419|
|actual\_delivery\_min|0.1752|0.0156|
|restaurant\_rating|0.0516|0.0239|
|promised\_eta\_min|0.0289|-0.002|
|value\_per\_item|0.0275|-0.0001|
|avg\_order\_value\_inr|0.0273|0.0002|
|order\_hour|0.0268|-0.0046|
|delivery\_distance\_km|0.0256|-0.0032|
|order\_value\_inr|0.0243|-0.0004|





L1 and L2 used the same data and the same strength (C = 0.1), with the saga solver, because the default lbfgs solver does not support L1. L1 set 25 of the 41 coefficients exactly to zero (L2 set none), and its test ROC AUC (0.7979) was slightly higher than L2's (0.7923). The features L1 removed are listed above.



The random forest's out-of-bag score is 0.9028, only a little above the always-no-refund accuracy of 0.8938.



Business sense: the top features delay\_min, delay\_ratio and actual\_delivery\_min all describe how late the order was, and restaurant\_rating describes food quality, so they make business sense: customers mostly ask for refunds when an order arrives late or the restaurant is poor.



Features with no real signal: promised\_eta\_min, value\_per\_item, avg\_order\_value\_inr, order\_hour, delivery\_distance\_km and order\_value\_inr have impurity importance of 0.024 to 0.029 but permutation importance at or below zero (-0.0046 to 0.0002), so shuffling them does not hurt the model. Impurity importance ranks them highly only because they are continuous columns with many split points.







## Task 8: Fairness check (city tier)

Threshold used: 0.2

|group|test orders|actual refunds|share predicted risky|recall|precision|
|-|-|-|-|-|-|
|Metro|634|67|0.1104|0.4328|0.4143|
|Tier-2|166|18|0.1807|0.5556|0.3333|

Absolute gaps (Metro minus Tier-2):

* demographic parity (share predicted risky): 0.0703
* equalized odds, recall: 0.1227
* equalized odds, precision: 0.081



Test sample sizes: Metro has 634 orders (67 refunds) and Tier-2 has 166 orders (18 refunds). With so few Tier-2 refunds, one order moves its recall by about 0.056, so the gaps are indicative only.



Verdicts (absolute gaps, threshold 0.2, a gap under about 0.10 is treated as small):

\- Demographic parity gap 0.0703: acceptable. Tier-2 orders are flagged somewhat more often (18.1% vs 11.0%), which costs only INR 15 per extra check and does not deny anyone a refund.

\- Equalized odds, recall gap 0.1227: borderline, slightly above 0.10. The model catches more real refunds in Tier-2 (0.5556) than in Metro (0.4328), so Metro refunds are the ones missed more often. With 18 Tier-2 refunds the gap is about two orders, so I consider it acceptable for now but worth monitoring.

\- Equalized odds, precision gap 0.081: acceptable. Tier-2 flags are correct less often (0.3333 vs 0.4143), meaning slightly more unnecessary checks there.



Mitigation I would try if a gap were not acceptable: choose a separate threshold for each city tier, for example a slightly lower threshold for Metro to raise its recall, and check the total INR cost again. Collecting more Tier-2 data would also make these estimates more reliable.







