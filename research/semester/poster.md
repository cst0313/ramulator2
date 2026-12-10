# When can Ramulator skip a DRAM timing check?

[Portrait PDF, 24 × 36 inches](figures/semester-poster.pdf) ·
[Interactive Plotly chart](figures/poster-pairs.html) · [Full article](article.md)

Start with one waiting read that needs three commands. Then compare two
requests to show why the later one cannot win, regardless of whether it is
ready. The central chart shows how much whole-process time the combined
scheduler saved. The final example shows how deleting a check can change
whether a later step logs an event.

The PDF and Plotly chart use the same Job 6661 records. Each dot is one
paired comparison. Each line shows the observed minimum and maximum, with
a separate mark for the median. Open the HTML locally to see both runtimes
and the selected comparator for any round.

The presentation follows the worked example in [Pekhimenko's ASPLOS 2015 poster](https://users.ece.cmu.edu/~omutlu/pub/toggle-aware-data-compression_src-asplos15-poster.pdf)
and the progression from mechanism to measured results in
[Zhang et al.'s ISCA 2019 poster](https://ppl.stanford.edu/papers/isca19_poster.pdf).
See the [claim table](claims.md) and [verification record](verification.md)
for what the experiment and model support.
