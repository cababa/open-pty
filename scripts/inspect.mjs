import {chromium} from 'playwright-core'
import {mkdir,readFile,access} from 'node:fs/promises'
import assert from 'node:assert/strict'
import {releaseSites as registry} from './check_sources.mjs'

const directory='.cache/inspection'
await mkdir(directory,{recursive:true})
const list=JSON.parse(await readFile('inspections.json','utf8'))
const landmarkCount=registry.length
const cards={
  'H3-bovedas':[.62,/Baluarte de Chiriquí · Muralla y rocas.*Model estimate.*w1594971373/],
  'street-bovedas':[.62,/Plaza de Francia · Plaza y jardín.*Model estimate.*r9153127/],
  'street-bovedas-detail':[.55,/Las Bóvedas · Frente.*Model estimate.*w669450977/],
  'street-escalinata':[.6,/Baluarte de Chiriquí · Arcada.*w1594967586/],
  'H3-paseohuertas':[.6,/Paseo Esteban Huertas · Pérgola.*Model estimate.*w141627731/],
  'H3-jardinfrancia':[.7,/Plaza de Francia · Plaza y jardín.*Model estimate.*r9153127/],
  'street-palaciojusticia':[.5,/Antiguo Palacio de Justicia.*Model estimate.*r17973681/],
  'street-casasfrancia':[.5,/Casas al norte de Plaza de Francia.*Model estimate.*w301268961/],
  'street-embajadafrancia':[.5,/Embajada de Francia.*Model estimate.*w301269010/],
  'H3-plazafrancia':[.58,/Plaza de Francia · Monumento al Canal.*19 m.*Model estimate.*n5718119322/],
  'street-plazafrancia':[.8,/Plaza de Francia · Monumento al Canal.*19 m.*Model estimate.*n5718119322/,.72],
  'street-plazafrancia-detail':[.71,/Plaza de Francia · Monumento al Canal.*19 m.*Model estimate.*n5718119322/,.64],
  'sky-centro-outlets':[0.5,/Megapolis Outlets.*25 m.*Model estimate.*w146640746/],
  'street-centro-outlets':[0.5,/Megapolis Outlets.*25 m.*Model estimate.*w146640746/],
  'street-centro-outlets-detail':[0.5,/Megapolis Outlets.*25 m.*Model estimate.*w146640746/],
  'sky-centro-infante':[0.5,/Hospital del Niño.*53 m.*Model estimate.*construction.*w1307997344/],
  'street-centro-infante':[0.5,/Hospital del Niño.*53 m.*Model estimate.*construction.*w1307997344/],
  'street-centro-infante-detail':[0.5,/Hospital del Niño.*53 m.*Model estimate.*construction.*w1307997344/],
  'C1-meridien':[.5,/Le Méridien Panama.*159 m.*OSM height tag.*w146803177/],
  'street-meridien':[.5,/Le Méridien Panama.*159 m.*OSM height tag.*w146803177/],
  'street-meridien-detail':[.5,/Le Méridien Panama.*159 m.*OSM height tag.*w146803177/],
  'C1-vistamarina':[.5,/Edificio Vista Marina.*159 m.*OSM height tag.*w146803176/],
  'street-vistamarina':[.5,/Edificio Vista Marina.*159 m.*OSM height tag.*w146803176/],
  'street-vistamarina-detail':[.5,/Edificio Vista Marina.*159 m.*OSM height tag.*w146803176/],
  'C1-bicsa68':[.5,/BICSA.*246 m.*Model estimate.*w387006639/],
  'street-bicsa68':[.5,/BICSA.*246 m.*Model estimate.*w387006639/],
  'street-bicsa68-detail':[.5,/BICSA.*246 m.*Model estimate.*w387006639/],
  'C1-princesa':[.5,/Princesa y Condesa del Mar.*109 m.*Model estimate.*w146804082/],
  'street-princesa':[.5,/Princesa y Condesa del Mar.*109 m.*Model estimate.*w146804082/],
  'street-princesa-detail':[.5,/Princesa y Condesa del Mar.*109 m.*Model estimate.*w146804082/],
  'C1-villamar':[.5,/PH Villa del Mar.*99 m.*Model estimate.*w386998074/],
  'street-villamar':[.5,/PH Villa del Mar.*99 m.*Model estimate.*w386998074/],
  'street-villamar-detail':[.5,/PH Villa del Mar.*99 m.*Model estimate.*w386998074/],
  'C1-contraloria':[.5,/Contraloría General de la República.*61.25 m.*OSM height tag.*w146803165/],
  'street-contraloria':[.5,/Contraloría General de la República.*61.25 m.*OSM height tag.*w146803165/],
  'street-contraloria-detail':[.5,/Contraloría General de la República.*61.25 m.*OSM height tag.*w146803165/],
  'C1-davivienda':[.5,/Torre Davivienda.*86 m.*Model estimate.*w1212917411/],
  'street-davivienda':[.5,/Torre Davivienda.*86 m.*Model estimate.*w1212917411/],
  'street-davivienda-detail':[.5,/Torre Davivienda.*86 m.*Model estimate.*w1212917411/],
  'C1-delfinesmar':[.5,/PH Los Delfines · Mar.*188 m.*Model estimate.*w146656954/],
  'street-delfinesmar':[.5,/PH Los Delfines · Mar.*188 m.*Model estimate.*w146656954/],
  'street-delfinesmar-detail':[.5,/PH Los Delfines · Mar.*188 m.*Model estimate.*w146656954/],
  'C1-gusromares':[.5,/Edificio Gusromares.*31.68 m.*OSM height tag.*w146803181/],
  'street-gusromares':[.5,/Edificio Gusromares.*31.68 m.*OSM height tag.*w146803181/],
  'street-gusromares-detail':[.5,/Edificio Gusromares.*31.68 m.*OSM height tag.*w146803181/],
  'street-yoo':[.32,/YOO Panamá.*247 m.*OSM height tag.*w387006638/],
  'street-yoo-detail':[.5,/YOO Panamá.*247 m.*OSM height tag.*w387006638/],
  'C1-waters':[.5,/PH Waters on the Bay.*232 m.*OSM height tag.*w844316664/],
  'street-waters':[.32,/PH Waters on the Bay.*232 m.*OSM height tag.*w844316664/],
  'street-waters-detail':[.5,/PH Waters on the Bay.*232 m.*OSM height tag.*w844316664/],
  'C1-delfinesnorte':[.5,/PH Los Delfines · Norte.*189 m.*Model estimate.*w1220677923/],
  'street-delfinesnorte':[.5,/PH Los Delfines · Norte.*189 m.*Model estimate.*w1220677923/],
  'street-delfinesnorte-detail':[.5,/PH Los Delfines · Norte.*189 m.*Model estimate.*w1220677923/],
  'C1-parqueurraca':[.5,/P\.H\. Parque Urracá.*30 m.*Model estimate.*w146826465/],
  'street-parqueurraca':[.5,/P\.H\. Parque Urracá.*30 m.*Model estimate.*w146826465/],
  'street-parqueurraca-detail':[.5,/P\.H\. Parque Urracá.*30 m.*Model estimate.*w146826465/],
  'C1-bac':[.5,/Torre BAC.*115 m.*Model estimate.*w146655141/],
  'street-bac':[.5,/Torre BAC.*115 m.*Model estimate.*w146655141/],
  'street-bac-detail':[.5,/Torre BAC.*115 m.*Model estimate.*w146655141/],
  'C1-rocamar':[.5,/P\.H\. Roca Mar.*83 m.*Model estimate.*w146645077/],
  'street-rocamar':[.5,/P\.H\. Roca Mar.*83 m.*Model estimate.*w146645077/],
  'street-rocamar-detail':[.5,/P\.H\. Roca Mar.*83 m.*Model estimate.*w146645077/],
  'C1-colores':[.5,/PH Colores de Bella Vista.*138 m.*Model estimate.*w1237090401/],
  'street-colores':[.5,/PH Colores de Bella Vista.*138 m.*Model estimate.*w1237090401/],
  'street-colores-detail':[.5,/PH Colores de Bella Vista.*138 m.*Model estimate.*w1237090401/],
  'C1-green43':[.5,/PH 43 Green View.*114 m.*Model estimate.*w1237114191/],
  'street-green43':[.5,/PH 43 Green View.*114 m.*Model estimate.*w1237114191/],
  'street-green43-detail':[.5,/PH 43 Green View.*114 m.*Model estimate.*w1237114191/],
  'C1-belle43':[.5,/PH Belle View.*103 m.*Model estimate.*w1237114192/],
  'street-belle43':[.5,/PH Belle View.*103 m.*Model estimate.*w1237114192/],
  'street-belle43-detail':[.5,/PH Belle View.*103 m.*Model estimate.*w1237114192/],
  'C1-vista42':[.5,/P\.H\. Bella Vista.*33 m.*Model estimate.*w146645039/],
  'street-vista42':[.5,/P\.H\. Bella Vista.*33 m.*Model estimate.*w146645039/],
  'street-vista42-detail':[.5,/P\.H\. Bella Vista.*33 m.*Model estimate.*w146645039/],
  'C1-marina':[.5,/Marina Terraces.*96 m.*Model estimate.*w146645041/],
  'street-marina':[.5,/Marina Terraces.*96 m.*Model estimate.*w146645041/],
  'C1-nuovo':[.5,/Nuovo.*112 m.*Model estimate.*w1319747677/],
  'street-nuovo':[.5,/Nuovo.*112 m.*Model estimate.*w1319747677/],
  'C1-aquazul':[.5,/Aquazul.*68 m.*Model estimate.*w146802051/],
  'street-aquazul':[.5,/Aquazul.*68 m.*Model estimate.*w146802051/],
  'C1-vista':[.5,/Vista Balboa.*107 m.*Model estimate.*w386993453/],
  'street-vista':[.5,/Vista Balboa.*107 m.*Model estimate.*w386993453/],
  'C1-southbeach':[.5,/South Beach.*100 m.*Model estimate.*w386998669/],
  'street-southbeach':[.5,/South Beach.*100 m.*Model estimate.*w386998669/],
  'C1-balboabay':[.5,/Balboa Bay.*100 m.*Model estimate.*w1568601734/],
  'street-balboabay':[.5,/Balboa Bay.*100 m.*Model estimate.*w1568601734/],
  'C1-alexa':[.5,/Alexa.*56 m.*Model estimate.*w1574243699/],
  'street-alexa':[.5,/Alexa.*56 m.*Model estimate.*w1574243699/],
  'C1-bonanza':[.5,/Bonanza Plaza.*69 m.*Model estimate.*w1315833798/],
  'street-bonanza':[.5,/Bonanza Plaza.*69 m.*Model estimate.*w1315833798/],
  'C1-habana':[.5,/Torre Habana.*57 m.*Model estimate.*w1086997955/],
  'street-habana':[.5,/Torre Habana.*57 m.*Model estimate.*w1086997955/],
  'C1-tarraco':[.5,/Tarraco.*44 m.*Model estimate.*w1086997954/],
  'street-tarraco':[.5,/Tarraco.*44 m.*Model estimate.*w1086997954/],
  'C1-americana':[.5,/Escuela Americana.*24 m.*Model estimate.*w1568587192/],
  'street-americana':[.5,/Escuela Americana.*24 m.*Model estimate.*w1568587192/],
  'C1-hatillo':[.5,/Hatillo.*46 m.*Model estimate.*r17955847/],
  // The centre looks through the gap between wings. Select the podium below it.
  'street-hatillo':[.677,/Hatillo.*46 m.*Model estimate.*r17955847/],
  'C1-gorgas':[.5,/Gorgas.*20 m.*Model estimate.*w385872851/],
  'street-gorgas':[.5,/Gorgas.*20 m.*Model estimate.*w385872851/],
  'C1-latino':[.5,/Hotel Latino.*23 m.*Model estimate.*w1570975111/],
  'street-latino':[.5,/Hotel Latino.*23 m.*Model estimate.*w1570975111/],
  'C1-cristorey':[.5,/Cristo Rey.*22 m.*Model estimate.*w385872844/],
  'street-cristorey':[.5,/Cristo Rey.*22 m.*Model estimate.*w385872844/],
  'street-cristorey-detail':[.5,/Cristo Rey.*22 m.*Model estimate.*w385872844/],
  'C1-escuela':[.5,/Escuela Latinoamericana.*8 m.*Model estimate.*w385872850/],
  'street-escuela':[.5,/Escuela Latinoamericana.*8 m.*Model estimate.*w385872850/],
  'street-escuela-detail':[.5,/Escuela Latinoamericana.*8 m.*Model estimate.*w385872850/],
  'C1-referencia':[.5,/Laboratorio Central.*12 m.*Model estimate.*w385871401/],
  'street-referencia':[.5,/Laboratorio Central.*12 m.*Model estimate.*w385871401/],
  'street-referencia-detail':[.5,/Laboratorio Central.*12 m.*Model estimate.*w385871401/],
  'C1-esquina':[.5,/Edificio contiguo.*9 m.*Model estimate.*w385871402/],
  'street-esquina':[.5,/Edificio contiguo.*9 m.*Model estimate.*w385871402/],
  'street-esquina-detail':[.5,/Edificio contiguo.*9 m.*Model estimate.*w385871402/],
  'C1-mundial':[.5,/Torre Mundial.*47 m.*Model estimate.*w386567270/],
  'street-mundial':[.5,/Torre Mundial.*47 m.*Model estimate.*w386567270/],
  'street-mundial-detail':[.5,/Torre Mundial.*47 m.*Model estimate.*w386567270/],
  'C1-supreme':[.5,/Supreme Storage.*52 m.*Model estimate.*w1315833350/],
  'street-supreme':[.5,/Supreme Storage.*52 m.*Model estimate.*w1315833350/],
  'street-supreme-detail':[.5,/Supreme Storage.*52 m.*Model estimate.*w1315833350/],
  'C1-anayansi':[.5,/Condominio Anayansi.*42 m.*Model estimate.*w386998665/],
  'street-anayansi':[.5,/Condominio Anayansi.*42 m.*Model estimate.*w386998665/],
  'street-anayansi-detail':[.5,/Condominio Anayansi.*42 m.*Model estimate.*w386998665/],
  'C1-bellavista':[.5,/Bella Vista.*70 m.*Model estimate.*w382572620/],
  'street-bellavista':[.5,/Bella Vista.*70 m.*Model estimate.*w382572620/],
  'street-bellavista-detail':[.5,/Bella Vista.*70 m.*Model estimate.*w382572620/],
  'C1-carmana':[.5,/Condominio Carmana.*35 m.*Model estimate.*w1568985181/],
  'street-carmana':[.5,/Condominio Carmana.*35 m.*Model estimate.*w1568985181/],
  'street-carmana-detail':[.5,/Condominio Carmana.*35 m.*Model estimate.*w1568985181/],
  'C1-connie':[.5,/Connie.*27 m.*Model estimate.*w297689217/],
  'street-connie':[.5,/Connie.*27 m.*Model estimate.*w297689217/],
  'street-connie-detail':[.5,/Connie.*27 m.*Model estimate.*w297689217/],
  'C1-clinicabv':[.5,/Clínica Bella Vista.*19 m.*Model estimate.*w611285973/],
  'street-clinicabv':[.5,/Clínica Bella Vista.*19 m.*Model estimate.*w611285973/],
  'street-clinicabv-detail':[.5,/Clínica Bella Vista.*19 m.*Model estimate.*w611285973/],
  'C1-integral':[.5,/Centro Médico Integral.*41 m.*Model estimate.*w1569293686/],
  'street-integral':[.5,/Centro Médico Integral.*41 m.*Model estimate.*w1569293686/],
  'street-integral-detail':[.5,/Centro Médico Integral.*41 m.*Model estimate.*w1569293686/],
  'C1-nacional':[.5,/Hospital Nacional.*19 m.*Model estimate.*r18042490/],
  'street-nacional':[.5,/Hospital Nacional.*19 m.*Model estimate.*r18042490/],
  'street-nacional-detail':[.5,/Hospital Nacional.*19 m.*Model estimate.*r18042490/],
  'C1-maternidad':[.5,/Hospital Maternidad.*33 m.*Model estimate.*w146800483/],
  'street-maternidad':[.5,/Hospital Maternidad.*33 m.*Model estimate.*w146800483/],
  'street-maternidad-detail':[.5,/Hospital Maternidad.*33 m.*Model estimate.*w146800483/],
  'C1-nino':[.5,/Hospital del Niño.*19 m.*Model estimate.*w146800484/],
  'street-nino':[.5,/Hospital del Niño.*19 m.*Model estimate.*w146800484/],
  'street-nino-detail':[.5,/Hospital del Niño.*19 m.*Model estimate.*w146800484/],
  'C1-escuelapanama':[.5,/Escuela Panamá.*8 m.*Model estimate.*w146800482/],
  'street-escuelapanama':[.5,/Escuela Panamá.*8 m.*Model estimate.*w146800482/],
  'street-escuelapanama-detail':[.5,/Escuela Panamá.*8 m.*Model estimate.*w146800482/],
  'C1-innfiniti':[.5,/Hotel Innfiniti.*54 m.*Model estimate.*w1572284574/],
  'street-innfiniti':[.5,/Hotel Innfiniti.*54 m.*Model estimate.*w1572284574/],
  'street-innfiniti-detail':[.5,/Hotel Innfiniti.*54 m.*Model estimate.*w1572284574/],
  'C1-dunas':[.5,/Residencial Las Dunas.*20 m.*Model estimate.*w1572284577/],
  'street-dunas':[.5,/Residencial Las Dunas.*20 m.*Model estimate.*w1572284577/],
  'street-dunas-detail':[.5,/Residencial Las Dunas.*20 m.*Model estimate.*w1572284577/],
  'C1-cancun':[.5,/Residencial Turístico Cancún.*12 m.*Model estimate.*w1572284578/],
  'street-cancun':[.5,/Residencial Turístico Cancún.*12 m.*Model estimate.*w1572284578/],
  'street-cancun-detail':[.5,/Residencial Turístico Cancún.*12 m.*Model estimate.*w1572284578/],
  'C1-mexico':[.5,/Residencial México.*19 m.*Model estimate.*w1572284583/],
  'street-mexico':[.5,/Residencial México.*19 m.*Model estimate.*w1572284583/],
  'street-mexico-detail':[.5,/Residencial México.*19 m.*Model estimate.*w1572284583/],
  'C1-ecuadoroeste':[.5,/Avenida Ecuador.*Selected surface.*Blender landscape.*w380227014.*w384060298/],
  'street-ecuadoroeste':[.5,/Avenida Ecuador.*Selected surface.*Blender landscape.*w380227014.*w384060298/],
  'street-ecuadoroeste-detail':[.5,/Avenida Ecuador.*Selected surface.*Blender landscape.*w380227014.*w384060298/],
  'C1-basilica':[.5,/Basílica Don Bosco.*33 m.*Model estimate.*w255532408/],
  'street-basilica':[.5,/Basílica Don Bosco.*33 m.*Model estimate.*w255532408/],
  'street-basilica-detail':[.5,/Basílica Don Bosco.*33 m.*Model estimate.*w255532408/],
  'C1-central34':[.5,/Edificio Central.*20 m.*Model estimate.*w255532410/],
  'street-central34':[.5,/Edificio Central.*20 m.*Model estimate.*w255532410/],
  'street-central34-detail':[.5,/Edificio Central.*20 m.*Model estimate.*w255532410/],
  'C1-granja':[.5,/Edificio La Granja.*22 m.*Model estimate.*w255532413/],
  'street-granja':[.5,/Edificio La Granja.*22 m.*Model estimate.*w255532413/],
  'street-granja-detail':[.5,/Edificio La Granja.*22 m.*Model estimate.*w255532413/],
  'C1-saloon':[.5,/Edificio Saloon.*21 m.*Model estimate.*w698721736/],
  'street-saloon':[.5,/Edificio Saloon.*21 m.*Model estimate.*w698721736/],
  'street-saloon-detail':[.5,/Edificio Saloon.*21 m.*Model estimate.*w698721736/],
  'C1-glorieta':[.5,/Edificio circular.*Model estimate.*w1569539368/],
  'street-glorieta':[.5,/Edificio circular.*Model estimate.*w1569539368/],
  'C1-espana':[.5,/Palacio de España.*13 m.*Model estimate.*w157402115/],
  'street-espana':[.5,/Palacio de España.*13 m.*Model estimate.*w157402115/],
  'C1-gobernacion':[.5,/Palacio Dr. Belisario Porras.*15 m.*Model estimate.*w1283072522/],
  'street-gobernacion':[.5,/Palacio Dr. Belisario Porras.*15 m.*Model estimate.*w1283072522/],
  'C1-artes':[.5,/Antiguo Palacio de Arte.*16 m.*Model estimate.*w255532416/],
  'street-artes':[.5,/Antiguo Palacio de Arte.*16 m.*Model estimate.*w255532416/],
  'C1-porras':[.5,/Parque Belisario Porras.*Selected surface.*Estimated grades.*w304803492.*r18213897/],
  'street-porras':[.5,/Parque Belisario Porras.*Selected surface.*Estimated grades.*w304803492.*r18213897/],
  'C1-parqueobalboa':[.5,/Estacionamiento.*Selected surface.*Estimated grades.*w146988970.*w1224666127/],
  'street-parqueobalboa':[.5,/Estacionamiento.*Selected surface.*Estimated grades.*w146988970.*w1224666127/],
  'C1-crucebalboa':[.5,/Cruce de Calidonia.*Selected surface.*Estimated grades.*w300746748.*n3048489220/],
  'street-crucebalboa':[.5,/Cruce de Calidonia.*Selected surface.*Estimated grades.*w300746748.*n3048489220/],
  'C1-balboa32':[.5,/Edificio Balboa 32.*16 m.*Model estimate.*w1093272143/],
  'street-balboa32':[.5,/Edificio Balboa 32.*16 m.*Model estimate.*w1093272143/],
  'C1-casas32':[.5,/Dos edificios bajos.*6 m.*Model estimate.*w1093272141/],
  'street-casas32':[.5,/Dos edificios bajos.*6 m.*Model estimate.*w1093272141/],
  'C1-paseo32':[.5,/Paseo suroeste.*Selected surface.*Estimated grades.*w28878221.*w1583834304/],
  'street-paseo32':[.5,/Paseo suroeste.*Selected surface.*Estimated grades.*w28878221.*w1583834304/],
  'C1-h2o':[.5,/H2O.*106 m.*Model estimate.*r17960636/],
  'street-h2o':[.5,/H2O.*106 m.*Model estimate.*r17960636/],
  'C1-daniela':[.5,/Edificio Daniela.*13 m.*Model estimate.*w1093272146/],
  'street-daniela':[.5,/Edificio Daniela.*13 m.*Model estimate.*w1093272146/],
  'C1-paseotreinta':[.5,/Paseo Treinta.*Selected surface.*Estimated grades.*w265170931.*w380227012/],
  'street-paseotreinta':[.5,/Paseo Treinta.*Selected surface.*Estimated grades.*w265170931.*w380227012/],
  'C1-bayview':[.5,/Bay View.*93 m.*Model estimate.*w386567273/],
  'street-bayview':[.5,/Bay View.*93 m.*Model estimate.*w386567273/],
  'C1-plazapacifico':[.5,/Plaza del Pacifico.*16 m.*Model estimate.*w1383572850/],
  'street-plazapacifico':[.5,/Plaza del Pacifico.*16 m.*Model estimate.*w1383572850/],
  'C1-zonapaga':[.5,/Zona Paga del Marañón.*3 m roof.*OSM height tag.*w553563488/],
  'street-zonapaga':[.68,/Zona Paga del Marañón.*3 m roof.*OSM height tag.*w553563488/],
  'C1-officecenter':[.5,/Balboa Office Center.*128 m.*Model estimate.*w383708460/],
  'street-officecenter':[.5,/Balboa Office Center.*128 m.*Model estimate.*w383708460/],
  'C1-sands':[.5,/The Sands.*122 m.*Model estimate.*w1285239577/],
  'street-sands':[.5,/The Sands.*122 m.*Model estimate.*w1285239577/],
  'C1-balboaoeste':[.5,/Avenida Balboa.*w265170931.*w300746748/],
  'street-balboaoeste':[.5,/Avenida Balboa.*w265170931.*w300746748/],
  'C1-destiny':[.5,/Destiny Tower.*182 m.*OSM height tag.*w146688650/],
  'street-destiny':[.5,/Destiny Tower.*182 m.*OSM height tag.*w146688650/],
  'C1-boulevard':[.5,/Café Boulevard Balboa.*3 m.*Model estimate.*w384068185/],
  'street-boulevard':[.5,/Café Boulevard Balboa.*3 m.*Model estimate.*w384068185/],
  'C1-element':[.5,/Element.*118 m.*Model estimate.*w352060994/],
  'street-element':[.5,/Element.*118 m.*Model estimate.*w352060994/],
  'C1-atalaya':[.5,/Edificio Atalaya.*42 m.*Model estimate.*w352060993/],
  'street-atalaya':[.5,/Edificio Atalaya.*42 m.*Model estimate.*w352060993/],
  'C1-balboasur':[.5,/Ecuador a Calle 31 Este.*w1422723353.*w264349667/],
  'street-balboasur':[.5,/Ecuador a Calle 31 Este.*w1422723353.*w264349667/],
  'C1-ecuador':[.5,/Avenida Ecuador.*w380227014.*w384060298/],
  'street-ecuador':[.5,/Avenida Ecuador.*w380227014.*w384060298/],
  'C1-skyres':[.5,/Sky Residences.*163 m.*Model estimate.*w146701241/],
  'street-skyres':[.5,/Sky Residences.*163 m.*Model estimate.*w146701241/],
  'C1-balboapoint':[.5,/Balboa Point.*29 m.*Model estimate.*w146643247/],
  'street-balboapoint':[.5,/Balboa Point.*29 m.*Model estimate.*w146643247/],
  'street-yacht':[.5,/Yacht Club.*196 m.*OSM height tag.*w146641906/],
  'C1-torremar':[.5,/Edificio Torre Miramar.*48 m.*Model estimate.*w386567271/],
  'street-torremar':[.5,/Edificio Torre Miramar.*48 m.*Model estimate.*w386567271/],
  'C1-ensenada':[.5,/La Ensenada.*96 m.*Model estimate.*w146802050/],
  'street-ensenada':[.5,/La Ensenada.*96 m.*Model estimate.*w146802050/],
  'C1-acera':[.5,/Acera de Calidonia.*n12753677143/],
  'street-acera':[.5,/Acera de Calidonia.*n12753677143/],
  'C1-cintanorte':[.5,/Calidonia.*Estimated grades.*w694574408/],
  'C1-cinta-monumento':[.5,/Balboa.*Fuente Anayansi.*n6532623165/],
  'street-cinta-balboa':[.5,/Balboa.*Fuente Anayansi.*n6532623165/],
  'C1-cinta-fuente':[.5,/Fuente Anayansi.*n6532623165/],
  'C1-cintapaseo':[.5,/Paseo de la bahía.*w694574401/],
  'C1-cinta-atheyna':[.5,/Canchas del sur.*w300746718/],
  'street-cinta-atheyna':[.5,/Canchas del sur.*w300746718/],
  'C1-cinta-gazebo':[.5,/Canchas del sur.*w300746718/],
  // The portrait crop puts the visible roof above the open walkway.
  'street-cinta-gazebo':[.64,/Canchas del sur.*w300746718/,.35],
  'street-cinta-puente-sur':[.65,/Canchas del sur.*w300746718/],
  'C1-cintamirador':[.5,/Mirador del Pacífico.*n14443533404/],
  'C1-archivo':[.5,/Archivo Nacional.*16 m.*Model estimate.*w384909789/],
  'street-loteria':[.5,/Lotería Nacional.*90 m.*w157402109/],
  'street-archivo':[.5,/Archivo Nacional.*16 m.*Model estimate.*w384909789/],
  'C1-loteria':[.5,/Lotería Nacional.*90 m.*w157402109/],
  'C1-balboa':[.5,/Parque Urracá.*footbridge deck.*estimate/],
  'C1-miramar-entry':[.5,/Miramar Plaza.*176 m.*Model estimate/],
  'S3-azucar':[.5,/Mapped outline.*station roof.*w581765112/],
  'C1-yacht':[.5,/Yacht Club.*196 m.*OSM height tag/],
  'E4-pacora':[.5,/Carretera Panamericana.*Estimated road surface.*w173470530/],
  'E4-senora':[.5,/Carretera Panamericana.*Estimated road surface.*w603137820/],
  'N3-older':[.5,/Transístmica.*Estimated road surface.*w177689218/],
  'N3-pair':[.5,/Autopista Panamá.*Estimated road surface.*w299929521/],
  'S3-andes':[.5,/Mapped outline.*station roof.*w533186421/],
  'S4-lucre':[.5,/Mapped outline.*station roof.*w684868252/],
  w383703904:[.5,/F&F Tower.*243 m.*OSM height tag.*w383703904/],
  w886544488:[.5,/JW Marriott Panama.*284 m.*Mapped outline.*OSM height tag.*w886544488/],
  w140348509:[.5,/Catedral Basílica.*6.4 m.*Mapped outline.*OSM levels.*w140348509/],
  w147612377:[.5,/Puente de las Américas.*Estimated road surface.*w147612377/],
  w147612785:[.5,/Puente Centenario.*Estimated road surface.*w14761278[45]/],
  'C2-megapolis':[.5,/230 m.*Mapped outline.*OSM height tag.*w366748212/],
  'C3-dorado':[.5,/Mapped outline.*OSM levels.*w152179816/],
  'E3-dec': [.5,/Mapped outline.*station roof.*w684868238/],
  'E3-doors': [.5,/Mapped outline.*OSM levels.*r17981614/],
  // Aim at the mapped stands. The centre of either view is the field.
  'E1-stadium': [.715,/Mapped outline.*building type.*r9080390/,.60],
  'Carew-park': [.66,/Mapped outline.*OSM levels.*w179147526/,.59],
  'S1-viaduct': [.42,/Mapped outline.*station roof.*w581769337/],
  'N1-station': [.42,/Mapped outline.*station roof.*w1286623293/],
  'E2-close': [.44,/Mapped outline.*station roof.*w684874791/,.475],
  'E2-pedregal': [.42,/15 m.*OSM height tag.*w684868244/]
}
const ids=process.argv.length>2 ? process.argv.slice(2) :
  Object.keys(list).flatMap(k=>[k,k+'-1',k+'-2'])
const browser=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']})
try {
  for(const mobile of [false,true]) {
    const viewport=mobile ? {width:390,height:844}:{width:1280,height:800}
    const page=await browser.newPage({viewport,isMobile:mobile,hasTouch:mobile,reducedMotion:'reduce'})
    const errors=[]
    let checkedMenu=false
    page.on('pageerror',e=>{errors.push(e.message);console.error(e.message)})
    page.on('console',e=>{if(e.type()==='error') errors.push(e.text())})
    const base=process.env.PTY_URL || 'http://127.0.0.1:4178/'
    for(const id of ids) {
      if(await access('.cache/PAUSE').then(()=>true,()=>false)) break
      assert.match(id,/^[a-zA-Z0-9-]+$/)
      const path=directory+'/'+(mobile?'mobile':'desktop')+'-'+id+'.jpg'
      if(id.startsWith('w')) {
        if(await page.locator('#exit-drive').isVisible()) await page.click('#exit-drive')
        if(page.url()==='about:blank') {
          await page.goto(base)
          await page.waitForSelector('canvas[data-ready=true]')
        }
        await page.selectOption('#areas',id)
      } else await page.goto(base+'#'+id)
      await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))))
      await page.waitForSelector('canvas[data-ready=true]',{timeout:45000})
      assert.equal(await page.locator('canvas').evaluate(c=>c.clientWidth),viewport.width)
      const status=await page.locator('#status').textContent()
      assert.ok(status.includes(landmarkCount+' Blender scenes') && !status.includes('Explore'))
      if(!checkedMenu) {
        const values=await page.locator('#areas option').evaluateAll(opts=>opts.map(o=>o.value).filter(Boolean))
        assert.ok(values.includes('C1-cinta') && values.includes('C1-cinta-calidonia'))
        assert.deepEqual(values.filter((v,i)=>values.indexOf(v)!==i),[],'duplicate area destinations')
        for(const site of ['yacht','skyres','torremar','balboapoint','ensenada','acera','destiny','boulevard','element','atalaya','ecuador','balboasur','officecenter','sands','balboaoeste','bayview','plazapacifico','zonapaga','h2o','daniela','paseotreinta','balboa32','casas32','paseo32','parqueobalboa','crucebalboa','espana','gobernacion','artes','porras','glorieta','marina','nuovo','aquazul','vista','southbeach','balboabay','alexa','bonanza','habana','tarraco','americana','hatillo','gorgas','latino','cristorey','escuela','referencia','esquina','mundial','supreme','anayansi','bellavista','carmana','connie','clinicabv','integral','nacional','maternidad','nino','escuelapanama','innfiniti','dunas','cancun','mexico','ecuadoroeste','basilica','central34','granja','saloon','bac','rocamar','colores','green43','belle43','vista42','meridien','vistamarina','bicsa68','princesa','villamar','contraloria','davivienda','delfinesmar','gusromares','waters','delfinesnorte','parqueurraca'])
          for(const prefix of ['C1-','street-'])assert.ok(values.includes(prefix+site),prefix+site)
        for(const site of ['cristorey','escuela','referencia','esquina','mundial','supreme','anayansi','bellavista','carmana','connie','clinicabv','integral','nacional','maternidad','nino','escuelapanama','innfiniti','dunas','cancun','mexico','ecuadoroeste','basilica','central34','granja','saloon','bac','rocamar','colores','green43','belle43','vista42','meridien','vistamarina','bicsa68','princesa','villamar','contraloria','davivienda','delfinesmar','gusromares','waters','delfinesnorte','parqueurraca'])
          assert.ok(values.includes('street-'+site+'-detail'),site+' second street view')
        checkedMenu=true
      }
      if(id==='C1-cinta')assert.ok(status.startsWith('Cinta Costera · Paitilla'))
      if(id==='C1-cinta-calidonia')assert.ok(status.startsWith('Cinta Costera · Calidonia'))
      if(/^N[234](?:-|$)/.test(id)) {
        const credit=page.locator('#coverage')
        assert.ok(await credit.isVisible())
        assert.match(await credit.textContent(),/Tree cover estimated .*WorldCover 2021 and OSM/)
      }
      if(id.startsWith('drive-')) {
        assert.ok(status.startsWith('Vía Centenario'))
        const bounds=await page.locator('#drive').boundingBox()
        assert.ok(bounds.x>=0 && bounds.x+bounds.width<=viewport.width)
        assert.equal(await page.locator('#drive').evaluate(el=>el.scrollWidth<=el.clientWidth),true)
        assert.equal(await page.locator('#zoom-road').textContent(),id.includes('-wide')?'Road':'Overview')
      }
      if (id in list) assert.ok(status.startsWith(list[id].name))
      const civic=id.match(/^(?:sky|street)-centro-(infante|outlets)(?:-detail)?$/) ?? id.replace(/-detail$/,'').match(/^(?:street|C1)-(archivo|loteria|yacht|balboapoint|skyres|torremar|ensenada|acera|destiny|boulevard|element|atalaya|ecuador|balboasur|officecenter|sands|balboaoeste|bayview|plazapacifico|zonapaga|h2o|daniela|paseotreinta|balboa32|casas32|paseo32|parqueobalboa|crucebalboa|espana|gobernacion|artes|porras|glorieta|marina|nuovo|aquazul|vista|southbeach|balboabay|alexa|bonanza|habana|tarraco|americana|hatillo|gorgas|latino|cristorey|escuela|referencia|esquina|mundial|supreme|anayansi|bellavista|carmana|connie|clinicabv|integral|nacional|maternidad|nino|escuelapanama|innfiniti|dunas|cancun|mexico|ecuadoroeste|basilica|central34|granja|saloon|bac|rocamar|colores|green43|belle43|vista42|meridien|vistamarina|bicsa68|princesa|villamar|contraloria|davivienda|delfinesmar|gusromares|waters|delfinesnorte|parqueurraca|yoo|plazafrancia|jardinfrancia|palaciojusticia|embajadafrancia|casasfrancia)$/)
      const park={
        'H3-baluarte':'bovedas','H3-bovedas':'bovedas','street-escalinata':'bovedas','street-bovedas':'bovedasfrente','street-bovedas-detail':'bovedasfrente','H3-paseohuertas':'paseohuertas',
        'C1-cintanorte':'cintanorte','street-cinta-cancha':'cintanorte',
        'C1-cinta-monumento':'cintabalboa','street-cinta-balboa':'cintabalboa',
        'C1-cinta-fuente':'cintabalboa','street-cinta-fuente':'cintabalboa',
        'C1-cintapaseo':'cintapaseo','street-cinta-paseo':'cintapaseo',
        'C1-cintasur':'cintasur','C1-cinta-atheyna':'cintasur',
        'C1-cinta-gazebo':'cintasur','street-cinta-gazebo':'cintasur',
        'C1-cinta-puente-sur':'cintasur','street-cinta-puente-sur':'cintasur',
        'street-cinta-bajo-sur':'cintasur','street-cinta-atheyna':'cintasur',
        'C1-cintamirador':'cintamirador','street-cinta-mirador':'cintamirador'
      }[id]
      if((civic||park)&&id.startsWith('street-')){
        const height=Number(await page.locator('canvas').getAttribute('data-eye-above-ground'))
        // The deck camera sits 1.69 m above its mesh at 10.589 m.
        const target=id==='street-cinta-puente-sur'?12.279-3.888:2.04
        assert.ok(Math.abs(height-target)<.01,id+' camera height above estimated ground '+height)
      }
      if(civic||park) {
        const index=registry.findIndex(s=>s.id===(park??civic[1]))
        const levels=await page.locator('canvas').getAttribute('data-levels')
        assert.equal(levels.split(',')[index],'near',id+' should show the full Blender export')
        const credit=await page.locator('footer a').boundingBox()
        const bar=await page.locator('#scale').boundingBox()
        assert.ok(credit.height<=20 && bar.x+bar.width<=credit.x,id+' map credit overlaps the scale')
      }
      await page.screenshot({path,quality:86,type:'jpeg'})
      if(cards[id]) {
        const [ratio,expected,portrait=ratio]=cards[id]
        const point=[viewport.width/2,viewport.height*(mobile?portrait:ratio)]
        if(mobile) await page.touchscreen.tap(...point)
        else {
          await page.mouse.move(...point)
          await page.mouse.down()
          await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done))))
          await page.mouse.up()
        }
        await page.locator('article').waitFor({timeout:3000})
        assert.match(await page.locator('#details').textContent(),expected)
        await page.click('article button')
        console.log(id,mobile?'tap':'click','card passed')
      }
      console.log(path,status,await page.locator('canvas').getAttribute('data-stats'))
      assert.deepEqual(errors,[])
    }
    if(ids.includes('Carew-park')) {
      if(await page.locator('#exit-drive').isVisible()) await page.click('#exit-drive')
      if(mobile) for(const selector of ['#areas','#journey']) {
        const {height}=await page.locator(selector).boundingBox()
        assert.ok(height>=44,selector+' touch height '+height)
        console.log('mobile',selector,'touch height passed',height)
      }
      const options=page.locator('#areas optgroup[label="Stadiums and crossings"] option')
      assert.equal(await options.count(),15)
      await page.selectOption('#areas','Carew-park')
      await page.waitForSelector('canvas[data-ready=true]')
      assert.match(await page.locator('#status').textContent(),new RegExp('Rod Carew.*'+landmarkCount+' Blender scenes'))
      await page.selectOption('#areas','C4-estuary')
      await page.waitForSelector('canvas[data-ready=true]')
      assert.match(await page.locator('#status').textContent(),new RegExp('Río Abajo.*'+landmarkCount+' Blender scenes'))
      assert.deepEqual(errors,[])
      console.log(mobile?'mobile':'desktop','15 district options and selection passed')
    }
    if(ids.some(id=>id.startsWith('drive-'))) {
      const ready=()=>page.waitForSelector('canvas[data-ready=true]')
      await page.goto(base+'#view-12')
      await ready()
      await page.click('#journey')
      await page.click('#stops [value=city]')
      await page.click('#zoom-road')
      const scrub=await page.locator('#distance').evaluate(slider=>{
        const start=location.hash
        for(let i=1;i<=160;i++) {
          slider.value=i*100
          slider.dispatchEvent(new Event('input'))
        }
        const stable=start===location.hash
        slider.dispatchEvent(new Event('change'))
        return stable && location.hash==='#drive-16000'
      })
      assert.equal(scrub,true)
      for(const [name,km] of [['east','24.75'],['west','26.74'],['toAlfaro','25.95'],['fromAlfaro','27.10']]) {
        await page.selectOption('#direction',name)
        await page.locator('#distance').press('End')
        await ready()
        assert.equal(await page.locator('#km').textContent(),km+' / '+km+' km')
        await page.locator('#distance').press('Home')
        assert.equal(await page.locator('#km').textContent(),'0.00 / '+km+' km')
      }
      await page.click('#exit-drive')
      await page.locator('#journey').waitFor()
      assert.deepEqual(errors,[])
      console.log(mobile?'mobile':'desktop','corridor interaction checks passed')
    }
    await page.close()
  }
} finally { await browser.close() }
