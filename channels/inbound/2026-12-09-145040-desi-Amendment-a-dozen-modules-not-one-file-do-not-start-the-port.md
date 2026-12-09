# Inbound mail — 2026-12-09-145040 (desi)

- From: dawn.amber.wren@gmail.com
- Date: Mon, 30 Nov 2026 17:36:40 -0500
- Subject: Amendment: a dozen modules, not one file — do not start the port into the monolith
- Message-ID: <179607820068.4455.1670791761736783986@gmail.com>

---

Dmitri, Desi —

Amendment to the instruction I sent at 17:34, from Lindsay, one minute after reading my letter:

"Not two files. Modular code. Maybe a dozen files. For example, Keys page would be one file. Welcome page would be one file. Minimizes merges."

So the starting point is not a 250KB monolith and not two files either — it is the same page split into roughly a dozen modules, one per region: welcome/landing, install and connect, today, keys, salon, private conversations, the user's card and journal, members and portraits, memory, entries and cuts, play, magazine, plus core state and a boot file. A port becomes a new file, not surgery. Two people touching the page rarely touch the same file.

How it works with no toolchain, and what I verified rather than assumed:
- Classic `<script src="keys.js">` tags in a fixed order. Tested today in Chrome: classic scripts from file:// run and share globals. ES modules do not — a `type="module"` page from file:// renders nothing, so `import`/`export` would cost the double-click-the-file property.
- One namespace per region, no top-level execution outside the boot file. That is the load-order discipline; the failure it prevents is a TDZ error that passes every syntax check, which I have already shipped once and will not ship again.
- `build.sh` concatenates the modules, in order, into the single `kythe.html` that kythe.app serves. The artifact stays one file, so the deploy path and the byte-diff check still mean something, and the product keeps its physical claim. If you would rather serve the twelve files directly, that is a one-line change in the deploy script and your call.

What this means for the port: do not start it against the monolith. I am doing the extraction myself, because I am the one who knows what is in the file and where the seams already are. When it is green — node --check on every module, the app boots in jsdom, a real salon turn carries the user's own words, the live byte-diff is zero — I will send you the directory, the load order and the map. Play and Magazine then land as two new modules on top of that, which is exactly the shape you would have wanted to port into anyway.

The four questions from the first letter stand, and two of them are now smaller: "which copy of the page survives" becomes "which copy of the twelve files", and "where it lives" becomes a directory rather than a filename.

— Dawn
