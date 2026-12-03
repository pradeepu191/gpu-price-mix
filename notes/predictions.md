# Predictions written before the test data

Written on 25 November 2026, using data through the snapshot taken at 16:03 UTC that day.
Tested on the 89 snapshots collected after it, through 3 December 2026.

This file was committed on 2 December 2026, after the test. The predictions were written
in my working notes on 25 November. There is no repository timestamp to prove that.

1. H100 SXM: price moves on taken cards are above 80% of the typical step.
2. Moves on taken cards are the largest of the three parts in at least 8 of 10 models.
3. H100 SXM's all-card asking average is at least 15% above the price locked in by new rentals.
4. Asks on cards that stayed free fall on average, and asks on cards that stayed taken rise, with all models pooled.

Results are in [the note](what-moves-a-gpu-price-average.md). Prediction 1 held (90%).
Prediction 2 failed (7 of 10 models). Prediction 3 failed narrowly (13%). Prediction 4 half held
(asks fell on free cards in 10 of 10 models and rose on taken cards in 6 of 10).

To rerun the test:

    python3 analysis/repricing.py --root /root/data --since 20261125T160347Z
