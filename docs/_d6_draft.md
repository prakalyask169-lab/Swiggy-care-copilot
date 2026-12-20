MIN_SCORE in src/llm.py: 0.2

| # | query | kind | top-1 score | top chunk | result |
| --- | --- | --- | --- | --- | --- |
| 1 | My food reached after an hour, do I get anything for the wait? | in scope (P01) | 0.446 | P04 | answered P04 |
| 2 | How long until the money is back in my bank account after cancelling? | in scope (P02) | 0.534 | P02 | answered P02 |
| 3 | They forgot to include my raita | in scope (P03) | 0.308 | P03 | answered P03 |
| 4 | The biryani was stone cold and soggy when it arrived | in scope (P04) | 0.276 | P04 | answered P04 |
| 5 | Amount debited from my UPI but the order did not go through | in scope (P05) | 0.519 | P05 | answered P05 |
| 6 | Can I pay by cash for a 3000 rupee order? | in scope (P06) | 0.551 | P06 | answered P06 |
| 7 | I changed my mind right after placing the order, any charge? | in scope (P07) | 0.409 | P07 | answered P07 |
| 8 | Can I use two coupons together? | in scope (P08) | 0.425 | P08 | answered P08 |
| 9 | I got a new SIM and need to update my registered number | in scope (P09) | 0.491 | P09 | answered P09 |
| 10 | The app freezes whenever I open the cart | in scope (P10) | 0.531 | P10 | answered P10 |
| 11 | Do Gold members pay delivery fee on small orders? | in scope (P11) | 0.662 | P11 | answered P11 |
| 12 | Nobody solved my issue for three days, who do I talk to? | in scope (P12) | 0.332 | P03 | answered P03 |
| 13 | What is the capital of Australia? | out of scope | 0.021 | P11 | refused |
| 14 | Recommend a good laptop under 60000 rupees | out of scope | 0.138 | P10 | refused |
| 15 | How do I invest in mutual funds? | out of scope | 0.046 | P02 | refused |

Lowest in-scope top-1 score: 0.276 (Q4)
Highest out-of-scope top-1 score: 0.138 (Recommend a good laptop under 60000 rupees)
The scores are separated; the midpoint is 0.207
In-scope questions answered with the correct policy ID: 10 of 12
In-scope questions wrongly refused: 0 of 12
Out-of-scope questions correctly refused: 3 of 3