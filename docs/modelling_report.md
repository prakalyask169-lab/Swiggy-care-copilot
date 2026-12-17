\# Modelling report



\## Part B

Task 1: Customer segments



Customer table: 1048 customers, standardised orders\_last\_90d, avg\_order\_value\_inr and customer\_tenure\_days.



&#x20;   K   inertia   silhouette

&#x20;   2   1473.63   0.5337

&#x20;   3    465.91   0.7000

&#x20;   4    362.45   0.5825

&#x20;   5    305.30   0.5770

&#x20;   6    260.36   0.4918



I chose K = 3. The silhouette score is highest at K = 3 (0.7000) and falls for every larger K. Inertia drops by about 68% from K = 2 to     K = 3 but only 15 to 22% at each later step, so the elbow is at K = 3. Three clear segments are also easy for the care team to act on.

