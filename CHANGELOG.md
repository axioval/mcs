# Changelog

All notable changes to Axioval MCS are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and
package/schema compatibility follows [Semantic Versioning](https://semver.org/)
once a release is tagged.

## [Unreleased]

- Documented: a rule on a role that a model never states is undecided in that model and
  does not pass.

## [0.4.0] - 2026-12-31

### The format

Version 0.4.0 only adds. Every document that is valid stays valid and keeps its
version and digest.

- **Roles**: a definition package declares in `roles` what rules mean by their objects,
  such as a load-bearing wall, without naming a model schema, and the selector `role`
  picks them (#26). A property may be declared without external names.
- **Neutral kinds**: the selector `objectKind` picks the objects of a kind every format
  has, such as every physical element, without a class or a role.
- **Mappings**: a package supplied with the models says in `mappings`, for a type system,
  which selector recognises a role and which expression reads a property (#27). Mappings
  of a format, an office and a project apply one after another. A test names those its
  models are read with.
- **Selections everywhere**: every parameter of a measured value that names objects takes a
  selector of the rule. `alignment`, `levels`, `roof` and others took class names only.
- The parameter `overall` of a measured value is called "Overall size": it is a width in
  `door_clear_width` and a height in `door_clear_height`.

The layout of an archive is still 0.2.0.

## [0.3.0] - 2026-12-30

### The format

Version 0.3.0 only adds. Every document that is valid stays valid and keeps its
version and digest.

- **Selectors that say what is missing**: `certain` takes a selector and leaves
  an object undecided where a statement the source does not make could change
  whether it is selected.
- **What a rule fills in**: in an expression `@name` stands for a parameter of the
  template, in place of a property, an object type or a step of a path, so one template
  serves any property, objects and path a rule names. In a `zone` it stands for a text.
- **Objects a member names**: an aggregate ranges over the objects a field of a measured
  member names, `{"kind": "member", "field": "other"}`, and reads anything about them.
- **Tests on a site**: a package test states the `terrain`, the context `zones` and
  the `pointClouds` beside its models, so rules on the ground, plots, zoning areas and
  what was built are tested too.
- **Names in several languages**: the `label` of an expression node takes a text with
  translations as well as one text, so findings name it in the reader's language.
- **Units**: a parameter of a measured value states the `unit` its number is in. Angles,
  areas, volumes and shares that were listed as lengths or plain numbers have their own
  kind. An angle takes a rule's plain number as degrees.
- **Labels**: the registry of measured values labels every parameter in English and
  German beside its description.
- **Tables in steps**: a `lookup` says in `steps` that the rows of a numeric key
  column apply up to, below, from or above the number in the cell, as standards
  state limits "up to 7 m" and "up to 13 m". The nearest step counts, and a blank
  cell is the open end.
- **Measurements you supply**: a definition package declares in `measurements` what
  an engine cannot measure, and whoever checks supplies the results another program
  computed, as a file beside the model. A result is a value, an interval or the
  reason there is none. Rules read it in the reserved set `axioval:supplied`.
  `measurements.schema.json` states the file. No package brings a program, and no
  engine starts one.
- **Ways**: `narrowest_width` is the least clear width of a corridor, a pavement
  or any other surface one walks on, between what stands in it, and the member list
  `narrow_places` tells every place narrower than a width, how long it stays so,
  where it lies and whether another way leads round it.
- **Sides of a flight**: the member list `flight_sides` tells of each side of a stair
  flight or a ramp's run how high barriers guard it above the pitch line, the share they
  run along and the fall beside it.
- **Routes**: the member list `route_legs` tells what the shortest walk out of a room
  passes: the rooms, stairs and ramps in walking order, the door each is entered by,
  its length, width, step, slope and turn, and how much of it leads one way only.
- **Along a line**: `line_spacing` takes `along`, so members are spaced along the
  object's own axis, the longer side of its footprint, its outline all round or the
  axis it is swept along. `bends` lists the bends of a pipe, a cable or a bar.
- **Ground**: `terrain_distances` tells how far the top or the underside of an object
  lies above the supplied terrain at every place, least and greatest.
- **Selections**: everything a value is measured against may be a selector parameter
  of the rule or, with `@anchor`, the object checked, where only source kinds could be
  named. So a neighbour's distance to the object checked can be read beside its own
  height or rating.
- **Whole plans**: `farthest_distance` tells how far the farthest place of a room lies
  from its windows or a sign, `overhangs` how far a roof, a storey or a bay reaches
  beyond each side of what it stands on or of a context zone, `joined_outline` what
  several objects measure as one, and `centroid` and `centre_distance` where a plan or
  a body centres.
- **Bodies**: `body_quality` tells whether a body is closed and in one piece,
  `embedded_stretches` how long a bar or a pile runs inside other objects.
- **Devices** reach a field in front of them: `field_angle`, `field_axis`,
  `field_turn_property` and `least_range` of the `effective_...` values.
- **Alignments beside one another**: `alignment_crossings` and `alignment_spacing`.
- **Ways that meet**: `passing_routes` lists the walks of other spaces that pass a
  space, a door or a stair.
- **Ends and rungs**: `member_ends` lists both ends of a wall, a beam, a barrier or a
  pipe with what each meets, `ladder_rungs` the rungs of a ladder.
- **Gaps, layers and spaces**: `facing_gaps` lists how far apart two bodies stand where
  they face each other, `layer_junctions` whether chosen layers run on where elements
  meet, `reached_spaces` the spaces one gets to through doors and openings.
- **Volumes and water**: `volume_between`, `volume_below_ground`, `volume_above_ground`
  and `earthwork_volume` measure parts of bodies beside heights and terrains,
  `water_basins` the water a floor or a roof holds.
- **Along alignments**: `sections_along` follows a body from station to station,
  `sight_field_bodies` lists what stands in the sight field of a crossing, and
  `envelope_intrusions` takes `widening` by radius and `cant`.
- **Views, scans and lightning**: `view_angle`, `sky_share` and `window_views` tell what a
  room sees through its windows, `scan_flatness` and `scan_lean` how a surface was
  built, `strike_places` where lightning may strike past the air terminals.
- **Profiles and directions by the rule**: `@name` in place of the clearance profile of
  `envelope_intrusions`, or of the direction a measured value takes, stands for a text
  of the rule.
- **Luminance**: `luminance` is how light the colours of an object are, from 0 to 1.
- **Barriers**: the member lists `barrier_openings`, `footholds` and
  `underside_gaps` tell the largest sphere that passes a railing, the parts one
  can stand on and the gap beneath it; `handrail_ends` each end of a handrail
  and what it meets.
- **Surfaces**: `surface_distances` lists the vertical distance between two
  surfaces at every place.
- **Alignments**: `body_station` is the least or greatest station of a body, and
  `alignment_distances` the clear distances along an alignment to other bodies.
  `alignment_pieces` cuts an alignment wherever one of its laws changes and tells
  curvature, gradient, vertical curvature, cant and height of the same place
  together; `sight_distances` the least sight distance over every stretch of a road,
  and `available_sight_distance` takes `over`. `max_along` and `min_along` read
  `height`.
- **Shared regions**: the coverage values `counterpart_…` take `shared_with`,
  `meeting`, `gap` and `between`, to ask what covers the region two objects share.
- **Places**: `guard_edges`, `steps`, `runs`, `edge_curves`, `rail_extensions`,
  `rail_gaps`, `landings` and `clear_widths` tell where their members lie, as the
  new lists of barriers and surfaces do. `steps`, `edge_curves`,
  `barrier_openings`, `footholds` and `handrail_ends` give each member a `key`
  that lasts from one delivery to the next, `guard_edges` with `corner`. A reader
  of an earlier version refuses these fields; it does not misread them.

The layout of an archive is still 0.2.0. The contract of 0.2.0 stays published
under its version.

## [0.2.0] - 2026-12-26

### The format

- **The format is data** (#19). `contract/` states it: one JSON Schema of the
  documents, and registries of the checks, measured values and relationships
  with their parameters and texts. The Pkl modules and the reference pages are
  written from it, and the engine enforces it. The Python binder that stated the
  same a second time is gone.
- **A conformance suite** (#16, #19): 758 packages and 76 archives a reader must
  accept or refuse, with the digest of every valid document.
- **Format versions** (#21). `schemaVersion` is the lowest version a document
  needs. Everything engine 0.11.0 reads is 0.1.0 and stays valid. Version 0.2.0
  adds pinned packages, package tests, the expressions `power`, `exp`, `ln`,
  `log10`, `extract`, `toNumber`, `daysBetween` and `addMonths`, more facts of a
  `source` selector, and several measured values and member lists.
- **Normal form and digest** (#20). Members at their default may be written out;
  they say nothing and change no digest.
- **Pinned definition packages** (#20): a rule set names a library by id, version
  and digest and accepts no other content.
- **Tests in packages** (#24): models with the objects each rule must find.
- Relaxed: `unitDimension` is optional and may be a plain name such as `length`;
  a folder may share a rule's id; ranges may use different units of one
  dimension.

### Archives

- **Layout 0.2.0** (#22). The normalized documents are the package, and Pkl
  sources are optional. The files documents name lie under `files/`, readme and
  licence under `about/`, tests under `tests/`. Readers still read layout 0.1.0.

### Authoring

- **The Pkl package `axioval.mcs`** (#23): depend on
  `package://axioval.github.io/mcs/axioval.mcs@0.2.0` instead of copying the
  schemas. An entry takes its `id` from its key.
- **The tool `mcs`** replaces `validate.py` and the old `mcs.py`: `check`, `pack`,
  `verify` and `inspect`, one file `mcs.pyz` in the release. Documents may be
  JSON. What a package means is checked by the engine.
- The manifest `axioval.json` names only the files: `ruleset` and `definitions`.
- Removed: `Expressions.EnumLiteralValue` (use `Values.EnumValue`), the
  `normalized...` helper functions, and the geometry adapter, whose names no
  engine knew.
- The examples are mapped to real IFC names and carry tests.

### Licence

- The schemas, examples and documentation are licensed under Apache-2.0 instead
  of AGPL-3.0-or-later (#18), so that anyone can adopt the format. The Python
  tools in `scripts/` and their tests stay under AGPL-3.0-or-later.

### On the way to 0.2.0

The entries below were written while the format was still stated by the Pkl
modules and a Python binder. What they say of the format holds; the files they
name may be gone.

### Added

- A rule set may rely on installed definitions packages (#13). The
  definition documents a rule-set package carries must be declared in
  `definitionPackages` rather than equal them; each declared ID the package
  does not carry resolves from definitions packages supplied to the binder,
  by the package ID of their documents, and binds with the carried ones
  under the same uniqueness and kind checks, each with its own package's
  assets. An ID that resolves to no supplied document, or to more than one,
  fails closed and names the ID; a carried package wins over a supplied one
  of the same ID, and a supplied package the rule set does not declare is
  ignored. `validate.py`, `mcs.py pack` and `mcs.py verify` take supplied
  packages with the repeatable `--definitions PATH`: a `.mcs` archive,
  verified first and refused unless it is a definitions package, or a
  package directory with a definitions-kind `axioval.json`. Supplied
  packages are never archived, and archives of existing packages keep their
  bytes. `examples/installed-library` declares
  `axioval:example.template-library` without carrying it; `check.sh` packs it
  twice, once with the library's archive and once with its directory,
  compares the bytes, verifies it with either, and requires `verify` without
  the library to fail naming the unresolved ID. The engine mirrors the rule
  (axioval/engine#395).

- `inspect` checks the normalized documents against the metadata offline
  (#13): the normalized mapping covers exactly the archived manifest's
  entrypoints, a rule set's entrypoint maps to the normalized rule set and
  every definition entrypoint to a normalized definition; the normalized
  rule set's package identity and schema version are the metadata's and its
  `definitionPackages` declare every carried definition package; every
  normalized definition has the metadata's schema version, and in a
  definitions archive exactly one carries the metadata's identity. The docs
  advise hosts to run `verify` on an archive from an untrusted registry
  before installing it.

- `Definitions.ParameterDefinition.fixed` lets a rule definition fix a
  parameter its instances may not override (#11): every instance takes the
  parameter's `defaultValue`, so a template can carry its logic, such as an
  `expression` requirement reading the template's other parameters, while
  instances state only values. Changing a fixed parameter means forking the
  definition. A fixed parameter requires a `defaultValue`, which Pkl and the
  binder both enforce, and its default binds it whatever `required` says. The
  binder refuses a rule instance that states a fixed parameter of its
  definition. `fixed` is a Pkl keyword, so authors write it in backticks.
  Normalized JSON omits it when `false`, so existing packages bind unchanged
  and render byte-identical JSON. The engine has yet to mirror the field.

- Definitions packages (#12): a registry manifest with `kind: "definitions"`
  publishes a library of definitions, such as rule templates, without a rule
  set. It names its modules in `definitionEntrypoints` and has no
  `entrypoint`; the JSON Schema keeps `kind: "ruleset"` exactly as strict as
  before through one `oneOf` branch per kind. The binder binds the documents
  of a definitions package together, as a rule set would load them, and
  requires the manifest identity to be the package identity of exactly one of
  them. Its `.mcs` archive carries `normalized/definitions/*.json` and no
  `normalized/ruleset.json`; `verify` re-evaluates and binds the definitions
  only. Readers take the kind from the archived manifest and refuse a
  definitions archive that carries a rule set, a rule-set archive without
  one, and metadata whose package identity is not the archived manifest's.
  Rule-set archives are written exactly as before: from the same sources
  the writer produces the same bytes, and archives packed earlier still
  verify. A rule set keeps naming the
  definition packages it binds by ID, which a host resolves from the
  definitions packages it has installed. `examples/template-library` is a
  definitions package, packed twice, compared and verified by `check.sh`.

- A catalogue may declare `results` and `ranges`, and `catalogue` takes an
  optional `at`, as the engine's do (axioval/engine#323,
  axioval/engine#324). `CalculationResults` names the `method`, `report`
  and `revision` `string` columns and the `date` `date` or `dateTime`
  column tracing each entry to an external calculation; `CatalogueRanges`
  names the `from` and `to` columns of entries stated per range `[from,
  to)`, both `number` or both `quantity` of one unit, and a `catalogue`
  node then takes its value `at` a position. Normalized JSON writes them
  after `columns`, and `at` after `column`, in the engine's order and omits
  them when unset. Pkl and the binder refuse a named column that is not
  declared, is the key or has another kind, a column named twice and range
  columns of different kinds or units as stated; the binder also refuses
  `at` on a catalogue without ranges and its absence on one with them.

- `Expressions.ZoneExpression` (`zone`) mirrors the engine's context zones
  (axioval/engine#324): the `value` a zone supplied beside the model states,
  of the zone named `zone` or of the zone of kind `standsIn` the object
  stands in, or without `value` the zone's ID. Normalized JSON writes
  `zone`, `standsIn` and `value` in the engine's order; Pkl and the binder
  refuse both or neither of `zone` and `standsIn` and a blank one or a blank
  `value`. The engine's kinds are now 56.

- A ruleset may declare `catalogues` of material or product data, by ID, and
  `Expressions.CatalogueExpression` (`catalogue`) takes a value from one, as
  the engine's catalogues do (axioval/engine#322). A `CatalogueDefinition`
  states a localized `name`, an optional `description`, the `columns` its
  file holds, declared as a table file's, and its `key`, the `string` column
  naming the entries; the host supplies the entries at check time as a CSV
  file or an `.xlsx` sheet, so the package states none. A `catalogue` node
  reads the `column` value of the entry whose key equals `key` exactly.
  Normalized JSON writes `catalogue`, `key` and `column` in the engine's
  order and omits empty `catalogues` and an unset `description`, so existing
  packages render byte-identically. Pkl and the binder refuse a catalogue ID
  that is blank or holds `:`, `;`, `|`, `/`, `#`, `=` or whitespace, a key
  that names no declared `string` column, and `reference`, `textPattern` and
  `selector` columns, which hold no value; the binder also refuses a map key
  other than the ID, columns a table file could not declare, column ids that
  are no identifiers, and a `catalogue` node naming an undeclared catalogue,
  an undeclared column or the key column, wherever the node stands.

- `axioval:measured` accepts every measured value of the engine's measured
  registry, and an aggregate's `measured` source every measured member list,
  mirrored from the engine at 0e1a0f61 in `scripts/measured_registry.json`, a
  projection of the engine's golden authoring catalogue: 202 values, among
  them `station;alignment=<kinds>[;path=<steps>]`, the station of an
  object's reference point along an alignment, which the engine's
  `catalogue-at` fixture reads its position with, `distance`,
  `count_within`, `slope`, `sum_within`, `min_within`,
  `max_within` and `mean_within` (axioval/engine#351, with the `zone`
  parameter and the optional `radius` of `count_within` of
  axioval/engine#360), `max_along`, `min_along`, `rate_along`,
  `alignment_cant_ratio` and `fall_in_flow` (axioval/engine#344), `azimuth`,
  `tilt`, `obstruction_angle`, `envelope_area`, `envelope_volume`,
  `compactness`, `cover`, `height_above_surface` and `distance_to_feature`
  (axioval/engine#354), the `zone_*` values with `zone` or `stands_in`
  (axioval/engine#327, axioval/engine#319, axioval/engine#321),
  `above_terrain` and `mean_terrain_height` (axioval/engine#325), the
  `setback_*` values (axioval/engine#326) and `undrained_area` and
  `drainage_path` (axioval/engine#335); and 70 member lists, among them
  `layers` (axioval/engine#334), `zone_neighbours`, `line_spacing` and
  `roof_features`. `schema/Types.pkl` and `schema/Expressions.pkl` list the
  same names.

- The binder checks a measured value's and a member list's parameters as the
  engine's `measured::parse` does, with the engine's messages: each key once
  and one the name takes, every required parameter, each value of its kind
  (path, source kind, objects, text, pattern, length, number, area, angle,
  choice, choices, vector, polygon, property, truth, table) or a rule
  parameter `@name` its kind takes, `@anchor` only in an `objects` parameter
  of a value measured for each object, `face=facing` with its `direction` and
  `tolerance`, exactly one of `radius`, `group` and `zone` (``one of
  `radius`, `group`, `zone` reaches the counterparts``) and nothing of a
  distance with `group` or `zone`, a walk's profile, and exactly one of
  `zone` and `stands_in`. A path's steps must also be steps a related
  selector writes.

- `tests/test_measured.py` checks the snapshot against the engine: with
  `AXIOVAL_ENGINE_CATALOGUE` pointing at the engine's
  `crates/engine/rules/tests/golden/catalogue.json` it fails when the engine
  adds, removes or changes a measured value or member list;
  `scripts/measured_registry.py` regenerates the snapshot.

- `Expressions.PairsExpression` (`pairs`), `Expressions.PreviousExpression`
  (`previous`) and `Expressions.NextExpression` (`next`) mirror the engine's
  consecutive members (axioval/engine#350): `pairs` applies an aggregate
  `function` to `value`, evaluated once per consecutive pair of the members
  `over` reaches and `where` selects, ordered by `by` ascending, with the later
  member in scope; `previous` and `next` read their `operand` of the earlier
  and the later member. Normalized JSON writes `function`, `over`, `where`,
  `by` and `value` in the engine's order. The binder checks the function,
  source and member filter as an aggregate's, requires `value` unless it
  counts, lets `by` and `value` read `axioval:member` over measured members,
  counts `pairs` toward the aggregate nesting limit, collects its member
  filter's rule outcomes, groups and relations, and refuses a `previous` or
  `next` outside the `value` of a `pairs` or within an aggregate, `argmin`,
  `argmax` or `pairs` nested there.

- The derived relationship `axioval:derived.flow` of the engine's
  distribution networks (axioval/engine#344) is documented as a path step:
  `forward` downstream, `backward` upstream and `either` every connected
  element, with `+` along the chain. The binder already accepted it, since a
  path step may name any `axioval:derived.<name>`; tests now pin it.

- `Expressions.InterpolateExpression` (`interpolate`) and
  `Expressions.Lookup2Expression` (`lookup2`) mirror the engine's table reads
  (axioval/engine#347, axioval/engine#348): `interpolate` reads a `table`
  parameter's `column` at a `key` of its `keyColumn`, interpolated linearly
  between the bracketing rows, and `lookup2` a two-key table at `rowKey` in
  `rowKeyColumn` and `columnKey` in `columnKeyColumn`, each matched exactly or
  interpolated with `interpolateRow` or `interpolateColumn`. `clamp` takes the
  nearest end row beyond the keys. Normalized JSON writes the fields in the
  engine's order and omits the default `false` of the three flags; the binder
  refuses a stated `false`, binds the table and its columns like `lookup`, and
  requires an interpolated key column, and the read column when any key is
  interpolated, to be an `integer`, `number` or `quantity` column.

- `Expressions.ArgminExpression` (`argmin`) and `Expressions.ArgmaxExpression`
  (`argmax`) mirror the engine's choice of the decisive member
  (axioval/engine#352): the `value` of the member whose `by` is least or
  greatest among those `over` reaches and `where` selects. The binder checks
  their source and member filter as an aggregate's, refuses a `where` on
  measured members, lets `by` and `value` read `axioval:member` over measured
  members, counts them toward the aggregate nesting limit, and collects their
  member filters' rule outcomes, groups and relations.

- `Expressions.InUnitExpression` (`inUnit`) mirrors the engine's unit-restate
  node (axioval/engine#277): its `operand` restated in a written, non-blank
  `unit` such as `mm` or `%`, bound by the binder and covered by the shared
  `inUnit` fixture through Pkl, normalized JSON and `.mcs`.

- Expressions and derived values, mirroring the engine: `Expressions.pkl`
  types every expression node kind (`literal`, `null`, `property`,
  `parameter`, `derived`, `lookup`, logic, comparison, choice, arithmetic,
  angle and slope, `aggregate` over a `path`, `group`, `selector` or
  `measured` member list, rule outcomes and text), scalar literals,
  comparison operators, aggregate functions and slope forms. A definition
  parameter may have `kind: expression`, bound by an `ExpressionValue`; an
  `expression` selector selects the objects its expression holds for; a
  ruleset may name derived `values`, each a localized `name`, an optional
  `description` and an `expression`, read by `derived` nodes and the reserved
  set `axioval:value`. Normalized JSON writes each node's fields in the
  engine's order with `label` last, omits unset fields, the default `true` of
  `caseSensitive`, `lowInclusive` and `highInclusive`, and empty `values`, and
  orders a lookup's `keys`, so existing packages render byte-identically. Pkl
  and the binder reject unknown kinds and fields, empty operand lists and
  branches, blank labels and names, literals that are not one finite scalar,
  an aggregate `value` that does not match its function and a `where` on
  measured members; the binder also rejects expressions deeper than 64
  levels, larger than 2,048 nodes or nesting aggregates more than two deep,
  unknown concepts, groupings, relations, classifications and derived values,
  `axioval:member` outside a measured aggregate, parameters and lookups
  outside an expression parameter or naming a parameter the rule neither
  binds nor defaults, rule outcomes naming no rule of the ruleset or read in
  a cycle, rule outcomes in values, classifications, groupings and relations,
  and values read in a cycle. The engine's 54 golden expression fixtures are
  shared in `tests/fixtures/expression` with a Pkl module authoring each; the
  tests require every fixture to render byte-identically, to bind in a
  package declaring the `ex:` concepts it names and to round-trip through
  `.mcs` byte for byte in the transport's canonical form (sorted keys,
  compact separators), and, with `AXIOVAL_ENGINE_FIXTURES`, byte equality
  with the engine's copies. An expression property names a qualified concept
  or a derived-set name, as a selector does. The new `examples/expressions` package derives a
  ramp's slope and checks it with an expression rule.
- Tables from data files, mirroring the engine: wherever a `table` value is
  allowed (a rule binding, a definition's `defaultValue`, a relation's
  `pairs`), a `tableFile` value may name a UTF-8 CSV file or a named `sheet`
  of an `.xlsx` workbook in the package, with its `sha256` and its `columns`
  (the table column `id` each fills, its `kind`, the file's `header`, and a
  quantity's `unit`). Pkl checks the reference's shape; the binder, given the
  package root, rejects columns that are not the table's or have another kind,
  undeclared required columns, a file outside the package, over 10,000,000
  bytes or with another SHA-256, and any header or cell the engine rejects,
  then binds the rows exactly as inline rows. The packer stores each table
  file as a declared asset in the `.mcs` inventory.
- Declared relations, mirroring the engine: a ruleset may declare
  `relations`, by ID, each running `from` one selector `to` another, `by`
  listed `pairs` (a table or table file of text `from` and `to` cells,
  naming objects by identity or by an external ID `scheme`) or by equal
  values of a `property` on both ends. The path step
  `axioval:derived.relation;id=<relation>` walks a relation. Pkl and the
  binder reject a relation ID that is blank or holds `:`, `;`, `|`, `/` or
  whitespace and a blank `scheme`; the binder also rejects unknown concepts,
  relation selectors that consult a rule's outcome or walk a declared
  relation, pairs other than non-blank text `from` and `to` cells, and path
  steps naming an undeclared relation. Normalized JSON omits empty
  `relations`, so existing packages render byte-identically.
- Supplied relation pairs, mirroring the engine: a relation may pair its
  objects `by` `kind: supplied`, taking its pairs from a CSV file or `.xlsx`
  sheet the host supplies at check time beside the model, so one rule
  package serves every project. It never states `pairs`; its optional
  `columns` declare the text columns `from` and `to` and their headers as a
  `tableFile`'s do (exactly two, each once, kind `string`, distinct headers;
  the headers `from` and `to` when omitted), and its optional `scheme` names
  objects by external ID. Pkl and the binder reject a blank `scheme`, `pairs`
  and any other columns. Normalized JSON orders `kind`, `columns`, `scheme`
  and omits unset fields; the packer stores no file for it.
- Derived groups and compartments, mirroring the engine: a ruleset may
  declare `groupings`, by ID, each grouping selected `members` `by` equal
  values of a property (`kind: property`, a derived class included), equal
  codes in a classification system (`kind: classification`), or as
  compartments (`kind: compartment`), the connected regions not separated by
  an element its `boundary` selector selects, joined across `separators`
  within an optional `tolerance` and `overlap`. The new `derivedGroup`
  selector selects a grouping's groups, the path step
  `axioval:derived.group;by=<grouping>` runs from a member to its group, and
  the reserved set `axioval:group` states a group's `key` and `members`. A
  path step may also name `axioval:derived.adjacent-across` with its
  tolerances. Pkl and the binder reject a grouping ID that is blank or holds
  `:`, `;`, `|`, `/` or whitespace, a negative tolerance and an overlap that
  is not positive; the binder also rejects undeclared groupings, grouping
  selectors that consult a rule's outcome or a derived group, a key in
  `axioval:group`, and classification rows that select a derived group.
  Normalized JSON omits empty `groupings`, so existing packages render
  byte-identically.
- A relationship path step may name a relationship kind,
  `axioval:relationship.<kind>` (`containment`, `aggregation`, `voids`,
  `fills`, `space-boundary`, `type`, `group`, `connection`), which every source
  answers under its own relationship types, mirroring the engine. Kinds join
  alternatives like any other relationship name; an unknown kind is rejected.
- Hierarchical classifications, mirroring the engine: a ruleset
  classification may declare `classes`, a tree of classes with an `id`, an
  optional `code`, a localized `name`, and an optional `parent`, whose rows
  then assign declared classes, leaves or inner ones. `<id>;level=<n>` in
  `axioval:classification` reads the class at level `n` of the tree, so a
  takeoff groups by any level. The new `derivedClass` selector selects a
  derived class, with `includeDescendants` together with every class below
  it. Pkl rejects repeated class IDs and codes; the binder also rejects
  undeclared or cyclic parents, rows assigning undeclared classes, levels
  beyond the tree or on a flat classification, and a `derivedClass` naming an
  undeclared class. Normalized JSON omits empty `classes`, so flat
  classifications render byte-identically.
- Rule folders may carry `annotations`, namespaced text keyed `scheme:name`
  that an importer keeps for a round trip (`ids:specification` for a folder
  translated from IDS), mirroring the engine. Checking never reads them;
  normalized JSON omits them when empty.
- A `date` literal may state its time zone, `Z` or `±hh:mm` of at most 14
  hours, as `xs:date` allows (`2022-01-01+00:00`), mirroring the engine; the
  binder refuses `-00:00` and an offset past 14:00. A date with a time zone
  never equals one without.
- A relationship path step may name several relationships separated by `|`,
  such as `IfcRelFillsElement|IfcRelVoidsElement:backward+`, as the engine's
  step grammar does: one direction after the last alternative applies to all,
  and with `+` the chain mixes them. `related` selector paths, category level
  paths, and `bottom_above_level;path=` steps share the grammar. The binder
  rejects an empty alternative, a relationship named twice in one step, and a
  direction inside an alternative; a derived relationship keeps its own colon,
  since only a colon followed by a direction word ends the last alternative.
  A `bottom_above_level` step may now also name a derived relationship without
  tolerances.
- Auxiliary rules, mirroring the engine: a rule instance may declare
  `auxiliary` (`true`; normalized JSON omits the default `false`), which runs
  it only for the rules that read its outcome through a gate or a
  `ruleOutcome` selector and reports nothing of its own. The binder rejects an
  explicit `false` and an enabled auxiliary rule no enabled rule reads.
- A `source` selector's `field` may be `timestamp`, when the source states it
  was written, as written, such as IFC's `FILE_NAME.time_stamp`, compared as
  text like the other fields.
- A step of a `related` selector's or a category level's `path` may end in `+`
  after a direction, such as `IfcRelAggregates:backward+`, to take the step one
  or more times, as the engine's traversal does; before, `+` was accepted only
  on a step without a direction.
- Property selectors and property references name the reserved attribute sets
  `axioval:attributes`, `axioval:type-attributes`, `axioval:presentation`,
  `axioval:material`, and `axioval:body`, as category levels already do. The
  set binds to itself; the property in it is still a property concept bound
  through the catalogs. A property-set pattern never searches these sets.
- A `related` selector's `path` may name relationships the checking
  application derives from geometry, as a category path may:
  `axioval:derived.<name>` with optional `;key=value` tolerances, a direction,
  and `+`, such as `axioval:derived.adjacent-space;reach=1`.
- Values measured from geometry, mirroring the engine: the reserved set
  `axioval:measured` names `extent_x`, `extent_y`, `extent_z`, `bottom`, `top`,
  `area`, `volume`, `x`, `y`, `z`, and `level_height`, and, with `;key=value`
  parameters, `bottom_above_level;path=<steps>` and
  `boundary_area;kind=<kind>[;plane=<metres>]`, matched ignoring ASCII case, in
  selectors, property references, and category levels. They bind to no
  concept; the binder rejects any other name in that set, a missing `path` or
  `kind`, malformed path steps, a `plane` below zero or not a number, repeated
  and unknown parameters, and compares a measured value with a `quantity`.
- Classifications a ruleset derives, mirroring the engine: `classifications`
  (`RuleSets.ClassificationDefinition`, by ID) with a `name`, an optional
  `description`, a `mode` `firstMatch` (default, omitted from normalized JSON)
  or `allMatch`, and ordered `rows` (`RuleSets.ClassificationRow`) of a
  `selector` and a `class`; normalized JSON omits an empty map. Selectors,
  property references, and category levels name a classification as a
  property in the reserved set `axioval:classification`, which binds to no
  concept. The binder checks exact keys, non-blank IDs equal to their keys,
  non-empty rows with non-blank classes, row selectors bound against the
  concepts and free of `ruleOutcome` selectors, no cycle among
  classifications, and that every reference names a declared classification.
- Rule gates and rule-outcome selectors, mirroring the engine: a rule instance
  or rule folder may declare a `gate` (`RuleSets.RuleGate`) on another rule of
  the same ruleset, a `rule` ID and a `condition` `allIfPassed`, `allIfFailed`,
  `passedObjects`, or `failedObjects`; a folder's gate applies to every rule in
  it and must name a rule outside it. A `ruleOutcome` selector
  (`Selectors.RuleOutcomeSelector`) selects the objects another rule `passed`
  or `failed`. Normalized JSON omits an unset gate. The binder checks exact
  keys, that every referenced rule is a rule instance of the same ruleset,
  also a disabled one, and rejects a rule depending on its own outcome and
  rules depending on one another's outcomes in a cycle.
- The presence operators `isEmpty` (present but null, blank text, or a list of
  nothing else) and `isNotEmpty` (present with a value), which, like `exists`,
  take no value, no quantifier, and no text option on property,
  property-pattern, and source selectors.
- A classification selector may name codes by `codePattern`, an XML Schema
  pattern over the whole code checked like a property-name pattern, or with
  neither `code` nor `codePattern` select any classification in its `system`.
  `code` becomes optional, normalized JSON omits an unset `code` or
  `codePattern`, and Pkl and the binder reject both together and
  `includeDescendants: true` with neither.
- A `source` selector (`Selectors.SourceSelector`) that compares a source's
  `fileName`, `application`, `schema`, or `project` as a property selector
  compares a text value, with `caseSensitive`, `trim`, and `quantifier`
  omitted at their defaults. It binds no concept, and the binder rejects any
  other field or key.
- Rule-instance refinements, mirroring the engine's rule instance, each
  optional and omitted from normalized JSON when empty: `severityBands`
  (`RuleSets.SeverityBand`, a finite `below` threshold above zero of the
  relative deviation and a `severity`, thresholds strictly ascending),
  `severityOverrides` (`RuleSets.SeverityOverride`, a `selector` bound against
  the concept catalogs and a `severity`), and `categories`
  (`RuleSets.CategoryLevel`, a property concept, an optional property-set
  concept or reserved set such as `axioval:attributes`, and an optional
  related-selector `path` that may also name derived relationships). The binder
  checks exact keys and rejects empty lists.
- Table columns of kind `date` and `dateTime`, whose cells are
  `Values.DateValue` and `Values.DateTimeValue` literals checked like any other
  date or date-time, so a table row can bound a value by date.
- A `propertyPattern` selector (`Selectors.PropertyPatternSelector`) that
  selects an object by the properties whose names match XML Schema patterns:
  `propertyPattern` and an optional `propertySetPattern`, matched against the
  source's own names and never bound through the concept catalogs, and
  `matched` (`any` or `all`) over the matching properties, no match being no
  match. `operator`, `value`, `caseSensitive`, `trim`, `quantifier`, and
  `precision` compare each matched value as on a property selector, and
  normalized JSON omits their defaults. The binder checks exact keys,
  `matched`, and that both patterns are non-empty and valid, rejecting
  character-class subtraction, `\i`/`\c` name escapes, and `\p{Is…}` block
  escapes.
- A `discipline` selector, `{"kind": "discipline", "value": "<token>"}`
  (`Selectors.DisciplineSelector`), that selects the objects of the sources
  declaring that discipline; an object whose source declares none is not
  evaluated, never a non-match. The token is 1 to 64 lowercase ASCII letters,
  digits, `-`, or `_`, starting with a letter or digit, and no vocabulary is
  fixed. Pkl and the binder reject any other token and any key besides `kind`
  and `value`; the selector nests like any other selector.
- `date` and `dateTime` values (`Values.DateValue`, `Values.DateTimeValue`) as
  parameter kinds and property `valueKind`s. The binder checks literals by the
  engine's rules: a real `YYYY-MM-DD` day in the years 0000 to 9999, and a
  date-time with a time from 00:00:00 to 23:59:59, up to nine fraction digits,
  and a required offset `Z` or `±hh:mm` of at most 14 hours, refusing `-00:00`.
  Property selectors order dates and date-times and take an optional
  `precision` `day`, only with a `date` or `dateTime` value, that compares a
  date-time with a date by the day it states; normalized JSON omits it when
  unset.
- A `related` selector that selects an object by the objects a relationship
  `path` reaches from it: steps `Relationship` or `Relationship:direction`
  (`forward`, `backward`, or `either`), a nested `selector`, and a `quantifier`
  `any` (default, omitted from normalized JSON), `all`, or `none`. The binder
  checks exact keys, a non-empty path of well-formed steps, the quantifier, and
  binds the nested selector against the concept catalogs.
- Table-valued rule parameters: a `table` parameter declares named `columns`,
  each with a kind (`string`, `textPattern`, `number`, `quantity` with a
  `unitDimension`, `integer`, `boolean`, `selector`, or `reference`) and a
  `required` flag, and its `TableValue` is a list of rows mapping column IDs to
  cells of those kinds. The binder rejects unknown columns, cells of another
  kind, missing required cells, malformed text patterns, columns on other
  parameter kinds, and `allowedValues` on tables, for bound rows and defaults
  alike. Normalized JSON omits `columns` elsewhere, so existing packages render
  unchanged.
- An optional property selector `quantifier`, `any` or `all`, that compares a
  list-valued (`stringList` or `referenceList`) property element by element;
  normalized JSON omits it when unset. The binder rejects other values and a
  quantifier on `exists`, checks a quantified `value` against the element kind,
  and requires a quantifier on every comparison of a list-valued property.
- Property selector operators `like` (whole-value wildcards), `contains`,
  `oneOf`, and `noneOf`, plus `caseSensitive` and `trim` text options that
  normalized JSON omits at their defaults. The binder requires a `string` for
  `matches`, `like`, and `contains`, a `stringList` whose elements fit the
  property's value kind for `oneOf` and `noneOf`, ordered value kinds for
  ordering operators, and text comparisons for non-default text options.
- Authoring adapters for version-bound `openbim.ifc` references and closed
  `openbim.geometry` capability IDs, plus an IFC4X3 directional-clearance example.
- MCS source-closure support for checksum-locked Pkl package imports, with
  declared-alias binding, required lock coverage, fresh-cache checksum
  reauthentication during packing, and explicit package-path traversal rejection.
- Deterministic, fail-closed `.mcs` transport tooling with exact source topology,
  normalized declarative payloads, complete checksummed inventory, bounded ZIP
  parsing, sandboxed source re-evaluation, and bilingual format documentation.
- Structured package source catalogs, citations, ordered bibliographic locators,
  requirement citations, and explicit bound-parameter citation targets.
- Targetable applicability groups and rule requirements that bind localized
  expected-state statements to named element populations.
- Package-contained explanatory images with localized alternative text and
  captions, safe relative paths, media declarations, content validation, and a
  10 MB per-image safety limit.
- MkDocs Material documentation site and GitHub Pages deployment.
- Reusable `ObjectTypeDefinition`, `PropertyDefinition`, and independent
  `PropertySetDefinition` vocabulary components.
- Canonical `ObjectTypeReferenceValue` and `PropertyReferenceValue` variants.
- Boxed `SelectorValue` parameters for capabilities that require an independent
  secondary object scope, with recursive fail-closed concept binding.
- Optional exact property-set qualification without property ownership.
- `referencedValueKind` constraints for typed property-reference parameters.
- Full DIN 276 KG 331 instructional fixture covering object type, strict
  `LoadBearing`, and container-agnostic `IsExternal` requirements.
- Negative tests for unknown concepts and property-kind mismatches.
- Contributor guide, roadmap, AGPL license, and GitHub Sponsors configuration.
- Accessible local SVG diagrams with separate wide and mobile compositions.
- A build-time prose guard that rejects en and em dashes in repository Markdown.
- Complete German suffix translations, localized navigation, and translated SVG diagrams.
- Browser-language routing with a persistent manual German and English selector.
- Source-level regression tests for locale coverage, disclosures, diagrams, task lists,
  and bounded text-only navigation.

### Changed

- The schemas, examples and documentation are licensed under Apache-2.0
  instead of AGPL-3.0-or-later (#18), so that anyone may adopt the format. The
  Python tools in `scripts/` and their tests keep AGPL-3.0-or-later.

- A parameter's `defaultValue` satisfies `required` (#14), as in the engine
  (axioval/engine#387): a rule instance may leave a required parameter with a
  default unstated, and only a required parameter without one must be stated.
  The binder accepts strictly more, so existing packages bind unchanged; a
  fixed parameter is no longer a special case. `ParameterDefinition.required`
  and the schema reference document the rule, and that a rule definition
  declares its capability's whole parameter signature.

- The shared expression fixtures are re-copied from the engine at 0e1a0f61
  with `catalogue-at` and `zone`.

- The shared expression fixtures are re-copied from the engine at 3cb7c47c
  with `catalogue`.

- A measured member list's parameters are checked against the registry, no
  longer only for their `key=value` shape, and an unknown measured name or
  member list, a parameter the name does not take, a missing or repeated one
  and a malformed value are refused with the engine's message, such as
  ``"`sum_within` needs `radius`"``, in place of the binder's earlier wording.

- The shared expression fixtures are re-copied from the engine at 04c9d69a
  with `pairs`, `pairs-next` and `aggregate-flow`; a kind counts as covered
  wherever a fixture holds it, since `previous` and `next` stand only within
  a `pairs`.

- `floor` and `ceil` take an optional `step`, as the engine's do
  (axioval/engine#349): with it they round down or up to multiples of `step`,
  which normalized JSON writes after `operand` and omits when unset, so
  existing packages render byte-identically. The shared expression fixtures
  are re-copied from the engine at f151027b with `floor-step`, `interpolate`,
  `lookup2`, `argmin` and `argmax`.

- Expressions mirror the engine's handling of stated-absent values
  (axioval/engine#269): `Expressions.SelectedExpression` (`selected`) states
  whether another rule of the ruleset selected the object in scope, bound by
  the binder like the other rule-reading nodes, so a `ruleOutcome`, `null` for
  an object the rule did not select, is guarded explicitly instead of making an
  implication pass vacuously. The expression page documents the truth rules: a
  comparison with `null` is `null`, `noneOf` is `not oneOf`, aggregates never
  skip a `null` member, and a requirement that is `null` is a
  missing-information finding. The shared fixtures add `selected`.

- `PackageMetadata.name` and `description` now use `LocalizedText`.
- Entity-type selectors now reference reusable object-type concepts instead of
  repeating raw external type-system/name pairs.
- The minimal property example uses one canonical property reference rather than
  treating `propertySet` and `property` as peer string parameters.
- Definition-package normalized output now includes object, property, and
  property-set catalogs.
- IFC entity bindings now use the release's semantic HTTPS type-system identity
  from `openbim.ifc@0.2.0`; project property/set examples use their own
  namespace until package-owned PSD/QTO occurrences ship.
- The public site now opens with a plain-language, three-page picture tour and
  keeps tool-builder reference material in a separate path.
- Tutorial source and validation commands are collapsed by default, while
  remaining statically highlighted and available on demand.
- All reader and reference source panels now stay closed until requested.
- Documentation caps the main column at 800 pixels and aligns prose, headings,
  diagrams, cards, and tables to one shared edge.
- Publication task lists render as styled, accessible checkboxes.
- Trusted local diagrams inherit the active light or dark site palette after
  safe site-level inlining, with static images as the no-script fallback.

### Fixed

- The `axioval:capability.expression` definitions of
  `tests/fixtures/fixed-parameter.pkl` and `examples/expressions` declare the
  capability's whole parameter signature, its optional `deviation` and
  `message` included, so the engine compiles them (#14).
- The examples and the expression conformance package compile in the engine
  (#15). `examples/din-276-331` checks that its KG 331 objects are walls with
  `axioval:capability.selector-conformance` (a `requirement` selector and an
  optional `message`) instead of the nonexistent
  `axioval:capability.entity-type-equals`; its tutorial follows in both
  languages. `examples/geometry-clearance` targets
  `axioval:capability.component-clearance` with its whole signature instead
  of the `openbim.geometry:clearance.directional` adapter ID, which no engine
  executes: pipe segments keep a 200 mm volume on their left and right free
  of walls. The conformance package `tests/test_expressions.py` generates
  declares the `expression` capability's `requirement`, `deviation` and
  `message`, binds each shared fixture as the operand of an `isDefined`
  requirement, types the fixture properties it combines, computes or
  compares, and states `slope_angle` as a plane angle; the shared fixtures
  keep their bytes. The nine `tests/fixtures` packages with invented
  `axioval:example.*` capabilities say that they are rendering and binding
  fixtures no engine compiles.
- Apple Pkl code fences now use a dedicated server-side lexer, including
  arbitrary-length custom string delimiters, and fail the docs build if they
  regress to unhighlighted plain text.
- Dark-mode diagrams theme an explicit SVG canvas, including the gradient-backed
  Start artwork.
- Documentation typography and spacing remain stable at wide desktop breakpoints.
- Definition-default validation no longer shadows the active ruleset document
  while binding.

### Security

- Sandboxed Pkl evaluation permits checksum-locked package/project-package modules
  and their required host-scoped HTTPS metadata and release assets while retaining
  arbitrary HTTPS, file, and environment resource denial plus the repository root
  boundary. The gate re-resolves a copied project with an empty cache and requires
  its generated dependency lock to match the committed bytes.
- Citation binding rejects unknown source and parameter references, duplicate IDs
  and locators, malformed publication dates, and non-HTTPS or credential-bearing
  source URLs.
- Normalization rejects unknown object/property/property-set IDs, mismatched
  referenced property kinds, and unresolved strict container qualifiers.

## [0.1.0] - 2026-08-31

### Added

- Initial Pkl authoring modules for types, values, selectors, definitions, and
  rule sets.
- Static `axioval.json` registry manifest contract.
- Repository-confined Pkl evaluation and deterministic normalized snapshots.
- Fail-closed cross-document package, definition, selector, and parameter binder.
- Minimal non-production package and CI validation workflow.

[Unreleased]: https://github.com/axioval/mcs/compare/49a2d765fe9a6a5b2f9cbf650500c30b9d6068d3...HEAD
[0.1.0]: https://github.com/axioval/mcs/commit/49a2d765fe9a6a5b2f9cbf650500c30b9d6068d3
