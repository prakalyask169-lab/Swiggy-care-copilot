# EDA findings

Computed on the raw orders file (4080 rows, duplicates included).

## (a) Five-number summary and skewness

                           min      Q1  median     Q3     max  skewness
    order_value_inr       95.0  244.75   312.0  430.0  8874.0    12.342
    delivery_distance_km   0.4    2.40     3.7    5.4    14.0     1.059
    actual_delivery_min   13.0   39.00    49.0   59.0   290.0     2.629
    restaurant_rating      2.5    3.70     4.1    4.4     5.0    -0.139

Most skewed column among the four columns is order_value_inr with skewness 12.342 because a small number of very large orders, upto INR9000, stretch the right tail far above the median

## (b) Outliers by the 1.5 x IQR rule

                          lower fence  upper fence  outliers
    order_value_inr            -33.12       707.88     421.0
    delivery_distance_km        -2.10         9.90     106.0
    actual_delivery_min          9.00        89.00     108.0
    restaurant_rating            2.65         5.45      13.0

## (c) Correlation with refund_requested (sorted by absolute value)

                          correlation
    actual_delivery_min        0.3343
    restaurant_rating         -0.1204
    order_hour                 0.0769
    items_count                0.0512
    orders_last_90d           -0.0337
    avg_order_value_inr        0.0334
    delivery_distance_km       0.0197
    promised_eta_min           0.0170
    customer_tenure_days      -0.0154
    customer_age              -0.0062
    order_value_inr            0.0004

## (d) Refund rate (percent) by group

### By city_tier

               refund rate %
    city_tier               
    Metro              10.06
    Tier-2             13.13

### By payment_mode

                      refund rate %
    payment_mode                   
    Card                      10.95
    Cash on Delivery          12.07
    UPI                       10.01
    Wallet                    11.48

### By weather

             refund rate %
    weather               
    Clear             9.79
    Rain             14.47
