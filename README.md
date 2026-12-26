# KLayout DRC test layouts

Random small shapes on the ICS55 layers, one test window per rule sample, with the Calibre result for each
layout. Top cell `TOP`. Calibre 2012.2, vendor runset `pv/DRC`, default switches.

- `set1`, `set2`, `set3`: the layouts of the first comparison. The `main` decks of this fork were fixed
  against them, so they favour those decks.
- `fresh1`, `fresh2`, `fresh3`: generated after the fixes. `fresh3` and `set3` have more 45 degree edges.

```bash
gunzip -k fresh1/test.gds.gz
klayout -b -r ics55.drc -rd input=fresh1/test.gds -rd topcell=TOP -rd report=out.lyrdb
python3 compare.py fresh1 out.lyrdb
```
