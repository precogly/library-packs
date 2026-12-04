# SPARTA Techniques

The tactics, techniques and sub-techniques of **SPARTA®** (Space Attack Research
and Tactic Analysis) v4.0.1, from The Aerospace Corporation, as a Precogly
taxonomy. Threat libraries map their threats to these entries with a
`threats-sparta.yaml` join (`taxonomy: sparta`).

- Source: <https://sparta.aerospace.org/>
- Version: v4.0.1 (STIX bundle `sparta_data_v4.0.1.json`,
  sha256 `c99e65daa091fb7494add5e70cd485c8c1661f97812a33d4183163f2d1703250`)
- Entries: 220 (87 techniques and 133 sub-techniques), with SPARTA's own IDs
  (`REC-0001`, `REC-0001.01` and so on). The deprecated IMP-0001 to IMP-0006 are
  left out.
- Tactics: Precogly taxonomy entries are flat, so each entry's description
  begins with its tactic, for example `Initial Access (ST0003): ...`, and the
  entries are grouped by tactic in `taxonomy.yaml`.
- Descriptions: the leading one or two sentences of the SPARTA description,
  unchanged apart from whitespace. The full text is at each `reference_url`.

SPARTA countermeasures (CM0001 to CM0090) are a separate pack,
`standards/sparta-countermeasures`, because Precogly maps countermeasures to
frameworks rather than to taxonomies.

## Attribution and licence

The Aerospace Corporation. This work is reproduced and distributed with the
permission of The Aerospace Corporation.

> The Aerospace Corporation hereby grants you a non-exclusive, royalty-free
> license to use SPARTA for research, development, and commercial purposes. Any
> copy you make for such purposes is authorized provided that you reproduce
> Aerospace’s copyright designation and this license in any such copy.

From the [SPARTA terms of service](https://sparta.aerospace.org/terms-of-service).
SPARTA® is a registered trademark of The Aerospace Corporation. The SPARTA
content is provided "AS IS" without warranty, and The Aerospace Corporation does
not claim that SPARTA lists every technique a threat actor could use.
