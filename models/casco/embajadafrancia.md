# Embajada de Francia · H3

The embassy on the north-west corner of the plaza: porch, balcony, clay roofs,
garden pavilion and north block. It replaces the generic block w301269010. See
[Las Bóvedas](bovedas.md) for the plan it shares with its neighbours.

| | |
| --- | --- |
| Origin | 8.9504170, -79.5324162 |
| Height | 15.59 m, estimated |
| Triangles, far / middle / near | 1,821 / 11,169 / 75,460 |
| Views | `#street-embajadafrancia` |

## What comes from the map

| Feature | OSM | Use |
| --- | --- | --- |
| Embajada de Francia | [w301269010 v12](https://www.openstreetmap.org/way/301269010/history/12) | Replaced the generic block. Used the outline and two tagged levels. Three corners moved 1.2 to 2.1 m to agree with two photos. |
| South roof | [w1384460261 v1](https://www.openstreetmap.org/way/1384460261/history/1) | Used the outline and the hipped shape. Pitch and eaves are estimates. |
| North roof | [w1384460262 v1](https://www.openstreetmap.org/way/1384460262/history/1) | Used the outline and the hipped shape. Pitch and eaves are estimates. |
| Monumento al Canal de Panamá | [n5718119322 v5](https://www.openstreetmap.org/node/5718119322/history/5) | Used the mapped point as the common origin of the scenes around the plaza. |
| Calle 1ra Oeste | [w82106817 v14](https://www.openstreetmap.org/way/82106817/history/14) | Laid brick over the mapped street beside the embassy. The tag says paving stones. The street stays on the map. |
| Calle 2da Oeste | [w45788352 v14](https://www.openstreetmap.org/way/45788352/history/14) | Laid brick over the first part of the mapped street in front of the embassy. The street stays on the map. |
| Street north of the plaza | [w604648782 v2](https://www.openstreetmap.org/way/604648782/history/2) | Laid brick over the mapped street up to the houses. The street stays on the map. |

## What is estimated

- **Outline.** Two photos, one from the plaza and one from the water, put
  three corners 1.2 to 2.1 m from the mapped outline. The model follows the
  photos there and the map elsewhere.
- **State.** Colours and front follow a photo of 2024. Its temporary banners
  are left out. The coolers and side shutters date from 2013 to 2018.
- **Hidden parts.** No photo shows the east side beyond its first two windows,
  the north-east front, the garden court or the back of the roofs.
- **Plain signs.** The plaques and the disc over the door are blank, and the
  flags are plain cloth.

## Photos

| Photo | Author | Terms | Used for |
| --- | --- | --- | --- |
| [Embajada de Francia en Panamá](https://commons.wikimedia.org/w/index.php?title=File:Embajada_de_Francia_en_Panam%C3%A1.jpg&oldid=1076787077) | dave massie, 2024 | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | Solved the camera. Observed the front in 2024. Colours, porch, windows, eaves, kerb and garden wall. Temporary banners left out. |
| [Panama 2017-03-10 (33479604502)](https://commons.wikimedia.org/w/index.php?title=File:Panama_2017-03-10_%2833479604502%29.jpg&oldid=991496745) | Guillaume Baviere from Uppsala, Sweden, 2017 | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) | Solved the camera. Observed the balcony railing, west side, pavilion eave and the sea wall along the street in 2017. |
| [Ciudad de Panamá - Panamá - 2018 0004](https://commons.wikimedia.org/w/index.php?title=File:Ciudad_de_Panam%C3%A1_-_Panam%C3%A1_-_2018_0004.jpg&oldid=1126317445) | Pedu0303, 2018 | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | Solved the camera. Observed porch depth, east corner, kerb and roof slope from above in 2018. |
| [El casco de perfil](https://commons.wikimedia.org/w/index.php?title=File:El_casco_de_perfil.jpg&oldid=1226927089) | Diego Cedeno, 2013 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Solved the camera. Observed the west and north-west fronts, the north block, its gable, the trees before it and the sea wall from the water. |
| [Cidade do panamá 20182](https://commons.wikimedia.org/w/index.php?title=File:Cidade_do_panam%C3%A1_20182.jpg&oldid=1125442714) | Pedu0303, 2018 | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | Observed the side door, its tiled canopy, the link to the pavilion and the brick before the north houses. |

The [source register](embajadafrancia.sources.json) pins each version and digest. The
photos informed observations and measurements. No photograph, texture or
traced outline is in the model. Distributed adaptations of the photos need the
same or a compatible licence.

Positions come from the [Geofabrik Panama extract of 26 December 2026](https://download.geofabrik.de/central-america/panama/panama-261226.osm.pbf).
Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Credit the map on
public works and offer qualifying changes to the data under ODbL.

## Terms for this contribution

cababa offers the original work in this scene under
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/): the generator,
the estimates in the plan, the shapes in `embajadafrancia.blend` and `embajadafrancia.glb` and this
note. The setup and export code comes from the project. Positions and outlines
from OpenStreetMap stay under ODbL 1.0. The photos keep their own licences.

## Rebuild and check

```sh
.venv-blender/bin/python -B models/casco/embajadafrancia.py
.venv-blender/bin/python -B scripts/check_blender.py embajadafrancia
.venv-blender/bin/python -B scripts/native_lod.py --only embajadafrancia
node scripts/check_sources.mjs
node --test scripts/bovedas.test.js scripts/plazafrancia.test.js
```
