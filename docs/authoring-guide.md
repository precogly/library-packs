# Library Packs: Author Guide

Library packs are modular bundles of threat-modeling content (components, threats, countermeasures, DFD templates, requirement sets and taxonomies) that organizations import into Precogly. This guide covers everything you need to create a pack.

On screen, Precogly calls a `framework` a "requirement set". The files and the API keep the word `framework`.

---

## Pack Types

| `pack_type` | Folder | What it contains | Example |
|---|---|---|---|
| `components` | `component-libraries/` | Any mix of components, threats, countermeasures, joins and DFD templates | `aws`, `azure` |
| `requirements` | `requirements/` | One or more frameworks with their requirements | `nist-csf`, `owasp-asvs` |
| `taxonomy` | `taxonomies/` | Classification entries (STRIDE, CWE, CAPEC and so on) | `stride-taxonomy`, `cwe` |

A components pack never holds a framework or a taxonomy. It links to the packs that do, with [`links_to`](#dependencies-and-links).

---

## Directory Structure

Every pack is a directory in the folder for its type:

```
packs/
├── component-libraries/ # Components, threats and controls (AWS, Azure, OT/ICS)
├── requirements/        # Requirement sets (NIST CSF, OWASP ASVS, SOC 2)
└── taxonomies/          # Classification systems (STRIDE, CWE, CAPEC, ATT&CK)
```

Only `pack.yaml` is required; all other files are optional depending on pack type.

```
component-libraries/aws/
├── pack.yaml                              # Pack metadata (required)
├── components.yaml                        # Component definitions
├── threats.yaml                           # Threat definitions
├── countermeasures.yaml                   # Countermeasure definitions
├── joins/
│   ├── components-threats.yaml            # Which threats apply to which components
│   ├── threats-countermeasures.yaml        # Which countermeasures mitigate which threats
│   ├── threats-stride.yaml               # Threat → STRIDE taxonomy mappings
│   ├── threats-cwe.yaml                  # Threat → CWE taxonomy mappings
│   ├── threats-capec.yaml                # Threat → CAPEC taxonomy mappings
│   ├── threats-mitre-attack.yaml         # Threat → ATT&CK taxonomy mappings
│   ├── countermeasures-nist-csf.yaml      # Which NIST CSF requirements a control meets
│   ├── countermeasures-owasp.yaml         # The same for OWASP
│   └── countermeasures-soc2.yaml          # The same for SOC 2
└── dfd-templates/
    └── s3-lambda.yaml                     # DFD template
```

---

## pack.yaml

Pack metadata. This is the only required file.

```yaml
pack:
  schema_version: 1
  slug: aws
  name: AWS
  pack_type: components
  description: |
    AWS pack covering core infrastructure and AI/ML services
    with associated threats and countermeasures.
  author: Precogly
  depends_on:
    - component-libraries/ai
  links_to:
    - taxonomies/stride-taxonomy
    - taxonomies/cwe
    - requirements/nist-csf
```

### Field Reference

| Field | Required | Description |
|---|---|---|
| `schema_version` | yes | Pack format version. Must be `1`. See [Pack format versioning](#pack-format-versioning). |
| `slug` | yes | Unique identifier. Lowercase alphanumeric + hyphens. |
| `name` | yes | Display name. |
| `version` | no | Leave it out: the release tool sets it. Only [uploaded packs](#uploaded-packs) set it. |
| `pack_type` | yes | `components`, `requirements` or `taxonomy`. |
| `description` | yes | Multi-line description. Search on the Libraries page looks in the name and description, so use the words people would search for, such as an industry or a region. |
| `author` | no | Author name. |
| `depends_on` | no | Packs this one needs (see below). |
| `links_to` | no | Taxonomy and requirement packs its join files point at (see below). |

Any other field is an error. So is an unknown field in a component, threat or countermeasure.

### Pack versions

Pack files in this repo have no `version`, and `tools/check_pack_files.py` refuses one. A pack's version is the release in which it last changed, such as `2026.12.27.1` (the release tag without `v`). The release tool compares each pack's content with the previous release and writes the version into the archive's `pack.yaml`. See [catalog format](catalog-format.md#pack-versions).

### Dependencies and links

```yaml
depends_on:
  - component-libraries/ai
links_to:
  - taxonomies/stride-taxonomy
  - taxonomies/cwe
  - requirements/nist-csf
```

| Key | Names | When someone imports the pack |
|---|---|---|
| `depends_on` | Components packs this one can't work without, because it uses their components, threats or countermeasures | Always imported first |
| `links_to` | Every taxonomy and requirement pack the files in `joins/` point at | Offered as a choice. Only STRIDE is ticked at the start |

Links to a pack that is not imported wait, and switch on by themselves when it is.

`links_to` must match the join files: `tools/check_pack_files.py` refuses a missing one and an unused one. A join file names a taxonomy or framework by its own slug, which can differ from its pack's slug. `taxonomy: stride` is in the pack `stride-taxonomy`, and `framework: nist-csf-2` in `nist-csf`.

Both lists name packs, never versions. Only the slug counts: the app takes the last path segment (`taxonomies/stride-taxonomy` resolves to slug `stride-taxonomy`) and ignores the folder in front. Plain slugs also work.

### Pack format versioning

`schema_version` declares which version of the pack format a pack uses. This is separate from the pack's version, which tracks changes to its content.

- **`schema_version: 1`**: the current and only format version.
- When the app loads a pack, it checks `schema_version` against its set of supported versions. If the version is unsupported, the pack is rejected with a validation error.
- If `schema_version` is missing, a validation warning is emitted (the pack can still be imported). This allows backwards compatibility for external packs that haven't adopted the field yet.

When we change the pack structure in the future (rename folders, add required fields, change YAML layout), we will bump the schema version. This lets the app know whether it can read a given pack.

---

## components.yaml

Defines the components in your pack.

```yaml
components:
  - id: s3
    name: Amazon S3
    category: datastore
    type: Object Storage
    provider: aws
    description: |
      Amazon Simple Storage Service (S3) provides scalable object storage
      for data backup, archival, and analytics.

  - id: lambda
    name: AWS Lambda
    category: process
    type: Serverless Function
    provider: aws
    description: |
      AWS Lambda lets you run code without provisioning servers.

  - id: api-gateway
    name: Amazon API Gateway
    category: process
    type: API Management
    provider: aws
    description: |
      Managed service for creating, publishing, and securing APIs.
```

### Field Reference

| Field | Required | Description |
|---|---|---|
| `id` | yes | Unique within pack. Lowercase + hyphens. |
| `name` | yes | Display name. |
| `category` | yes | `process`, `datastore`, `external_human_actor`, `external_system_actor`. Any other value is a validation error. |
| `kind` | no | The CycloneDX asset type the component exports as, for example `device`, `service`, `api`, `gateway`, `data-store`. Defaults from the category: `process` gives `process`, `datastore` gives `data-store`, the two actor categories give `actor`. Any value outside the asset type list is a validation error. |
| `type` | yes | Free-text component type (e.g. "Object Storage", "NoSQL Database"). |
| `provider` | no | Provider name (e.g. `aws`, `azure`, `gcp`). |
| `icon` | no | Path of an SVG inside the pack, such as `icons/s3.svg`. |
| `parent` | no | `id` of another component in this pack that this one is a kind of. |
| `description` | no | Multi-line description. |

---

## threats.yaml

Defines threats. Can be component-specific or general-purpose. STRIDE and other taxonomy mappings are defined in join files (see `threats-{taxonomy}.yaml` below).

```yaml
threats:
  - id: s3-public-exposure
    name: S3 Bucket Public Exposure
    description: |
      S3 bucket is publicly accessible, exposing sensitive data
      to unauthorized users.

  - id: lambda-injection
    name: Lambda Code Injection
    description: |
      Malicious input exploits Lambda function leading to code execution.
```

### Field Reference

| Field | Required | Description |
|---|---|---|
| `id` | yes | Unique within pack. Lowercase + hyphens. |
| `name` | yes | Display name. |
| `description` | yes | What the threat is and how it occurs. |

---

## countermeasures.yaml

Defines security controls that mitigate threats.

```yaml
countermeasures:
  - id: s3-block-public-access
    name: S3 Block Public Access
    description: |
      Enable S3 Block Public Access settings at account and bucket level.
      Prevents accidental public exposure.
    control_functions: [preventive]

  - id: apigw-waf
    name: API Gateway WAF Integration
    description: |
      Enable AWS WAF to protect against common web exploits.
      Block SQL injection, XSS, and known bad actors.
    control_functions: [preventive]
```

### Field Reference

| Field | Required | Description |
|---|---|---|
| `id` | yes | Unique within pack. |
| `name` | yes | Display name. |
| `description` | yes | What the control does and how it helps. |
| `control_functions` | no | A list with one value: `preventive` (default), `detective`, `corrective`, `deterrent`, `recovery` or `compensating`. Only the first value is used. |

---

## Join Files

Join files live in the `joins/` directory and define the relationships between items.

### components-threats.yaml

Maps threats to the components they apply to.

```yaml
mappings:
  - component: s3
    threats:
      - threat: s3-public-exposure
      - threat: s3-data-tampering
      - threat: dataflow-eavesdropping
        applies_to: flow
        flow_types: [data, message]
      - threat: dataflow-mitm
        applies_to: flow
        severity: high

  - component: api-gateway
    threats:
      - threat: apigw-injection
        applies_to: both
        flow_types: any
```

`applies_to` values:

| Value | Meaning |
|---|---|
| `component` | Threat applies to the component itself. The default, so leave it out |
| `flow` | Threat applies to flows involving the component |
| `both` | Threat applies to both |

Two optional keys on each threat entry:

| Key | Default | Meaning |
|---|---|---|
| `flow_types` | data-like flows only (`data`, `message`, `event`) | The flow types a `flow` or `both` link reaches: a list of flow types (see `flowType` under templates) or `any`. A link that says nothing never lands on a `signal`, `energy`, `physical`, `control`, `process` or `financial` flow. Only with `applies_to: flow` or `both`. |
| `severity` | `medium` | The level a generated threat starts with: `info`, `low`, `medium`, `high` or `critical`. |

### threats-countermeasures.yaml

Maps countermeasures to the threats they mitigate.

```yaml
mappings:
  - threat: s3-public-exposure
    countermeasures:
      - s3-block-public-access
      - s3-bucket-policy
      - s3-access-logging

  - threat: lambda-injection
    countermeasures:
      - lambda-input-validation
      - lambda-vpc
      - lambda-code-signing

  - threat: apigw-injection
    countermeasures:
      - apigw-waf
      - apigw-request-validation
      - lambda-input-validation       # shared with lambda-injection
```

#### Cross-component countermeasure sharing

A countermeasure can appear in multiple threat mappings across different components. In the example above, `lambda-input-validation` is assigned to both `lambda-injection` (on the Lambda) and `apigw-injection` (on the API Gateway). This models defense-in-depth: input validation matters at both the edge and the backend.

### threats-{taxonomy}.yaml

Maps threats to taxonomy entries (STRIDE, CWE, CAPEC, ATT&CK, etc.). File naming convention: `threats-{taxonomy-slug}.yaml`.

```yaml
# joins/threats-stride.yaml
taxonomy: stride

mappings:
  - threat: s3-public-exposure
    entries: [information-disclosure]
  - threat: lambda-injection
    entries: [tampering]
```

```yaml
# joins/threats-cwe.yaml
taxonomy: cwe

mappings:
  - threat: s3-public-exposure
    entries: [CWE-862, CWE-200]
  - threat: lambda-injection
    entries: [CWE-78]
```

| Field | Required | Description |
|---|---|---|
| `taxonomy` | yes | Slug of the taxonomy (must be loaded from a taxonomy pack). |
| `threat` | yes | ID of a threat in this pack (or qualified slug for cross-pack). |
| `entries` | yes | List of `external_id` values from the taxonomy. |

### countermeasures-{framework}.yaml

Maps countermeasures to the requirements they meet. File naming convention: `countermeasures-{framework-slug}.yaml`. Each file names one framework, so a standard with levels needs one file per level, with each requirement in the file for its level.

Link a control to a requirement only when it fully meets it. Every mapping means "satisfies".

```yaml
# joins/countermeasures-nist-csf.yaml
framework: nist-csf-2

mappings:
  - countermeasure: s3-bucket-policy
    requirements:
      - "PR.AC-4"

  - countermeasure: lambda-least-privilege
    requirements:
      - "PR.AC-1"
```

| Field | Required | Description |
|---|---|---|
| `framework` | yes | Slug of the framework. Its pack goes in `links_to`. |
| `countermeasure` | yes | ID of a countermeasure in this pack. |
| `requirements` | yes | List of `section_code` values from the framework. |

### requirements-{framework}.yaml

Maps requirements between two frameworks. The file name carries the target framework.

For example, IEC 81001 requirement "5.3" maps to FDA Premarket requirement "FDA-PM-1". The mappings appear in the **Compliance** part of the item report.

```yaml
# joins/requirements-fda-premarket.yaml
framework: fda-premarket-2023
source_framework: iec-81001-2021

mappings:
  - requirement: "5.3"
    entries:
      - "FDA-PM-1"

  - requirement: "6.1"
    entries:
      - "FDA-PM-2"
      - "FDA-PM-3"
```

| Field | Required | Description |
|---|---|---|
| `framework` | yes | Slug of the **target** framework (the one being mapped to). |
| `source_framework` | yes | Slug of the **source** framework (the one being mapped from). |
| `requirement` | yes | `section_code` of a requirement in the source framework. |
| `entries` | yes | List of `section_code` values in the target framework. |

As above, add a mapping only when meeting the source requirement fully meets the target one.

**Deferred activation:** If either framework is not imported when the pack is loaded, the mappings are stored as pending and activate automatically when both frameworks become available.

**Directionality:** Each file defines mappings in one direction. Create separate files for each direction if needed.

---

## taxonomy.yaml

Defines external threat classification taxonomies and their entries. Taxonomy packs provide the reference data that other packs map their threats to via join files.

```yaml
taxonomies:
  - slug: capec
    name: CAPEC Attack Patterns
    version: "CAPEC v3.9"
    description: "Common Attack Pattern Enumeration and Classification"
    source_url: "https://capec.mitre.org/"
    entries:
      - external_id: CAPEC-1
        title: Accessing Functionality Not Properly Constrained by ACLs
        description: "Access to functionality is mitigated by an authorization framework that an attacker gets around."
        reference_url: "https://capec.mitre.org/data/definitions/1.html"
      - external_id: CAPEC-6
        title: Argument Injection
        description: "An attacker changes the behavior of an application by injecting command syntax."
        reference_url: "https://capec.mitre.org/data/definitions/6.html"
```

### Field Reference

| Field | Required | Description |
|---|---|---|
| `slug` | yes | Unique taxonomy identifier. |
| `name` | yes | Display name. |
| `version` | no | The edition the entries were taken from, such as `ATT&CK v19.1`. At most 20 characters. Leave it out when you do not know it. |
| `description` | no | What the taxonomy is. |
| `source_url` | no | URL to the taxonomy's official home. |
| `entries[].external_id` | yes | Unique entry ID within the taxonomy (e.g., `CWE-79`, `T1190`, `spoofing`). |
| `entries[].title` | yes | Display name for the entry. |
| `entries[].description` | no | What the entry represents. |
| `entries[].reference_url` | no | Direct link to the entry's official page. |

---

## DFD Templates

Templates are pre-built diagrams stored in the `dfd-templates/` directory. Each template produces a ready-to-use canvas when a user selects it. A template is a data flow diagram: nodes, edges and trust zones. They sit in a components pack.

```yaml
# dfd-templates/s3-lambda.yaml
template:
  slug: aws-s3-lambda
  name: "S3 + Lambda"
  description: "Simple serverless pattern with S3 storage and Lambda processing"
  category: serverless
  diagram_type: level1

canvas_data:
  nodes:
    - id: "actor-user"
      type: "humanActor"
      position: { x: 50, y: 150 }
      data:
        label: "User"
        actorType: "user"
        description: "End user uploading files"

    - id: "sb-aws"
      type: "systemScope"
      position: { x: 180, y: 50 }
      style: { width: 500, height: 300 }
      data:
        label: "AWS Serverless"

    - id: "tb-aws"
      type: "trustZone"
      parentId: "sb-aws"
      position: { x: 30, y: 50 }
      style: { width: 440, height: 220 }
      data:
        label: "AWS Account"
        zoneType: "trust"
        trustLevel: 75
        technology: "AWS"

    - id: "datastore-s3"
      type: "datastore"
      parentId: "tb-aws"
      position: { x: 50, y: 60 }
      data:
        label: "S3 Bucket"
        component_ref: "s3"
        description: "Object storage for uploaded files"
        dataSensitivity: "confidential"

    - id: "process-lambda"
      type: "process"
      parentId: "tb-aws"
      position: { x: 250, y: 60 }
      data:
        label: "Lambda"
        component_ref: "lambda"
        description: "Processes uploaded files"

  edges:
    - id: "edge-1"
      source: "actor-user"
      target: "datastore-s3"
      type: "dataFlow"
      data:
        label: "Upload File"
        protocol: "HTTPS"
        encrypted: true
        authentication: ["oidc"]

    - id: "edge-2"
      source: "datastore-s3"
      target: "process-lambda"
      type: "dataFlow"
      data:
        label: "S3 Event Trigger"
        flowType: "event"
        protocol: "AWS Internal"
        encrypted: true
        authentication: ["hmac"]
```

### Template Metadata

| Field | Required | Description |
|---|---|---|
| `slug` | yes | Unique template identifier. |
| `name` | yes | Display name. |
| `description` | yes | What the template represents. |
| `category` | yes | See template categories below. |
| `diagram_type` | yes | `context`, `level1`, or `level2` |

### Template Categories

`webApplication`, `mobileApplication`, `microservices`, `dataPipeline`, `authentication`, `paymentProcessing`, `cloudInfrastructure`, `iot`, `apiGateway`, `other`

### Node Types

| `type` | Use for | Key `data` fields |
|---|---|---|
| `process` | Applications, services, functions | `technology`, `dataSensitivity`, `component_ref`, `kind` |
| `datastore` | Databases, file storage, caches | `technology`, `dataSensitivity`, `component_ref`, `kind` |
| `humanActor` | Users, admins, attackers | `actorType` |
| `systemActor` | External APIs, third-party services, field devices | `systemType`, `vendor`, `component_ref`, `kind` |
| `trustZone` | Trust, network and other zones | `zoneType`, `trustLevel`, `technology` |
| `systemScope` | Top-level system containers | `owner`, `classification` |
| `table` | Tables of notes beside a diagram | `headerRow`, `columnWidths`, `rows` (array of `{ height, cells }`) |

Containers (`trustZone`, `systemScope`) support nesting via `parentId` and must set `style: { width, height }`.

Table nodes are canvas annotations with no DFD semantics. They do not participate in threat analysis. Each cell in `rows[].cells` supports `text`, `fill` (`yellow`, `gray`, etc.), `rowSpan`, and `colSpan`.

A node's optional `kind` names the CycloneDX asset type of the component the node becomes (`device`, `service`, `api`, `gateway`, `data-store`, `actor` and so on; the same list as the `kind` key in `components.yaml`). When absent, the kind comes from the linked library component, or from the category when the library says nothing.

Trust zones nest: a `trustZone` whose `parentId` is another `trustZone` becomes a child zone, which is how Purdue levels or subnets inside a site are modelled.

### Trust Zone Types

`zoneType` is the CycloneDX zone type. Valid values: `availability`, `compliance`, `data`, `deployment`, `functional`, `geographic`, `logical`, `network`, `organizational`, `physical`, `process`, `tenant`, `trust`. The default is `trust`; use `network` for network segments such as a DMZ, a VPC or a Purdue level.

`trustLevel` is an optional integer from 0 (untrusted, internet) to 100 (most trusted). A zone without it exports no trust level.

**Retired:** the old values `zoneInternet`, `zoneDmz`, `zoneInternal` and `zoneRestricted` (and the variants `dmz`, `internal`, `internet`, `privateSecured`) are not zone types. A template that still uses one fails validation and the import is refused; map them to `trust` (or `network`) and say the trust level with `trustLevel`.

### Edge Types

Edges are `type: "dataFlow"` (a flow between two component nodes) or `type: "trustBoundary"` (a boundary between two trust zone nodes).

#### `dataFlow`

| `data` field | Required | Description |
|---|---|---|
| `label` | no | Display label on the edge. |
| `flowType` | no | CycloneDX flow type: `control`, `data`, `energy`, `event`, `financial`, `message`, `physical`, `process`, `signal`. Default `data`. Protocol, port and encryption only apply to the data-like types (`data`, `message`, `event`). |
| `protocol` | no | `HTTP`, `HTTPS`, `gRPC`, `WebSocket`, `TCP`, `UDP`, `MQTT`, `AMQP`, `SQL`, `Custom` |
| `encrypted` | no | `true` or `false` |
| `authentication` | no | List of authentication methods on the flow: the CycloneDX values (`api-key`, `basic`, `bearer`, `certificate`, `hmac`, `jwt`, `kerberos`, `mtls`, `oauth2`, `oidc`, `saml`, `session-cookie`, `ssh`, `totp` and the rest of the spec list) or `unspecified` when the flow is authenticated but the template does not know how. An empty list, or no key, means not recorded. `none` means explicitly unauthenticated and cannot sit beside other values. |
| `dataClassification` | no | List of: `PII`, `Customer Data`, `Financial`, `PHI`, `Confidential`, `Internal`, `Public` |
| `description` | no | Edge description. |

**Retired:** the boolean `authenticated` is no longer read. A template that still has it fails validation and the import is refused; replace `authenticated: true` with the real method (`authentication: ["oidc"]`) or, only when the method is unknown, `authentication: ["unspecified"]`, and drop `authenticated: false`.

#### `trustBoundary`

`source` and `target` are trust zone node ids. A flow whose ends sit on opposite sides of the boundary (in either zone or any zone nested inside it) is marked as crossing it.

| `data` field | Required | Description |
|---|---|---|
| `label` | no | Display label. |
| `boundaryType` | no | CycloneDX boundary type: `data`, `functional`, `network`, `organizational`, `physical`, `process`, `trust`. Default `trust`. |
| `authenticationMethods` | no | Authentication the crossing requires, same values as `authentication` above. |
| `accessControlMethods` | no | Authorization the crossing requires: `abac`, `acl`, `capability`, `dac`, `mac`, `pbac`, `radac`, `rbac`, `rebac`, or `none`. |
| `dataValidation`, `logging`, `monitoring` | no | `true` or `false`. |
| `rateLimit` | no | Free text, for example `100 req/s`. |

The format changed with these keys but `schema_version` stays `1`: validation refuses the two retired keys by name, which is all a version bump would have done.

### Linking Nodes to Components

Use `component_ref` in a node's `data` to link it to a component defined in `components.yaml`:

```yaml
data:
  label: "S3 Bucket"
  component_ref: "s3"     # matches id in components.yaml
```

When a user creates a DFD from this template, the node will be linked to the S3 component, automatically inheriting its associated threats and countermeasures.

---

## Requirement Packs

Requirement packs define frameworks and their requirements. Other packs point at these requirements in their join files.

### Identifier keys: `id` vs `slug`

Different item types use different identifier keys. Using the wrong key causes silent import failures.

| Item type | Key | Why |
|---|---|---|
| Components | `id` | Pack-local. Scoped to the pack that defines them. |
| Threats | `id` | Pack-local. Scoped to the pack that defines them. |
| Countermeasures | `id` | Pack-local. Scoped to the pack that defines them. |
| Frameworks | `slug` | Shared across packs. Multiple packs reference the same framework via join files. |
| Taxonomies | `slug` | Shared across packs. Multiple packs reference the same taxonomy via join files. |

Validation catches this automatically on import and suggests the fix.

```yaml
# requirements/nist-csf/pack.yaml
pack:
  schema_version: 1
  slug: nist-csf
  name: "NIST CSF 2.0"
  pack_type: requirements
  author: "Precogly"
  description: "NIST Cybersecurity Framework 2.0"

frameworks:
  - slug: nist-csf-2
    name: "NIST CSF"
    version: "2.0"
    kind: guidance
    issuer: "NIST"
    description: "NIST Cybersecurity Framework"
    requirements:
      - section_code: "PR.AC-1"
        description: "Identities and credentials are managed"
      - section_code: "PR.AC-4"
        description: "Access permissions managed with least privilege"
      - section_code: "SC-8"
        description: "Transmission confidentiality and integrity"
```

---

### Framework fields

`version` here is the edition of the standard itself (`"2.0"`, `4.0.3`). It is not the pack's version.

`kind` is optional and says what sort of document the framework is. Any other value is refused.

| `kind` | Meaning | Examples |
|---|---|---|
| `regulation` | A law. | GDPR, CRA, EU MDR |
| `certification` | A standard you can be certified or attested against. | PCI DSS, SOC 2, ISO 27001, IEC 62443 |
| `guidance` | Advice from an authority. | NIST CSF, FDA premarket guidance |
| `verification` | A list of checks to test a system against. | OWASP ASVS, OWASP AISVS |
| `awareness` | A list of top risks. | OWASP Top 10 |
| `unspecified` | None of these, or unknown. | |

### Levels

A standard with levels is one pack with one framework per level. Each level holds only the requirements it adds, so no requirement appears twice.

| Pack | Framework slugs | Names |
|---|---|---|
| `iec-62443` | `iec-62443-sl1`, `iec-62443-sl2` | IEC 62443 SL-1, IEC 62443 SL-2 |
| `owasp-asvs` | `asvs-4-l1`, `asvs-4-l2`, `asvs-4-l3` | OWASP ASVS Level 1, Level 2, Level 3 |

---

## Uploaded Packs

An organization can upload its own pack to its own install as a `.tar.gz` in the same format as a released pack. It is not contributed to this repo and not released, so the author sets `pack.version`, a date with a counter such as `2026.12.27.1`. Raise it on every change.

Every path in the archive starts with the pack's slug (`acme-controls/pack.yaml`). The file rules in [catalog format](catalog-format.md#archives) apply.

```
# Check it. The folder must sit at <some folder>/<folder for its type>/<slug>/.
uv run tools/check_pack_files.py --packs-dir my-packs --uploaded

# Build the archive (COPYFILE_DISABLE stops macOS adding extra files).
COPYFILE_DISABLE=1 tar -czf acme-controls.tar.gz -C my-packs/requirements acme-controls
```

---

## Cross-Pack References

When your pack depends on another, you can reference its items using qualified slugs (`{pack-slug}/{item-id}`):

```yaml
# In your threats-countermeasures.yaml, referencing another pack's countermeasure
mappings:
  - threat: my-custom-threat
    countermeasures:
      - my-local-countermeasure        # same pack: plain id
      - aws/s3-block-public-access     # different pack: qualified slug
```

Declare the dependency in `pack.yaml`:

```yaml
depends_on:
  - component-libraries/aws
```

---

## Validation

Pack validation runs automatically when you click **Import** in the UI. If issues are found, you will see a dialog listing each problem with a suggested fix. Errors block import and must be fixed. Warnings pause the import for review; if they are acceptable, click **Import Anyway** to continue.

You can also run validation explicitly via the API:

```
POST /api/packs/validate/
{"slug": "your-pack-slug"}
```

### What validation checks

| Check | Severity | What it catches |
|---|---|---|
| Required metadata (`slug`, `name`, `version`, `pack_type`) | Error | Missing pack identity fields. The release tool adds `version`. |
| Missing `schema_version` | Warning | Pack format version not declared |
| Unsupported `schema_version` | Error | Pack uses a format version the app cannot read |
| Valid `pack_type` | Error | Any type but the three |
| Only known fields | Error | A field the app does not read, in `pack.yaml` or an entry |
| Frameworks and taxonomies only in their own packs | Error | A components pack that holds one |
| `depends_on` and `links_to` used for the right packs | Warning | A taxonomy or requirement pack in `depends_on`, a components pack in `links_to` |
| Framework entries use `slug` not `id` | Warning | Wrong key name (causes silent skip) |
| Taxonomy entries use `slug` not `id` | Warning | Wrong key name (causes silent skip) |
| Components/threats/countermeasures have `id` | Error | Missing identifier |
| Valid `control_functions` in countermeasures | Warning | Invalid enum value |
| Valid `category` in components | Error | Invalid enum value |
| Valid `kind` in components and template nodes | Error | Value outside the CycloneDX asset type list |
| Valid `applies_to`, `flow_types`, `severity` in `components-threats.yaml` | Error | Value outside its list; `flow_types` on an `applies_to: component` entry |
| Template `zoneType`, `flowType`, `boundaryType` | Error | Value outside the CycloneDX lists, including the retired `zoneInternet`, `zoneDmz`, `zoneInternal`, `zoneRestricted` |
| Template `trustLevel` | Error | Not an integer from 0 to 100 |
| Template `authentication` | Error | Not a list, or the retired boolean `authenticated` is present |
| Join file references resolve | Error | Broken cross-references |
| Template `component_ref` values resolve | Error | Broken template links |

---

## Validation Checklist

Before submitting a pack, verify:

- [ ] `pack.yaml` has `schema_version: 1` as the first field in the `pack:` section
- [ ] `pack.yaml` has all required fields (`slug`, `name`, `pack_type`, `description`) and no `version`
- [ ] All `id` / `slug` values are unique within their file
- [ ] All `id` values are lowercase alphanumeric with hyphens (`^[a-z0-9]+(-[a-z0-9]+)*$`)
- [ ] Each countermeasure has at most one `control_functions` value, from the list above
- [ ] `links_to` names every pack the join files point at, and no others
- [ ] Each framework `kind` is from the list above
- [ ] Every requirement mapping is one the control fully meets
- [ ] All references in join files point to ids that exist in the pack (or in a pack from `depends_on`)
- [ ] All threat refs in `threats-{taxonomy}.yaml` join files resolve to valid threat IDs
- [ ] All `framework` slugs in `countermeasures-*.yaml` files are in a published requirement pack
- [ ] All `source_framework` slugs in `requirements-*.yaml` files are in a published requirement pack
- [ ] All `section_code` values match requirements in the referenced framework
- [ ] DFD template `component_ref` values match ids in `components.yaml`
- [ ] Component and node `kind` values, template `zoneType`, `flowType` and `boundaryType` values are from the CycloneDX lists above; no `zoneRestricted` family values remain
- [ ] Flow edges use `authentication` lists, never the retired boolean `authenticated`; `unspecified` only where the method is unknown
- [ ] Flow threat links that should reach non-data flows (signal, control, energy and so on) say so with `flow_types`
