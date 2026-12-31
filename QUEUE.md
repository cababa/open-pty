# Open PTY coverage and work queue

**Always use verified open licences.** See [contributor rules](AGENTS.md) and [source clearance](SOURCES.md). Historical observations and published measurements remain historical claims until individually cleared.

Each checkpoint uses the December 26, 2026 Geofabrik Panama extract.
Bounds are [west, north, east, south] in local metres. Tile counts exclude
empty sea cells. Counts refer to source polygons before landmark replacement,
and road entries count clipped way segments. See the per-tile
[coverage ledger](public/city/manifest.json). A processed tile has automated
geometry checks. Only the camera samples below have visual evidence.
Neither status implies surveyed geometry or verified heights.

| Batch | Bounds | Tiles | Height tag | Levels estimate | Type estimate | Roads |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 01 core | −6000, −6000, 8000, 6000 | 30 | 267 | 22084 | 5562 | 12280 |
| 02 bay | −12000, −8000, 14000, 10000 | 75 | 498 | 30766 | 8398 | 19351 |

## 01 · Core checkpoint

Desktop and mobile views 0–4 cover Bayfront, Casco Viejo, Avenida Balboa,
downtown and Punta Pacífica. Four towers and five civic and religious
models replace matching map polygons. Geographic review identified a
mirrored compass. The fix is covered by a +52° bearing assertion. Landmark
cards now distinguish published heights from rounded model estimates.

## 02 · Bay checkpoint

Final views 5–7 cover Costa del Este, San Felipe and Teatro Nacional.
Amador and Panamá Viejo were visually checked during review. They remain
navigable, with bookmarks deferred until their landmarks are modeled.
The extension adds Ocean Two, Pearl Tower, La Merced and San José. Automated
checks cover all 75 tiles. The western edge was uninspected at this checkpoint. Opus 5.6 passed
the combined geographic recheck. The dated extract URL returned HTTP 200.
Fable 5.2 passed all four framing fixes on recheck. The Avenida Balboa
and Punta Pacífica cameras now show BICSA and JW Marriott from base to crown.
The portrait San Felipe view targets La Merced. Teatro and Palacio Nacional
share a close view. Production Chrome checks covered eight views at 1440 ×
900 and emulated 390 × 844, landmark selection, compass, pan and zoom.
No physical phone or street-level survey has been tested.

## Queue

The [owner’s six-bucket plan](NEIGHBORHOODS.md) defines the order and completion
criteria. These are overlapping work packages. Sample areas do not assert
administrative boundaries. Start with the existing core, continue with Z1–Z4,
then C3–C4, E1–E3 and S1–S4, followed by N1–N4 and E4.

### 03 · Metro audit and regional expansion

| Candidate | Local bounds | Tiles | Height tag | Levels estimate | Type estimate | Road segments |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Metro | −12000, −16000, 28000, 10000 | 168 | 699 | 47426 | 19038 | 37361 |
| Regional | −24000, −42000, 46000, 12000 | 768 | 957 | 47873 | 24356 | 48656 |

Metro retained every bay building polygon and road ID. It changed 214 road
segments as boundary clipping moved. Centenario and Arraiján Centro lay
outside that candidate. Regional retained every metro road and building
ID. The western approach and Gamboa were inspected at #Z2-edge and
#Z4-gamboa. [Route checks](routes.json) trace both banks and the airport
access. The Centenario outbound bore is w1329174232. The return uses w1329174229.

### 04 · Elevated Metro and Gonzalillo crossing

The regional base for all 24 rows was reviewed and published at
[3d6c1be](https://github.com/Rolilink/open-pty/commit/3d6c1be).
The counts in the table remain the source counts before replacement.
Checkpoint 04 adds two modeled sites and 21 generic elevated stations.
It retains the regional extract. The 88 bridge-tagged subway ways span
128 clipped pieces. They total 68.57 km **of track**, counting each
direction separately, yard tracks, switches and the airport branch.
The source tags do not establish viaduct heights.

| Sample | Change | Evidence | Still open |
| --- | --- | --- | --- |
| S1 | Two lines, transfer passage, stairs and connecting spur | [San Miguelito](models/skyline/station.md), #S1-transfer, #S1-viaduct, #S1-1 | Entrances, heights and clearance |
| N1 | Station shell, access stairs and covered crossing | [Villa Zaita](models/casco/station.md), #N1-station, #N1-1 | Terminal and interchange |
| C3, S3 | Line 1 toward Los Andes | #C3-line and #S3-line | Station façades and approach grades |
| E2, E3 | Line 2 and airport branch | #E2-line and #E3-rail | ITSE and airport access |
| N2 | Replaced the nominal 4 m step with an estimated 0.5 m crown along [w858710466](https://www.openstreetmap.org/way/858710466) | #N2-1 and #N2-2, deck-end ray tests | River clearance and actual grade |

[Integration tests](scripts/metro.test.js) check connected elevations,
station pads, rail clearance samples, station replacement IDs, finite
meshes, both ramps and the N2 crossing. Rays check all 21 generic
canopies after slope adjustments, and the Don Bosco deck against roofs
w1324864534 and w383894110. See #E2-close and #E2-pedregal. The road
mask moved 176 pier sites, used paired supports at 105 and omitted 72
of 1,089 candidates. Some spans remain unsupported. The projected station plans and
pier positions are estimates. The initial S1 and N1 public photos below
informed these changes. Other streets still need reference checks.

Opus 5.6 and Fable 5.2 cleared checkpoint 04 after corrections. All 98
tests passed and a separate extraction matched the corridor data byte for
byte. Chrome checked 20 targeted views and all 16 bookmarks on desktop
and emulated mobile, including taps or clicks on the four Metro cards at
#S1-viaduct, #N1-station, #E2-close and #E2-pedregal. No physical phone
test was performed. The JS bundle measured 942 kB before gzip.

The visual review flagged three apparent pier conflicts near the traffic
island in #S1-viaduct. The centres at approximately (1440, −6536),
(1429, −6506) and (1419, −6476) sit at least 2.09 m from the estimated
road edges of w673876311 and w1328255080. Perspective and actual road
widths need a closer comparison. The Don Bosco canopy remains schematic.

### 05 · Arraiján Centro to Panamá via Puente Centenario

Checkpoint 04 was published at
[c6fab13](https://github.com/Rolilink/open-pty/commit/c6fab1307221ab108b371e0f14e4a9020128c95d).
Checkpoint 05 follows the [priority road corridor](CENTENARIO.md) from
Arraiján Centro through Z4 to La Paz and the Tumba Muerto ramps. This is
a cross-package connection. It leaves the 24 sampling windows intact.
The La Paz trips measure 24.75 and 26.74 km. The
Alfaro alternatives cover 25.95 and 27.10 km.

- 137 full road ways plus the two carriageways of the existing bridge.
  The four traces match an independent check of 1,989 directed edges.
  The model covers two bores, both portals of each, approach cuts, 30
  bridge-tagged feeder and mainline ways, and 40,837 estimated trees on
  17 tiles. The [reference table](CENTENARIO.md#representative-checks-and-attribution)
  covers five public views. No road-wide survey is implied.
- Repeated generation matched the route ledger, geometry and 17 tree
  files byte for byte. All 120 Node tests and three Python corridor tests
  passed. Independent local ray checks sampled 418,145 route positions
  at 0.25 m intervals and 514,215 centre and lateral positions on detailed
  ways. The maximum route height discrepancy was under 1.4 cm against
  the modeled pavement. These are internal consistency checks.
- Production Chrome checked road and overview views on both sides and
  over the Canal, the portals, town and both city connections. The viewer
  uses the active way at crossings. The corrected terrain covers the
  full portal blend. Inward parapets stop at shared pavement and the
  slider waits until release to write browser history.
- Open issues include a few merge paint fragments, the transition to
  generic cream streets near the Alfaro loop, a jagged kerb at the fork,
  pale cut slopes, angular source bends and
  the planting boundary. No physical phone or Safari check was performed.
  Continue C3–C4 and E1–E3 next with the existing modeler pair.

Opus 5.6 and Fable 5.2 cleared checkpoint 05 after the tunnel, slider,
camera and fork corrections. The final production check covered 25
views each at 1280 × 800 and 390 × 844, plus the four route selectors,
slider endpoints and a 160-input scrub on both. Build output was 962 kB
of JavaScript before gzip. Hardware frame times remain unmeasured.

### 06 · Corredores, Río Abajo and the stadiums

Checkpoint 05 was published at
[fcdf40c](https://github.com/Rolilink/open-pty/commit/fcdf40c8bfc441d70c9308f6a5851ea6e9e1306f).
The [new ledger](corredores.json) traces all 169 named motorway ways
on Corredor Norte and Sur in both directions. Only 32 of these ways
and two additional loop roads have detailed pavement. See the
[coverage table, source credits and reproduction steps](CORREDORES.md).

| Sample | Detailed geometry and evidence | Still open |
| --- | --- | --- |
| C3 access | #C3-norte and #C3-deck. Two decks over paired loops, open roof w179141198 and 1,028 crowns inside mapped wood | Remaining approaches and transitions onto generic roads |
| C4 coast | #C4-bay and #C4-estuary. Both marine decks, 1.4 km of Río Abajo and two OSM tidal flats | Bank detail, measured widths and tide level |
| E1 | #E1-access and #E1-stadium. Costa del Este overpass, Rommel Fernández stadium and track | Palms, ramp levels, eastward road connections |
| Supplemental | #Carew-park and #Carew-stands. Estadio Nacional Rod Carew near Vía Centenario, outside C3 and S3 sample circles | Stadium height and surrounding fields |
| E2–E3 | Motorway continuity only in this batch | Airport branch and terminal access |

The five new [Mapillary comparisons](CORREDORES.md#evidence) include
one roadside view near Rod Carew that does not verify the stadium.
The outlet has proximity evidence only. Both stadium heights and road
profiles are estimates. The two Sur tunnels remain gaps in the rendered
street network. The corridor checks do not establish legal routing.

All 137 Node tests passed. The two corridor generators reproduced their
outputs byte for byte. Python checks cover the river seam, tree clearance
and the earlier Centenario corridor. Production Chrome exercised 15 new
views at 1280 × 800 and 390 × 844, both stadium cards and the district
menu. The production JavaScript bundle is 984 kB before gzip. Phone
checks used emulation. Physical device performance remains unmeasured.

Opus 5.6 and Fable 5.2 cleared the recheck after the Norte roof and
camera corrections. The mobile gate view leaves foreground space to
keep both towers visible. The tidal channel retains angular edges.

### 07 · Don Bosco, Tocumen airport and 24 de Diciembre

Checkpoint 06 was published at
[f4d7de7](https://github.com/Rolilink/open-pty/commit/f4d7de7a0b54ecd211f2b98f00f7fa538869a00a).
See [east-side evidence and rebuild](EAST.md), [directed approaches](east.json)
and the [native asset ledger](models/native.json). The six regions, 24 samples
and 768 source tiles are unchanged. See the loading pilot below.

| Package | Added and tested | Remaining |
| --- | --- | --- |
| E2 | Don Bosco station and entrances, Domingo Díaz decks over the roundabout and the Corredor interchange | Pedregal approaches, street trees, roof and sidewalk detail |
| E3 | T1 and connection to T2, departure curbs, ITSE and airport track, eastern Sur ramps, Panamericana, 24 de Diciembre station and both stairs | Airport approaches beyond the checks, ground-floor detail, sparse building outlines in the suburb |
| Tour | F&F Tower, JW Marriott, Catedral, Américas and Centenario selected by OSM way, clicked on desktop and tapped in phone emulation | Additional district stops after site reviews |

All 157 Node checks passed, including the six traces, two rail envelopes,
four terminal ramp ties, road grade bounds, native silhouette comparison
and deck versus structure height. Blender 5.3.1 reopened all three
authoring scenes and reimported each export. Seven street-level
observations are credited in EAST.md. Access levels, road profiles,
heights and finishes remain estimates. Testing used local Chrome.
The 12 Python regressions passed and the base check covered 768 tiles.
Opus 5.6 and Fable 5.2 cleared publication after the native privacy scan,
platform and portrait framing fixes. Use the separate access views to
see the stair ends cropped in the two station close-ups on phones.

### 08 · Western Corredor Sur and El Dorado

Checkpoint 07 is on main at [c230968](https://github.com/Rolilink/open-pty/commit/c230968ede12845db2f928a6ea18de7b63565e81).
The [08 evidence and rebuild](WEST.md) cover eight directed OSM traces,
two new Blender landmarks, 15 views and two clickable height records.
The owner separately reported matching imports of the three 07 exports
in Godot 4.7.2 and Three r188 at 39,614 triangles and a maximum bounds
difference of 0.839 mm. That comparison covers import and placement only.

| Area | Checked in this batch | Remaining |
| --- | --- | --- |
| C1–C2 | West Sur tunnels w26488072 and w386415590, portal merges, streets above, Balboa viaducts, Megapolis tower and link | Beyond the western traces, check Cinta Costera ramp joins, sidewalk continuity and other connecting ways |
| C3 | El Dorado retail hall, two garage wings, four ramp movements, toll canopies, Norte over La Amistad and 1,015 crowns on mapped woodland | Juan Pablo II and Juan Rivera Reyes upper crossings, northern feeder ramps and interchange street detail |

The unchanged 768-tile grid passed its geometry audit. Native scenes
reopened with matching GLBs. The 174 Node tests include across-width
pavement checks at the two west portal junctions. The 13 Python tests
include crown buffers, mapped exclusions and offline reference controls.
The new sites retain named concrete, paint, glass and metal groups.
Physical phone costs and the two new assets in other engines are unverified.
Opus 5.6 and Fable 5.2 cleared publication after the west junction fixes,
source notes, guide and mobile visibility checks. See WEST.md for residuals.

### 09 · San Miguelito and Samaria

Checkpoint 08 is on main at [3808236](https://github.com/Rolilink/open-pty/commit/3808236b85d1c418fa1675b1fe26b24e19ec21d3).
The [09 evidence and rebuild](TRANSIT.md) cover two more original Blender
stations, nine new stops and five rechecks. The [seven native assets](models/native.json)
share the geographic and height ledger with the viewer.

| Area | Tested | Remaining |
| --- | --- | --- |
| S3 | Los Andes rail and bus transfer, two arterial widths, bus access and 12 shelter positions | Wooded south approach, arcade and hillside block detail |
| S4 | Villa Lucre approaches, two access paths and two independent through carriageways. Mapped elevated spur end retained | Separate residential sample and Brisas del Golf |
| S2 | 49 OSM stair ways, two tile owners, terrain and landing estimates | Sparse housing, unverified tread counts and landings |
| N1, S1, C3 | Villa Zaita access, San Miguelito transfer and two Line 1 perspectives rechecked | Real clearances and adjacent street access |

Production Chrome covered 28 frames and eight station selections at
1280 × 800 and 390 × 844. The 191 Node tests include both dense overhead
probes and horizontal column checks. Thirteen Python regressions passed.
All 768 base tiles passed the regional checks. See TRANSIT.md for the
frame samples and limits. No physical phone or cross-engine result for
these two new models is implied. Opus 5.6 and Fable 5.2 cleared publication
after the entry, spur, sidewalk, source and detail-level rechecks. The
32 homepage bookmark captures and 32 other regression views passed.

### 10 · Río Chagres and the north

Checkpoint 09 is on main at [adc8980](https://github.com/Rolilink/open-pty/commit/adc8980a3157eed030cae644750b58f40ac1b9b8).
The [northern evidence, sources and rebuild](NORTH.md) cover 11 new
stops and five rechecks. Two new editable Blender scenes bring the
[native inventory](models/native.json) to nine. The earlier procedural
landmarks remain queued for gradual replacement.

| Package | Checked | Estimated or outstanding |
| --- | --- | --- |
| N2 | Río Las Lajas alignment and 670 m reach under Cinta Norteña | Bank profile, water level, channel width and grade |
| N3 | Three decks, six 850 m approaches, four directed traces across the river, two supplemental border views | Structural dimensions, deck and river heights, exact administrative boundary |
| N4 | Calzada Larga and a separate southern Lake Alajuela shore view | Culvert hydrology unconfirmed, seasonal shoreline and forest extent |

The 27,481 generated trees use mapped OSM woods and ESA WorldCover 2021
with obstacle checks across 768 tiles. The 32 northern desktop and
emulated phone captures include four picks. Both bridges passed all
three detail levels on both viewports. The regression pass covered
38 other views and 32 homepage captures. See NORTH.md for costs and gaps.
All 206 Node and 15 Python tests passed. Opus 5.6 and Fable 5.2 cleared
publication after the credit, marking, bank and detail-level rechecks.

### 11 · Eastern river crossings and highlands

Checkpoint 10 is on main at [6d1b416](https://github.com/Rolilink/open-pty/commit/6d1b416f607c91bfe84887a95a5765ab28f50292).
The [E4 evidence and rebuild](PACORA.md) cover two new editable Blender
scenes and a generic Calle San Martín span. Pacora, the two Panamericana
crossings, Las Garzas and the three highland locations remain distinct.
All four terrain samples fit inside the original regional bounds.
The adjusted Cerro Azul peak is still about 30% and needs field evidence.
The [native ledger](models/native.json) now lists eleven assets.

All 224 Node and 17 Python tests passed, with geometry checks across
768 base tiles. Chrome covered 28 E4 frames and four bridge picks,
46 regression views, 32 homepage captures and three levels on six sites
at desktop and emulated phone sizes. The phone zoom trial recorded
21.6 ms p95 CPU submission. Physical device and GPU costs are unknown.
Opus 5.6 and Fable 5.2 cleared the release after both Pacora footway
landings were cut back to the shoulders, the approach stripes were
aligned and the portrait view was reframed. A new regression samples
8,018 positions across the two pedestrian links.

### 12 · Balboa, Norte connections and Line 1

Checkpoint 11 is on main at [709af2c](https://github.com/Rolilink/open-pty/commit/709af2cad8f5ebd4b892d859f92a38c0951ea948).
The [avenue views, evidence and rebuild](AVENIDAS.md) cover 14 new stops
and two S3 rechecks. The [native ledger](models/native.json) now has
13 original Blender sites. Earlier procedural landmarks remain in the
gradual rework queue.

| Area | Tested | Estimated or incomplete |
| --- | --- | --- |
| C1–C2 | Yacht Club, Cinta Costera, Italia, four Balboa transfers, two lower crossings and seven ties to generic roads | Façade detail, widths at the eastern fork, ramp profiles and secondary approaches |
| C3 | Juan Rivera Reyes and Juan Pablo II, five open roofs, motorway clearance and fork grades | Toll equipment, spans, side streets and power lines |
| S3 | Pan de Azúcar, stair crossing, rail path and 2,328 host overhead samples with 4.94 m minimum, Los Andes recheck | Station height and pad, median vegetation and adjoining hill blocks |

All 245 Node and 20 Python tests passed along with the 768 base tile
checks. Both new native scenes reopened and matched their GLBs. The
3,058 new trees use OSM and WorldCover with a separate clearance test.
A second generation matched all five avenue JSON files byte for byte.
Chrome checked 32 district captures, 50 regression views and 32 homepage
views on desktop and emulated phone. Opus 5.6 and Fable 5.2 cleared
publication after review of the extra 19 supports, tree credits, clearance
datum and camera corrections. See [runtime notes](AVENIDAS.md#runtime-checks).
The busy Sur merge and unmeasured span layout remain follow-ups.

### Package status and sampled evidence

All 24 are planned and have generated samples. The counts below use centroid
inclusion for buildings and intersecting ways for roads within 170 m in H
and 850 m elsewhere. Do not add overlapping windows. Each anchor has one
overview and two road views tested on desktop and emulated phone, 144
renders. No physical device was tested. The [inspection records](inspections.json)
give coordinates, headings, tile IDs, road IDs and counts. Open a view
with #H1, #H1-1 or #H1-2, substituting any package ID. Each row lists
building polygons by explicit OSM height tag, levels estimate and type
estimate. None are independently surveyed. Blank model entries have only
generic geometry. The [model registry](src/models.js) links to exact
replacement IDs, sources and declared heights.

| Package | Anchor | Roads | Tag / levels / type | Modeled features | Open checks |
| --- | --- | ---: | ---: | --- | --- |
| C1 | [Avenida Balboa](https://www.openstreetmap.org/#map=17/8.97634/-79.52251) | 637 | 18 / 247 / 317 | BICSA w387006639, Yacht Club w146641906 and Balboa viaducts | La Exposición and promenade widths |
| C2 | [Obarrio](https://www.openstreetmap.org/#map=17/8.98286/-79.5184) | 653 | 8 / 145 / 697 | F&F w383703904, JW w886544488, The Point w336197255, Megapolis w366748212, Sur tunnels | Parque Omar, tower setbacks and podiums |
| H1 | [Plaza Mayor](https://www.openstreetmap.org/#map=17/8.95262/-79.53495) | 126 | 0 / 153 / 9 | Catedral w140348509, Municipal w301268537, Museo r2389829, Merced w301268556, San José w157401240 | Unmodeled façades, balconies and street widths |
| H2 | [Teatro Nacional](https://www.openstreetmap.org/#map=17/8.95282/-79.5331) | 71 | 0 / 76 / 14 | Teatro and Palacio w140348512 | Las Garzas and San Francisco de Asís |
| H3 | [Paseo Esteban Huertas](https://www.openstreetmap.org/#map=17/8.949594/-79.531938) | 9 | 0 / 15 / 0 | [Plaza de Francia monument](models/casco/plazafrancia.md) n5718119322, [bastion and arcade](models/casco/bovedas.md) w1594967586, [sea walls](models/casco/murallafrancia.md) w1594971373, [Las Bóvedas](models/casco/bovedasfrente.md) w669450977, [plaza and garden](models/casco/jardinfrancia.md) r9153127, [trees and lamps](models/casco/arbolesfrancia.md) w140631654, [Paseo Esteban Huertas](models/casco/paseohuertas.md) w141627731, [Palacio de Justicia](models/casco/palaciojusticia.md) r17973681, [French Embassy](models/casco/embajadafrancia.md) w301269010, [two houses](models/casco/casasfrancia.md) w301268961 | Surveyed heights, position of the obelisk, east side of the palace, waterfront houses north-west of the embassy |
| H4 | [5 de Mayo · Calidonia](https://www.openstreetmap.org/#map=17/8.9627/-79.539403) | 76 | 3 / 56 / 9 | — | Santa Ana to El Chorrillo transition |
| E1 | [Costa del Este](https://www.openstreetmap.org/#map=17/9.01069/-79.46425) | 476 | 5 / 266 / 20 | Ocean Two w386075633, Pearl w548994115, Rommel Fernández r9080390, Sur overpass | Tidal channels and Santa María |
| Z1 | [Amador](https://www.openstreetmap.org/#map=17/8.93176/-79.54448) | 119 | 2 / 10 / 14 | Biomuseo w74450873 | Ancón port and Amador island detail |
| Z2 | [Puente de las Américas](https://www.openstreetmap.org/#map=17/8.943/-79.5655) | 63 | 0 / 46 / 73 | Américas w147612377 + w863696429, Howard w573290163 and four hangars, Arraiján w604103611 and four neighbors | Road restrictions, sidewalks and Farfán |
| Z3 | [Miraflores](https://www.openstreetmap.org/#map=17/8.9961/-79.5918) | 124 | 0 / 7 / 107 | Miraflores w388289618 + w516775942 | Lock water levels, Clayton and Pedro Miguel |
| Z4 | [Puente Centenario](https://www.openstreetmap.org/#map=17/9.031/-79.6352) | 56 | 0 / 0 / 32 | Centenario w147612784 + w147612785, [corridor](CENTENARIO.md) | Gamboa road, Summit and deck elevations |
| C3 | [Betania](https://www.openstreetmap.org/#map=17/9.01235/-79.52756) | 398 | 15 / 3308 / 64 | Norte access decks, El Dorado interchange and mall w152179816, Juan Rivera Reyes and Juan Pablo II | Secondary joins and street detail |
| C4 | [Panamá Viejo](https://www.openstreetmap.org/#map=17/9.00556/-79.48583) | 174 | 3 / 68 / 113 | Tower w669457331, cathedral ruins, Cabildo w1095209538, Terrín, Alarcón, Santo Domingo, lower Río Abajo and Sur viaducts | Riverbank continuity and missing ruins |
| E2 | [Don Bosco](https://www.openstreetmap.org/#map=17/9.05464/-79.41539) | 349 | 3 / 86 / 590 | Don Bosco w684874791 and covered crossing | Pedregal access and sidewalks |
| E3 | [Tocumen airport](https://www.openstreetmap.org/#map=17/9.066/-79.387) | 293 | 1 / 18 / 7 | T1 r17981614, T2 w553554329 + annex w1311648675, 24 de Diciembre w684868238 | Airport spur and station approaches, Nuevo Tocumen |
| S1 | [San Miguelito interchange](https://www.openstreetmap.org/#map=17/9.030094/-79.50655) | 523 | 14 / 1334 / 309 | San Miguelito w581769337 and r19661996 | Hillside access and interchange levels |
| S2 | [Samaria](https://www.openstreetmap.org/#map=17/9.051094/-79.494288) | 440 | 3 / 7 / 65 | 49 stair ways | Sparse housing, tread counts and grades |
| S3 | [Los Andes](https://www.openstreetmap.org/#map=17/9.049169/-79.508445) | 535 | 0 / 120 / 343 | Los Andes w533186421 and both Zona Paga shelters, Pan de Azúcar w581765112 | Median and hillside blocks |
| S4 | [Villa Lucre](https://www.openstreetmap.org/#map=17/9.04712/-79.48671) | 321 | 0 / 9 / 26 | Villa Lucre w684868252 outside sample | Sparse housing and Brisas del Golf |
| N1 | [Villa Zaita](https://www.openstreetmap.org/#map=17/9.079872/-79.527203) | 218 | 0 / 1 / 24 | Villa Zaita w1286623293 | Sparse housing and lake edges |
| N2 | [Gonzalillo](https://www.openstreetmap.org/#map=17/9.0913161/-79.5235883) | 162 | 0 / 1 / 2 | Cinta Norteña w858710466 and Río Las Lajas | Very few mapped buildings at Calle Gonzalillo |
| N3 | [Chilibre](https://www.openstreetmap.org/#map=17/9.14753/-79.61962) | 102 | 0 / 0 / 3 | Supplemental Chagres w177689218 and w299929521/522 | Very few buildings, Colón boundary and slopes |
| N4 | [Caimitillo](https://www.openstreetmap.org/#map=17/9.16104/-79.54192) | 127 | 0 / 0 / 321 | Calzada Larga w1257919934 and separate lake sample | Seasonal shoreline and forest limits |
| E4 | [Pacora](https://www.openstreetmap.org/#map=17/9.08298/-79.29037) | 272 | 6 / 2494 / 4 | Panamericana w173470530/473924313, w1454375273 and w603137820, Cabobre w147076695 | Las Garzas housing and Cerro Azul grades |

### Reviews and publication

- 92a0aff published reviewed samples in C1, C2, H1, H2 and E1.
- Checkpoint 03 passed geographic review by Opus 5.6 with packages.json
  included. Fable 5.2 cleared publication of the sampled views after the
  sparse coverage notice, mobile picker, camera and bridge changes.
  The council reviewed the regional evidence and selected corrections.
  Each package still has open checks above. Publication of generated
  geography does not close any package.
- 82 tests passed. A separate generation from the cached sources matched
  772 map files byte for byte, including the manifest, terrain and corridors.
  Production Chrome exercised 16 bookmarks at 1440 × 900 and 390 × 844
  with picking, compass, zoom and pan. The 24 inspection sets used
  1280 × 800 and 390 × 844. The JS bundle is about 922 kB before gzip.
- S1-1, S3-1, H2-1 and H3-1 now have clear sight lines. The N2-1 and N2-2
  road gaps were corrected in checkpoint 04. Other limits include the generic
  block beside Miraflores, screen and stay shimmer, soft riverbanks and
  schematic street materials. C4 retains the mapped tidal channel edges.
- Keep all uninspected streets and missing buildings open. H4 uses a
  Calidonia transition at 5 de Mayo. H3 is on the mapped Paseo Esteban
  Huertas w141627731. S4 uses Villa Lucre node 4701742032.

### Reference checks

The [Mapillary workflow](MAPILLARY.md) supplies metadata. On 2026-12-27
the owner found vicinity image IDs at 20 anchors within 175 m and at
four more within 500 m. The table uses the smaller sample where available. Metadata alone
does not establish a visual match. Inconclusive lookups and changed
anchors remain unverified. Counts indicate unique IDs and sequences
in the individual search circle. Original imagery stays outside Git.

| Sample | Public example | Images / sequences |
| --- | --- | ---: |
| C1 | [Viewer 2024-01-08](https://www.mapillary.com/app/?pKey=388332420450819) · 175 m | 2835 / 90 |
| C2 | [Viewer 2015-11-17](https://www.mapillary.com/app/?pKey=2998912957004361) · 175 m | 3141 / 74 |
| H1 | [Viewer 2015-11-13](https://www.mapillary.com/app/?pKey=2917625625150813) · 175 m | 4992 / 62 |
| H2 | [Viewer 2020-07-15](https://www.mapillary.com/app/?pKey=4084870004913848) · 175 m | 2758 / 31 |
| H3 | [Viewer 2017-06-23](https://www.mapillary.com/app/?pKey=812021529407584) · 175 m | 382 / 10 |
| H4 | [Viewer 2020-07-15](https://www.mapillary.com/app/?pKey=983349832201773) · 175 m | 5756 / 137 |
| E1 | [Viewer 2015-11-15](https://www.mapillary.com/app/?pKey=1027791821084914) · 175 m | 1525 / 41 |
| Z1 | [Viewer 2024-01-07](https://www.mapillary.com/app/?pKey=734637625266154) · 175 m | 1372 / 36 |
| Z2 | [Viewer 2024-01-07](https://www.mapillary.com/app/?pKey=906973281017491) · 175 m | 646 / 34 |
| Z3 | [Viewer 2021-01-19](https://www.mapillary.com/app/?pKey=1114163859059410) · 500 m | 436 / 4 |
| Z4 | [Viewer 2024-01-10](https://www.mapillary.com/app/?pKey=1922165014867906) · 175 m | 407 / 22 |
| C3 | [Viewer 2024-01-06](https://www.mapillary.com/app/?pKey=444315371554469) · 175 m | 860 / 20 |
| C4 | [Viewer 2024-01-08](https://www.mapillary.com/app/?pKey=909557703913953) · 500 m | 4147 / 70 |
| E2 | [Viewer 2024-01-08](https://www.mapillary.com/app/?pKey=1499441987327076) · 175 m | 852 / 20 |
| E3 | [Viewer 2014-07-03](https://www.mapillary.com/app/?pKey=270770684741152) · 175 m | 1122 / 31 |
| S1 | [Viewer 2020-03-12](https://www.mapillary.com/app/?pKey=1468881286794473) · 175 m | 5626 / 128 |
| S2 | [Viewer 2024-01-05](https://www.mapillary.com/app/?pKey=1107260843645444) · 175 m | 184 / 9 |
| S3 | [Viewer 2021-05-27](https://www.mapillary.com/app/?pKey=3903219213120872) · 175 m | 1968 / 55 |
| S4 | [Viewer 2023-01-25](https://www.mapillary.com/app/?pKey=516345117298228) · 175 m | 326 / 8 |
| N1 | [Viewer 2026-05-27](https://www.mapillary.com/app/?pKey=1026141433307126) · 175 m | 1872 / 56 |
| N2 | [Viewer 2024-01-08](https://www.mapillary.com/app/?pKey=1594115138104958) · 175 m | 747 / 15 |
| N3 | [Viewer 2024-01-09](https://www.mapillary.com/app/?pKey=699762745684962) · 500 m | 4207 / 65 |
| N4 | [Viewer 2024-01-07](https://www.mapillary.com/app/?pKey=7104618416282745) · 500 m | 1601 / 29 |
| E4 | [Viewer 2018-09-04](https://www.mapillary.com/app/?pKey=514483006399602) · 175 m | 686 / 9 |

The separate Cerro Azul pin remains inconclusive. No conclusion about
imagery absence follows from a missing layer or an empty Graph response.
Z2 supplemental samples include [Arraiján Centro](https://www.mapillary.com/app/?pKey=899546175004137)
at 8.9516364, −79.65336865 and [Panamá Pacífico](https://www.mapillary.com/app/?pKey=314020154475718)
at 8.91961691, −79.59505311. These links establish proximity only.

#### N3 border research

The owner confirmed captures within 175 m of both supplemental points.
The road alignment test checks the points against the mapped centerlines
within 2 cm in projected coordinates. This checks conversion precision only.
The administrative boundary remains unverified. See the [two dated
deck observations](NORTH.md#canopy-and-visual-evidence). Both views were
rendered at desktop and phone sizes. Nearby structures are sparse.

| View | Latitude, longitude | Tile | Mapped crossing |
| --- | --- | --- | --- |
| #N3-trans | 9.20455868, −79.62634976 | -6_-13 | [Transístmica](https://www.openstreetmap.org/way/177689218) |
| #N3-auto | 9.19298878, −79.65254474 | -8_-13 | [Autopista](https://www.openstreetmap.org/way/299929521) |

#### Manual comparisons

I inspected seven public viewer images. Images are credited to their
contributors under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
No imagery or viewer tiles are included.

- H1 [jorge12, 2020-08-05](https://www.mapillary.com/app/?pKey=516375032734243)
  shows a narrow street with raised sidewalks and balconies. The camera
  point falls inside the Museo footprint, so #H1-control shifts about
  9 m onto w49696342. The model lacks the observed paving and façades.
- Z2 [kaart_2, January 2024](https://www.mapillary.com/app/?pKey=906973281017491)
  shows truss cross bracing, suspended members and a divided center marking.
  #Z2-deck represents those elements. Side fencing is simplified.
- Z4 [kaart_1, 2024-01-10](https://www.mapillary.com/app/?pKey=1922165014867906)
  shows central stays to the left of the northeast carriageway. #Z4-deck
  checks that arrangement. Lighting, barriers and cable widths are approximate.
- C1 [kaart_2, 2024-01-08](https://www.mapillary.com/app/?pKey=388332420450819)
  shows lane markings, shade trees and setbacks missing by BICSA.
- E1 [kaartcam for Kaart, 2015-11-15](https://www.mapillary.com/app/?pKey=1027791821084914)
  shows teal glass, a white façade grid and palms at the drive. The model
  simplifies those features. This older view may predate nearby construction.
- S1 [stephanieev, 2020-03-12](https://www.mapillary.com/app/?pKey=1468881286794473)
  shows elevated twin Metro guideways and piers. Checkpoint 04 adds
  estimated viaducts and station geometry to the original ground alignment.
- N1 [edward, 2026-05-27](https://www.mapillary.com/app/?pKey=1026141433307126)
  shows elevated rail and pedestrian stairs on piers near Villa Zaita.
  The station model now includes these features.

### Adaptive loading pilot after 07

Keep the six regions and 24 work areas as editorial groups. Test a separate
asset index on a dense downtown parent, a station district, an adjacent
sparse parent and a long road across their boundaries. Keep the original
grid, terrain sampling, URLs and default homepage in production during the pilot.

The owner's prototype used 768 tiles and 72 cameras. Splitting 62 parents
above 64 KiB of raw streets and footprints or 256 footprints reduced
aggregate requested gzip bytes by 61% at 500 m. Median requests rose
from three to seven. These are payload estimates. Check actual loading
before expanding the pilot.

The owner's separate Mac mini checkpoint 07 archive also measured 3D
membership. Godot 4.7.2 and Three r188 loaded the same 1,517 GLBs
with 8,339,777 triangles and 14,192,007 vertices. Maximum world bounds
difference was 0.84 mm. At 500 m over 72 cameras, selection saved
34.8% of compressed bytes and 32.2% of triangles. Keep Tocumen airport
(3.86 MB either way) and Puente Centenario (2.91 MB either way) as
zero-savings controls. This comparison uses the owner's checkpoint 07
archive. It establishes neither runtime gains nor parity for later models.

1. Recursively try 1 km, 500 m and 250 m cells at those thresholds.
   Store each whole feature once by stable ID. Index padded bounds across
   every intersected cell. Retain WGS84 anchors, local metres and the
   same Blender and GLB asset records for either engine.
2. Start with two concurrent requests, nearest visible cells first,
   one mesh upload per frame and a byte-bounded LRU cache. Cancel stale
   requests, ignore stale completions and keep a coarse parent visible
   until replacement coverage is ready. Exercise failure and retry.
3. Compare IDs with the unsplit baseline at edges, corners and negative
   coordinates. Check terrain, curbs, crossing roads, landmark ownership
   and taps. Test rapid reversals, cold and warm cache and zoom thresholds.
4. Compare 72 stops at 500 m plus the homepage on desktop and emulated
   phone. Record bytes, requests, memory, time to first useful frame,
   p95 frame work and missed frames. Require continuous coverage and no
   homepage regression before proposing any wider change.

### 13 · Adaptive loading trial on 013fada

The [isolated comparison](PILOT.md) covered 336 visits across two loaders
and two viewport sizes. Whole-feature recovery fixed the long control.
83 of 84 stops per profile matched counts. Cold savings were only 1.05%
with 505 extra requests and an additional startup index. Desktop home
settled in 7.03 s vs 1.91 s, emulated phone in 10.45 s vs 1.56 s.
Keep the production grid. Future experiments should separate caching
and encoding gains before subdividing and bound rebuilds per frame.

### 14 · Central and eastern skyline

[Geometry, evidence and limitations](SKYLINE.md) · [Native source ledger](models/native.json).
For image reports, use both `#sky-SUFFIX` and `#street-SUFFIX`.
Windows are editorial samples in X east, Z south metres. They are
not district boundaries. All twelve views were inspected before and
after on desktop and emulated phone. Counts refer to refined generic
parents only. Each named Blender site replaces its overlapping shells.

| Area · suffix | West, north, east, south | Refined parents | Evidence and remaining gaps |
| --- | --- | ---: | --- |
| Avenida Balboa · balboa | −2500, −1130, −200, 960 | 38 | YOO Panamá w387006638, OSM 247 m and 78 levels. Balcony and pedestal dimensions estimated. Rivage w146809911 now steps to its eight-level base. |
| Calle 50 · calle50 | −900, −2400, 1350, −1130 | 14 | Global Bank w894389293 and w385324956, OSM 176 m. Garage height estimated. Tower Financial Center w1580838300 now 57 levels, estimated 182.4 m. Plaza Banco General w1363457686 tagged 122 m, remaining parcel schematic. |
| Coco del Mar · coco | 2030, −3440, 3460, −1500 | 12 | Le Mare, Windrose and Ocean Sky shafts now separate from lower podiums. All three heights estimated from 50, 48 and 45 levels at 160, 153.6 and 144 m. No verified metric roof survey. |
| Punta Paitilla · paitilla | −100, −680, 790, 600 | 0 | Punta Roca w336197254 beside The Point, published 138 m tip and 129 m roof. 46 reported floors vs 44 mapped levels. Remaining neighbors lack sufficient usable parts. |
| Costa del Este · costa | 4340, −5560, 7300, −3450 | 44 | Vitri w482165280 tagged 280.7 m, 74 levels with a nine-level base part. Crown estimated. Top Towers w453595897 and Paseo del Mar w1333282769 both have paired 45-level shafts, estimated 144 m. |
| Santa María east · santa | 7440, −7740, 10100, −5200 | 1 | At (8331, −6617) w960755372 is tagged 186 m and 53 levels, r13200452 tagged 15 m and four levels. Replaces the 6 m default on w960755371. No verified name. Hotel w886550175 south-west of this site remains a separate 6 m type estimate. |

All 109 parent roof unions match the rounded source plans. Ten have
a child peak at least 20 m above the generic parent's base extrusion.
Of 251 emitted sections, 243 use levels, seven use metric tags and one
uses a type estimate. These are mapping checks, not field measurements.
Four new native and GLB pairs passed reopen and import checks. See
[the licensing audit](SOURCES.md) for evidence held out of new work.

### 15 · Wider skyline omissions

Additional search window [−3300, −8500, 11000, 1500] outside the
six earlier samples. Fourteen parents gained 42 separate sections.
All 24 tall gaps use estimated heights based on OSM levels. Earlier
109 parent records remain identical. No new Blender sites in this pass.
The following eight new overview bookmarks were compared before and
after on desktop and emulated phone. Other changes in the table received
geometry checks. All measurements are local model metres.

| Overview or area | OSM parent | Updated upper volumes |
| --- | --- | --- |
| #sky-century | r17956954 | 76.8 m |
| #sky-hills | w1318234249 | Three at 96 m |
| #sky-condado | w1275450344 | 134.4 and 115.2 m |
| #sky-north | w1344912884 and w1344912886 | Four and three at 76.8 m |
| #sky-lefevre | w477028219 | Two at 89.6 m |
| #sky-alba | w383833365 | 83.2 m above a stepped base |
| #sky-vivendi | w1318592793 | 115.2 m |
| #sky-sabana | w1343837284 | 80 m |
| Around Pacific Hills | w1318234252, w1318464112, w1309516171 | 112 m, 112 m, 76.8 and 80 m |
| Green Park and Atlantis | w1309410881, w1349030396 | 70.4 m each |

No independent photo identification for the eastern Santa María shaft
or individual Coco del Mar façades was established in this pass.
Keep both as OSM geometry pending stronger evidence. The current
Santa María part has no name tag. Do not infer its name from the hotel
or a district photo. [Rebuild and evidence](SKYLINE.md).

### Next batches

1. Prioritize the eastern skyline when a verified site reference adds
   information. The owner is checking Ocean Sky w1340173419. Preserve
   its mapped 45-level shaft and eight-level podium while waiting.
   Keep Santa María east w960755372 unnamed. Check adjacent blocks in
   all six skyline districts for missed parts, overlaps and setbacks.
2. Continue with adjacent San Felipe blocks and the five procedural
   neighbours at Panamá Viejo. On the Canal, verify the Miraflores
   chambers, approach paths and off-lot stairs independently before
   further work. Keep service access distinct from public routes and
   static water levels marked illustrative.
3. Continue the six-region and terrain rechecks with the pinned DSM.
   The owner is checking alternative terrain data. Keep unresolved
   evidence on hold. Revisit adaptive loading only if startup, memory
   and frame costs improve without coverage regressions.

### Standing terrain track · checkpoint 16

Retain the complete 70 × 54 km elevation grid alongside the skyline.
Audit the vertical datum, surface returns and coastal bias, grid and
tile seams, Gatún, Chagres, lock levels, Cerro Azul, the northern and
San Miguelito hills, and both Arraiján crossings including the approach
grades and clearance under each bridge. Distinguish surface data, model
ground and structure elevations. Only evaluate open, documented terrain
alternatives. Preserve the independent terrain reporting workflow.

[Checkpoint 16 measurements and GIS export](TERRAIN.md) cover 1,514,481
grid nodes. The ground bytes stayed unchanged. Repaired the Balboa–Sur
fine grid edge and checked 1,465 shared edges, urban transitions, shore
windows, Canal water, hill profiles and both crossings. Keep Américas
approach slopes and waterfront grading on the recheck list. The ocean
offset and lock stages are illustrative. Preserve this terrain track
through the next skyline, historic core and Canal work.

### 17 · Avenida Balboa towers and neighbouring blocks

Keep the existing GLO-30 grid. Any comparison with additional ground
surveys is separate and pending vertical-datum confirmation. No alternate
terrain input enters this build.

| Window | Inspection stops | Evidence and scope |
| --- | --- | --- |
| Avenida Balboa | #sky-rivage · #street-rivage | P.H. Rivage w146809911, OSM 233 m, 70 levels, separate shaft and eight-level part. New Blender model. |
| Avenida Balboa | #sky-white · #street-white | White Tower w146655142, OSM 218 m and 62 levels, nine-level base and separate shaft plan. New Blender model. Façade and crown illustrative. |
| Balboa window | #sky-steps | 25 additional outlines, 61 height sections. w237881174 gains a 60.8 m upper section. |
| Calle 50 window | #sky-terraces | 15 additional outlines, 32 sections. w382561036 gains a 51.2 m upper section. |
| Coco del Mar | #sky-coco-block | Three additional outlines, eight sections. Paired roofs at w1319998967 and w1319998971. |
| Costa del Este | #sky-costa-block | Seven additional outlines, 18 sections. w386063819 steps from 19.2 to 64 m. |

All 119 additional generic section heights use mapped levels × 3.2 m.
The named towers use metric tags. No new height evidence in Punta
Paitilla or Santa María east. Keep the earlier geometry there. Hold
Waters on the Bay for better site identification. Do not transfer
photographic details between neighbouring buildings.

### 18 · Historic waterfront and Canal banks

| Package | Bookmarks | What changed |
| --- | --- | --- |
| H2 San Felipe | #H2-francisco · #H2-wing | [Iglesia San Francisco de Asís](models/casco/francisco.md), mapped plan, six OSM parts and two doors. Estimated 35 m above a 4 m site grade. Retain Teatro Nacional, Palacio Nacional and the adjoining courtyard. |
| Z3 Pedro Miguel | #Z3-pedro · #Z3-gates · #Z3-upper | [Pedro Miguel locks](models/skyline/pedro.md), two axes, ten gates, paired banks, approach connections and control house. Estimated 27 m above the modeled bed at 15 m. Water stages are illustrative. |

Both are new editable Blender scenes. The existing elevation raster is
unchanged. See the [integration and check record](TERRAIN.md#18--local-foundations).

### 19 · Santa María east and Panamá Viejo

| Area | Bookmarks | Evidence and interpretation |
| --- | --- | --- |
| Santa María east, tile 4_-4 | #sky-santa · #sky-podium · #street-santa | At X 8331, Z −6617, w960755372 has 186 m and 53 levels. The surrounding r13200452 podium has 15 m and four levels. Preserve the shared cutout and show the counts on selection. Band spacing and finish are illustrative. No verified tower name or façade photograph. |
| C4 Panamá Viejo, tile 1_-3 | #C4-torre · #C4-arcos | [Cathedral lookout](models/casco/viejotorre.md), a new Blender model replacing the procedural tower on w669457331. Estimated 30 m above a modeled 7.32 m grade. Mapped footprint and individually credited photo evidence. No camera geolocation. |

See the [checks and remaining limits](SKYLINE.md#19--mapped-levels-and-the-cathedral-lookout)
and [open source register](SOURCES.md#checkpoint-19). The active landmark
count remains 61. The next work is tracked in [Next batches](#next-batches).

### 20 · Z3 Lago Miraflores and visitor centre

| Area | Bookmarks | Evidence and interpretation |
| --- | --- | --- |
| Lake, Pedro Miguel to Miraflores | #Z3-lake · #Z3-inlet · #Z3-outlet | Both banks and two islands of OSM r2314152 v12. Static model stage 16.82 m between the two existing sills. Service grades checked on w1113747655 and w85687069. Access permissions unchanged. |
| Miraflores east bank | #Z3-visitor · #Z3-gallery · #Z3-lock | [Native visitor centre](models/casco/mirador.md) on w388289618 only. Estimated 32 m above a 7.86 m model grade. The procedural chamber group still owns w516775942. Its historic evidence remains on hold. |

See the [terrain checks](TERRAIN.md#20--lago-miraflores) and
[source register](SOURCES.md#checkpoint-20). No alternative terrain,
unreferenced elevation points or unresolved photo sources entered this
batch. The original 24 inspection areas and six regions remain in place.

### 21 · Punta Paitilla waterfront

[The Point](models/skyline/point.md) on w336197255 in tile `0_-1`
replaces the procedural landmark. Inspect the full tower at #sky-point,
the upper setbacks at #sky-point-top, the approach at #street-point and
the pair with Punta Roca at #sky-paitilla. OSM tags give 266 m and 67
levels. Podium, intermediate heights, glazing and crown details are
estimates. See the [register](SOURCES.md#checkpoint-21) and
[integration checks](SKYLINE.md#21--the-point).

### 22 · Costa del Este waterfront

E1, tile `3_-3`. [Ocean Two](models/skyline/ocean.md) now replaces the
procedural tower on w386075633. The PBF gives 246 m, 73 levels and
distinct shaft and six-level podium footprints. Blue glazing and white
angular balconies follow a construction-era observation. Their sizes,
the setbacks and entrance are estimates. Vitri and Murano retain their
own sites. Use #sky-ocean, #sky-ocean-top and #street-ocean for reports.
See the [checks](SKYLINE.md#22--ocean-two) and [credits](SOURCES.md#checkpoint-22).

Stop here per owner request. On resumption check a neighbouring block
for overlooked OSM parts under [Next batches](#next-batches). Keep
Ocean Sky on hold and Santa María east anonymous.

### 23 · Bella Vista, Parque Urracá and Miramar

C1, tile `-1_-1`. This neighborhood pass adds [the park and its crossing](models/skyline/urraca.md)
and [Torres Miramar](models/skyline/miramar.md). The two shafts retain
their mapped separation above the nine-level podium. The 55 levels
include the podium. The total of 176 m is estimated. The two
carriageways pass below the footbridge. Its two curved paths return
to local grade. A narrow foundation at Miramar leaves the sloped park
surface intact. Keep w1258625494 as a separate building.

Use `#C1-urraca`, `#C1-balboa`, `#C1-ramp`, `#C1-miramar` and
`#C1-miramar-entry` for review. The registry now contains 27 Blender
landmarks, with 63 landmarks in the viewer overall. Prior evidence
holds remain in force. See [sources](SOURCES.md#checkpoint-23).
The work covers this block. It does not establish coverage of every
street in Bella Vista or every neighborhood in Panamá Centro.

### 24 · Calidonia civic block

Avenida Perú, Calle 31 Este and Calle 32 Este in C1. Tile `-1_0` contains
643 base building records and 567 road segments. This pass replaces the
two generic buildings on opposite sides of Avenida Perú and the Lotería
parts. It retains the surrounding hotels, alleys and block grid. The
registry now has 29 Blender landmarks and the viewer has 65 in total.

| Desktop view | Camera X, Y, Z in metres | What to inspect |
| --- | --- | --- |
| #C1-calidonia | −1876.68, 313.25, 332.30 | Both sites and the avenue |
| #C1-archivo | −1916.78, 46.79, 174.16 | [Archivo Nacional](models/skyline/archivo.md), two wings and a raised portico |
| #street-archivo | −1938.73, 16.84, 154.78 | Gate, four columns and the historical crossing |
| #C1-loteria | −1688.51, 170.58, 208.54 | [Lotería](models/skyline/loteria.md), an octagonal tower at one corner of a two-level podium |
| #street-loteria | −1888.23, 16.77, 231.10 | Shopfronts, awnings, pale rails and entrance |

The tower has 25 mapped levels and a tagged 90 m roof. The tallest
antenna tip is estimated at 94.6 m. The archive has two mapped levels
and an estimated total height of 16.42 m. See [the source register](SOURCES.md#checkpoint-24).
The rear elevations, roofs and shopfront details are estimates. Most other streets in
Calidonia still need individual inspection. The seafront park and its
connections to the promenade need a separate pass.

### 25 · Calidonia waterfront park

[Five independent scenes](models/skyline/cinta.md) follow the Calidonia
section of the Cinta Costera. The crossing connections, waterfront park
and Mirador loop complement the civic block. This brings the registry to
34 native Blender scenes and the viewer to 70 total landmarks, including
historical assets. The existing evidence holds are unchanged. Public
renders for this checkpoint show approved sites and ordinary OSM masses.

| Camera | Main feature |
| --- | --- |
| `#C1-cinta-calidonia` | Cinta Costera · Calidonia |
| `#C1-cintanorte` | Calidonia · Canchas del norte |
| `#street-cinta-cancha` | Canchas · Paseo peatonal |
| `#C1-cinta-monumento` | Monumento a Vasco Núñez de Balboa |
| `#street-cinta-balboa` | Balboa · Plaza |
| `#C1-cinta-fuente` | Fuente Anayansi · Parque |
| `#street-cinta-fuente` | Fuente Anayansi · Estanque |
| `#C1-cintapaseo` | Cinta Costera · Pasarela |
| `#street-cinta-paseo` | Paseo de la bahía |
| `#C1-cintasur` | Centro Atheyna Bylon · Canchas |
| `#C1-cinta-atheyna` | Centro de Entrenamiento Atheyna Bylon |
| `#C1-cintamirador` | Mirador del Pacífico |
| `#street-cinta-mirador` | Mirador · Bahía de Panamá |

The promenade retains access to Bella Vista. The waterfront park pass
does not cover the entire coast, yacht marina, all Calidonia buildings
or every named tower facing Avenida Balboa. The park fittings, grade
transitions and planting infill are estimated. See
[the 25th source checkpoint](SOURCES.md#checkpoint-25).

### 26 · Calidonia, Avenida Balboa frontage

Start at `/#C1-avenida`. The [street and five buildings](models/skyline/balboa.md)
face the park near Calles 38 to 41. The 13 added views include an aerial
overview and six matched pedestrian and exterior stops. The two older
Yacht Club links remain available. The current viewer inventory includes
39 Blender scenes, of which 27 have individual registers and 12 are
on evidence hold. The historical viewer totals 75 landmarks.

The new PR visuals show only the verified set plus mapped context.
Yacht Club has new geometry and an independent source record.
Its predecessor remains on hold. The next stretch south includes
Destiny and Element, then the office and apartment towers around
Calle 27 Este. Further visual research and clearance are required there.

### 27 · Calidonia Sur

[Four buildings and two public streets](models/skyline/sur.md) connect
Avenida Ecuador and the Balboa frontage to Calle 31 Este in the model.
The three new Balboa walks stop before cross streets. Rivage is an
existing landmark. The new work adds Destiny, Café Boulevard Balboa,
Element, Atalaya, the planted median on Avenida Ecuador and the
three stretches of Balboa sidewalk with a crossing to the park. Use `/#C1-calidonia-sur` for the
whole group and the guide for twelve paired views.

The register now includes 45 Blender scenes. Of these, 33 have
individual evidence records and 12 remain on hold. The full historical
viewer lists 81 sites. The public proof views include only the cleared
scenes and map context. The neighbourhood remains in progress. The blocks by Calle 27 Este, including Balboa Office
Center and The Sands, still require source and footprint review.

## Checkpoint 28

The default build now uses the same 33 checked Blender scenes as the
export library. Seven 2 km cells contain these scenes. Two adjacent cells
in the Godot example include surrounding roads, buildings and terrain,
with 11 detailed scenes in the northern cell and 14 in the southern one.
This measures model coverage only. The terrain and ordinary map tiles
cover the wider region. Calidonia is still in progress.

Aerial and street cameras still work at both Canal crossings, on the
Arraiján to Centenario drive and at the stations. The bridges use
simplified road decks, and stations use mapped outlines. The earlier
cable, truss and other custom models remain excluded while their evidence
is unresolved. Future detailed replacements need their own source records.

Continue on the Calle 27 Este block, verifying the separate tower and
podium outlines of Balboa Office Center and The Sands before modelling.

## Checkpoint 29

[Calidonia Oeste](models/skyline/oeste.md) adds Balboa Office Center,
The Sands Apartments & Mall and four sections of inland pavement along
Avenida Balboa. Two short model paths lead to the entrances. The
streets remain open between sections. Start with `/#C1-calidonia-oeste`
or one of the [street views](AVENIDAS.md#calidonia-oeste--checkpoint-29).

The catalogue now includes 36 scenes in seven 2 km cells. The Godot
sample has 11 detailed scenes in its northern cell and 17 in its
southern cell. It offers eleven camera positions. The other eight
released scenes are outside these two cells. Twelve earlier native
models remain on evidence hold. The 768 ordinary map tiles are unchanged.

Continue checking the southwestern end of Avenida Balboa toward the
seafood market. Confirm the administrative boundary, mapped upper parts,
road crossings and open visual records before picking the next sites.
The blocks away from the waterfront still need individual work.

## Checkpoint 30

[Marañón](models/skyline/maranon.md) adds Bay View, Plaza del Pacífico
and the Zona Paga del Marañón shelter in Calidonia. Start at
`/#C1-calidonia-maranon` or visit an [individual entrance](AVENIDAS.md#marañón--checkpoint-30).
The approved catalogue has 39 Blender scenes in eight detail cells.
The 4 km square Godot sample contains 31, with 11 in `-1_-1`, 18 in
`-1_0` and two in `-2_0`. Its fourth block `-2_-1` supplies context.
It has 18 cameras. The 768 base map tiles are unchanged. Twelve older
native scenes remain on evidence hold.

Stay within Calidonia for the western Cinta Costera paths and gazebo.
Check the link across Avenida Balboa and keep cycle and pedestrian
lines separate. The seafood market w146827049 falls on the Santa Ana
side of the mapped boundary and belongs in its own area review.

## Checkpoint 31

[Western Cinta Costera](models/skyline/cintasur.md) updates one scene
in Calidonia, package [C1](https://github.com/Rolilink/open-pty/issues/18).
Inspect Gazebo 1, the training centre and the pedestrian crossing.
The [western audit](models/skyline/cintasur.md#western-path-audit)
found all 17 mapped walking and cycling lines in its window.
The inland connection from w300746723 to Avenida Balboa remains open.
Check the two street levels at `/#street-cinta-puente-sur` and
`/#street-cinta-bajo-sur`. Open the same area with cameras 19–24
in Godot. The 39 released scenes, 31 in the sample and 768 base tiles
are unchanged in count. Twelve earlier scenes remain on evidence hold.

Keep the next area in Calidonia. Seek an individually cleared, recent
view of the training centre and refine the remaining western frontage
one footprint at a time. Coordinate with C1 contributors before starting.
Leave the seafood market for [H4](https://github.com/Rolilink/open-pty/issues/33).

## Checkpoint 32

[Calidonia between Calle 30 and Calle 31 Este](models/skyline/treinta.md)
adds H2O, Edificio Daniela and their shared corner in
[C1](https://github.com/Rolilink/open-pty/issues/18). Open `/#C1-h2o`
and `/#street-paseotreinta` or Godot stops 25–30. The catalogue now has
42 detailed scenes. The four-block Godot sample can swap 34 of them.
The 768 base tiles and 12 earlier evidence holds are unchanged.

Continue within Calidonia. Compare Atalaya and Element immediately
across Calle 31 with individually cleared views. Check the adjoining
low blocks and the walk to Calle 32 before extending the street.
A verified façade reference for Daniela and the connection from the
western park through the parking edge remain useful independent tasks.
Coordinate work in the zone issue and leave it open for the next block.

## Checkpoint 33

[Atalaya, Element and Calle 32 Este](models/skyline/calle32.md) continue
[C1](https://github.com/Rolilink/open-pty/issues/18) in Calidonia. Two
towers have new gallery details. Balboa 32, the two adjoining low buildings
and the southwest walk add three scenes. Godot stops 31–40 cover the
frontage. The catalogue has 45 detailed scenes, including 37 within the
four sample blocks. The 768 base tiles and 12 evidence holds are unchanged.

The photographs identify Atalaya. A closer, openly licensed view would
help confirm Element, the Calle 32 façade treatments and the sidewalk.
The western parking connection and the survey of La Exposición remain
separate tasks. Check the C1 issue for current claims before starting.

## Checkpoint 34

[The parking edge and two crossings](models/skyline/balboa-access.md)
answer the western approach question in [C1](https://github.com/Rolilink/open-pty/issues/18).
The parking boundary has no mapped pedestrian link through it.
Use the earlier bend to find the separate branch across Avenida Balboa.
The issue stays open for La Exposición. Check current claims there
before choosing an inland block.

Two new Blender scenes bring the released total to 47. The four
Godot context blocks contain 39 of them, with stops 41–44 at these
two scenes. The 768 base tiles and 12 evidence holds are unchanged.

## Checkpoint 35

[La Exposición](models/skyline/exposicion.md) covers the civic buildings
and Parque Belisario Porras in Calidonia. The original four examples on
[C1](https://github.com/Rolilink/open-pty/issues/18) now have evidence.
Check claims before choosing the next piece. The audit lists eight
more nearby buildings. An open survey of the Pabellón de Cuba entrance
or an openly licensed view showing the levels of Casa Porras would help.

Five new Blender scenes bring the released total to 52. The four Godot
context blocks show 44 of them, with stops 45–54 in this area. The 768
base tiles and 12 evidence holds are unchanged.

## Checkpoint 36

Three more [Calidonia high-rises](models/skyline/calle42.md) now have
their own tower and podium outlines. Compare Marina Terraces, Nuovo
and Aquazul along Calle 42. The [audit](models/skyline/calle42-audit.json)
includes the two side-road junctions and a separate parking aisle.
These buildings bring the released total to 55. The four Godot blocks
include 47 of them. Stops 55–60 cover the additions. The 768 base tiles
and 12 evidence holds are unchanged.

[C1](https://github.com/Rolilink/open-pty/issues/18) remains open for
source checks and additional blocks. An individual open image showing
a named tower, street edge or entrance would improve the estimates.
Check existing claims before choosing a frontage.

## Checkpoint 37

[Calles 39 and 40](models/skyline/vista.md) add Vista Balboa, South
Beach, Balboa Bay and Alexa. The four sites and ten nearby roads
are in [C1](https://github.com/Rolilink/open-pty/issues/18). The
signal at Avenida 5a Sur and two parking gates now have visible
models. Their appearance and the position of each tower entrance
remain estimates. Volunteers can check a single door or signal
against a verified open source.

There are now 59 released scenes. The four Godot blocks include 51
with detail swaps. Stops 61–68 show this block. The original 768 base
tiles and the 12 evidence holds are unchanged.

## Checkpoint 38

[Calle 41 and Avenida Cuba](models/skyline/bonanza.md) add Bonanza
Plaza, Torre Habana, Edificio Tarraco and Escuela Americana to
[C1](https://github.com/Rolilink/open-pty/issues/18). The two avenues
have mapped lane counts. Calle 41 changes from asphalt to concrete
at Avenida Justo Arosemena. Look for the signals at Calle 39 Este and
the gate off Avenida Cuba. Support positions and doorways are estimates.

This brings the release to 63 scenes. The four Godot blocks include
55 with detail swaps and 76 camera stops. The 768 base tiles and 12
earlier evidence holds are unchanged. To contribute, pick a single
entrance or road feature on #18 and follow the [mapping skill](.agents/skills/map-open-pty/SKILL.md).

## Checkpoint 39

[Edificio Hatillo](models/skyline/hatillo.md), the Gorgas faculty
building and Hotel Latino join [C1](https://github.com/Rolilink/open-pty/issues/18).
At Hatillo, the podium has a mapped courtyard. Two upper wings meet at a
glazed bridge. Six camera stops show the three sites. The two Calle 36
signals and the gate off Calle 35 have estimated hardware.

This brings the release to 66 scenes, with 58 detail swaps in the
four Godot blocks and 82 camera stops. The 768 base tiles and 12
earlier evidence holds are unchanged. A useful next task for a
contributor is to check the orientation of the Hatillo lobby against
a geolocated, openly licensed street view.

## Checkpoint 40

The [Cristo Rey block](models/skyline/cristorey.md) adds the church,
Escuela Latinoamericana, Laboratorio Central and the unnamed corner
building to [C1](https://github.com/Rolilink/open-pty/issues/18).
Each has an aerial view and two street views. Three gates join the
road model. On Calle 36, the pavement changes from asphalt to concrete.

The release includes 70 scenes, 62 detail swaps in the four Godot
blocks and 94 camera stops. There are still 768 base tiles and 12
older evidence holds. A [research-only task](models/skyline/cristorey.md#help-with-one-detail)
is to check the church roof from Calle 37. The two verified
photographs show nearly the same side.

## Checkpoint 41

The [Balboa and Avenida 5a Sur group](models/skyline/mundial.md)
adds Torre Mundial, Supreme Storage and Condominio Anayansi to
[C1](https://github.com/Rolilink/open-pty/issues/18). There are
three new editable buildings and nine camera positions. The one-way
drive on Balboa now clears the stepped frontage.

The release has 73 scenes, 65 detail swaps in the four Godot blocks,
103 cameras and 768 base tiles. Twelve earlier sites remain on hold.
A [research-only task](models/skyline/mundial.md#help-with-one-detail)
is to check the probable sloping frontage from across the avenue using
a second independent open source.

## Checkpoint 42

[Perejil](models/skyline/bellavista.md) adds P.H. Bella Vista, Condominio
Carmana and P.H. Connie to [C1](https://github.com/Rolilink/open-pty/issues/18).
Three segments of Avenida Central have lane markings. Three gates
follow mapped locations. One has an explicit restriction.

The release has 76 scenes, 68 detail swaps in four Godot blocks,
112 cameras and 768 base tiles. Twelve earlier sites remain on hold.
The next [research task](models/skyline/bellavista.md#help-with-one-detail)
is to find an openly licensed view of the two roof heights at P.H.
Bella Vista.

## Checkpoint 43

The [medical buildings](models/skyline/nacional.md) add Clínica Bella
Vista, Centro Médico Integral de Alta Especialidad and Hospital
Nacional to [C1](https://github.com/Rolilink/open-pty/issues/18).
Two bus markers, three lanes along Avenida Perú, a short section of
Calle 38 and a driveway across Avenida Cuba give street context.

The release contains 79 verified scenes, 71 detail swaps in four
Godot blocks, 121 cameras and 768 base tiles. Twelve earlier sites
remain on evidence hold. A [research task](models/skyline/nacional.md#help-with-one-detail)
is to pin the hospital canopy to a street using an independent
open view.

## Checkpoint 44

[Calles 33 and 34](models/skyline/nino.md) add four Blender buildings in
[C1](https://github.com/Rolilink/open-pty/issues/18). Hospital del Niño
now has two roof levels beside an open passage under its bridge.
The other stops are Hospital Maternidad, Escuela Panamá and Hotel
Innfiniti. The package has 83 verified scenes, 75 detail swaps in
four terrain blocks, 133 cameras and 768 base tiles. Twelve earlier
sites remain on evidence hold.

[Help identify the hospital entrance](models/skyline/nino.md#help-with-one-detail)
with a licensed view that includes a fixed corner or the bridge.

## Checkpoint 45

[Avenida Ecuador and Avenida México](models/skyline/ecuadoroeste.md)
add three residences and a planted strip to
[C1](https://github.com/Rolilink/open-pty/issues/18). The road layer
now includes 15 mapped trees and both México carriageways. The
package has 87 verified scenes, 79 detail swaps, 145 camera positions,
four terrain blocks and 768 base tiles. Twelve earlier sites remain
on evidence hold.

[Verify a frontage](models/skyline/ecuadoroeste.md#check-a-frontage)
with an open photograph showing a street corner and a clearly
identifiable building. A short research PR can stand alone.

## Checkpoint 46

[Basílica Don Bosco and Avenida Central](models/skyline/basilica.md)
add four buildings and a forecourt to
[C1](https://github.com/Rolilink/open-pty/issues/18). The package has
91 verified scenes, 83 detail swaps, 157 camera positions, four terrain
blocks and 768 base tiles. Twelve earlier sites remain on evidence hold.

[Check a side street](models/skyline/basilica.md#check-the-side-streets)
with an open photograph to help locate an entrance at Central,
La Granja or Saloon. Claim a single frontage in the issue.

## Checkpoint 47

[Six C1 buildings near Avenida Balboa](AVENIDAS.md#avenida-balboa-and-calles-4243--checkpoint-47)
add 18 stops at Calles 42–43. The package has 97 approved scenes,
89 detail swaps, 175 cameras and four Godot terrain blocks. Twelve earlier
sites remain on evidence hold. The next research task in
[issue 18](https://github.com/Rolilink/open-pty/issues/18) is to verify
the upper façade of Torre BAC and a street-level entrance at Roca Mar.

## Checkpoint 48

[Twelve waterfront buildings](AVENIDAS.md#eastern-avenida-balboa--checkpoint-48)
add 36 viewpoints to [C1](https://github.com/Rolilink/open-pty/issues/18).
The release now includes 109 approved scenes, 101 detail swaps,
211 cameras and four Godot terrain blocks. Twelve earlier scenes stay
on evidence hold. Verify the upper BICSA setback and the exact boundary
between the two hotel frontages in a later evidence pass.
