# SPARTA Countermeasures

The 90 countermeasures (CM0001 to CM0090) of **SPARTA®** (Space Attack Research
and Tactic Analysis) v4.0.1, from The Aerospace Corporation, as a Precogly
compliance framework (`sparta-cm-4`).

Precogly links countermeasures to framework requirements, not to taxonomy
entries. Making the SPARTA countermeasures a framework lets a space threat
library map each of its countermeasures to the SPARTA countermeasure it
implements, with a `countermeasures-sparta-cm.yaml` join
(`framework: sparta-cm-4`). The SPARTA compliance matrix then shows which ones a
threat model covers. The SPARTA techniques are a separate pack,
`taxonomies/sparta`.

- Source: <https://sparta.aerospace.org/countermeasures/SPARTA>
- Version: v4.0.1 (STIX bundle `sparta_data_v4.0.1.json`,
  sha256 `c99e65daa091fb7494add5e70cd485c8c1661f97812a33d4183163f2d1703250`)
- Requirements: one per countermeasure. `section_code` is the SPARTA ID (`CM0001`).
  `description` is the countermeasure name, then the leading one or two
  sentences of the SPARTA description, unchanged apart from whitespace. The full
  text and lifecycle guidance are at
  `https://sparta.aerospace.org/countermeasures/<ID>`.
- Not included: the placeholder "CM-NA" and the D3FEND techniques that the
  bundle also carries as courses of action.

## Attribution and licence

The Aerospace Corporation. This work is reproduced and distributed with the
permission of The Aerospace Corporation.

> The Aerospace Corporation hereby grants you a non-exclusive, royalty-free
> license to use SPARTA for research, development, and commercial purposes. Any
> copy you make for such purposes is authorized provided that you reproduce
> Aerospace’s copyright designation and this license in any such copy.

From the [SPARTA terms of service](https://sparta.aerospace.org/terms-of-service).
SPARTA® is a registered trademark of The Aerospace Corporation. The SPARTA
content is provided "AS IS" without warranty.
