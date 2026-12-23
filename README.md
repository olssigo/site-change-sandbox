# Site Change Sandbox

Test websites that change while you scrape them.

Most scraping sandboxes stay the same. Real sites do not: a new deploy renames every class, a table becomes a grid of
cards, a list moves to client-side rendering. This sandbox does that to eleven generated sites over one hour, and gives
you the correct records for every page at every minute. Use it to see:

- which site changes break your scraper,
- whether it notices, or keeps returning nothing (or the wrong thing) without an error,
- whether it recovers.

It runs on your machine, makes no outside requests, and needs only Python 3.10 or newer.

## Quick start

```
git clone https://github.com/olssigo/site-change-sandbox
cd site-change-sandbox
python3 -m lab
```

1. Open the console at <http://127.0.0.1:8100>. It links to every page.
2. Point your scraper at the pages. Nothing changes until you start the clock.
3. Press **Start**. For the next hour, pages change minute by minute.

You do not have to wait for a change. Add `?step=N` to any page to see it as it is at minute N:

```
http://127.0.0.1:8101/products?step=0
http://127.0.0.1:8101/products?step=60
```

Ports, timing and other settings are in `lab.toml`.

## Check your results

The console serves the ground truth: the records on a page at a given minute, with their links, titles and values.

```python
import json, re, urllib.request

def get(url):
    return urllib.request.urlopen(url).read().decode()

minute = 35
html = get(f"http://127.0.0.1:8101/products?step={minute}")
truth = json.loads(get(f"http://127.0.0.1:8100/truth?page=shop/products&step={minute}"))

found = set(re.findall(r'href="([^"]+)"', html))   # replace this line with your scraper
expected = {record["href"] for record in truth["records"]}
print(f"recall: {len(expected & found)}/{len(expected)}")
```

| On port 8100 | What it gives |
|---|---|
| `/truth?page=shop/products&step=35` | the correct records at that minute; leave out `step` for right now |
| `/changelog` · `/changelog.json` | every change: when, on which page, and what |
| `/state.json` | the clock, and the name and address of every page |
| `POST /start` · `POST /reset` | start the clock, or go back to minute 0 |

Records behind a "Load more" button or an infinite scroll are listed in `later`: they are not on the page yet.

## What changes

39 kinds of change that can break a scraper:

| | |
|---|---|
| **A** Structure | renamed or hashed class names, extra wrappers, a full redesign, an A/B test, lists that split or merge |
| **S** Order and meaning | swapped columns, swapped prices, ads with the same markup as records |
| **R** Rendering and loading | client-side rendering, late lists, infinite scroll, iframes, shadow DOM, a very large DOM |
| **O** Obfuscation | class names randomized on every request, split characters, hidden decoys, digits as SVG |
| **D** HTML differs from the rendered page | decoy records, stale data, or only part of the list in the HTML |
| **C** Page status | a 301 redirect, a 404, a 503 maintenance page, a soft 404 |

Five more (**B**) change only the content, such as new posts or new image URLs. A scraper should not report those as
breakage.

## The sites

| Port | Site | Language | Pages |
|---|---|---|---|
| 8101 | Online store | English | `/products` `/sale` `/compare` `/reviews` `/product/linen-throw` |
| 8102 | Local news | English | `/latest` `/section/science` `/most-read` `/news/2026/12/harbor-vote` |
| 8103 | Public office boards | Korean | `/notice/list.do` `/press/list.do` `/minwon/list.do` `/bid/list.do` |
| 8104 | Job board | English | `/openings` `/remote` `/companies` `/internships` |
| 8105 | Forum | German | `/forum/allgemein` `/beliebt` `/thema/48213` |
| 8106 | Rentals and stays | Japanese | `/chintai` `/map` `/yado` |
| 8107 | Event listings | English | `/schedule` `/calendar` `/tickets` `/upcoming` |
| 8108 | Blog (control) | English | `/books` `/recipes` `/notes` |
| 8109 | Marketplace | Thai | `/products` `/flash-sale` `/shop/baan-suay` `/product/kaew-nam` |
| 8110 | Property listings | Vietnamese | `/cho-thue` `/ban-do` `/chi-tiet/can-ho-lac-hong` |
| 8111 | News and classifieds | Arabic, right to left | `/akhbar` `/most-read` `/classifieds` |

The blog is the control: it only gets new posts. If your scraper reports a breakage there, it is a false positive.

## Scenarios

Which page changes when, and how, depends on a seed. The same seed always gives the same hour.

```
python3 -m lab            # scenario A
python3 -m lab --seed B   # scenario B: other data, other changes
```

Any other word works too, and gives a scenario nobody has seen yet.

## Our own test

We built this to test [Olssigo](https://olssigo.com), which turns a web page into a JSON file of selectors (a "map") and
rebuilds it when the site changes. The results, failures included, are in [this post](https://olssigo.com/blog/we-changed-websites-161-times-to-break-our-own-scraper.html).

The maps from that test are in `olssigo-maps/`, listed in `olssigo-maps/index.json`: the first map of each page
(`scan.json`) and the ones rebuilt after a change (`29-A2.json` is from minute 29, after change A2), in one folder per
scenario. You do not need them to use the sandbox.

## Good to know

- This is a stress test. An hour here packs in far more changes than a real site makes, so how often something breaks
  here says nothing about how often it breaks on the web.
- All names, prices, articles and pictures are generated.

## License

Apache License 2.0. See [LICENSE](LICENSE).
