# Two houses north of Plaza de Francia · H3

The white house with the iron balcony and the cream house with its stepped
gable and look-out tower. They close the north side of the plaza and replace
the generic blocks w301268961 and w301268629. See [Las Bóvedas](bovedas.md) for
the plan they share with their neighbours.

| | |
| --- | --- |
| Origin | 8.9504713, -79.5320616 |
| Height | 19.91 m, estimated |
| Triangles, far / middle / near | 1,713 / 10,882 / 57,666 |
| Views | `#street-casasfrancia` |

## What comes from the map

| Feature | OSM | Use |
| --- | --- | --- |
| House at the north-west corner of the plaza | [w301268961 v2](https://www.openstreetmap.org/way/301268961/history/2) | Replaced the generic block. Used the outline and two tagged levels. Heights and openings are estimates. |
| House on the north side of the plaza | [w301268629 v2](https://www.openstreetmap.org/way/301268629/history/2) | Replaced the generic block. Used the outline and three tagged levels. Heights and openings are estimates. |
| House behind them on Calle 2da Oeste | [w301268927 v2](https://www.openstreetmap.org/way/301268927/history/2) | Replaced the generic block with a plain front and roof. Used the outline. |
| Monumento al Canal de Panamá | [n5718119322 v5](https://www.openstreetmap.org/node/5718119322/history/5) | Used the mapped point as the common origin of the scenes around the plaza. |

## What is estimated

- **State.** The fronts follow a photo of 2018, with details from 2013 to 2024.
- **Heights.** Two and three floors are tagged. Eaves, ridge and tower are read
  from cameras solved on the palace and the embassy, within about 5 per cent.
- **Place.** The fronts stand 0.9 m north of the mapped line. The two sets of
  photos disagree by 2 to 3 m on the west corner. The model lies between.
- **Hidden parts.** No photo shows the backs, the roof terrace or the lower
  part of the east side.
- **Plain signs.** The medallion on the gable is blank.

## Photos

| Photo | Author | Terms | Used for |
| --- | --- | --- | --- |
| [Cidade do panamá 20182](https://commons.wikimedia.org/w/index.php?title=File:Cidade_do_panam%C3%A1_20182.jpg&oldid=1125442714) | Pedu0303, 2018 | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | Observed the state in 2018. Both fronts, their heights, shutters, blinds, roofs and dormers. |
| [PLAZA DE FRANCIA PANORAMICA](https://commons.wikimedia.org/w/index.php?title=File:PLAZA_DE_FRANCIA_PANORAMICA.jpg&oldid=1248386585) | Guisepitt, 2015 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | Observed the gable, tower, canopy, plants and ground floor of the east house in 2015. |
| [Embajada de Francia en Panamá](https://commons.wikimedia.org/w/index.php?title=File:Embajada_de_Francia_en_Panam%C3%A1.jpg&oldid=1076787077) | dave massie, 2024 | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | Observed the west corner, side wall, brackets, ironwork, a lamp post and the kerb in 2024. |
| [Panama 2017-03-10 (33479604502)](https://commons.wikimedia.org/w/index.php?title=File:Panama_2017-03-10_%2833479604502%29.jpg&oldid=991496745) | Guillaume Baviere from Uppsala, Sweden, 2017 | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) | Observed the right part of the west house and its gable in 2017. |
| [Inac](https://commons.wikimedia.org/w/index.php?title=File:Inac.jpg&oldid=1225644951) | Luis8ortega, 2013 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Observed the tower and the canopy. |
| [Casa del Soldado de la Independencia .](https://commons.wikimedia.org/w/index.php?title=File:Casa_del_Soldado_de_la_Independencia_..jpg&oldid=1261845493) | Joseph vasquez alen, 2013 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Observed the eave and balcony on the east side. |

The [source register](casasfrancia.sources.json) pins each version and digest. The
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
the estimates in the plan, the shapes in `casasfrancia.blend` and `casasfrancia.glb` and this
note. The setup and export code comes from the project. Positions and outlines
from OpenStreetMap stay under ODbL 1.0. The photos keep their own licences.

## Rebuild and check

```sh
.venv-blender/bin/python -B models/casco/casasfrancia.py
.venv-blender/bin/python -B scripts/check_blender.py casasfrancia
.venv-blender/bin/python -B scripts/native_lod.py --only casasfrancia
node scripts/check_sources.mjs
node --test scripts/bovedas.test.js scripts/plazafrancia.test.js
```
