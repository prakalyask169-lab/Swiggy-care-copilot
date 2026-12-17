\# Modelling report



\## Part B

Task 1: 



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



