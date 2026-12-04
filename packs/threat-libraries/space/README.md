# Space Systems

A threat library for space missions: ground segment, space link, spacecraft,
user segment, and the development, test and launch environment.
33 components, 143 threats and
100 countermeasures.

- Threats map to STRIDE and to **SPARTA®** techniques (`taxonomies/sparta`), and
  to CWE, CAPEC, MITRE ATT&CK and ATT&CK for ICS where an entry in those curated
  subsets fits.
- Countermeasures map to the SPARTA countermeasures framework
  (`standards/sparta-countermeasures`, `sparta-cm-4`).
- RF and optical link threats (`link-*`) attach to `signal` flows, so draw
  uplinks, downlinks, crosslinks and GNSS as `signal` flows between the
  ground station and spacecraft components. Use `data` for TC/TM over SLE or
  the WAN, `control` for antenna control, and `message` for the onboard bus.
- The pack covers only space-specific items. Generic IT, cloud and OT
  components come from the existing cloud and OT/ICS packs.

## Attribution and licence

This pack refers to SPARTA technique and countermeasure IDs and names.
The Aerospace Corporation. This work is reproduced and distributed with the
permission of The Aerospace Corporation.

> The Aerospace Corporation hereby grants you a non-exclusive, royalty-free
> license to use SPARTA for research, development, and commercial purposes. Any
> copy you make for such purposes is authorized provided that you reproduce
> Aerospace’s copyright designation and this license in any such copy.

From the [SPARTA terms of service](https://sparta.aerospace.org/terms-of-service).
SPARTA® is a registered trademark of The Aerospace Corporation. Threat and
countermeasure descriptions in this pack are original text.
