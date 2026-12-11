# gpu-price-mix

Companies rent GPUs (the chips that run AI) by the hour, and some groups now publish a daily "average rental price" for each kind of GPU, much like an average house price for a city. Contracts can even pay out based on those averages.

But an average can move for reasons that have nothing to do with prices changing. If more expensive machines happen to get rented today, the average goes up even though nobody raised their price.

This project collects regular snapshots of every datacenter GPU listed on [Vast.ai](https://vast.ai), a public rental marketplace, and tries to separate four things:

1. **Real price changes:** the same machines got cheaper or more expensive, at prices someone could rent at.
2. **Changes in what got rented:** prices stayed the same, but the average shifted because different kinds of machines were rented. Economists call this a *mix* or *composition* effect.
3. **Luck:** when only a handful of rentals happen in an hour, which ones they were is partly chance, so the average jumps around even if nothing changed.
4. **Prices nobody can act on:** a seller can change the asking price of a card that is already taken. Nobody pays the new price, but an average of listings still moves.

**The write-up so far: [What moves an average GPU rental price?](notes/what-moves-a-gpu-price-average.md)** It is two pages with one chart, written for readers new to the topic.

It is a work in progress. Everything below may change as more data comes in.

## What is collected

| Source | What | How often |
| --- | --- | --- |
| Vast.ai | Every offer for 11 datacenter GPU models (A100 through B300), both free and currently rented machines, with price, GPU count, location, reliability and seller | Every 2 hours for on-demand rentals, every 6 hours for interruptible ones |
| [Ornn](https://data.ornn.com) | Ornn's public GPU price index (OCPI) and token price index (OTPI): current hourly values, daily settlement prices, and the recent history its free tier offers | Hourly, daily, and weekly |

A few terms:

- **On-demand:** rent any time, stop any time, pay by the hour, never interrupted.
- **Interruptible:** cheaper, but the machine can be taken back mid-job. Vast calls these "bid" offers.
- **Index:** a single published number meant to summarize a market's price, here dollars per GPU per hour.
- **Card:** one physical GPU.
- **Snapshot:** a saved copy of every listing at one moment.

**The raw data is not in this repository.** It stays on the collection server. Vast's and Ornn's terms limit redistribution, and I have asked Vast about research use. Only code and summary results are published here.

## Findings so far

From 151 snapshots of on-demand listings taken every 2 hours, 20 November to 3 December 2026. The [note](notes/what-moves-a-gpu-price-average.md) has the detail, the chart and the limits.

- **Most movement in the average asking price comes from cards nobody can rent.** In 7 of 10 GPU models, the biggest cause of a 2-hour move was sellers changing the price on cards that were already taken. For the H100 SXM that was 3.46 points of a typical 3.75% move. These prices mostly go back and forth instead of trending.
- **The average asking price sits above what new renters lock in.** When a card goes from rentable to taken, a rental most likely started at the price shown while it was free. The asking average was above that price by 17% for the H100 SXM and by 9% to 11% for three other models. In three models there was no gap or a small one the other way.
- **Vast's search does not return every live machine.** In a direct test, 10 of 10 machines missing from a search answered when asked for by ID. The collector now asks for missing machines one at a time, and gaps remain: a card went missing 24,598 times, and in 92% of cases it was back within six hours. Without filling those gaps, cards "coming and going" looks like a major cause of price movement when it is not.
- **Vast lists the same machine several times at once.** One 8-GPU machine often appears as a 1-GPU, 2-GPU, 4-GPU and 8-GPU offer at the same time. In an early check, counting offers overstated the number of GPUs by more than 40%, so this project counts each physical card once.
- **The market is small and concentrated.** At a typical moment there were about 144 H100 SXM cards on about 36 machines from about 16 sellers. The two largest sellers held 32% to 41% of the cards in every snapshot.
- **Most listed cards are taken.** Typically 94% of H100 SXM cards were not available to rent, and about 2 cards were rented per hour.
- **Averages built from few rentals are noisy.** Simulating hours with no price changes at all, an average built from 20 random rentals landed within about 18% of the market average on either side in 90% of hours. With the back-and-forth cards set aside it was about 10%.
- **Pulling in extreme prices made little consistent difference.** Indices often pull the most extreme prices in toward a cutoff before averaging (called *winsorizing*). Here it neither helped nor hurt reliably across snapshots.

Four predictions were written before the last week of data and tested only on it. One held, one half held and two failed. They are in [notes/predictions.md](notes/predictions.md).

**What these findings are not:** they describe Vast's listed prices and a simulation of an averaging method. They are not a measurement of any published index's accuracy. Listed prices are not the same as completed rentals, Vast is not the whole market, and indexes built from completed rentals are designed to avoid the problems described here.

**Not done yet:** comparing Vast's prices with Ornn's index over time, checking for time-of-day patterns, and a second data source with completed trades.

## How to run it

Requires Python 3.10 or later. The collectors were built to run on a small always-on Linux server.

```bash
git clone https://github.com/pradeepu191/gpu-price-mix.git
cd gpu-price-mix
python3 -m venv ~/venv && source ~/venv/bin/activate
pip install vastai matplotlib
vastai set api-key <your Vast API key>   # a read-only key is enough

python3 -m unittest discover -s tests     # all tests should pass

# one snapshot of each source
python3 collectors/vast/collect_vast.py --root /root/data --force-bid
python3 collectors/ornn/collect_ornn.py backfill --root /root/data/ornn

# what moved the average, rental starts, and the gap between asking and locked-in prices
python3 analysis/repricing.py --root /root/data

# the noise study, on every full snapshot so far
python3 analysis/noise_study.py --root /root/data --model "H100 SXM" --all-runs

# redraw the chart in the note
python3 analysis/note_chart.py
```

Vast limits how many search results each account can fetch per day, which is why the collector covers datacenter GPUs only and runs every 2 hours rather than every hour.

To run the collectors on a schedule, copy the files in `deploy/` to `/etc/systemd/system/` and enable the timers. The comments in each file explain the schedule.

## How the collectors keep the data trustworthy

- Every response is saved exactly as received, before any processing, so nothing is lost if a source changes its format.
- Every request is logged, including failures, so a gap in the data always has a recorded reason.
- Vast often lists one machine several times as overlapping bundles, so the analysis follows each physical GPU card by its ID and counts it once.
- Vast returns at most 512 results per search and does not reliably return the cheapest ones first, so the collector queries one GPU model at a time and splits any full result by price range until nothing is cut off.
- Vast's search leaves out some live machines, so the collector keeps a list of machines seen in the past week and asks for each missing one by ID.
- Ornn's daily prices are dated by New York midnight, which falls at 04:00 or 05:00 UTC depending on daylight saving. Comparisons use New York dates.

## Layout

```
collectors/vast/   Vast offer collector, and the probe used to explore the API
collectors/ornn/   Ornn index collector
analysis/          the studies behind the findings, and data loading helpers
notes/             the write-up, its chart, the chart's numbers, and the predictions
tests/             unit tests for collectors and analysis
deploy/            systemd service and timer files for the collection server
```

## How this was built

I built this with substantial help from Claude (Anthropic). Claude wrote most of the code in this repository, including the collectors, the tests and the analysis, drafted the write-up, and helped shape the research questions. The Ornn collector began from an existing starter script and was then reworked. I set up and run the collection server, ran every analysis on real data, and checked the results.

## License

The code is MIT licensed. This covers the code only, not any data collected with it.
