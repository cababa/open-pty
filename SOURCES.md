# Open sources and release gate

Apply [AGENTS.md](AGENTS.md) to every contribution. Default to hold.
Public visibility and a working download do not establish rights.

## Cleared geographic inputs

The following checks apply to these versions and transformations only.
Checksums are SHA-256 over the downloaded bytes, rechecked 2026-12-28.
The public credit and liability notices in [viewer guide](GUIDE.md) travel
with the data. Do not remove them from redistributions.

* © OpenStreetMap contributors, [copyright and attribution](https://www.openstreetmap.org/copyright),
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), [Geofabrik Panama
  2026-12-26](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf).
  Projected, selected, simplified, tiled and annotated. Some elevations
  and heights are estimates. Keep attribution on produced works. Keep
  adapted databases available under ODbL with source or qualifying changes.
  This permission covers the database, not external media linked in tags.
  Hash `1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55`.
* Copernicus WorldDEM-30, DLR e.V. 2010–2014 and Airbus Defence and Space
  GmbH 2014–2018, EU and ESA, [COP-DEM-GLO-30-F terms](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf).
  [N08 W080](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N08_00_W080_00_DEM/Copernicus_DSM_COG_10_N08_00_W080_00_DEM.tif)
  `a6de73ee056d78eb1697358f34a17cbd89edcd66318743b2d60e63266a33fd6c`
  and [N09 W080](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N09_00_W080_00_DEM/Copernicus_DSM_COG_10_N09_00_W080_00_DEM.tif)
  `3f680f7b6fdf15f10182c5d869024e74a2eeb3bb4981f50a792f59f884283215`.
  Resampled, smoothed and locally adjusted. Retain the modified-product
  attribution, licence information and disclaimer. No share-alike term
  for the model. Do not extend this clearance to higher resolutions.
* Zanaga et al., ESA WorldCover consortium, [2021 v200](https://doi.org/10.5281/zenodo.7254221)
  [N09W081](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N09W081_Map.tif)
  `5499be8460bd54605192bd75adc122c243b76c0abfec3d04e0acf0ba51149e59`.
  [ESA terms](https://esa-worldcover.org/en/data-access) and
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Sampled and filtered for cover. Credit the dataset and indicate
  modifications. No share-alike term.

## Evidence held out of new work

The audit baseline is `013fadab0b5d4f3f6c0257f60883d534b2157fde`.
**Hold every earlier external reference except the exact cleared inputs
above.** This includes all pre-register landmark references, unlinked
observations, analogues, unpinned text, photographs and supplemental
satellite samples. Existing geometry and historical credits remain for
continuity. They carry unresolved evidence gaps. Do not reuse them as
verified inputs or treat this inventory as clearance of existing models
for redistribution. Recheck sources individually or replace their
contribution using cleared evidence before further modelling from them.
Code dependencies retain their own notices and licences.

The inventory below locates earlier links by host in model and viewer
source, model metadata and project notes. It excludes the OSM and
Geofabrik hosts, licence hosts, loopback, tests and generated data.
Some links are documentation only. A host listing never approves or
rejects a file by itself. Check the credited original and exact version.

| Host | Historical locations |
| --- | --- |
| commons.wikimedia.org | `TRANSIT.md`, `models/amador/README.md`, `models/amador/index.js`, `models/arraijan/README.md`, `models/arraijan/index.js`, `models/casco/README.md`, `models/casco/azucar.md`, `models/casco/beisbol.js`, `models/casco/beisbol.md`, `models/casco/bridge.js`, `models/casco/donbosco.md`, `models/casco/dorado.md`, `models/casco/index.js`, `models/casco/lucre.md`, `models/casco/station.js`, `models/casco/station.md`, `models/locks/README.md`, `models/locks/index.js`, `models/native.json`, `models/pacifico/README.md`, `models/pacifico/index.js`, `models/skyline/README.md`, `models/skyline/andes.md`, `models/skyline/bridge.js`, `models/skyline/estadio.js`, `models/skyline/estadio.md`, `models/skyline/index.js`, `models/skyline/megapolis.md`, `models/skyline/station.js`, `models/skyline/station.md`, `models/skyline/t1.md`, `models/skyline/yacht.md`, `models/tocumen/README.md`, `models/tocumen/index.js`, `models/viejo/README.md`, `models/viejo/index.js` |
| copernicus-dem-30m.s3.amazonaws.com | `README.md` |
| dataspace.copernicus.eu | `README.md` |
| de.wikipedia.org | `models/casco/bridge.js` |
| doi.org | `NORTH.md`, `PACORA.md`, `README.md`, `models/skyline/bridge.js` |
| dpu.mupa.gob.pa | `NEIGHBORHOODS.md` |
| earth-search.aws.element84.com | `models/casco/dorado.md` |
| en.wikipedia.org | `models/casco/beisbol.js`, `models/casco/beisbol.md`, `models/casco/bridge.js`, `models/native.json`, `models/skyline/README.md`, `models/skyline/bridge.js`, `models/skyline/index.js`, `models/skyline/yacht.md` |
| es.wikipedia.org | `models/casco/README.md`, `models/casco/donbosco.md`, `models/casco/index.js`, `models/casco/lucre.md`, `models/casco/station.js`, `models/casco/station.md`, `models/native.json`, `models/skyline/README.md`, `models/skyline/estadio.js`, `models/skyline/estadio.md`, `models/skyline/yacht.md` |
| files.sicultura.gob.pa | `models/arraijan/README.md`, `models/arraijan/index.js` |
| github.com | `EAST.md`, `QUEUE.md` |
| help.mapillary.com | `models/casco/dorado.md`, `models/casco/lucre.md` |
| manglar.uninorte.edu.co | `models/viejo/README.md`, `models/viejo/index.js` |
| pancanal.com | `NEIGHBORHOODS.md`, `models/locks/README.md`, `models/locks/index.js` |
| registry.opendata.aws | `models/casco/dorado.md`, `models/locks/README.md`, `src/main.js` |
| worldcover2021.esa.int | `NORTH.md` |
| www.bomberos.gob.pa | `models/arraijan/README.md`, `models/arraijan/index.js` |
| www.dvidshub.net | `models/pacifico/README.md`, `models/pacifico/index.js` |
| www.gacetaoficial.gob.pa | `models/arraijan/README.md`, `models/arraijan/index.js` |
| www.govinfo.gov | `models/skyline/bridge.js` |
| www.grupoaluman.com | `models/tocumen/README.md`, `models/tocumen/index.js` |
| www.mapillary.com | `AVENIDAS.md`, `CENTENARIO.md`, `CORREDORES.md`, `EAST.md`, `MAPILLARY.md`, `NORTH.md`, `PACORA.md`, `QUEUE.md`, `TRANSIT.md`, `WEST.md`, `models/casco/azucar.md`, `models/casco/dorado.md`, `models/casco/lucre.md`, `models/casco/senora.md`, `models/casco/transistmica.md`, `models/diciembre/README.md`, `models/native.json`, `models/skyline/andes.md`, `models/skyline/bridge.js`, `models/skyline/centenario.md`, `models/skyline/chagres.md`, `models/skyline/megapolis.md`, `models/skyline/pacora.md`, `models/skyline/station.md`, `models/skyline/t1.md`, `models/skyline/yacht.md` |
| www.minsa.gob.pa | `NEIGHBORHOODS.md` |
| www.patronatopanamaviejo.org | `models/viejo/README.md`, `models/viejo/index.js` |
| www.post-tensioning.org | `models/tocumen/README.md`, `models/tocumen/index.js` |
| www.prensa.com | `models/tocumen/README.md` |
| www.tvn-2.com | `models/arraijan/README.md`, `models/arraijan/index.js` |
| zeta.com.pa | `models/tocumen/README.md`, `models/tocumen/index.js` |

## Historical photo grants

For older photographs, check the original file revision and the
licence text in effect when the photographer made the declaration.
Commons templates can change after upload. The five records below use
[CC BY-SA 3.0 Unported](https://creativecommons.org/licenses/by-sa/3.0/)
from the original options. All five files were uploaded by 123Hollic,
who identified the photographs as own work and chose
`self|GFDL|cc-by-sa-all`. Each matching image version was checked
against the Commons file history. The [redirect at the time](https://commons.wikimedia.org/w/index.php?oldid=12667874)
led to the dated templates below. The [later redirect](https://commons.wikimedia.org/w/index.php?oldid=358278310)
also lists 4.0. This project relies on the original 3.0 option.

| Photographer’s declaration | Upload date (UTC) | Licence template at upload | Scope |
| --- | --- | --- | --- |
| [Edificios-Calle50Panamá.jpg](https://commons.wikimedia.org/w/index.php?oldid=16916665) | 15 Dec 2008 | [16311278](https://commons.wikimedia.org/w/index.php?oldid=16311278) | [Global Bank](models/skyline/globalbank.sources.json) · screened and excluded |
| [Torres Miramar.jpg](https://commons.wikimedia.org/w/index.php?oldid=16953030) | 16 Dec 2008 | [16311278](https://commons.wikimedia.org/w/index.php?oldid=16311278) | [Miramar Plaza](models/skyline/miramar.sources.json) · twin towers and podium |
| [Condominio Punta Roca.jpg](https://commons.wikimedia.org/w/index.php?oldid=18008263) | 29 Jan 2009 | [17142282](https://commons.wikimedia.org/w/index.php?oldid=17142282) | [Punta Roca](models/casco/roca.sources.json) · original and later orientation correction |
| [Ocean two.jpg](https://commons.wikimedia.org/w/index.php?oldid=33190568) | 18 Dec 2009 | [19551160](https://commons.wikimedia.org/w/index.php?oldid=19551160) | [Ocean Two](models/skyline/ocean.sources.json) · construction stages |
| [Torre Vitri centro.jpg](https://commons.wikimedia.org/w/index.php?oldid=44004636) | 17 Sep 2010 | [41506110](https://commons.wikimedia.org/w/index.php?oldid=41506110) | [Vitri](models/skyline/vitri.sources.json) · early silhouette |

For the same check on Sky Residence.JPG, see [checkpoint 26](#checkpoint-26).
The registers distinguish upload dates from capture dates where known.
The capture date of Torres Miramar.jpg remains ambiguous.
Attribute the creator and source, link the applicable licence, retain
notices and indicate changes. Apply the same or compatible terms to
distributed adaptations. No photo pixels are included. The correction
leaves unrelated article credits and later grants unchanged. For example,
[the Miraflores photograph](https://commons.wikimedia.org/w/index.php?oldid=138083853)
was taken in February 2013. Its photographer MusikAnimal explicitly
chose CC BY-SA 4.0 on upload in October 2014.

## New evidence

Run `node scripts/check_sources.mjs` before review. Each new native
source must have a sibling register. Include dates, immutable revision or
file fingerprint, source and terms links, creator, required credit,
modifications, share-alike obligations and an explicit verification.
Read the original file page and the actual licence. Metadata validation
cannot verify authority, accuracy, compatibility or the content viewed.
Add new source families only after documenting the exact check.

[Mapillary's May 12, 2025 notice](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data)
links [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
Keep earlier observations on hold. For each new capture independently
check the viewer ID, actual subject, contributor, capture date, applicable
terms and intended use. Credit the creator, link the image and terms,
identify changes and preserve share-alike for adaptations. Discovery
records alone cannot establish these. Never store imagery, tokens or
private data. Treat aggregate observations, measurements and artistic
estimates separately. Do not inherit a photograph's licence for unrelated
code or assume rights to objects depicted.

## Checkpoint 14

The four [site registers](SKYLINE.md) document the individual sources.
The part table uses the pinned ODbL database only. [Held fingerprints](models/held.json)
cover the inherited Blender, GLB, model generators and procedural model
code. The gate rejects silent changes to those assets and additional JS
model files. For an upgrade, re-establish the evidence, document any
replacement and have the hold change reviewed. Keep older credits.
The hold is about evidence. It is not a finding of infringement.
The checks do not police all external URLs or establish an overall
licence for original project code.

## Checkpoint 17

[P.H. Rivage](models/skyline/rivage.sources.json) and
[White Tower](models/casco/white.sources.json) have separate evidence
registers. Only the two Guillaume Baviere views contributed photographic
observations to Rivage. The ProtoplasmaKid view was inconclusive.
The White Tower photo record is metadata only. Its file licence and
digest do not verify an architectural detail. The [model notes](SKYLINE.md#17--balboa-and-nearby-blocks)
separate the source records, mapped tags and interpretations.
The 50 additional generic sites use the cleared Panama PBF only.
No change to the earlier evidence holds or to the elevation dataset.

## Checkpoint 18

[San Francisco de Asís](models/casco/francisco.sources.json) uses the
pinned OSM extract alone. The church ornament is interpretive.
[Pedro Miguel](models/skyline/pedro.sources.json) uses OSM geometry and
a [2013 control-house reference by Carlos J. Ramirez](https://commons.wikimedia.org/w/index.php?title=File:Canal_de_Panama_-_Esclusas_de_Pedro_Miguel_-_CJRD.JPG&oldid=1224451224)
under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
No imagery was embedded. Retain credit and link the source and terms,
identify changes and share adaptations of the photo under the same or
compatible terms. Host banks and grade transitions are estimated using
the same mapped features and previously cleared elevation grid.

## Checkpoint 19

The [tower ledger](models/casco/viejotorre.sources.json) records the
individual file versions, Flickr sources, digests and attribution for
[Panamá Viejo](https://commons.wikimedia.org/?curid=199077669),
[Panamá Viejo – 55395250383](https://commons.wikimedia.org/?curid=199077690)
and [Panamá Viejo – 55395119921](https://commons.wikimedia.org/?curid=199077694)
by xiquinhosilva, 26 January 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
All three originals matched the recorded byte sizes and SHA-1 hashes.
Their Commons revisions 1306786725, 1306786684 and 1306786679 respectively
record the Flickr licence reviews. Aggregate tones and repeated dark
spans informed original geometry. No photographs or textures are
distributed. Retain attribution and indicate changes on reuse. The
historic JS tower is excluded from the scene. Its old credits and the
holds on neighbouring work remain in place.

The level-count layer uses [Geofabrik Panama](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf),
26 December 2026, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Attribute
produced works and share publicly used derivative databases or
qualifying changes under ODbL. The compiler joins the tags to existing
projected surfaces. The six source versions are
[w960755372 v2](https://www.openstreetmap.org/way/960755372/history/2),
[r13200452 v1](https://www.openstreetmap.org/relation/13200452/history/1)
with [outer w960755371 v2](https://www.openstreetmap.org/way/960755371/history/2),
[w894389291 v3](https://www.openstreetmap.org/way/894389291/history/3),
[w894389294 v3](https://www.openstreetmap.org/way/894389294/history/3),
[w1363457686 v1](https://www.openstreetmap.org/way/1363457686/history/1)
and [w1568321467 v1](https://www.openstreetmap.org/way/1568321467/history/1).

## Checkpoint 20

[Lago Miraflores r2314152 v12](https://www.openstreetmap.org/relation/2314152/history/12),
[w388289618 v2](https://www.openstreetmap.org/way/388289618/history/2)
and [n1538872772 v10](https://www.openstreetmap.org/node/1538872772/history/10)
come from the pinned [26 December 2026 Geofabrik Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf),
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Projected the bank rings and islands into project metres and derived
`models/lake.json` interpolation weights via `scripts/lake.py`.
Keep credit visible and make the derivative database or qualifying
changes available under ODbL. The static 16.82 m surface is a visual
estimate tied to the two modeled sills. No OSM point elevations were used.

The [visitor centre register](models/casco/mirador.sources.json)
records exact versions, dates, authors, checksums and rights. Both
originals matched SHA-1 and SHA-256. Verified Salvador.C's
[26 June 2010 photograph](https://commons.wikimedia.org/w/index.php?title=File:08-130Centro_de_Visitantes_-_Flickr_-_Salvador.C.jpg&oldid=1216013512)
under [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) via
the Flickr review and MusikAnimal's
[9 February 2013 photograph](https://commons.wikimedia.org/w/index.php?title=File:Miraflores_Visitors_Center_at_the_Panama_Canal.JPG&oldid=1225450384)
as own work under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
Only aggregate tones informed the original materials. No photographs
or derived textures are distributed. Retain authors, source and licence
links, notices and change descriptions on reuse. Distribute adaptations
of MusikAnimal's photograph under the same or a compatible licence.
Old procedural credits remain archived and confer no new clearance.

## Checkpoint 21

[The Point register](models/skyline/point.sources.json) records the
individual evidence for the new Blender scene. The name PH The Point,
266 m height, 67 levels and projected outline come from
[w336197255 v3](https://www.openstreetmap.org/way/336197255/history/3)
in the [26 December 2026 Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf),
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Credit
produced works and offer publicly used derivative databases or qualifying
changes under ODbL.

[Panama 08 2013 The Point 7030.jpg](https://commons.wikimedia.org/w/index.php?title=File:Panama_08_2013_The_Point_7030.jpg&oldid=1322041659)
by Mariordo (Mario Roberto Durán Ortiz), 20 August 2013, own work,
[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
The original file was independently rechecked against its revision,
author and grant. It informed an original architectural interpretation.
No photographic pixels are distributed. Keep attribution, notices and
licence links, identify changes and share any adaptations of the photo
under the same or compatible terms. Earlier procedural credits stay
archived. This clearance covers only the specified evidence.

The two pavement ends use the same extract,
[Calle Roberto Lewis w180575162 v4](https://www.openstreetmap.org/way/180575162/history/4)
and [Calle Alberto Boyd w550788058 v5](https://www.openstreetmap.org/way/550788058/history/5).
The centerlines and terminal nodes are mapped. The width, curb and
angled pavement edges are rendering estimates. The same ODbL attribution
and database obligations apply.

## Checkpoint 22

The [Ocean Two register](models/skyline/ocean.sources.json) pins the
[26 December 2026 extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
and three OSM versions for the [parent](https://www.openstreetmap.org/way/386075633/history/7),
[shaft](https://www.openstreetmap.org/way/1317933093/history/2) and
[podium](https://www.openstreetmap.org/way/1317933096/history/1).
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Attribute
produced works and offer publicly used derivative databases or qualifying
changes under ODbL. Plans were projected, rotated and simplified.

[Ocean two.jpg](https://commons.wikimedia.org/w/index.php?title=File:Ocean_two.jpg&oldid=1088705238)
by 123Hollic, own work dated 5 November 2009. We chose the
[CC BY-SA 3.0 Unported](https://creativecommons.org/licenses/by-sa/3.0/)
grant. The original matched the supplied SHA-256. The design uses
observations during construction. No photograph, tracing or texture
is included. Credit the creator and source, retain notices, link the
licence, mark changes and share any adaptations of the photo under
the same or compatible terms. This review excludes other legacy images.

## Checkpoint 23

Bella Vista uses the same 26 December 2026 Panama extract,
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Retain attribution on produced works and offer publicly used derivative
databases or qualifying changes under ODbL. The [park plan](models/skyline/urraca.plan.json)
publishes the source coordinates in project metres. The registers for
[Urracá](models/skyline/urraca.sources.json) and
[Miramar](models/skyline/miramar.sources.json) include the source hashes
and object versions. The base elevation grid is unchanged. The viewer
estimates a 5.25 m EGM2008 foundation along the Miramar lot and blends
to the existing surface. Keep the Copernicus notices above.

- [Parque Urraca - Ciudad de Panamá 2025.jpg](https://commons.wikimedia.org/w/index.php?title=File:Parque_Urraca_-_Ciudad_de_Panam%C3%A1_2025.jpg&oldid=1203679001)
  by National507, own work, 17 November 2025, Wikimedia Commons,
  [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
  The lawn, tree form, path and bench colours informed the park palette.
- [Torres Miramar.jpg](https://commons.wikimedia.org/w/index.php?title=File:Torres_Miramar.jpg&oldid=969730064)
  by 123Hollic, own work, uploaded 16 December 2008, Wikimedia Commons,
  [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
  The photograph shows twin shafts, blue glass, pale vertical fins,
  rounded balconies and a striped podium. Retain attribution and notices,
  link the licence, mark changes and share photo adaptations under the
  same or compatible terms. Both photographs were used for observation.
  No tracing, embedded imagery or external textures.

The lane painting uses the three-lane tags on Avenida Balboa ways
w697805214 v13, w1124504382 v4, w1227045733 v5, w1262198713 v4,
w1318180629 v4, w1327549851 v2 and w1329449551 v1, and the two-lane
link w146688137 v4. Widths and paint spacing are illustrative.

## Checkpoint 24

Calidonia uses the same verified Geofabrik Panama extract of 26 December
2026. The [archive register](models/skyline/archivo.sources.json) and
[Lotería register](models/skyline/loteria.sources.json) identify the
individual OSM versions and original photograph hashes. © OpenStreetMap
contributors, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Avenida Perú w1587007436 v1 has two one-way asphalt lanes. Calle 31 Este
w380227012 v15 and Calle 32 Este w28878221 v22 are one-way asphalt streets.
Widths, paint, verges and shopfronts are illustrative.

The following Wikimedia Commons photographers declare their own work.
The models use original geometry based on visual observations. No
photograph, tracing or external texture is embedded.

- Pierre Garrido, [Vista del edificio de los Archivos Nacionales de Panamá](https://commons.wikimedia.org/w/index.php?title=File:Vista_del_edificio_de_los_Archivos_Nacionales_de_Panam%C3%A1.jpg&oldid=1249001830), 2016.
  The central portico, fence, palm rows and an earlier crossing near the
  gate are visible. Its current location and condition are unconfirmed.
- Randy Navarro B., [Archivo Nacional de Panamá 02](https://commons.wikimedia.org/w/index.php?title=File:Archivo_Nacional_de_Panam%C3%A1_02.jpg&oldid=815749818)
  and [Archivo Nacional de Panamá 01](https://commons.wikimedia.org/w/index.php?title=File:Archivo_Nacional_de_Panam%C3%A1_01.jpg&oldid=815749824), 2017.
  The end wall, column relief and wing proportions informed the model.
  These three archive views use [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- Ayaita, [EdificioLoteriaPanama.JPG](https://commons.wikimedia.org/w/index.php?title=File:EdificioLoteriaPanama.JPG&oldid=1223640548),
  and ADelBarrioB, [Edificio la Loteria Panamá 2.jpg](https://commons.wikimedia.org/w/index.php?title=File:Edificio_la_Loteria_Panam%C3%A1_2.jpg&oldid=1282761714),
  2012. [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
  The views show the blue crown, recessed ribbons of glazing, projecting
  pale shades and a blue podium with shop awnings.

Retain author credit and notices, link the license and identify changes on
reuse. Share adaptations of the photographs under their respective license
or a compatible one. Historical holds remain unchanged.

## Checkpoint 25

The [Calidonia waterfront](models/skyline/cinta.md) covers five park scenes.
Map, road marks, footprint controls and path selection derive from the
26 December 2026 Geofabrik snapshot credited above. See
[the plan](models/skyline/cinta.plan.json) and
[the grade controls](models/skyline/cinta.grades.json).
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Attribute produced works. Release publicly used derivative databases with
the required source or qualifying changes under the same terms. Continue
to carry the modified Copernicus WorldDEM-30 credit and disclaimer in the
elevation and media layers. No new elevation product was introduced.

The five individual registers link each original revision and record file
hashes, upload dates, authorship checks, observations and reuse obligations.
The images supplied visual evidence only. All geometry, including the
abstract emblem, paving, jets, equipment and planting, was built in Blender.
No photo is included, traced, sampled for a texture or redistributed.

- [Northern courts](models/skyline/cintanorte.sources.json)
- [Balboa and Anayansi](models/skyline/cintabalboa.sources.json)
- [Paseo](models/skyline/cintapaseo.sources.json)
- [Southern sports grounds](models/skyline/cintasur.sources.json)
- [Mirador](models/skyline/cintamirador.sources.json)

### Visual references for the waterfront

The following Wikimedia Commons authors declare their own work under
[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).

- Ayaita, [CintaCostera Pma.jpg](https://commons.wikimedia.org/w/index.php?title=File:CintaCostera_Pma.jpg&oldid=1152921312) and
  [CintaCostera AvBalboa.jpg](https://commons.wikimedia.org/w/index.php?title=File:CintaCostera_AvBalboa.jpg&oldid=1152929719), 2012. The views informed the pavilion roof type,
  pale coping and angular grey sea defences.
- Ayaita, [FuenteRoja CintaCosteraPanama.JPG](https://commons.wikimedia.org/w/index.php?title=File:FuenteRoja_CintaCosteraPanama.JPG&oldid=1262555362) and
  [FuenteRoja CintaCosteraPANAMA.jpg](https://commons.wikimedia.org/w/index.php?title=File:FuenteRoja_CintaCosteraPANAMA.jpg&oldid=1152933895), 2012. Dark pool edges, a pale cap and several forms
  of fountain jet. The exact basin and present operation remain uncertain.
- Joseph vasquez alen, [Monumento a Vasco Núñez de Balboa..jpg](https://commons.wikimedia.org/w/index.php?title=File:Monumento_a_Vasco_N%C3%BA%C3%B1ez_de_Balboa..jpg&oldid=1230466484), 2013, and
  Kiwanils, [BALBOA DIRIGIENDO EL TRAFICO.JPG](https://commons.wikimedia.org/w/index.php?title=File:BALBOA_DIRIGIENDO_EL_TRAFICO.JPG&oldid=1224119545), 2012. The views informed the plinth,
  supports, globe and dark upper silhouette of the Balboa monument.

The following views are under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

- JAVR2020, [Cinta Costera de Panamá.jpg](https://commons.wikimedia.org/w/index.php?title=File:Cinta_Costera_de_Panam%C3%A1.jpg&oldid=861160029), 2018, and
  ProtoplasmaKid, [Avenida Balboa y Cinta Costera.jpg](https://commons.wikimedia.org/w/index.php?title=File:Avenida_Balboa_y_Cinta_Costera.jpg&oldid=808999916), 2018.
  Crossed rails, coin viewers and lamp arms are local types. Locations and
  equipment on the model terrace are illustrative.
- [edward](https://www.mapillary.com/app/user/edward), Mapillary,
  [1135215668497200](https://www.mapillary.com/app/?pKey=1135215668497200&focus=photo) and
  [2327596897688989](https://www.mapillary.com/app/?pKey=2327596897688989&focus=photo), 27 August 2025.
  Streetside canopy, curb context and branched lamp outlines only.
  See the pinned Commons revisions for
  [the first capture](https://commons.wikimedia.org/w/index.php?title=File:Mapillary_(1135215668497200%2C_t95PN0WAXoOs7iJvBujZbg)_(edward)_2025-08-27_14H27M58S365.jpg&oldid=1316635855) and
  [the second](https://commons.wikimedia.org/w/index.php?title=File:Mapillary_(2327596897688989%2C_t95PN0WAXoOs7iJvBujZbg)_(edward)_2025-08-27_14H28M42S370.jpg&oldid=1263954515). The source capture, author,
  image key and license were matched to structured data for each file and
  checked against the [Mapillary terms](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data).
  No live service, credentials or user photos are needed to use the park.

Retain the author notices, source and license links, identify changes
and use the applicable share-alike terms for adaptations of any photo.
Historical evidence holds continue. The PR renders substitute ordinary
OpenStreetMap masses at the affected locations. Their captions use
[Inter 4.1](https://github.com/rsms/inter/releases/tag/v4.1),
© 2016 The Inter Project Authors, [SIL OFL 1.1](https://github.com/rsms/inter/blob/v4.1/LICENSE.txt).
The verified archive has SHA-256
`9883fdd4a49d4fb66bd8177ba6625ef9a64aa45899767dde3d36aa425756b11e`.
The exported pictures and film contain no bundled fonts.

## Checkpoint 26

The [Avenida Balboa block](models/skyline/balboa.md) covers Sky Residences,
Balboa Point, Yacht Club, Edificio Torre Miramar, La Ensenada and their
public frontage in Calidonia. Five building plots use the 26 December
2026 Geofabrik Panama extract. © OpenStreetMap contributors, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The projected [17 building outlines](models/skyline/balboa.plan.json)
and [15 street and landing features](models/skyline/acera.plan.json)
are derivative geographic data under ODbL 1.0. The plan files retain
versions, dates, tags and geometry. Each model's register links to the
exact OSM histories. The source extract, grid, projection, elevation
processing, terms, credits and disclaimers above still apply.

### Replacing the held tower

The former [Yacht Club evidence and credits](https://github.com/Rolilink/open-pty/blob/997098f3c12061c969b7916dc6172421cf838811/models/skyline/yacht.md)
remain historical. Their unresolved references stay on hold. We rebuilt
the generator, Blender scene, GLB and two distance meshes from the
approved OSM footprints and the observations below. The three old
fingerprints now guard against restoring the withdrawn files in
[the regression test](scripts/balboa.test.js). The public model key is
unchanged. The 12 other native sites on hold and their corresponding
fingerprints are untouched.

### Individual visual checks

- [Sky Residence.JPG](https://commons.wikimedia.org/w/index.php?title=File:Sky_Residence.JPG&oldid=1257726941) by 123Hollic · [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
  We use the photographer’s [original declaration](https://commons.wikimedia.org/w/index.php?oldid=33914708)
  dated 8 January 2010. The author selected `cc-by-sa-all` alongside GFDL.
  [The redirect active that day](https://commons.wikimedia.org/w/index.php?oldid=12667874)
  points to the [multi-licence template](https://commons.wikimedia.org/w/index.php?oldid=19551160)
  offering versions 3.0, 2.5, 2.0 and 1.0. We chose 3.0. The subsequent
  [change to the redirect](https://commons.wikimedia.org/w/index.php?oldid=358278310)
  explains why today's description also lists 4.0.
- [Panama City financial district.jpg](https://commons.wikimedia.org/w/index.php?title=File:Panama_City_financial_district.jpg&oldid=1322651543) by Dronepicr · [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).
- [Panama City 2016.jpg](https://commons.wikimedia.org/w/index.php?title=File:Panama_City_2016.jpg&oldid=1150957666) by Dronepicr · [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).
- [Panama City panorama.jpg](https://commons.wikimedia.org/w/index.php?title=File:Panama_City_panorama.jpg&oldid=1244242028) by Makelelecba · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

The original Commons pages identify the photographers and their grants.
We checked the revision, creator statement, licence, dimensions and
original file hashes. Per-site registers retain the upload and capture
dates, permanent revision links, file digests, credit and reuse terms.
The photographs informed building order, form and colour. No photographic
pixels, third-party textures, corporate marks or photo adaptations are
distributed. Reuse of the photos must retain attribution and indicate
changes. Adaptations of share-alike photos must respect the applicable
share-alike grant. Geographic share-alike requirements are separate.

No Mapillary capture was used here. Nearby index records were insufficient
to verify the individual images. The visual set uses only registered
scenes with verified evidence and ordinary OSM context. See checkpoint 25
for the open font in the review media. Existing holds still apply to
the wider historical viewer.

## Checkpoint 27

[Calidonia Sur](models/skyline/sur.md) uses the same verified Geofabrik
Panama extract of 26 December 2026 and the elevation notices above.
Plan © OpenStreetMap contributors, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The [four parcels and six parts](models/skyline/sur.plan.json),
[Ecuador features](models/skyline/ecuador.plan.json) and
[Balboa frontage](models/skyline/balboasur.plan.json) are geographic
derivatives under ODbL 1.0. Each record keeps the local geometry,
tags, edit date and version. The six scene registers supply exact
history links, individual file grants and digests.

### Building observations

- [Destiny Panama Bay.JPG](https://commons.wikimedia.org/w/index.php?title=File:Destiny_Panama_Bay.JPG&oldid=1139813720) by 123Hollic, taken on 2 December 2009,
  [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
  The photographer's [original declaration](https://commons.wikimedia.org/w/index.php?oldid=32662269)
  includes `cc-by-sa-all`. The [redirect in force at upload](https://commons.wikimedia.org/w/index.php?oldid=12667874)
  led to a [template offering 3.0](https://commons.wikimedia.org/w/index.php?oldid=19551160).
  We selected that version and verified the original and Rotatebot's
  2011 rotation. The photo informs the tower and gives partial context
  for the neighbouring café. The low eave cannot be identified securely.
- Guillaume Baviere, [Panama 2017-03-19 (33861734570)](https://commons.wikimedia.org/w/index.php?title=File:Panama_2017-03-19_(33861734570).jpg&oldid=1195159055)
  and [Panama 2017-03-19 (34226616836)](https://commons.wikimedia.org/w/index.php?title=File:Panama_2017-03-19_(34226616836).jpg&oldid=932743802),
  [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/).
  The original Commons files and FlickreviewR results match the earlier
  [Rivage checks](models/skyline/rivage.sources.json). Element and
  Atalaya were identified provisionally by skyline order. The photographs
  give limited evidence about their entrances.

### Mapillary observations

Two photographs by [edward](https://www.mapillary.com/app/user/edward),
captured on 27 August 2025, show street furnishings on Avenida Ecuador.

| Capture | Verified Commons version | Visible detail |
| --- | --- | --- |
| [1133897431414147](https://www.mapillary.com/app/?pKey=1133897431414147&focus=photo) | [1316631934](https://commons.wikimedia.org/w/index.php?title=File:Mapillary_(1133897431414147%2C_t95PN0WAXoOs7iJvBujZbg)_(edward)_2025-08-27_14H29M30S403.jpg&oldid=1316631934) | Palm crowns, kerb colour, paving and lamp proportions |
| [1484397109574722](https://www.mapillary.com/app/?pKey=1484397109574722&focus=photo) | [1316631774](https://commons.wikimedia.org/w/index.php?title=File:Mapillary_(1484397109574722%2C_t95PN0WAXoOs7iJvBujZbg)_(edward)_2025-08-27_14H30M26S377.jpg&oldid=1316631774) | Junction lawn, short posts and yellow edging |

Both Commons records identify the same photographer, the exact source
capture, sequence `t95PN0WAXoOs7iJvBujZbg` and the individual
[CC BY-SA 4.0 licence](https://creativecommons.org/licenses/by-sa/4.0/).
We checked the [Mapillary terms](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data), file descriptions,
structured author, source and licence fields and original JPEG digests.
The Mapillary coverage index independently matched both IDs, their dates
and sequence within a metre of the corresponding Commons coordinates.
The photos were inspected through the verified Commons copies. The
coverage index by itself only locates possible references. The reported
headings are unreliable for reconstructing the direction of these shots.

The two crossing nodes are OSM n2700381799 and n2700381790.
The stripes and raised landing are illustrative. The trees, poles,
posts and paving are original approximations. The
Ecuador views provide neighbourhood context for the separate Balboa walk.
The photographs were reduced or cropped privately for observation.
No photographic pixels, textures or traced imagery are distributed.
Photographic adaptations require the applicable attribution, change
notice and share-alike terms in the individual registers.

## Checkpoint 28

### Release catalogue and bridges

The default web build and Godot export share a [scene catalogue compiler](scripts/scenes.mjs).
The initial release contains 33 Blender scenes from 45 native authoring entries.
Twelve earlier native entries remain on hold. Historical procedural landmark
implementations remain outside this release too. A bookmark can still open
an OSM building outline or a plain deck. A bookmark by itself establishes
neither the presence of a custom model nor the clearance of a source.

The compiler carries each released site's source records into
`scenes/credits.json`. Keep that file next to `scenes/catalog.json` and
the assets when sharing. The overview, intermediate and local meshes
represent the same sites. They carry the same attribution requirements.
No new photographic material was used for these delivery changes.
The two credited Mapillary observations in checkpoint 27 remain attached
to their sites. Neither the viewer nor the sample calls an image service.

The ordinary road, canopy and deck renderers use the existing OSM database,
terrain and mapped or classified vegetation. Road sections, trees, roof
assemblies and rail supports are procedural estimates. The crossing
continuations in [decks.json](public/decks.json) use the same 26 December
2026 Geofabrik Panama extract. Source URLs, hashes, node order, versions
and terrain notices are included. The mapped alignments are

[w863696429 v7](https://www.openstreetmap.org/way/863696429/history/7),
[w147612377 v23](https://www.openstreetmap.org/way/147612377/history/23),
[w1294803418 v1](https://www.openstreetmap.org/way/1294803418/history/1),
[w1294803421 v1](https://www.openstreetmap.org/way/1294803421/history/1),
[w147612784 v18](https://www.openstreetmap.org/way/147612784/history/18),
[w147612785 v18](https://www.openstreetmap.org/way/147612785/history/18),
[w177689218 v6](https://www.openstreetmap.org/way/177689218/history/6),
[w299929521 v11](https://www.openstreetmap.org/way/299929521/history/11),
[w299929522 v11](https://www.openstreetmap.org/way/299929522/history/11),
[w173470530 v10](https://www.openstreetmap.org/way/173470530/history/10),
[w473924313 v4](https://www.openstreetmap.org/way/473924313/history/4),
[w603137820 v4](https://www.openstreetmap.org/way/603137820/history/4),
[w1454375273 v1](https://www.openstreetmap.org/way/1454375273/history/1).

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The derived
database is available in this repository under the same licence.
[Vertical profiles](TERRAIN.md#checkpoint-28) and widths include estimates.
Keep the full Copernicus and ESA WorldCover notices in the sample, viewer
and exported data. The clearance check validates record structure and the
release selection. Review the linked evidence when adding a scene.

## Checkpoint 29

### Calidonia Oeste

Plan © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), Geofabrik Panama,
26 December 2026. The 21:21:21 UTC [extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
has SHA-256 `1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55`.
The mapped features in the [tower plan](models/skyline/oeste.plan.json)
and [street plan](models/skyline/balboaoeste.plan.json) are adapted OSM
data available under ODbL 1.0. We compared their versions, tags and
projected coordinates with that extract. The pavement also uses
Copernicus WorldDEM-30. Its separate terms, product notices, grid
hash and processing details are in the street plan's `terrain` entry.
The [Blender guide](models/skyline/oeste.md) covers placement and rebuilding.

The [office](models/skyline/officecenter.sources.json) uses w383708460
v4 and the three parts w1328644311–13 v1. The [apartment and mall](models/skyline/sands.sources.json)
use w1285239577 v3, w1285239578 v4 and w1309931598 v1. Their heights
are estimates from the mapped level counts. The [street register](models/skyline/balboaoeste.sources.json)
lists the avenue, side streets, service road, footway, crossing, tree,
lot edges and building outlines that constrain the paving. Road widths,
kerbs, furniture and entrance paths are illustrative. The
[grade notes](TERRAIN.md#checkpoint-29) cover the existing relief.

#### Visual references

Virpana, [Mercado de Mariscos de la Ciudad de Panamá](https://commons.wikimedia.org/w/index.php?title=File:Mercado_de_Mariscos_de_la_Ciudad_de_Panam%C3%A1.jpg&oldid=1285449685),
26 October 2025, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
The author uploaded this as their own work. The view from the market
shows a light façade with paired openings, corner balconies and a dark
roof band, then a slimmer building with a pale core and darker glass.
The relative order of the outlines toward Rivage and Destiny supports
this identification. The exact camera position is unknown.

RB Photo (\*rb-photo\*), [Panama City, Panama 202501125029](https://commons.wikimedia.org/w/index.php?title=File:Panama_City%2C_Panama_202501125029.jpg&oldid=1315817583),
20 January 2025, [Flickr original](https://www.flickr.com/photos/romanboed/54300357101/),
[CC BY 2.0](https://creativecommons.org/licenses/by/2.0/).
The Commons file description gives the capture time as 20 January 2025
at 12:50:29. The upload and successful Flickr review were on 13 July 2025.
This second angle supports the office's pale wall, recessed glazing
and low roof offsets.

The downloaded originals matched the SHA-1 values at Commons. The site
registers also record SHA-256 digests and licence terms. Both skyline
identifications are probable. Neither photograph establishes dimensions
or the design of the hidden street frontage. Private inspection crops
were used for comparison. No photograph was traced, embedded or distributed.

On 29 December 2026 UTC, Mapillary's coverage layer returned 1,327
distinct capture IDs within 85 m of the office origin and 872 within
85 m of The Sands. The [coverage tool](MAPILLARY.md) locates potential
references. The sampled Graph lookups did not return image metadata.
No Mapillary photograph informed these three scenes. The two verified
photographs used in [Calidonia Sur](#checkpoint-27) have their own credits.

## Checkpoint 30

### Marañón · Calidonia

Plan © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), Geofabrik Panama,
26 December 2026. The [Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
dated 21:21:21 UTC has SHA-256
`1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55`.
The [building footprints](models/skyline/maranon.plan.json) and
[station plan](models/skyline/zonapaga.plan.json) are adapted data under
ODbL 1.0. These preserve feature revisions, tags and projected geometry.
See the [terrain notes](TERRAIN.md#checkpoint-30) for the unchanged
Copernicus display grid, notices and relative heights.

* [Bay View](models/skyline/bayview.sources.json) uses w386567273 v3
  and six parts w1310777929–34 v2. The wings, oval and courtyard retain
  their mapped shapes. The three upper parts have 24 tagged levels each.
* [Plaza del Pacífico](models/skyline/plazapacifico.sources.json) uses
  w1383572850 v1 with w179079692 v4, w1310777928 v3 and w1383572851 v1.
  The two five-level wings and two-level link use estimated heights
  of 3.2 m per mapped level.
* [Zona Paga del Marañón](models/skyline/zonapaga.sources.json) uses
  w553563488 v7, the bus station w1285239590 v3 and 15 adjacent ways.
  The tagged 3 m roof follows a shallow estimated slope. The columns,
  tactile panels, platform furniture and gates are original estimates.

[Panama City panorama.jpg](https://commons.wikimedia.org/w/index.php?title=File:Panama_City_panorama.jpg&oldid=1244242028)
by Makelelecba, 4 February 2020, Wikimedia Commons revision 1244242028,
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The photographer's
self-licence and JPEG SHA-1 were checked. The [Bay View register](models/skyline/bayview.sources.json)
records both digests and terms. A private crop supported the light
curved bands, central glazing and stepped skyline. Approximate bearings
from the camera put the wings 23.0° and 19.5° west of north and the
oval between them at 21.0°. The identification remains probable.
The extra 16 m at the crown is a visual estimate. No measured height
or extra storeys follow from this photograph. No image was traced,
embedded or redistributed.

On 29 December 2026 UTC the [Mapillary coverage check](MAPILLARY.md#marañón--29-december-2026)
found 1,010 distinct IDs within 85 m of Bay View, 277 at Plaza del
Pacífico and 2,388 at the shelter. The circles overlap. Metadata
probes returned no usable images, including a public control. No
Mapillary image informed this pass. The plaza and shelter lack
verified photographic views. Architectural details and all entrance
steps remain estimates.

## Checkpoint 31

### Western Cinta Costera · Calidonia

The [southern plan](models/skyline/cinta.plan.json) uses the same
[26 December 2026 extract](#checkpoint-30).
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The [scene register](models/skyline/cintasur.sources.json) now includes
dated OSM history links for all 53 features listed in the southern
section. Versions, selected tags and coordinates were checked against
the pinned extract. The 78 records include seven adjacent Mirador ways,
the parking boundary and the restricted service road used for the
[western path audit](models/skyline/cintasur.md#western-path-audit).
The count includes shared sources. See [checkpoint 25](#checkpoint-25) for the shared
park inputs, individual image credits and data reuse requirements.
[Terrain](TERRAIN.md#checkpoint-31) and its original notices still apply.

[Panama 2017-03-19 (34226621996).jpg](https://commons.wikimedia.org/w/index.php?title=File:Panama_2017-03-19_%2834226621996%29.jpg&oldid=1147425604)
© Guillaume Baviere, 19 March 2017, [Flickr original](https://www.flickr.com/photos/84554176@N00/34226621996/)
via Wikimedia Commons, [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/).
FlickreviewR 2 confirmed the licence on 2 October 2018. The register
pins the file version, SHA-1 and SHA-256 alongside revision 1147425604.
The photograph informed the swept and separated tips of the outer
palm leaves. No species or individual positions were inferred. No
photograph was traced, textured onto a model or redistributed.
Keep the author credit, original and licence links, identify changes
and retain the applicable share-alike terms on any adaptation.

The earlier Ayaita pavilion reference supports a general roof type.
The two previously verified Mapillary views by edward support street
planting and lamp forms. Neither establishes the specific gazebo
details, bridge hardware or training centre façade. The [new coverage
search](MAPILLARY.md#western-cinta-costera) provides camera locations only.
The [scene guide](models/skyline/cintasur.md) identifies the estimates.

## Checkpoint 32

### Avenida Balboa at Calle 31 Este

The [Geofabrik Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
dated 26 December 2026 supplies the [parcel plan](models/skyline/treinta.plan.json)
and [street plan](models/skyline/paseotreinta.plan.json). Both buildings
are inside [Calidonia r11381614 v10](https://www.openstreetmap.org/relation/11381614/history/10).
The plans retain selected feature versions, tags and projected vertices.
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Keep the
notice and share the adapted database under the same terms.

* [H2O](models/skyline/h2o.sources.json) replaces r17960636 v2. Its
  sole outer w352060992 v3 matches the six-level podium w1309931599 v2.
  The 33 levels of w1309528488 v2 include those first six levels.
* [Edificio Daniela](models/skyline/daniela.sources.json) replaces
  w1093272146 v2. The outline and four levels are mapped. The two
  buildings use an assumed 3.2 m per level, with estimated entrances.
* [Paseo Treinta](models/skyline/paseotreinta.sources.json) uses
  w265170931 v28 and w380227012 v15 from the shared junction
  n1902485290 v3. Calle 30 Este w28878254 v16 and the other road,
  footway and parcel records constrain the extent. The paving, furniture,
  drainage and curb profile are estimates. The underlying roads and
  [elevation source](TERRAIN.md#checkpoint-32) remain unchanged.

### Visual checks for H2O

Guillaume Baviere’s [first skyline](https://commons.wikimedia.org/w/index.php?title=File:Panama_2017-03-19_%2833861734570%29.jpg&oldid=1195159055)
and [second skyline](https://commons.wikimedia.org/w/index.php?title=File:Panama_2017-03-19_%2834226616836%29.jpg&oldid=932743802)
of 19 March 2017, [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/),
show the order of the towers, the pale frame and staggered end openings.
Felipe Valduga’s [Cinta Costera](https://commons.wikimedia.org/w/index.php?title=File:Cinta_Costera.jpg&oldid=1231647073),
26 February 2015, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/),
helps distinguish the inset blue grid and upper gallery. The [identification](models/skyline/h2o.md#reading-the-skyline)
is probable. The register records page revisions and image hashes.

These are observations only. No photographic content, traced geometry
or photographic adaptations are distributed. The street-level details
and Daniela’s façades are original estimates. [Mapillary metadata](MAPILLARY.md#h2o-and-edificio-daniela)
identified possible follow-up views. No Mapillary image entered this pass.

## Checkpoint 33

### Calidonia between Calles 31 and 32 Este

The 26 December 2026 [Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
has SHA-256 `1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55`.
All five building outlines lie within [Calidonia r11381614 v10](https://www.openstreetmap.org/relation/11381614/history/10).
The [tower](models/skyline/sur.plan.json), [street building](models/skyline/calle32.plan.json)
and [pavement](models/skyline/paseo32.plan.json) plans retain the feature
versions, projected coordinates and levels used here. © [OpenStreetMap
contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Retain attribution, and make the derived database available on the same terms.

* [Atalaya](models/skyline/atalaya.sources.json) uses w352060993 v5 and
  w1583834306–07 v1. [Element](models/skyline/element.sources.json) uses
  w352060994 v4 and w1583834310–11 v1. In each case the two parts cover
  the parent. The respective totals of 13 and 37 levels already include
  their lower floors. The 3.2 m floor allowance is an estimate.
* [Edificio Balboa 32](models/skyline/balboa32.sources.json) has five
  mapped levels on w1093272143 v3. The [two neighbours](models/skyline/casas32.sources.json)
  have two and one on w1093272141 and w1093272142 v2. Their appearances
  are original estimates. No unverified photographs informed them.
* [The street](models/skyline/paseo32.sources.json) uses Calle 32 Este
  w28878221 v22, driveways w1583834304–05 v1 and gate n14410960486 v1
  for alignment and clearance. The [terrain and elevation notes](TERRAIN.md#checkpoint-33)
  distinguish the mapped axes from the estimated width and grades.
  The gate is a positional constraint. Access rights are unknown.

### Visual references for Calle 32

[Ayaita’s EdificioAtalaya Panama.JPG](https://commons.wikimedia.org/w/index.php?title=File:EdificioAtalaya_Panama.JPG&oldid=1223640201),
21 July 2012, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/),
identifies the foreground building by name. Repeated inset panels,
pale slab edges and open, glazed and planted corners inform Atalaya.
The colourful gallery edges seen to its left probably belong to Element.
The geotag falls inside Atalaya’s mapped wing. It cannot calibrate a
camera or establish dimensions. The two [2017 views by Guillaume Baviere](models/skyline/element.md#observations-and-credits)
remain useful for skyline context. Dates, authors and file hashes are in
the tower registers.

Mapillary photographer [edward](https://www.mapillary.com/app/user/edward)
captured [1133897431414147](https://www.mapillary.com/app/?pKey=1133897431414147&focus=photo)
and [1484397109574722](https://www.mapillary.com/app/?pKey=1484397109574722&focus=photo)
on 27 August 2025. The [first](https://commons.wikimedia.org/wiki/Special:PermanentLink/1316631934)
and [second](https://commons.wikimedia.org/wiki/Special:PermanentLink/1316631774)
Commons revisions and file hashes confirm the credited copies under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
Nearby concrete, yellow kerb sections, short posts and silver lamp
masts informed the palette. The actual paving, planting and lights on
Calle 32 remain unverified. See the [candidate search](MAPILLARY.md#atalaya-element-and-calle-32-este).

All photographs were inspected as references only. No pixels, traced
shapes or photographic adaptations are included. The [block guide](models/skyline/calle32.md)
identifies the scope of original additions and the separate data terms.

## Checkpoint 34

### The parking edge and crossings in Calidonia

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), via the
[Geofabrik Panama extract of 26 December 2026](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf).
The [parking register](models/skyline/parqueobalboa.sources.json) and
[crossing register](models/skyline/crucebalboa.sources.json) record
the checked versions, dates and changes. Their accompanying plans
preserve selected projected vertices and the source digest. Retain the
notices and offer the adapted database or qualifying changes under ODbL.
The existing [terrain](TERRAIN.md#checkpoint-34) retains its own terms.

The [access check](scripts/check_balboa_access.py) verifies ten junctions
in the pinned extract. The walking and service endpoints are distinct.
The [Mapillary searches](MAPILLARY.md#parking-and-crossings-in-calidonia)
provide candidate IDs only. No photos, traced details or texture maps
were imported. The [scene guide](models/skyline/balboa-access.md)
distinguishes observed map features from estimated geometry.

## Checkpoint 35

### La Exposición and Parque Belisario Porras

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), via the
[Geofabrik Panama extract of 26 December 2026](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf).
The [block audit](models/skyline/exposicion-audit.json) identifies the
snapshot, projected measurements and versioned map objects. Keep the
credits and make any public derivative database or qualifying changes
available under ODbL. The [terrain](TERRAIN.md#checkpoint-35) retains
its own terms.

The five source registers cover [España](models/skyline/espana.sources.json),
[the Gobernación](models/skyline/gobernacion.sources.json),
[Arte](models/skyline/artes.sources.json),
[the circular building](models/skyline/glorieta.sources.json)
and [the park](models/skyline/porras.sources.json).
Records include exact versions, dates, checksums, credits and changes.

Each of these Wikimedia Commons file pages has an individual own-work
declaration and a Creative Commons Attribution-ShareAlike grant.
The uploader and creator matched, and each original matched the file
digest published by Commons. The dates below are the recorded capture
dates. These views document historical appearance.

| File revision | Creator and date | Licence | Visual observation |
| --- | --- | --- | --- |
| [La Sede de la Embajada de España en Panamá.jpg](https://commons.wikimedia.org/wiki/Special:PermanentLink/1230013821) | Mabelin · 2013-09-06 | [BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | España · three arches and blue awnings |
| [GOBERNACION DE LA REPÚBLICA DE PANAMÁ.jpg](https://commons.wikimedia.org/wiki/Special:PermanentLink/1247895133) | RicardoAndres39 · 2016-09-22 | [BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | Gobernación · gallery and green hoods |
| [EDIFICIO DE LA PROCURADORIA.JPG](https://commons.wikimedia.org/wiki/Special:PermanentLink/1225038491) | Mirna Isabel Jaramillo · 2013-09-24 | [BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Arte · split stairs and clock gable |
| [Apariencia Hispanica.jpg](https://commons.wikimedia.org/wiki/Special:PermanentLink/1247354052) | Bacalao9820 · 2016-09-17 | [BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | Arte · pale green panels and pierced rails |
| [Monumento del parque Belisario Porras.jpg](https://commons.wikimedia.org/wiki/Special:PermanentLink/1230468853) | Betsali653 · 2013-09-29 | [BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Park · stone piers, lantern and lawn edges |
| [Ciudad de Panama Belisario Porras.jpg](https://commons.wikimedia.org/wiki/Special:PermanentLink/1247713743) | Rouso488 · 2016-09-08 | [BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | Park · stepped apron and plinth |

Only architectural and landscape observations informed the original
geometry. No pixels, textures, silhouettes traced from photographs,
portraits or copies of sculptures are included. Retain attribution and
change notices and follow the individual share-alike terms if reusing
or adapting any photograph. The [Mapillary results](MAPILLARY.md#la-exposición-and-parque-porras)
are metadata leads only. See the [scene guide](models/skyline/exposicion.md#credits)
for the terms on the original work.

## Checkpoint 36

### Calle 42 · Calidonia

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The
[Geofabrik Panama extract of 26 December 2026](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
supplies the three outlines, six building parts, streets and boundary
check. Keep attribution and offer the derivative database or qualifying
changes under ODbL. See the [audit](models/skyline/calle42-audit.json)
for the SHA-256 digest and versioned objects, and the
[terrain record](TERRAIN.md#checkpoint-36) for elevation terms.

The individual registers for [Marina Terraces](models/skyline/marina.sources.json),
[Nuovo](models/skyline/nuovo.sources.json) and [Aquazul](models/skyline/aquazul.sources.json)
describe each change. No photographic reference could be confidently
matched to these three frontages. [Mapillary results](MAPILLARY.md#calle-42-in-calidonia)
remain metadata leads. No external imagery, textures, copied designs
or claimed measured heights are included. See the [scene notes](models/skyline/calle42.md#credits)
for the scope of the original contributions.

## Checkpoint 37

### Calles 39 and 40 · Calidonia

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The [Geofabrik Panama extract of 26 December 2026](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
supplies four outlines, six parts, ten road ways, one signal junction,
two gates and the district boundary. The [report](models/skyline/vista-audit.json)
records the digest, versions, selected tags, access checks and measurements.
Keep attribution and offer any publicly used derivative database
or qualifying changes under ODbL.

See [Vista Balboa](models/skyline/vista.sources.json),
[South Beach](models/skyline/southbeach.sources.json),
[Balboa Bay](models/skyline/balboabay.sources.json) and
[Alexa](models/skyline/alexa.sources.json) for the individual sources,
and [terrain](TERRAIN.md#checkpoint-37) for elevation and notices.
[Mapillary](MAPILLARY.md#calles-39-and-40-in-calidonia) returned metadata.
The open photographs checked did not establish the four street frontages.
No external image, texture or design was used. The [block guide](models/skyline/vista.md#credits)
describes which details are estimates and the scope of CC0 for the
original contributions.

## Checkpoint 38

### Calle 41 and Avenida Cuba

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The [26 December 2026 Geofabrik Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
provides four outlines, four parts, nine selected roads, 16 connecting
roads, two signal nodes, one gate and the district boundary. The
[audit](models/skyline/bonanza-audit.json) includes the extract hash,
versions and method. Keep attribution and supply publicly used
derivative databases or qualifying changes under ODbL.

See the individual records for [Bonanza Plaza](models/skyline/bonanza.sources.json),
[Torre Habana](models/skyline/habana.sources.json), [Tarraco](models/skyline/tarraco.sources.json)
and [Escuela Americana](models/skyline/americana.sources.json).
Two photographs by Virpana on Wikimedia Commons document Avenida Cuba
on 10 October 2025. Both carry individual [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
dedications. The Torre Habana register records the original file digests.

- [Avenida Cuba en Ciudad de Panamá](https://commons.wikimedia.org/wiki/Special:PermanentLink/1098805387)
- [Avenida Cuba (Ciudad de Panamá)](https://commons.wikimedia.org/wiki/Special:PermanentLink/1098805367)

The photos show grey pavement and white dashes. Their precise positions
along the avenue are unconfirmed. They provide no site-specific facade,
door or height evidence. No photos or derived textures ship here.
The [Mapillary searches](MAPILLARY.md#calle-41-and-avenida-cuba)
returned metadata only. See [terrain](TERRAIN.md#checkpoint-38) for
the elevation source and [credits](models/skyline/bonanza.md#credits)
for original work.

## Checkpoint 39

### Hatillo and neighbours

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The [Geofabrik Panama extract of 26 December 2026](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
provides two multipolygons, six rings, two venue points, six roads
and their 32 connections to other highway ways. The [audit](models/skyline/hatillo-audit.json)
records the digest, selected tags and measurements. Preserve attribution
and offer publicly used derivative databases or qualifying changes
under ODbL. See the individual records for [Hatillo](models/skyline/hatillo.sources.json),
[Gorgas](models/skyline/gorgas.sources.json) and [Hotel Latino](models/skyline/latino.sources.json).

Nacionpty507pan took the following photographs on 29 September 2020,
each published as the photographer’s own work on Wikimedia Commons
under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

- [Edificio Hatillo Panama.jpg](https://commons.wikimedia.org/wiki/Special:PermanentLink/916507687)
  shows the upper gap, glazed top floor, curved canopy and pale fins.
- [Alcaldía de Panamá.jpg](https://commons.wikimedia.org/wiki/Special:PermanentLink/788144385)
  shows the recessed entry, flat canopy and horizontal bands of fins.

File revisions and digests are pinned in the Hatillo register. The
observations informed independent modelling. No photographs, derived
textures, insignia or lettering are included. Retain credit and notices
and use the required share-alike terms if distributing adaptations of
the photographs. See [the block guide](models/skyline/hatillo.md#credits)
for original contributions and [terrain](TERRAIN.md#checkpoint-39)
for elevation data. [Mapillary](MAPILLARY.md#hatillo-and-neighbours)
provided only metadata.

## Checkpoint 40

### Iglesia Cristo Rey and Calles 36 and 37

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The [dated Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
from Geofabrik supplies four buildings, five parts and the road network.
The [audit](models/skyline/cristorey-audit.json) records selected tags,
node membership, versions, projected ways, areas and the digest. See
the registers for the [church](models/skyline/cristorey.sources.json),
[school](models/skyline/escuela.sources.json),
[laboratory](models/skyline/referencia.sources.json) and
[unnamed building](models/skyline/esquina.sources.json).
Road and control records are grouped by proximity. They do not
establish ownership by a particular site. Keep the attribution with
produced works. Make public derivative databases or qualifying changes
available under ODbL.

Virpana took both photographs of the avenue elevation on 17 October
2025 and published each as the photographer’s own work under
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).

- [Iglesia de Cristo Rey en Ciudad de Panamá.jpg](https://commons.wikimedia.org/wiki/Special:PermanentLink/1102357012)
  shows the arched entry, pale surrounds, balcony and upper window.
- [Iglesia de Cristo Rey en Ciudad de Panamá 2025.jpg](https://commons.wikimedia.org/wiki/Special:PermanentLink/1102357002)
  shows the belfry on the left and the tiled wing on the right.

The photographs have very similar sightlines. They do not establish
the rear of the church or its height. Their exact SHA-256 checksums
are in the church register. No image, texture or artwork is embedded.
[Mapillary](MAPILLARY.md#cristo-rey-and-neighbours) supplied only
metadata. See the [model notes](models/skyline/cristorey.md#credits)
for original contributions and [elevation credits](TERRAIN.md#checkpoint-40)
for the terrain.

## Checkpoint 41

### Torre Mundial, Supreme Storage and Condominio Anayansi

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The Geofabrik [Panama extract of 26 December 2026](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
supplies three buildings, seven parts, the service drive and street
network. [The report](models/skyline/mundial-audit.json) records the
digest, versions, node membership, projected coordinates and the
discrepancies at both ends of the front partition. Retain attribution
on produced works and make public derivative databases or qualifying
changes available under ODbL.

See the registers for [Torre Mundial](models/skyline/mundial.sources.json),
[Supreme Storage](models/skyline/supreme.sources.json) and
[Condominio Anayansi](models/skyline/anayansi.sources.json). Nearby
road records are grouped by site for convenience. They imply no
ownership or access rights.

The [six individual Commons records](MAPILLARY.md#checking-the-approach)
credit [edward](https://www.mapillary.com/app/user/edward) for the
Mapillary photographs of 27 August 2025 under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
These are visual observations of an approach. The association with
the tower remains uncertain. The model contains no photograph or
texture derived from one. Retain credits, licence links, notices and
change information for reused images and respect share-alike terms
when distributing adaptations. See the [terrain record](TERRAIN.md#checkpoint-41)
and [model credits](models/skyline/mundial.md#credits).

## Checkpoint 42

### P.H. Bella Vista, Condominio Carmana and P.H. Connie

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The Geofabrik [Panama extract of 26 December 2026](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
supplies the seven building rings, ten streets and adjacent nodes
in the [Perejil report](models/skyline/perejil-audit.json). The audit
checks selected tags, projected geometry, topology and source versions.
Keep attribution on produced works and make publicly used adapted
databases or qualifying changes available under ODbL.

The registers for [P.H. Bella Vista](models/skyline/bellavista.sources.json),
[Carmana](models/skyline/carmana.sources.json) and
[P.H. Connie](models/skyline/connie.sources.json) group nearby roads and
gates by location. They imply no ownership or right of access.
[Mapillary metadata](MAPILLARY.md#perejil-and-avenida-central) supplied
research leads only. No photograph was used. See the [terrain record](TERRAIN.md#checkpoint-42)
and [model credits](models/skyline/bellavista.md#credits).

## Checkpoint 43

### Calidonia medical buildings

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The [Panama extract of 26 December 2026](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
from Geofabrik supplies six rings, a building relation, adjoining
roads and stop points. The [audit](models/skyline/hospital-audit.json)
records versions and projected geometries. Retain attribution on
produced works and make publicly used adapted databases or qualifying
changes available under ODbL.

See [Clínica Bella Vista](models/skyline/clinicabv.sources.json),
[Centro Médico Integral](models/skyline/integral.sources.json) and
[Hospital Nacional](models/skyline/nacional.sources.json). Grouping
road or stop records by proximity implies no ownership or public access.

[Virpana](https://commons.wikimedia.org/wiki/User:Virpana),
[Hospital Nacional (Ciudad de Panamá).jpg](https://commons.wikimedia.org/wiki/Special:PermanentLink/1200575837),
25 October 2025, own work on Wikimedia Commons, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
We checked the original 3264 × 2448 file, SHA-256
`ededfab6780f3737bf842afcd376c51f7aea30a14634e572248acd10190032e2`.
The [guide](models/skyline/nacional.md#the-photo) identifies the visible
features, uncertain angle and omitted details. No reference image
or texture was distributed. [Mapillary metadata](MAPILLARY.md#hospital-nacional-and-neighbouring-clinics)
provided leads only. See the [terrain record](TERRAIN.md#checkpoint-43)
and [credits](models/skyline/nacional.md#credits).

## Checkpoint 44

### Calles 33 and 34 in Calidonia

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Geofabrik’s [26 December 2026 Panama extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
supplies the footprints, parts, bridge, paths and street context. The
[audit](models/skyline/calle34-audit.json) retains versions, projected
coordinates and the selected tags. Retain attribution and offer
publicly used derivative databases or qualifying changes under ODbL.

[Hospital Maternidad](models/skyline/maternidad.sources.json) holds the
shared street and node checks. See [Hospital del Niño](models/skyline/nino.sources.json)
for the bridge, the other hospital outline, Calle 34 Este and eight image
checks. [Escuela Panamá](models/skyline/escuelapanama.sources.json) covers
Calle 33 and the school. [Hotel Innfiniti](models/skyline/innfiniti.sources.json)
includes its three neighbours. File grouping implies no ownership.

[Virpana](https://commons.wikimedia.org/wiki/User:Virpana) · 1 October 2025
· Wikimedia Commons · own work · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
[The red entrance](https://commons.wikimedia.org/wiki/Special:PermanentLink/1099692828)
informed the estimated palette, frame and fins at Hospital del Niño.
[The curved façade](https://commons.wikimedia.org/wiki/Special:PermanentLink/1101298829)
could not be assigned to the selected outline. Six [Mapillary views by edward](MAPILLARY.md#looking-for-a-second-angle),
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), were
checked for location only. None resolved the entrance position.
No pictures or textures from these sources are distributed.

The [terrain notes](TERRAIN.md#checkpoint-44) explain the displayed
elevations. [Scope and credits](models/skyline/nino.md#credits) cover
the original work and the separate upstream terms.

## Checkpoint 45

### Avenida Ecuador and Avenida México in Calidonia

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The [26 December 2026 Geofabrik extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
supplies outlines, levels, contacts, tree points, roads and junctions.
Retain attribution and offer publicly used derivative databases or
qualifying changes under ODbL. The [audit](models/skyline/ecuadoroeste-audit.json)
contains the selected records. The fifteen tree points remain distinct
from [their rendering positions](AVENIDAS.md#tree-positions).

See [Las Dunas](models/skyline/dunas.sources.json),
[Turístico Cancún](models/skyline/cancun.sources.json) and
[Residencial México](models/skyline/mexico.sources.json) for building
records. [The median register](models/skyline/ecuadoroeste.sources.json)
also covers shared street context and individual image credits.
[Six Mapillary photographs](MAPILLARY.md#palms-and-hedges) by
[edward](https://www.mapillary.com/app/user/edward), 27 August 2025,
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/),
informed planting and kerb choices. No photographs were embedded.
The three façades, heights and door positions are estimates.

[Terrain](TERRAIN.md#checkpoint-45) and [original contribution credits](models/skyline/ecuadoroeste.md#credits)
apply to this pass.

## Checkpoint 46

### Basílica Don Bosco and Avenida Central in Calidonia

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The [26 December 2026 Geofabrik extract](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf)
supplies outlines, parts, levels, the bell tower height, roof tags,
streets, signal nodes, the bus stop, fence, gate and main entrance.
Retain attribution and offer publicly used derivative databases or
qualifying changes under ODbL. See the [audit](models/skyline/basilica-audit.json)
and registers for [Don Bosco](models/skyline/basilica.sources.json),
[Central](models/skyline/central34.sources.json),
[La Granja](models/skyline/granja.sources.json) and
[Saloon](models/skyline/saloon.sources.json).

[Two Wikimedia Commons views](models/skyline/basilica.md#two-views-of-the-façade)
by Carmen Miranda S. (CC BY-SA 3.0) and MrJaca26 (CC BY 4.0) informed
the church façade. Their individual revision links, dates, hashes and
licence notices are in the Don Bosco register. No photo pixels were used.
[Mapillary](MAPILLARY.md#basílica-don-bosco-and-avenida-central)
provided candidate metadata only. See the [terrain calculation](TERRAIN.md#checkpoint-46)
and [credits](models/skyline/basilica.md#credits).

## Checkpoint 47

[Six buildings along Avenida Balboa and Calles 42–43](AVENIDAS.md#avenida-balboa-and-calles-4243--checkpoint-47)
use the [pinned OSM extract](#cleared-geographic-inputs). Reproduce the
[19-way audit](models/skyline/balboatowers-audit.json) with
`python3 scripts/check_balboatowers.py --pbf .cache/panama-latest.osm.pbf`
in the OSM environment. Each scene has its own versioned records.

For [Torre BAC](models/skyline/bac.sources.json) and [P.H. Bella Vista](models/skyline/vista42.sources.json),
edward's 27 August 2025 Mapillary frames on Wikimedia Commons are
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
All six originals matched the pinned file hashes. Street observations
informed the canopy and colour studies. The Calle 42 match remains
tentative. The camera coordinates provide no surveyed elevation or
upper-floor detail. No image, texture or tracing ships with these scenes.
A 2009 church view near Calle 43 was excluded as evidence of its towers.

Original architectural details, generators, approach geometry and tests
contributed by Rolilink use [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
The map database, photographic references and terrain retain their own terms.

## Checkpoint 48

The [eastern Avenida Balboa audit](models/skyline/balboaeste-audit.json)
records twelve outlines and two building parts. Reproduce it with
`python3 scripts/check_balboatowers.py --block balboaeste --pbf .cache/panama-latest.osm.pbf`.
Five heights come from OSM. Seven are estimates. The new [BICSA](models/skyline/bicsa68.md)
model uses only the pinned extract and original detail. The older
procedural geometry stays frozen. Its historical measurements and
photographs did not enter the new model.

The [Le Méridien](models/skyline/meridien.sources.json),
[Vista Marina](models/skyline/vistamarina.sources.json),
[Contraloría](models/skyline/contraloria.sources.json) and
[Davivienda](models/skyline/davivienda.sources.json) registers identify
the specific 27 August 2025 street frames by edward from Mapillary via
Wikimedia Commons. The originals matched the recorded hashes.
Credit the photographer and retain [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
for photographic adaptations. Only general observations inform the
original geometry. No files, textures or tracings are distributed.

Map data © OpenStreetMap contributors, ODbL 1.0. Retain attribution
and share derivative databases or qualifying changes under ODbL.
Original model details, code and tests contributed by Rolilink use
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
Terrain and imagery retain their existing terms.

## Centro · checkpoint 49

The [coverage report](CENTRO.md) and [version ledger](models/centro.json)
cover 18 on-demand tiles generated in Blender from the pinned 26 December
2026 Panama extract. Map data © OpenStreetMap contributors under
[ODbL 1.0](https://www.openstreetmap.org/copyright). The inventory records
the exact extract digest, boundary IDs, feature versions, part ownership
and assumptions. Retain attribution and share public database adaptations
or qualifying changes under ODbL. No external photographs, textures or
held model files were used in this layer. The adjusted [Copernicus grid](TERRAIN.md)
supplies the foundation samples. Original code and design details by
Rolilink use [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).

## Checkpoint 50

The [façade revisions](AVENIDAS.md#façade-relief--checkpoint-50) use the
same registered outlines, terrain and observations as checkpoints [47](#checkpoint-47)
and [48](#checkpoint-48). No imagery is embedded. The particular street
views by [edward](https://www.mapillary.com/app/user/edward) on Mapillary
via Wikimedia Commons, 27 August 2025, retain their
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) credits.
See each model’s source file for the applicable views, original links
and versions. The upper floors, hidden faces, interior offsets and exact
dimensions are interpretations. No additional height or entrance tags
were inferred from a photograph.

Map data © OpenStreetMap contributors under [ODbL 1.0](https://www.openstreetmap.org/copyright).
Preserve attribution and share public database adaptations under ODbL.
The original geometry details, code, guide and tests contributed by Rolilink
use [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
Terrain and all third-party material retain their terms.

## Checkpoint 51

The [BICSA register](models/skyline/bicsa68.sources.json) pins three
hash-verified skyline views by Dronepicr (CC BY 3.0), RB Photo (CC BY 2.0)
and Makelelecba (CC BY-SA 4.0). Internal crops informed the relative
silhouette and bronze glazing. No photo or tracing ships. The old asset
remains frozen. Partial heights and wing assignments are estimates.

[Hilton Panama](https://www.openstreetmap.org/node/8243944690/history/5)
falls inside [this outline](https://www.openstreetmap.org/way/1221217345/history/2).
No floor count is inferred. Its 39.7 m contextual podium is illustrative.
Resident feedback informs the non-through frontage and shared arches at
[Princesa and Condesa](https://www.openstreetmap.org/way/146804082/history/4).
The screens represent reported access, with estimated positions and sizes.
This is a visual model, not pedestrian routing information. The street
and outline records are unaltered. Map data © OpenStreetMap contributors,
[ODbL 1.0](https://www.openstreetmap.org/copyright). Preserve attribution
and share database adaptations on those terms. Original details by
Rolilink use [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).

## Cinta Costera harbors

[The harbor plan](models/skyline/cinta_water.plan.json) contains a projected
selection of the 26 December 2026 Geofabrik Panama extract. Plans and
footprints © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Preserve attribution
and provide public derivative databases on those terms. The modified
Copernicus grade is the same as for the [west park](#checkpoint-25).

[Club de Yates y Pesca](models/skyline/clubdeyates.sources.json) and
[Puerto Fiscal and Mercado de Mariscos](models/skyline/puertofiscal.sources.json)
list the OSM feature versions, photo creators, Commons revisions, checksums,
terms and use. Images informed the design. No photographs are embedded in
the meshes. The public source gallery links to the credited Commons files.
The interior and exterior evidence for the market roof differs from its
flat roof tag. See [the modeled interpretation](models/skyline/puertofiscal.md).
Boat placement and tide are illustrative. Original modeling by Rolilink
uses [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).

## Eastern Cinta Costera park

The [park plan](models/skyline/cinta_east.plan.json) selects 168 OSM nodes
and ways from the pinned 26 December Panama snapshot. Map data ©
[OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Provide public
derivative databases under those terms. The [park guide](models/skyline/cinta_east.md)
links four registers with the exact feature versions and the creators, hashes,
revision URLs, terms and observations for each open photo. Mapillary frames
by edward via Commons use CC BY-SA 4.0. Photos informed the design and are
linked in the contributor gallery. No image is embedded in a mesh.

See [the Calidonia grade](#checkpoint-25) for the modified Copernicus
surface. Vehicle positions, planting infill, seating, jet shapes and bridge
profiles are illustrative. Original additions by Rolilink use
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).

## Balboa street buildings

[Street inventory and method](STREETS.md) · [Marbella block](evidence/streets/marbella.json)

The derived outlines and tags use the [same pinned OSM extract](CENTRO.md) as
the district layer. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0. The [street ledger](models/streets.json) identifies every way or
relation version and the [terrain guide](TERRAIN.md) gives the elevation terms.
Mapillary views by edward and a panorama by Omar David Sandoval Sida,
all via Wikimedia Commons under CC BY-SA 4.0, inform the Marbella frontage. The block file records the original key, Commons revision,
exact file hash, creator, license, observed feature and changes for each image.
The photographs remain with the source. Only independently authored geometry
is shown in the 3D tiles.

## Marbella tower courts

[Bayfront and Grandbay](models/skyline/bayfront.md) use two OSM outlines and names from the pinned extract. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The tower heights and levels are estimates. Twelve views by edward from Mapillary and one panorama by Omar David Sandoval Sida via Wikimedia Commons are licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The [Bayfront](models/skyline/bayfront.sources.json) and [Grandbay](models/skyline/grandbay.sources.json) records identify the exact revisions and observations. See [terrain sources](TERRAIN.md) for the ground surface. The geometry uses no photographic textures.

## Edificio La Abeja

[OSM w913235074 v2](https://www.openstreetmap.org/way/913235074/history/2) supplies the stepped outline, hospital use and five recorded levels. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0, from the pinned extract. [Nine Mapillary frames](evidence/streets/abeja.json) by edward via Wikimedia Commons, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), inform the glass, column treatment, fence, planted approach and west arch. The record pins each capture and exact file version. The scene uses original geometry and colors, with no embedded photographs, text or logos. See [terrain sources](TERRAIN.md).

## Avenida Central bank

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The pinned [way 385160877 v8](https://www.openstreetmap.org/way/385160877/history/8) supplies the outline, five levels and red roof color. [Two historical photographs](evidence/streets/bancocentral.json) show the rounded frontage, masonry piers, canopy and projecting eave. RicardoAndres39 photographed the branch in 2015 ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)). Sandra Cohen-Rose and Colin Rose photographed the oblique view in 2009 ([CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/)). Both records come from Wikimedia Commons. The color image informs material choices. The sepia image helps place the openings. The [model](scripts/street_bank.py) includes no photographs, text or logos. See [terrain sources](TERRAIN.md).

## Santa Ana commercial rows

The [11 building records](evidence/streets/santaanacentral.json) cite four neighborhood photos via Wikimedia Commons. The district view is by 123Hollic. Two Avenida Central views are by Mónica J. Mora. The Plaza 5 de Mayo view is by CuentaPty507. All four are [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Each entry links the original revision and records the creator, file checksums, license and intended use. The viewer labels these as **Area photos**. They establish street character and roof scale.

The same register links 37 distinct Mapillary photographs by jorge12, kaart_1, kaart_2, kaart_4, kaartcam and edward. Each entry identifies the applicable façades, creator, original capture, date, digest, viewing method and observation. [Mapillary terms](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The photographs are linked by building in the contributor map. The 2026 images guide the colors of the narrow gallery, Textura and Pantera. Older views help resolve the depth of the balconies, shutters, curved corner and arched openings. Scaffolding, vehicles and market stalls obscure some fronts. The Vendela courtyard building and the five-level neighbor of Textura have only shared area references.

OSM supplies the footprints, parts, floor counts and Kodak roof tags. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The height convention, gable pitch and ridge, door and balcony positions, materials without a mapped color and all other relief are estimates. The lower part of Kodak extends to the adjoining wall at a seam smaller than 5.5 cm in the projected data. No photograph is embedded in a mesh.

## Santa Ana east

[Three registered area photos](evidence/streets/santaanaeste.json) from Wikimedia Commons provide district context for Las Gemelas 1 and Costa Sur. 123Hollic, Mónica J. Mora and CuentaPty507 licensed their photos under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Each entry links the specific file revision, credit, license and checksum. These establish district scale. The same register links 15 individual Mapillary captures by kaart_1, kaart_2, kaart_4 and kaartcam, including one shared distant view. Each capture has a public URL, photographer, capture time, reviewed rendition digest and a list of the applicable buildings. [Mapillary image terms](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). No image is embedded.

- Compare the [older street approach](https://www.mapillary.com/app/?pKey=848897709031602) with the [podium of Las Gemelas 1](https://www.mapillary.com/app/?pKey=310173838194274). They show the projecting courses and grille under the apartment wing. Some views through the market shelter are weather-obscured. The shelter is a separate footprint.
- On [Costa Sur](https://www.mapillary.com/app/?pKey=763315222287556), red fins project in front of gray window bands. The [corner](https://www.mapillary.com/app/?pKey=3518950545020742) shows the shorter end above the shuttered shop and the return along the highway.

The two parents and their parts come from © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Mapped levels set the step heights at an estimated 3.2 m per level. The lower wing of Costa Sur meets both outside edges within 5 cm of the projected vertices. Thresholds follow the adjusted Copernicus terrain described above. The curb height, entry locations, relief and finishes are estimates.

## PH Bahia Balboa

[Way 918964589, version 3](https://www.openstreetmap.org/way/918964589/history/3) supplies the outline and name. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The [plan](models/skyline/bahiabalboa.plan.json) records the extract digest, Copernicus inputs, terrain range, design estimates and camera-facing profile. The site has no verified height or level count.

[Twelve street captures](models/skyline/bahiabalboa.sources.json) by edward via Mapillary and Wikimedia Commons, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), support a visual estimate. Each record links its exact file revision and records the original key, creator, license, checksums and visual observations. The tower contains no photo textures or advertising artwork. [Comparison method](models/skyline/bahiabalboa.md).

## Western Calle 50

[The photo register](evidence/streets/callecincuentaoeste.json) links 35 distinct Mapillary captures by kaart_1 and kaart_4 (CC BY-SA 4.0) to seven buildings. The observations cover the shop crest, balcony pattern, screened entrance, arches and roof steps. Four Wikimedia Commons photos supply area context. The two-wing property w383639824 remains obscured. Each record identifies the creator, license, source, reviewed image digest and applicable sites. No source pixels are bundled.

- Ayaita and James Castle via Wikimedia Commons, CC BY-SA 3.0.
- AnyGang via Wikimedia Commons, CC0 1.0.
- Christian Córdova via Wikimedia Commons, CC BY 2.0.

Mapped roof form, color, levels and building parts use the project OpenStreetMap extract. No image has been applied to the mesh.

## Central Calle 50

[The photo register](evidence/streets/callecincuentacentro.json) includes 40 distinct Mapillary captures by kaart_1, kaart_2 and kaart_4 (CC BY-SA 4.0) for the seven commercial buildings. Three Wikimedia Commons photographs provide street context. Compare the bank’s main elevation with the fins over the side driveway, and the two gables of Grupo Tova with its smaller entrance canopy. Each record lists the source, author, license, image digest, observations and applicable properties. The project distributes no Mapillary image files.

James Castle via Wikimedia Commons, CC BY-SA 3.0. AnyGang via Wikimedia Commons, CC0 1.0. Christian Córdova via Wikimedia Commons, CC BY 2.0. Floor counts and the stepped plan are from the OpenStreetMap extract.

## East of Obarrio

[The source register](evidence/streets/callecincuentafrontenac.json) links four Wikimedia Commons area photographs and 18 direct views by kaart_1, kaart_2, kaart_4 and kaart5 via Mapillary (CC BY-SA 4.0). Six distinct captures per building show the stepped glass, the separate groups of red fins and the white west galleries. A side street reveals the shaded terrace and lower roof. The tree-screened entrance remains an estimate and the church name is unknown. The images are linked by source, license, creator, observations and reviewed file digest.

- Lucas Martínez Farra… and James Castle via Wikimedia Commons, CC BY-SA 3.0.
- LittleT889 via Wikimedia Commons, CC BY-SA 4.0.
- AnyGang via Wikimedia Commons, CC0 1.0.

OpenStreetMap records the church on [way 1286594653](https://www.openstreetmap.org/way/1286594653) and the name of the nearby grounds separately.

## Eastern Calle 50

The [district and street images](evidence/streets/callecincuentaeste.json) show different types of fronts in Panama City. Use them for context only. The mapped building uses, parcel shapes and floor counts come from OpenStreetMap. Office fins and the residential bays are estimates.

Ayaita, Lucas Martínez Farra… and James Castle via Wikimedia Commons, CC BY-SA 3.0. AnyGang via Wikimedia Commons, CC0 1.0. See the source record for the image-to-site assignments, review history, version links and terms.

## Punta Paitilla

[Four licensed views of Punta Paitilla](evidence/streets/paitillapunta.json) provide context for its shoreline, apartment blocks and balcony shadows. None establishes individual entrances or exact wall dimensions. OpenStreetMap supplies the floor counts and outlines.

Mariordo (Mario Roberto Duran Ortiz), three photographs via Wikimedia Commons, CC BY-SA 3.0. Guillaume Baviere from Uppsala, Sweden, one photograph via Wikimedia Commons, CC BY-SA 2.0. The register keeps the creator names and original version links for each file.

## Ocean Reef

[The two registered views](evidence/streets/oceanveintisiete.json) provide island and coastal context. Ruud Kuijer’s photograph of the Ocean Reef roundabout is available via Wikimedia Commons under CC BY-SA 4.0. The city panorama is by Lucas Martínez Farra… via Wikimedia Commons under CC BY-SA 3.0. The model contains no image textures or copy of the sculpture.

OpenStreetMap supplies the island outlines and the name, five levels and separate footprint of P.H. Ocean 27. Its external detailing is approximate.

## BICSA bank frontage on Avenida Balboa

[Source file and image revisions](models/skyline/bicsa68.sources.json) · [Observation notes](models/skyline/bicsa68.md)

Street observations © edward via Mapillary and Wikimedia Commons, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Skyline observations © Dronepicr [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/), RB Photo [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) and Makelelecba [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) via Wikimedia Commons. The street sequence covers the westbound approach through the junction to the Hilton. Only visual observations guided the reconstruction. No photographs, text or textures were copied into the model. The 68 levels and the site boundary are credited to [OpenStreetMap contributors](https://www.openstreetmap.org/way/387006639/history/5) under ODbL 1.0.

## Hilton Panama · Entrance at the Balboa waterfront

[Source register](models/frontages/hilton.sources.json) · [Original block](https://github.com/Rolilink/open-pty/pull/62) · [Current study](models/frontages/hilton.json)

The [hotel point](https://www.openstreetmap.org/node/8243944690) and [version 2 outline](https://www.openstreetmap.org/way/1221217345/history/2) come from the pinned extract © OpenStreetMap contributors, ODbL 1.0. Four street photographs by edward from Mapillary via Wikimedia Commons carry [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The bay view by Dronepicr via Wikimedia Commons carries [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Source revisions, terms and the observations used for each image are in the register. The model contains no photo textures, advertising or lettering. Only the podium’s frontage was studied.

## Decapolis and the elevated crossing

The [plan](models/skyline/decapolis.plan.json) records the Decapolis Hotel (way 366748213 v3), the adjoining pedestrian bridge (way 1316005333 v2), the pinned Panama extract and the adjusted Copernicus surface. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The [model notes](models/skyline/decapolis.md) distinguish the mapped outlines from estimated vertical dimensions and the separate street frontage.

The [image register](models/skyline/decapolis.sources.json) records eight individual direct captures by kaart_2, kaart_4 and kaartcam. Each was matched to the creator and UTC date in Mapillary, reviewed at the relevant bearing and checked against [Mapillary’s image notice](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data) and its [CC BY-SA 4.0 link](https://creativecommons.org/licenses/by-sa/4.0/). SHA-256 identifies the reviewed rendition, which can change if the provider regenerates a preview. Link to the stable capture and creator profile. No pixels are included in the model, gallery or repository. Apply attribution, change notices and share-alike to any adapted imagery. The older evidence holds still apply.

## Golden Tower

[Way 385314605 v4](https://www.openstreetmap.org/way/385314605/history/4) records the Via Italia hotel outline. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The [plan](models/skyline/goldentower.plan.json) includes the pinned extract and adjusted Copernicus ground samples.

The [eight individually verified Mapillary views](models/skyline/goldentower.sources.json) by kaart_1 and kaart_4 show the entrance name, shaped bronze cladding, slotted courses, piers and canopy. [Image terms](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data) link to [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The records identify the reviewed renditions, photographers, public capture links, dates and observations. No pixels, logo or billboard graphics are reproduced. [Dimensions and limitations](models/skyline/goldentower.md).

## Plaza Paitilla and the northern building

[Plaza Paitilla](models/skyline/plazapaitilla.md) follows [way 387015498 v1](https://www.openstreetmap.org/way/387015498/history/1) and [way 919360748 v2](https://www.openstreetmap.org/way/919360748/history/2). The [separate glass building](models/skyline/paitillanorte.md) uses [way 919360747 v1](https://www.openstreetmap.org/way/919360747/history/1). Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The respective plans retain the extract checksum and adjusted Copernicus ground samples. Building heights, upper uses, floor counts, entrances and the apparent continuity of the shop frontage are estimates.

[Thirteen street views of the plaza](models/skyline/plazapaitilla.sources.json) and [six of the blue building](models/skyline/paitillanorte.sources.json) share two captures, for 17 distinct Mapillary views by kaart_1, kaart_4 and kaart5. Each entry records its public photo link, author, capture date, rendition digest and observation. [Mapillary terms](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). No source imagery or advertising artwork is embedded in the model.

## F&F Tower

[Way 383703904 v9](https://www.openstreetmap.org/way/383703904/history/9) supplies the name, 243 m height, 52 levels and footprint. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [plan](models/skyline/ffbella.plan.json) includes the pinned Geofabrik extract and the Copernicus GLO-30 grid, credits, disclaimer and terrain samples.

[Eleven Mapillary captures](models/skyline/ffbella.md#photographs) by kaart_1, kaart_2 and kaart_4 ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) show the lower walls, drive and rotating levels. Two Wikimedia Commons images by James Castle ([CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)) show the profile and projecting slabs. [Version and attribution records](models/skyline/ffbella.sources.json) identify each view. The new Blender geometry contains no photographs. The shaft width, floor grouping, rotations, tip, slab and recess depths are estimates.

## MultiBank 50

The [OSM plan and level count](https://www.openstreetmap.org/way/1319998977/history/1) come from © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Six direct photographs by kaart_1, kaart_2 and kaart5 via Mapillary are available under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Compare the [open frame](https://www.mapillary.com/app/?pKey=437849605234872), [underside of the projecting beam](https://www.mapillary.com/app/?pKey=900531254908845) and [west wall above the drive](https://www.mapillary.com/app/?pKey=381150964879304).

The [register](evidence/streets/callecincuentaeste.json) links each photograph, its author, observation and reviewed digest to the footprint. Commons photographs provide street context. No logos, advertising or photographic surfaces appear in the mesh. [Model notes](STREETS.md#edificio-multibank-50) describe the estimates.

## Plaza de Francia and Las Bóvedas

Ten scenes cover the bastion, the plaza and the buildings around it. Positions and outlines come from the [Geofabrik extract of 26 December 2026](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf), with the [obelisk](https://www.openstreetmap.org/node/5718119322/history/5) as their common origin. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The [plan](models/casco/bovedas.plan.json) keeps the mapped shapes apart from the estimates.

95 Wikimedia Commons photographs informed the shapes, colours, counts and estimated heights: 60 under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), 16 under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), 6 under [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/), 6 under [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/), 5 under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) and 2 under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). One register per scene names every author, version, digest and observation: [obelisk and pedestals](models/casco/plazafrancia.sources.json) · [arcade and grand stair](models/casco/bovedas.sources.json) · [sea walls and rocks](models/casco/murallafrancia.sources.json) · [front of the vaults](models/casco/bovedasfrente.sources.json) · [trees and lamps](models/casco/arbolesfrancia.sources.json) · [plaza and garden](models/casco/jardinfrancia.sources.json) · [Paseo Esteban Huertas](models/casco/paseohuertas.sources.json) · [former Palace of Justice](models/casco/palaciojusticia.sources.json) · [French Embassy](models/casco/embajadafrancia.sources.json) · [two houses to the north](models/casco/casasfrancia.sources.json).

No photograph, texture, lettering, portrait or sculpture is in the models. Busts, statues, plaques and signs are plain. The [model notes](models/casco/bovedas.md) explain why the obelisk stands 4.4 m from its mapped point and how the heights were estimated.

## Neighborhood blocks in Calidonia and Bella Vista

The [quick pass](BLOCKS.md) covers 705 additional outlines with three to five tagged levels and 666 outlines with estimated type heights. [The ledger](models/blocks/centro.json) identifies the 26 December 2026 Panama extract, its digest, boundary relations and object versions. Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Terrain uses the existing [pinned grade](TERRAIN.md).

The [seven credited photographs](evidence/blocks/centro.json) by kaart_2, edward, kaartcam and kaart_4 include two checked revisions on Wikimedia Commons and five direct Mapillary captures. They are [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) under the [Mapillary image terms](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data). Only factual observations of five fronts informed the new geometry. No photo pixels, sign designs or textures were copied.

## San Francisco district studies

The [San Francisco coverage table and rebuild steps](BLOCKS.md#san-francisco) describe 2,144 additional outlines from the 26 December 2026 [Panama PBF](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf). The SHA-256, district boundary, element versions, height basis and tile digests are in [the ledger](models/blocks/francisco.json). Projected coordinates, outlines, building parts and derived geographic data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The documented Copernicus ground estimates and notices in [TERRAIN.md](TERRAIN.md) still apply.

The [observation register](evidence/blocks/francisco.json) credits 48 specific Mapillary captures under CC BY-SA 4.0 and one historical Commons skyline by flam3boy under CC BY-SA 3.0. The latter establishes area context only. Exact subjects, creators, dates, camera coordinates, digests, terms and limits appear alongside the observations. The [individual library](models/studies/francisco.sources.json) repeats the applicable credits for reuse. Photographs served only as visual evidence. This project contains no photograph pixels or extracted textures. Retain each original credit and apply its share-alike terms to any image adaptation.
