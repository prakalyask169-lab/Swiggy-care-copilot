# Data audit

## Raw shape

4080 rows, 21 columns

## Exact duplicate rows

80

## Columns, data types and missing values

|Column|Data type|Missing|
|-|-|-|
|order\_id|str|0|
|customer\_id|str|0|
|order\_date|str|0|
|order\_hour|int64|0|
|city|str|0|
|city\_tier|str|0|
|cuisine\_category|str|0|
|membership\_level|str|0|
|payment\_mode|str|0|
|weather|str|0|
|items\_count|int64|0|
|order\_value\_inr|int64|0|
|delivery\_distance\_km|float64|0|
|promised\_eta\_min|int64|0|
|actual\_delivery\_min|int64|0|
|restaurant\_rating|float64|169|
|customer\_age|float64|195|
|customer\_tenure\_days|int64|0|
|orders\_last\_90d|int64|0|
|avg\_order\_value\_inr|int64|0|
|refund\_requested|int64|0|

## Numeric summary (df.describe())

|stat|order\_hour|items\_count|order\_value\_inr|delivery\_distance\_km|promised\_eta\_min|actual\_delivery\_min|restaurant\_rating|customer\_age|customer\_tenure\_days|orders\_last\_90d|avg\_order\_value\_inr|refund\_requested|
|-|-|-|-|-|-|-|-|-|-|-|-|-|
|count|4080.0|4080.0|4080.0|4080.0|4080.0|4080.0|3911.0|3885.0|4080.0|4080.0|4080.0|4080.0|
|mean|17.28|3.59|397.34|4.13|36.51|50.96|4.08|40.8|557.57|10.91|370.72|0.11|
|std|3.78|1.58|370.4|2.37|9.92|18.84|0.49|13.89|293.42|5.78|184.17|0.31|
|min|10.0|1.0|95.0|0.4|15.0|13.0|2.5|18.0|3.0|1.0|156.0|0.0|
|25%|14.0|2.0|244.75|2.4|29.0|39.0|3.7|28.0|417.75|5.0|262.0|0.0|
|50%|18.0|3.0|312.0|3.7|35.0|49.0|4.1|41.0|588.0|13.0|298.5|0.0|
|75%|20.0|5.0|430.0|5.4|42.0|59.0|4.4|53.0|755.0|15.0|355.0|0.0|
|max|23.0|9.0|8874.0|14.0|80.0|290.0|5.0|65.0|1309.0|22.0|963.0|1.0|





PART A :



TASK-5:

JUSTIFICATIONS/REASONS:



1.The 80 duplicate rows are removed leaving 4000 orders and order\_date converted with the explicit format %d-%m-%y.

2.The median is used for filling the missing values of restaurant\_rating and customer\_age as the median is not affected by the outliers.

&#x20; The median used for restaurant\_rating and customer\_age are 4.1 and 41.

3.The IQR rule flagged about 410 orders as is\_high\_value\_order. Deleting them would be wrong because they are genuine large orders and may carry refund information. Flagging keeps them available.



TASK-6:

JUSTIFICATIONS/REASONS:

1.The bin edges used as distance edges are 0,2,4,7,10,14 and every row lands in a band.

2.An alphabetical integer encoding would be wrong for this column because according to alphabetical order (Basic, Gold, Silver) gold becomes below silver while actually the order is Basic, Silver and Gold.

3.Scaling will happen in Part B not now because scaling now would use test-set statistics, which leaks information.

4.The cleaning median and the customer segments in Part B are computed on all rows, including future test rows. That's a small deliberate simplification.





&#x20;

