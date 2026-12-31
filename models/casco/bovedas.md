# Baluarte de Chiriquí, arcade and grand stair · H3

The curved arcade behind the canal monument, the grand stair and the promenade
over the vaults. The area has ten scenes. All share the origin, levels and
seams in [bovedas.plan.json](bovedas.plan.json):

- [Obelisk and pedestals](plazafrancia.md)
- Arcade and grand stair, in this note
- [Sea walls, sentry box and rocks](murallafrancia.md)
- [Front of the vaults](bovedasfrente.md)
- [Plaza and garden](jardinfrancia.md)
- [Trees and lamps](arbolesfrancia.md)
- [Paseo Esteban Huertas](paseohuertas.md)
- [Former Palace of Justice](palaciojusticia.md)
- [French Embassy](embajadafrancia.md)
- [Two houses north of the plaza](casasfrancia.md)

| | |
| --- | --- |
| Origin | 8.9495129, -79.5319706 |
| Height | 9.59 m, estimated |
| Triangles, far / middle / near | 2,115 / 14,074 / 83,764 |
| Views | `#H3-bovedas`, `#street-escalinata`, `#H3-baluarte` |

## What comes from the map

| Feature | OSM | Use |
| --- | --- | --- |
| Monumento al Canal de Panamá | [n5718119322 v5](https://www.openstreetmap.org/node/5718119322/history/5) | Used the mapped point as the common origin of the scenes around the plaza. |
| Baluarte de Chiriquí | [w1594967586 v1](https://www.openstreetmap.org/way/1594967586/history/1) | Used the seaward edge as the foot of the bastion wall. The inner edge follows the photos, which centre the arcade on the obelisk. No height is tagged. |
| Steps from the plaza to the promenade | [w112727134 v5](https://www.openstreetmap.org/way/112727134/history/5) | Used the way for the place of the grand stair. Steps, width and direction come from photos. |
| Paseo Esteban Huertas | [w141627731 v8](https://www.openstreetmap.org/way/141627731/history/8) | Hidden in the viewer where the modeled promenade takes its place. |
| Carlos J. Finlay plaque | [n5718119323 v4](https://www.openstreetmap.org/node/5718119323/history/4) | Used the point to place a blank tablet beside the west end arch. |

## The monument group left its mapped points

The mapped obelisk and pedestals disagree with the wall around them. The wall
outline is newer (16 December 2026). Its inner edge is a ring that opens about
15 degrees farther west than the photos show from the mapped obelisk, and its
centre lies about 4 m farther north.

Three separate camera solves, for the stair, the vault front and the
promenade, each asked for the same 15 degrees. With the obelisk 4.4 m from its
node, the two ends of the arcade fall 0.2 to 1.9 m from the mapped outline, and
the garden kerb agrees with the photos within about 2 m. So the obelisk, the
pedestals, the arcade, the lamps and the stair turn and move as one group. The
palace, the embassy, the garden and the north end of the vaults stay on the map.

What does not fit after that is in the plan too:

- **Stair.** The photos show 37 steps. At their measured depth the foot lies
  about 3 m north of the mapped bend of the wall. The model keeps the steps and
  moves the bend.
- **Vault front.** The photos show seven doors on about 43 m. The map leaves
  47 m. The model keeps the doors and [widens the wall between them](bovedasfrente.md).

## What is estimated

OSM has no heights here. Thirty-five Commons photos were solved as cameras.
Counts come straight from them: nine arches, two larger end arches, seven
doors, 37 steps, twelve lamps. Lengths rest on the map, so allow about 7 per
cent. The project terrain is level, and the plaza has it at 0.

| Reading, metres above the terrain | Model |
| --- | --- |
| Brick plaza and gallery floor | 0.40 and 0.60 |
| Crown of the nine arches | 5.12 |
| Promenade | 5.85 |
| Parapet of the arcade and the vaults | 6.85 |
| Parapet to the sea | 6.65 |
| Top of the lamps | 9.59 |

- **Wear.** The coats of paint, damp and lost plaster follow the photos in
  kind and rough place. They do not copy real marks.
- **Hidden parts.** No photo shows the south face of the bastion from the
  front.
- **Plain signs.** The gallery tablets and the memorial are blank. No lettering, emblem, portrait or relief is reproduced.

## How it is built

[bovedas.py](bovedas.py) builds six of the ten scenes from one module per part:
`bovedas_arcade.py`, `bovedas_stair.py`, `bovedas_walls.py`,
`bovedas_vaults.py`, `bovedas_plaza.py`, `bovedas_trees.py` and
`bovedas_pergola.py`. The parts share four small libraries:

- `bovedas_kit.py` draws walls with real openings, cut stone, lamps and benches.
- `bovedas_flora.py` draws trees, hedges, climbers and grass.
- `bovedas_weather.py` cuts a surface into small faces and gives each the
  nearest of a few close tones, so wear is geometry and not a texture.
- `bovedas_skin.py` gives the stair and the sea walls one finish.

## Photos

| Photo | Author | Terms | Used for |
| --- | --- | --- | --- |
| [Homenage a francia](https://commons.wikimedia.org/w/index.php?title=File:Homenage_a_francia.jpg&oldid=1301722941) | Kiwanils, 2013 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Solved the camera together with two other photos, then read arch and coping heights. Observed the end arches, ring stones and plinth. |
| [La Plaza de Francia](https://commons.wikimedia.org/w/index.php?title=File:La_Plaza_de_Francia.JPG&oldid=1218629555) | Robinson Urriola, 2012 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Solved the camera together with two other photos, then read arch and coping heights and the curve of the arcade. |
| [Editatona Mujeres feministas. Panamá, marzo 30 de 2019. 07](https://commons.wikimedia.org/w/index.php?title=File:Editatona_Mujeres_feministas._Panam%C3%A1%2C_marzo_30_de_2019._07.jpg&oldid=971249453) | RandyNavarroB, 2019 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | Solved the camera together with two other photos, then read the heights of the arches, coping and lamps. Observed the bays, courses and shade of the gallery in 2019. |
| [Editatona Mujeres feministas. Panamá, marzo 30 de 2019. 06](https://commons.wikimedia.org/w/index.php?title=File:Editatona_Mujeres_feministas._Panam%C3%A1%2C_marzo_30_de_2019._06.jpg&oldid=1155579266) | RandyNavarroB, 2019 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | Observed the east pier and the wall finish in 2019. |
| [Plaza de Francia 08-078-DMHN](https://commons.wikimedia.org/w/index.php?title=File:Plaza_de_Francia_08-078-DMHN.tif&oldid=981646816) | Juan Carlos Sarli Ramírez, 2016 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | Observed the arch rings, capitals and tablet spacing. |
| [Detalle de la Plaza de Francia](https://commons.wikimedia.org/w/index.php?title=File:Detalle_de_la_Plaza_de_Francia.jpg&oldid=1247749810) | Evelyn Barrios, 2016 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | Observed the arch rings and capitals behind the monument. |
| [Los pasillos de la plaza de Francia](https://commons.wikimedia.org/w/index.php?title=File:Los_pasillos_de_la_plaza_de_Francia.jpg&oldid=1230174034) | Juana cortes, 2013 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Observed the gallery tablets, beams, scored render and depth of shade. |
| [Panorama in Plaza de Francia - Casco Viejo (Old City)](https://commons.wikimedia.org/w/index.php?title=File:Panorama_in_Plaza_de_Francia_-_Casco_Viejo_%28Old_City%29.jpg&oldid=1303832816) | Adam Jones, 2013 | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) | Observed the gallery tablets and scored render. |
| [El Gallo de la Plaza de Francia](https://commons.wikimedia.org/w/index.php?title=File:El_Gallo_de_la_Plaza_de_Francia.jpg&oldid=1247798257) | Ssaucedoc, 2016 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | Observed the gallery wall and beams. |
| [Panama 2017-03-10 (32822261033)](https://commons.wikimedia.org/w/index.php?title=File:Panama_2017-03-10_%2832822261033%29.jpg&oldid=1327100764) | Guillaume Baviere from Uppsala, Sweden, 2017 | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) | Observed the gallery and tablets in 2017. |
| [Plaza de Francia 01](https://commons.wikimedia.org/w/index.php?title=File:Plaza_de_Francia_01.JPG&oldid=1219570547) | Caropi, 2012 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Observed the promenade parapet, piers, stone benches and brick bands. |
| [Plaza de Francia -1](https://commons.wikimedia.org/w/index.php?title=File:Plaza_de_Francia_-1.JPG&oldid=1295680567) | Esthersita05, 2013 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Observed the promenade paving, parapet and lamps from the bastion. |
| [KunaPanama](https://commons.wikimedia.org/w/index.php?title=File:KunaPanama.jpg&oldid=1160162896) | Ayaita, 2011 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Observed the edge of the coping and the plants at its foot. |
| [Imponente Plaza de Francia](https://commons.wikimedia.org/w/index.php?title=File:Imponente_Plaza_de_Francia.JPG&oldid=1225644384) | Anelita Cocoa Celis, 2013 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Solved the camera. Observed the lamp ring, the stair landing and the sea face. |
| [Detalle de La Plaza de Francia](https://commons.wikimedia.org/w/index.php?title=File:Detalle_de_La_Plaza_de_Francia.jpg&oldid=1224970709) | Mabelin, 2013 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Solved the camera. Observed the lamp ring and the deck. |
| [Las Bovedas](https://commons.wikimedia.org/w/index.php?title=File:Las_Bovedas.jpg&oldid=1218656443) | Esandoval14, 2011 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Observed the north end of the deck. |
| [Muralla de las Bóvedas PTY](https://commons.wikimedia.org/w/index.php?title=File:Muralla_de_las_B%C3%B3vedas_PTY.jpg&oldid=1230510721) | David A. Nuñez Linares, 2013 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Observed the lamp ring from the plaza. |
| [Panamá - panoramio](https://commons.wikimedia.org/w/index.php?title=File:Panam%C3%A1_-_panoramio.jpg&oldid=626200107) | Octavio Cogley, 2010 | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) | Observed the outline, kerb and paving of the terrace behind the arcade. |
| [Panamá - panoramio (3)](https://commons.wikimedia.org/w/index.php?title=File:Panam%C3%A1_-_panoramio_%283%29.jpg&oldid=1190799174) | Octavio Cogley, 2010 | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) | Observed the tones and bond of the deck brick. |
| [08-078-DMHN Plaza de Francia](https://commons.wikimedia.org/w/index.php?title=File:08-078-DMHN_Plaza_de_Francia.jpg&oldid=739586365) | M.vanicatte, 2013 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Observed the brick of the terrace. |
| [Monumento historico de la plaza francia](https://commons.wikimedia.org/w/index.php?title=File:Monumento_historico_de_la_plaza_francia.jpg&oldid=1230469838) | Betsali653, 2013 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Solved the camera. Observed the benches, edge course and end of the terrace. |
| [Casco Viejo, Panama - Flickr - Johams Leguisamo](https://commons.wikimedia.org/w/index.php?title=File:Casco_Viejo%2C_Panama_-_Flickr_-_Johams_Leguisamo.jpg&oldid=1216980268) | Johams Leguisamo from Panama, 2008 | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | Solved the camera. Observed the deck benches and brick. |
| [Muralla de la Plaza de Francia](https://commons.wikimedia.org/w/index.php?title=File:Muralla_de_la_Plaza_de_Francia.jpg&oldid=1234392571) | Luis J. Juarèz Ford, 2013 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Solved the camera. Observed the deck and its lamps. |
| [Monumento de la plaza francia](https://commons.wikimedia.org/w/index.php?title=File:Monumento_de_la_plaza_francia.jpg&oldid=1230468529) | Betsali653, 2013 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Observed the terrace edge and benches. |
| [Plaza de Francia..-](https://commons.wikimedia.org/w/index.php?title=File:Plaza_de_Francia..-.jpg&oldid=1231344073) | Joseph vasquez alen, 2013 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Counted the steps of the grand stair. Observed the landing blocks, lamps, ball post, riser colours and curved lower flight. |
| [P DE FRANCIA 2](https://commons.wikimedia.org/w/index.php?title=File:P_DE_FRANCIA_2.jpg&oldid=1219343735) | ADelBarrioB, 2006 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Observed the step shape, piers and riser colours. |
| [Escalinatas de la Plaza Francia](https://commons.wikimedia.org/w/index.php?title=File:Escalinatas_de_la_Plaza_Francia.jpg&oldid=1225165863) | Yuls03, 2013 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Counted the steps. Observed the dry colours of the treads and brick edges. |
| [Casco antiguo- Plaza Francia.](https://commons.wikimedia.org/w/index.php?title=File:Casco_antiguo-_Plaza_Francia..jpg&oldid=1224503859) | Karinacarrillo92, 2013 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Solved the camera. Observed the stepped outer parapet, the ledge and the sea face beside the stair. |
| [Concurrida Plaza de Francia](https://commons.wikimedia.org/w/index.php?title=File:Concurrida_Plaza_de_Francia.JPG&oldid=1224896538) | Linette Gonzalez, 2013 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Counted the steps and flights of the grand stair. |
| [Colores de la Plaza Francia](https://commons.wikimedia.org/w/index.php?title=File:Colores_de_la_Plaza_Francia.jpg&oldid=1217214507) | Oray27s, 2011 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Counted every step edge and saw the whole flight from the tablet side. |
| [Plaza de Francia 1](https://commons.wikimedia.org/w/index.php?title=File:Plaza_de_Francia_1.jpg&oldid=1231343712) | Jjimenez0921, 2012 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Solved the camera. Observed the leaning sea face and its colour, wide coping, drains, peeled stretch and the notch at the foot of the stair. |
| [Wikplazadefrancia](https://commons.wikimedia.org/w/index.php?title=File:Wikplazadefrancia.jpg&oldid=1119378154) | Melpanama, 2010 | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) | Solved the camera. Observed the sea face, coping and notch. |
| [Plaza de Francia..-.](https://commons.wikimedia.org/w/index.php?title=File:Plaza_de_Francia..-..jpg&oldid=1231344061) | Joseph vasquez alen, 2013 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Observed the ball post at the foot of the stair. |
| [Escaleras de la Plaza de Francia](https://commons.wikimedia.org/w/index.php?title=File:Escaleras_de_la_Plaza_de_Francia.JPG&oldid=1232551085) | Bea abramovich, 2012 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | Observed cracks, brick ends and dry treads. |
| [Plaza de Francia - Flickr - Arleen-VH](https://commons.wikimedia.org/w/index.php?title=File:Plaza_de_Francia_-_Flickr_-_Arleen-VH.jpg&oldid=1219570425) | Arleen-VH, 2011 | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | Observed the plates on the stair piers. |
| [Muralla de las Bóvedas, Baluarte de Chiriquí - Flickr - Abdelo-kun](https://commons.wikimedia.org/w/index.php?title=File:Muralla_de_las_B%C3%B3vedas%2C_Baluarte_de_Chiriqu%C3%AD_-_Flickr_-_Abdelo-kun.jpg&oldid=1219131734) | Abdiel Lezcano, 2012 | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | Observed the north end of the deck above the vaults. |

The [source register](bovedas.sources.json) pins each version and digest. The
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
the estimates in the plan, the shapes in `bovedas.blend` and `bovedas.glb` and this
note. The setup and export code comes from the project. Positions and outlines
from OpenStreetMap stay under ODbL 1.0. The photos keep their own licences.

## Rebuild and check

```sh
.venv-blender/bin/python -B models/casco/bovedas.py
.venv-blender/bin/python -B scripts/check_blender.py bovedas
.venv-blender/bin/python -B scripts/native_lod.py --only bovedas
node scripts/check_sources.mjs
node --test scripts/bovedas.test.js scripts/plazafrancia.test.js
```
