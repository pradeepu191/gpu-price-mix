# What moves an average GPU rental price?

*Twelve days of Vast.ai listings, 20 November to 3 December 2026. Deepu Pradeep.*

## The short version

I recorded every listing for eleven datacenter GPU models on Vast.ai (a marketplace where owners rent out GPUs by the hour) every two hours for twelve and a half days. Ten are shown here. The eleventh, the GB200, had one unchanging price. Then I asked what makes the average asking price move.

- **Mostly, it is not prices anyone can act on.** In 7 of 10 models, the biggest cause of movement was sellers changing the asking price on cards that were already taken. It tied for biggest in one more. For the H100 SXM, that was 3.46 points of a typical 3.75% move.
- **The average asking price sits above what new renters lock in.** By 17% for the H100 SXM, and by 9% to 11% for three other models.
- **The listings themselves have holes.** Without correcting for that, most of the "cards coming and going" in the data is cards that were simply not shown.

This matters because GPU rental prices are becoming a traded benchmark. An average of listed prices is the easiest index to build, and these results show three ways it can mislead.

## What I measured

A snapshot is a saved copy of every listing at one moment. I have 151 of them, two hours apart. Vast lists one machine several times, as bundles of 1, 2, 4 or 8 cards (a card is one physical GPU), so I count each card once. Each card is either rentable or taken at each snapshot.

Between two snapshots, the average asking price of a model can change for three reasons. They add up exactly to the change.

1. The price changed on a card that was taken at both snapshots. Nobody could rent at either price.
2. The price changed on a card that was rentable at one snapshot or both.
3. Cards entered or left the listings. This is the mix effect: the average moves although no price did.

## Finding 1: most movement comes from cards nobody can rent

![What moves the average asking price, by GPU model](step_parts.png)

In the three models at the top, nearly all the movement comes from the first cause. These prices also go back and forth instead of trending. Over the twelve days, the average H100 SXM price on taken cards travelled a total distance of 519% of the price and ended 0.7% below where it started. For the H100 NVL it travelled 583% and ended 1.6% higher.

Does anyone pay these prices? Vast's own documentation says a rental contract locks in the price at the time of rental, and it cannot be changed afterward ([source](https://docs.vast.ai/documentation/host/hosting-overview)). So a new asking price on a taken card is paid by nobody until that card is rented again.

Not every such move is noise. The H200 is the counterexample: its prices on taken cards ended 43% higher, which looks like a real repricing. A seller who raises the price on a rented card may be showing the true price for the next renter. The point is narrower. You cannot tell which it is from the listing alone.

## Finding 2: the asking average overstates what renters lock in

When a card is rentable at one snapshot and taken at the next, a rental most likely started, at the price shown while it was free. I call that the locked-in price. It is the closest thing to an executed trade (a deal that actually happened) in listing data.

| Model | Rentals starting per hour (cards) | Average asking price | Average locked-in price | Asking is higher by |
| --- | --- | --- | --- | --- |
| H100 SXM | 2.2 | $2.85 | $2.44 | 17% |
| H100 NVL | 0.9 | $3.62 | $3.26 | 11% |
| H200 | 5.8 | $6.12 | $5.55 | 10% |
| H200 NVL | 7.0 | $4.49 | $4.11 | 9% |
| A100 SXM4 | 8.7 | $1.01 | $0.95 | 7% |
| A100 PCIE | 7.3 | $0.75 | $0.72 | 3% |
| B200 | 6.6 | $9.24 | $8.94 | 3% |
| B300 | 4.1 | $10.70 | $10.72 | 0% |
| H100 PCIE | 0.7 | $2.58 | $2.58 | 0% |
| L40S | 6.1 | $0.66 | $0.69 | minus 4% |

One pattern may explain the gap. In every model, the asking price of a card that stayed free fell on average from one snapshot to the next. In most models, the price of a card that stayed taken rose slightly. My reading is that sellers cut the price of an idle card until it rents, and some raise it once it has. That is a guess about motive.

The table also shows how thin this market is. About two H100 SXM cards are rented per hour. An average built from so few rentals is noisy even when no price changes: in a simulation, 20 random rentals landed within about 18% of the market average on either side. With the back-and-forth cards from Finding 1 set aside it was still about 10%. And 20 is far more than an hour provides.

## Finding 3: the listings have holes

Vast's search does not return every live machine. In a direct test, 10 of 10 machines missing from a search answered when asked for by their id. My recorder now asks for missing machines one by one, and gaps remain. Across the twelve days a card went missing 24,598 times. In 92% of cases it was back within six hours, and 86% of those came back at the same price.

Before I filled those short gaps, cards "entering or leaving" looked like the main cause of movement in several models. After, real turnover was a handful of cards per two hours. Anyone building an average from this kind of feed will see mix effects that are not real unless they check.

Real mix effects exist too. On 24 November, 38 H100 SXM cards from one seller left the listings. They were the cheapest in that market. Their exit alone pushed the average up by about 11% while no price changed.

## What I predicted, and what happened

On 25 November I wrote down four predictions, then tested them only on the 89 snapshots collected afterward. They are in [predictions.md](predictions.md). I did not commit that file until 2 December, so the date rests on my word and not on a timestamp.

| Prediction | Result on new data | Verdict |
| --- | --- | --- |
| H100 SXM: moves on taken cards are above 80% of a typical move | 90% | Held |
| Moves on taken cards are the largest cause in at least 8 of 10 models | 7 of 10 | Failed |
| H100 SXM asking average is at least 15% above the locked-in price | 13% | Failed, narrowly |
| Prices fall on cards that stay free and rise on cards that stay taken | Fell in 10 of 10 models. Rose in 6 of 10 | Half held |

I report the misses because they show how far to trust the rest. The direction of each finding survived new data. The exact sizes did not, and they vary a lot by model.

## Limits

- **One marketplace, twelve days.** Vast is the low-price end of GPU rental. None of this may hold for larger clouds or longer periods.
- **"Taken" is what the listing shows.** A card could be held back by its seller instead of rented. Either way nobody could rent it at that price.
- **Snapshots are two hours apart.** Rentals that start and end in between are missed, and the locked-in price can be up to two hours stale.
- **This is about averages of listed prices only.** Indexes built from executed trades are designed to avoid these problems, and nothing here measures them.

## How this was built

Code and tests are in this repository. The recorder is in `collectors/`, the analysis behind every number here is `analysis/repricing.py` and `analysis/noise_study.py`, and the chart is drawn by `analysis/note_chart.py` from `notes/step_parts.csv`. Claude wrote most of the code with me directing and checking it. Raw listings are not published, because the sites' terms limit redistribution. No sellers or machines are identified.
