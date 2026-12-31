# Plaza de Francia monument · H3

The obelisk of the Panama Canal memorial, the raised floor around it and
five pedestals. The scene adds geometry to an empty part of tile `-1_1`.
It replaces no mapped feature. The mapped obelisk is
[n5718119322 v5](https://www.openstreetmap.org/node/5718119322/history/5) at
8.9493863, −79.5320252, or X −1322.375168, Z 2279.895834 m.

**The group stands 4.4 m from that node and turns 15 degrees
anticlockwise.** The first version stood on the node. The arcade, the stair
and the vault front were then measured in photos, and each asked for the same
turn. The newer mapped wall agrees with it. The [bastion notes](bovedas.md)
give the evidence. The obelisk now stands at 8.9494252, −79.5320161, 1.0 m
east and 4.3 m north of the node.

## What comes from the map

| Feature | OSM | Use |
| --- | --- | --- |
| Monumento al Canal de Panamá | [n5718119322 v5](https://www.openstreetmap.org/node/5718119322/history/5) | Origin of the coordinates |
| Ferdinand-Marie de Lesseps | [n5718141521 v3](https://www.openstreetmap.org/node/5718141521/history/3) | Name and order of the pedestal |
| Armand Reclus | [n5718097930 v3](https://www.openstreetmap.org/node/5718097930/history/3) | Name and order of the pedestal |
| Lucien Bonaparte Wise | [n5718111327 v3](https://www.openstreetmap.org/node/5718111327/history/3) | Name and order of the pedestal |
| Pedro J. Sosa | [n5718141522 v3](https://www.openstreetmap.org/node/5718141522/history/3) | Name and order of the pedestal |
| Leon Boyer | [n5718097830 v3](https://www.openstreetmap.org/node/5718097830/history/3) | Name and order of the pedestal |
| Footway | [w696174774 v2](https://www.openstreetmap.org/way/696174774/history/2) | Hidden in the viewer. The brick of the [plaza](jardinfrancia.md) takes its place. |

The names of the people follow the OSM tags. Sosa, Lesseps and, faintly,
Boyer can also be read on the pedestals in the photos. The Commons
descriptions of the two 2013 photos name Reclus and Wyse. OSM spells the
last one Wise. The generator uses Wyse.

## What is estimated

OSM has no height for any of these features. Three Commons photos (page IDs
28271804, 21701212 and 78025839) were solved together against the mapped
points, before the group was turned. Heights and widths were then read on the faces of the stone, not on
the axis of the obelisk.

| Reading, metres above the terrain | Photos | Model |
| --- | --- | --- |
| Top of the bird | 18.75 and 18.92 | 18.85 |
| Tip of the shaft | 17.74 and 17.91 | 17.87 |
| Foot of the shaft | 4.62 to 4.68 | 4.68 |
| Top of the cornice | 4.20 to 4.30 | 4.28 |
| Half width of the shaft at its foot | 0.757 to 0.795 | 0.775 |

A fourth photo, 51953739, was solved alone from the base. It puts the joints
of the shaft at the same heights up to 9 m and the top about 0.3 m higher.
The scale rests on the map, so allow about 7 per cent, or 1.3 m on the total
height. The first version of this scene used 17.38 m from two other photos.

Small pedestals are 1.69 m high and the Lesseps one 2.59 m. The main
heights, widths and floor curves are in the [plan](plazafrancia.plan.json).
Colours and small trim are in the [generator](plazafrancia.py).

## Choices to know about

- **Pedestals stand on an even ring.** The photos put all five 9.27 to
  9.44 m from the obelisk, about 22.5 degrees apart. The mapped points are
  uneven. The plan keeps both, before the turn: `en` is the mapped point and
  `at` the one in use. The place and the turn of the group are in
  `bovedas.plan.json` under `monument`.
- **Busts, medallions and plates are plain.** Each bust is a simple bronze
  head and shoulders of the right size. The oval medallions, the four dark
  plates and the tan plate have no artwork, portrait, emblem or lettering.
  The bird is a simple cockerel.
- **Round floor.** The strip under the pedestals is a disc of radius
  10.9 m around the obelisk, 0.60 m above the terrain. The real edge runs
  about 0.9 m closer to the pedestals due north. The value matches the
  brick plaza next to it. The south edge follows the two end arches and the
  gallery floor held in `bovedas.plan.json`.
- **Levels.** The brick plaza lies at 0.40, so the kerb rises 0.20 m. The
  photos suggest about 0.08 m. The court is also at 0.40, 0.20 m below the
  strip. The photos suggest about 0.27 m.
- **Paving.** Thirty slabs fan out from the obelisk, every other one warmer
  in tone, as in 73321240 and 51953739. Cracks, damp and worn paint are
  placed by a fixed random seed and do not copy real marks.
- **No trees.** Clipped trees stood in the court in photos from 2012 to
  2016. The photos of 2017 and 2019 show none. No photo shows chains or
  posts around the monument.
- **Not included.** The arcade, the steps, the lamps, the brick plaza and
  the Finlay plaque belong to the [bastion](bovedas.md) and the
  [plaza](jardinfrancia.md).

## Photos

| Page | Photo | Author | Terms | Used for |
| --- | --- | --- | --- | --- |
| 28271804 | [Homenage a francia](https://commons.wikimedia.org/w/index.php?title=File:Homenage_a_francia.jpg&oldid=1301722941) | Kiwanils, 2013 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Heights, widths, pedestals, bird |
| 21701212 | [La Plaza de Francia](https://commons.wikimedia.org/w/index.php?title=File:La_Plaza_de_Francia.JPG&oldid=1218629555) | Robinson Urriola, 2012 | CC BY-SA 3.0 | Heights, widths, shaft marks |
| 78025839 | [Editatona, 07](https://commons.wikimedia.org/w/index.php?title=File:Editatona_Mujeres_feministas._Panam%C3%A1%2C_marzo_30_de_2019._07.jpg&oldid=971249453) | RandyNavarroB, 2019 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | Third view of the solve, state in 2019 |
| 78025833 | [Editatona, 06](https://commons.wikimedia.org/w/index.php?title=File:Editatona_Mujeres_feministas._Panam%C3%A1%2C_marzo_30_de_2019._06.jpg&oldid=1155579266) | RandyNavarroB, 2019 | CC BY-SA 4.0 | Pedestal mouldings, kerb |
| 51953739 | [Detalle de la Plaza de Francia](https://commons.wikimedia.org/w/index.php?title=File:Detalle_de_la_Plaza_de_Francia.jpg&oldid=1247749810) | Evelyn Barrios, 2016 | CC BY-SA 4.0 | Base, frieze, shaft joints, medallion |
| 73321240 | [Panama 2017-03-10](https://commons.wikimedia.org/w/index.php?title=File:Panama_2017-03-10_%2832822261033%29.jpg&oldid=1327100764) | Guillaume Baviere, 2017 | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) | South and east faces, paving |
| 28544214 | [Nuestra Plaza de Francia](https://commons.wikimedia.org/w/index.php?title=File:Nuestra_Plaza_de_Francia.JPG&oldid=1230916428) | Anelita Cocoa Celis, 2013 | CC BY-SA 3.0 | West face, floor from above |
| 51748833 | [Plaza de Francia 08-078-DMHN](https://commons.wikimedia.org/w/index.php?title=File:Plaza_de_Francia_08-078-DMHN.tif&oldid=981646816) | Juan Carlos Sarli Ramírez, 2016 | CC BY-SA 4.0 | West face, plates |

The [source register](plazafrancia.sources.json) also lists the four photos
behind the first version, by Joseph vasquez alen, Ivo Kruusamägi and Abraham
Menahem. The photos informed observations and measurements. No photograph,
texture or traced outline is in the model.

Positions come from the [Geofabrik Panama extract of 26 December 2026](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf).
Credit the map on public works and offer publicly used derivative databases
or qualifying changes under ODbL. Distributed adaptations of the photos
require the same or a compatible licence.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

## Terms for this contribution

cababa offers the original work in this scene under
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). That covers
the new code in the generator, the estimates in the plan, the shapes modeled
in `plazafrancia.blend` and `plazafrancia.glb`, this note and the test. Three
things stay outside the grant. The setup, export and check code in the
generator comes from the project's `francisco.py`. The positions and outlines taken from OpenStreetMap remain under
ODbL 1.0. The photos keep their own licences and are not included.

## Rebuild and check

```sh
.venv-blender/bin/python -B models/casco/plazafrancia.py
.venv-blender/bin/python -B scripts/check_blender.py plazafrancia
.venv-blender/bin/python -B scripts/native_lod.py --only plazafrancia
node scripts/check_sources.mjs
node --test scripts/plazafrancia.test.js scripts/east.test.js scripts/west.test.js
```

Views `#H3-plazafrancia`, `#street-plazafrancia` and
`#street-plazafrancia-detail`.
