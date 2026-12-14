#!/usr/bin/env python3
"""Country pages: /<lang>/<country>.html for 43 countries in 8 languages, plus /<lang>/countries.html.

Everything comes from data the site already has: prices, last week's prices and motorway
prices in index.html (via tools/extract_data.js), the toll tab, the tips, and the country
cards in winter-tyres.html and car-equipment.html. Netlify runs this on every deploy, so the
pages follow the weekly price update without anyone touching them. Standard library only.
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://tanksmart.eu'
LANGS = ['en', 'sl', 'hr', 'de', 'es', 'it', 'cs', 'uk']

ISO = {'Slovenia':'si','Croatia':'hr','Bosnia':'ba','Serbia':'rs','N. Macedonia':'mk','Montenegro':'me','Kosovo':'xk','Albania':'al','Austria':'at','Italy':'it','Hungary':'hu','Bulgaria':'bg','Greece':'gr','Romania':'ro','Czechia':'cz','Slovakia':'sk','Poland':'pl','Germany':'de','Switzerland':'ch','France':'fr','Netherlands':'nl','Belgium':'be','UK':'gb','Ireland':'ie','Spain':'es','Portugal':'pt','Luxembourg':'lu','Denmark':'dk','Sweden':'se','Norway':'no','Finland':'fi','Iceland':'is','Estonia':'ee','Latvia':'lv','Lithuania':'lt','Malta':'mt','San Marino':'sm','Andorra':'ad','Monaco':'mc','Ukraine':'ua','Moldova':'md','Belarus':'by','Turkey':'tr'}

# Land neighbours that are on TankSmart. * = by ferry or tunnel. Belarus is left out on purpose:
# its border crossings are closed or heavily restricted, so "cheaper there" would be bad advice.
NB = {
 'Slovenia': ['Croatia','Austria','Italy','Hungary'],
 'Croatia': ['Slovenia','Hungary','Serbia','Bosnia','Montenegro'],
 'Bosnia': ['Croatia','Serbia','Montenegro'],
 'Serbia': ['Hungary','Romania','Bulgaria','N. Macedonia','Kosovo','Montenegro','Bosnia','Croatia'],
 'N. Macedonia': ['Serbia','Kosovo','Albania','Greece','Bulgaria'],
 'Montenegro': ['Croatia','Bosnia','Serbia','Kosovo','Albania'],
 'Kosovo': ['Serbia','Montenegro','Albania','N. Macedonia'],
 'Albania': ['Montenegro','Kosovo','N. Macedonia','Greece'],
 'Austria': ['Germany','Czechia','Slovakia','Hungary','Slovenia','Italy','Switzerland'],
 'Italy': ['France','Switzerland','Austria','Slovenia','San Marino'],
 'Hungary': ['Austria','Slovakia','Ukraine','Romania','Serbia','Croatia','Slovenia'],
 'Bulgaria': ['Romania','Serbia','N. Macedonia','Greece','Turkey'],
 'Greece': ['Albania','N. Macedonia','Bulgaria','Turkey'],
 'Romania': ['Hungary','Ukraine','Moldova','Bulgaria','Serbia'],
 'Czechia': ['Germany','Poland','Slovakia','Austria'],
 'Slovakia': ['Czechia','Poland','Ukraine','Hungary','Austria'],
 'Poland': ['Germany','Czechia','Slovakia','Ukraine','Lithuania'],
 'Germany': ['Denmark','Poland','Czechia','Austria','Switzerland','France','Luxembourg','Belgium','Netherlands'],
 'Switzerland': ['Germany','Austria','Italy','France'],
 'France': ['Belgium','Luxembourg','Germany','Switzerland','Italy','Monaco','Spain','Andorra'],
 'Netherlands': ['Germany','Belgium'],
 'Belgium': ['Netherlands','Germany','Luxembourg','France'],
 'UK': ['Ireland','France*'],
 'Ireland': ['UK'],
 'Spain': ['France','Andorra','Portugal'],
 'Portugal': ['Spain'],
 'Luxembourg': ['Belgium','Germany','France'],
 'Denmark': ['Germany','Sweden'],
 'Sweden': ['Norway','Finland','Denmark'],
 'Norway': ['Sweden','Finland'],
 'Finland': ['Sweden','Norway','Estonia*'],
 'Iceland': [],
 'Estonia': ['Latvia','Finland*'],
 'Latvia': ['Estonia','Lithuania'],
 'Lithuania': ['Latvia','Poland'],
 'Malta': ['Italy*'],
 'San Marino': ['Italy'],
 'Andorra': ['Spain','France'],
 'Monaco': ['France'],
 'Ukraine': ['Poland','Slovakia','Hungary','Romania','Moldova'],
 'Moldova': ['Romania','Ukraine'],
 'Belarus': [],
 'Turkey': ['Bulgaria','Greece'],
}

FULL = {
 'sl': {'Bosnia':'Bosna in Hercegovina','N. Macedonia':'Severna Makedonija'},
 'en': {'Bosnia':'Bosnia and Herzegovina','N. Macedonia':'North Macedonia'},
 'hr': {'Bosnia':'Bosna i Hercegovina','N. Macedonia':'Sjeverna Makedonija'},
 'de': {'Bosnia':'Bosnien und Herzegowina'},
 'es': {'Bosnia':'Bosnia y Herzegovina'},
 'it': {'Bosnia':'Bosnia ed Erzegovina'},
 'cs': {'Bosnia':'Bosna a Hercegovina'},
 'uk': {'Bosnia':'Боснія і Герцеговина'},
}

L = {
'sl': dict(h1='{n}: gorivo, cestnine in pravila za voznike', title='{n}: cene goriva, cestnine in pravila | TankSmart',
  desc='{n}: cene bencina in dizla ta teden, kje se splača natočiti, cestnine in vinjeta, zimska oprema in obvezna oprema v avtu.',
  upd='Cene posodobljene: {d}', intro='Cene goriva, cestnine, zimska pravila in obvezna oprema na enem mestu. Na vrhu so cene tega tedna, spodaj je primerjava s sosednjimi državami, da vidiš, kje se splača natočiti.',
  h_prices='Cene goriva ta teden', b95='Bencin 95', diesel='Dizel', b98='Bencin 98/100', week='v tednu',
  tank='50 l bencina stane okoli <strong>{a} €</strong>, 50 l dizla okoli <strong>{b} €</strong>.',
  mw='Na avtocesti je gorivo dražje: bencin okoli {a} €/l, dizel okoli {b} €/l.',
  rank='Po ceni bencina je na {r}. mestu od {n} držav na TankSmart, po ceni dizla na {d}. mestu (1. mesto je najcenejše).',
  tip='Nasvet:', h_where='Kje se splača natočiti?', where='Primerjava s sosednjimi državami. Ker gre za povprečja, je razlika na posamezni črpalki lahko drugačna.',
  there='Ceneje tam: {x} € manj na 50 l', here='Ceneje tukaj: {x} € manj na 50 l', eq='Skoraj enako', ferry='trajekt',
  h_eu='V primerjavi z Evropo', island='{n} nima kopenske meje z drugo državo na TankSmart, zato je tu',
  belarus='Primerjave s sosednjimi državami za Belorusijo ne prikazujem, ker so mejni prehodi zaprti ali močno omejeni. Namesto tega je tu',
  eu=' primerjava s povprečjem vseh 43 držav: bencin 95 v povprečju stane {a} €/l, dizel {b} €/l. Za 50 l bencina tu plačaš {c}, za 50 l dizla {e}.',
  cheaper='{x} € manj', dearer='{x} € več',
  h_toll='Cestnina in vinjeta', h_winter='Zimska oprema', h_equip='Obvezna oprema v avtu',
  calc='Izračunaj strošek poti', all='Cene v vseh 43 državah', more='Več:', g_toll='Vinjete in cestnine po Evropi', g_winter='Zimske gume po Evropi', g_equip='Obvezna oprema v avtu',
  hub_title='Cene goriva po državah | TankSmart', hub_h1='Cene goriva po državah', hub_desc='Cene bencina in dizla, cestnine, zimska pravila in obvezna oprema za 43 evropskih držav, vsaka na svoji strani.',
  hub_intro='Izberi državo in vidiš cene tega tedna, kje se splača natočiti, cestnine in pravila za voznike.', hub_link='Cene po državah'),
'en': dict(h1='{n}: fuel, tolls and rules for drivers', title='{n}: fuel prices, tolls and driving rules | TankSmart',
  desc='{n}: petrol and diesel prices this week, where it pays to fill up, tolls and vignettes, winter equipment and what you must carry in the car.',
  upd='Prices updated: {d}', intro='Fuel prices, tolls, winter rules and required car equipment in one place. This week\'s prices are at the top, and below them a comparison with neighbouring countries shows where it pays to fill up.',
  h_prices='Fuel prices this week', b95='Petrol 95', diesel='Diesel', b98='Petrol 98/100', week='this week',
  tank='50 l of petrol costs about <strong>€{a}</strong>, 50 l of diesel about <strong>€{b}</strong>.',
  mw='Fuel costs more on the motorway: petrol about €{a}/l, diesel about €{b}/l.',
  rank='For petrol it ranks {r} of {n} countries on TankSmart, for diesel {d} (1 is the cheapest).',
  tip='Tip:', h_where='Where does it pay to fill up?', where='A comparison with neighbouring countries. These are averages, so the difference at a single station can be different.',
  there='Cheaper there: €{x} less per 50 l', here='Cheaper here: €{x} less per 50 l', eq='About the same', ferry='ferry',
  h_eu='Compared with Europe', island='{n} has no land border with another country on TankSmart, so here is',
  belarus='I don\'t show a comparison with neighbouring countries for Belarus, because the border crossings are closed or heavily restricted. Instead, here is',
  eu=' a comparison with the average of all 43 countries: petrol 95 costs €{a}/l on average, diesel €{b}/l. For 50 l of petrol you pay {c} here, for diesel {e}.',
  cheaper='€{x} less', dearer='€{x} more',
  h_toll='Tolls and vignettes', h_winter='Winter equipment', h_equip='Required car equipment',
  calc='Calculate trip cost', all='Prices in all 43 countries', more='More:', g_toll='Vignettes and tolls in Europe', g_winter='Winter tyres in Europe', g_equip='Required car equipment',
  hub_title='Fuel prices by country | TankSmart', hub_h1='Fuel prices by country', hub_desc='Petrol and diesel prices, tolls, winter rules and required car equipment for 43 European countries, each on its own page.',
  hub_intro='Pick a country to see this week\'s prices, where it pays to fill up, tolls and rules for drivers.', hub_link='Prices by country'),
'hr': dict(h1='{n}: gorivo, cestarine i pravila za vozače', title='{n}: cijene goriva, cestarine i pravila | TankSmart',
  desc='{n}: cijene benzina i dizela ovaj tjedan, gdje se isplati natočiti, cestarine i vinjete, zimska oprema i obvezna oprema u autu.',
  upd='Cijene ažurirane: {d}', intro='Cijene goriva, cestarine, zimska pravila i obvezna oprema na jednom mjestu. Na vrhu su cijene ovog tjedna, a ispod usporedba sa susjednim državama, da vidiš gdje se isplati natočiti.',
  h_prices='Cijene goriva ovaj tjedan', b95='Benzin 95', diesel='Dizel', b98='Benzin 98/100', week='u tjednu',
  tank='50 l benzina stoji oko <strong>{a} €</strong>, 50 l dizela oko <strong>{b} €</strong>.',
  mw='Na autocesti je gorivo skuplje: benzin oko {a} €/l, dizel oko {b} €/l.',
  rank='Po cijeni benzina je na {r}. mjestu od {n} država na TankSmartu, po cijeni dizela na {d}. mjestu (1. mjesto je najjeftinije).',
  tip='Savjet:', h_where='Gdje se isplati natočiti?', where='Usporedba sa susjednim državama. Riječ je o prosjecima, pa razlika na pojedinoj crpki može biti drugačija.',
  there='Jeftinije tamo: {x} € manje na 50 l', here='Jeftinije ovdje: {x} € manje na 50 l', eq='Gotovo isto', ferry='trajekt',
  h_eu='U usporedbi s Europom', island='{n} nema kopnenu granicu s drugom državom na TankSmartu, pa je ovdje',
  belarus='Usporedbu sa susjednim državama za Bjelorusiju ne prikazujem jer su granični prijelazi zatvoreni ili jako ograničeni. Umjesto toga ovdje je',
  eu=' usporedba s prosjekom svih 43 država: benzin 95 u prosjeku stoji {a} €/l, dizel {b} €/l. Za 50 l benzina ovdje platiš {c}, za 50 l dizela {e}.',
  cheaper='{x} € manje', dearer='{x} € više',
  h_toll='Cestarina i vinjeta', h_winter='Zimska oprema', h_equip='Obvezna oprema u autu',
  calc='Izračunaj trošak puta', all='Cijene u sve 43 države', more='Više:', g_toll='Vinjete i cestarine u Europi', g_winter='Zimske gume u Europi', g_equip='Obvezna oprema u autu',
  hub_title='Cijene goriva po državama | TankSmart', hub_h1='Cijene goriva po državama', hub_desc='Cijene benzina i dizela, cestarine, zimska pravila i obvezna oprema za 43 europske države, svaka na svojoj stranici.',
  hub_intro='Odaberi državu i vidi cijene ovog tjedna, gdje se isplati natočiti, cestarine i pravila za vozače.', hub_link='Cijene po državama'),
'de': dict(h1='{n}: Sprit, Maut und Regeln für Autofahrer', title='{n}: Spritpreise, Maut und Regeln | TankSmart',
  desc='{n}: Benzin- und Dieselpreise dieser Woche, wo sich Tanken lohnt, Maut und Vignette, Winterausrüstung und Pflichtausrüstung im Auto.',
  upd='Preise aktualisiert: {d}', intro='Spritpreise, Maut, Winterregeln und Pflichtausrüstung auf einen Blick. Oben stehen die Preise dieser Woche, darunter ein Vergleich mit den Nachbarländern, damit du siehst, wo sich Tanken lohnt.',
  h_prices='Spritpreise diese Woche', b95='Benzin 95', diesel='Diesel', b98='Benzin 98/100', week='zur Vorwoche',
  tank='50 l Benzin kosten etwa <strong>{a} €</strong>, 50 l Diesel etwa <strong>{b} €</strong>.',
  mw='An der Autobahn ist Sprit teurer: Benzin etwa {a} €/l, Diesel etwa {b} €/l.',
  rank='Beim Benzinpreis liegt das Land auf Platz {r} von {n} Ländern auf TankSmart, beim Diesel auf Platz {d} (Platz 1 ist am günstigsten).',
  tip='Tipp:', h_where='Wo lohnt sich Tanken?', where='Ein Vergleich mit den Nachbarländern. Es sind Durchschnittswerte, an einzelnen Tankstellen kann der Unterschied anders sein.',
  there='Dort günstiger: {x} € weniger für 50 l', here='Hier günstiger: {x} € weniger für 50 l', eq='Etwa gleich', ferry='Fähre',
  h_eu='Im Vergleich mit Europa', island='{n} hat keine Landgrenze zu einem anderen Land auf TankSmart, deshalb steht hier',
  belarus='Einen Vergleich mit den Nachbarländern zeige ich für Belarus nicht, weil die Grenzübergänge geschlossen oder stark eingeschränkt sind. Stattdessen steht hier',
  eu=' ein Vergleich mit dem Durchschnitt aller 43 Länder: Benzin 95 kostet im Schnitt {a} €/l, Diesel {b} €/l. Für 50 l Benzin zahlst du hier {c}, für Diesel {e}.',
  cheaper='{x} € weniger', dearer='{x} € mehr',
  h_toll='Maut und Vignette', h_winter='Winterausrüstung', h_equip='Pflichtausrüstung im Auto',
  calc='Fahrtkosten berechnen', all='Preise in allen 43 Ländern', more='Mehr:', g_toll='Vignetten und Maut in Europa', g_winter='Winterreifen in Europa', g_equip='Pflichtausrüstung im Auto',
  hub_title='Spritpreise nach Land | TankSmart', hub_h1='Spritpreise nach Land', hub_desc='Benzin- und Dieselpreise, Maut, Winterregeln und Pflichtausrüstung für 43 europäische Länder, jedes auf einer eigenen Seite.',
  hub_intro='Wähle ein Land und sieh die Preise dieser Woche, wo sich Tanken lohnt, Maut und Regeln für Autofahrer.', hub_link='Preise nach Land'),
'es': dict(h1='{n}: combustible, peajes y normas para conductores', title='{n}: precios del combustible, peajes y normas | TankSmart',
  desc='{n}: precios de gasolina y diésel esta semana, dónde compensa repostar, peajes y viñetas, equipo de invierno y equipo obligatorio en el coche.',
  upd='Precios actualizados: {d}', intro='Precios del combustible, peajes, normas de invierno y equipo obligatorio en un solo sitio. Arriba están los precios de esta semana y debajo una comparación con los países vecinos, para ver dónde compensa repostar.',
  h_prices='Precios del combustible esta semana', b95='Gasolina 95', diesel='Diésel', b98='Gasolina 98/100', week='en la semana',
  tank='50 l de gasolina cuestan unos <strong>{a} €</strong> y 50 l de diésel, unos <strong>{b} €</strong>.',
  mw='En autopista el combustible es más caro: gasolina unos {a} €/l, diésel unos {b} €/l.',
  rank='Por precio de la gasolina está en el puesto {r} de {n} países en TankSmart, por el diésel en el {d} (el puesto 1 es el más barato).',
  tip='Consejo:', h_where='¿Dónde compensa repostar?', where='Comparación con los países vecinos. Son medias, así que la diferencia en una gasolinera concreta puede ser otra.',
  there='Más barato allí: {x} € menos por 50 l', here='Más barato aquí: {x} € menos por 50 l', eq='Casi igual', ferry='ferri',
  h_eu='Comparado con Europa', island='{n} no tiene frontera terrestre con otro país de TankSmart, así que aquí va',
  belarus='No muestro una comparación con los países vecinos para Bielorrusia, porque los pasos fronterizos están cerrados o muy restringidos. En su lugar, aquí va',
  eu=' una comparación con la media de los 43 países: la gasolina 95 cuesta de media {a} €/l, el diésel {b} €/l. Por 50 l de gasolina aquí pagas {c}; por el diésel, {e}.',
  cheaper='{x} € menos', dearer='{x} € más',
  h_toll='Peajes y viñeta', h_winter='Equipo de invierno', h_equip='Equipo obligatorio en el coche',
  calc='Calcular el coste del viaje', all='Precios en los 43 países', more='Más:', g_toll='Viñetas y peajes en Europa', g_winter='Neumáticos de invierno en Europa', g_equip='Equipo obligatorio en el coche',
  hub_title='Precios del combustible por país | TankSmart', hub_h1='Precios del combustible por país', hub_desc='Precios de gasolina y diésel, peajes, normas de invierno y equipo obligatorio de 43 países europeos, cada uno en su página.',
  hub_intro='Elige un país para ver los precios de esta semana, dónde compensa repostar, los peajes y las normas para conductores.', hub_link='Precios por país'),
'it': dict(h1='{n}: carburante, pedaggi e regole per chi guida', title='{n}: prezzi del carburante, pedaggi e regole | TankSmart',
  desc='{n}: prezzi di benzina e gasolio di questa settimana, dove conviene fare il pieno, pedaggi e vignette, dotazioni invernali e obbligatorie in auto.',
  upd='Prezzi aggiornati: {d}', intro='Prezzi del carburante, pedaggi, regole invernali e dotazioni obbligatorie in un unico posto. In alto i prezzi di questa settimana, sotto il confronto con i paesi vicini, per vedere dove conviene fare il pieno.',
  h_prices='Prezzi del carburante questa settimana', b95='Benzina 95', diesel='Gasolio', b98='Benzina 98/100', week='in una settimana',
  tank='50 l di benzina costano circa <strong>{a} €</strong>, 50 l di gasolio circa <strong>{b} €</strong>.',
  mw='In autostrada il carburante costa di più: benzina circa {a} €/l, gasolio circa {b} €/l.',
  rank='Per il prezzo della benzina è al {r}° posto su {n} paesi di TankSmart, per il gasolio al {d}° (il 1° posto è il più economico).',
  tip='Consiglio:', h_where='Dove conviene fare il pieno?', where='Confronto con i paesi vicini. Sono medie, quindi la differenza in un singolo distributore può essere diversa.',
  there='Più economico lì: {x} € in meno ogni 50 l', here='Più economico qui: {x} € in meno ogni 50 l', eq='Quasi uguale', ferry='traghetto',
  h_eu='Rispetto all\'Europa', island='{n} non ha confini terrestri con altri paesi di TankSmart, quindi qui trovi',
  belarus='Per la Bielorussia non mostro il confronto con i paesi vicini, perché i valichi di frontiera sono chiusi o molto limitati. Qui trovi invece',
  eu=' il confronto con la media dei 43 paesi: la benzina 95 costa in media {a} €/l, il gasolio {b} €/l. Per 50 l di benzina qui paghi {c}, per il gasolio {e}.',
  cheaper='{x} € in meno', dearer='{x} € in più',
  h_toll='Pedaggi e vignetta', h_winter='Dotazioni invernali', h_equip='Dotazioni obbligatorie in auto',
  calc='Calcola il costo del viaggio', all='Prezzi in tutti i 43 paesi', more='Altro:', g_toll='Vignette e pedaggi in Europa', g_winter='Pneumatici invernali in Europa', g_equip='Dotazioni obbligatorie in auto',
  hub_title='Prezzi del carburante per paese | TankSmart', hub_h1='Prezzi del carburante per paese', hub_desc='Prezzi di benzina e gasolio, pedaggi, regole invernali e dotazioni obbligatorie per 43 paesi europei, ognuno nella sua pagina.',
  hub_intro='Scegli un paese per vedere i prezzi di questa settimana, dove conviene fare il pieno, i pedaggi e le regole per chi guida.', hub_link='Prezzi per paese'),
'cs': dict(h1='{n}: palivo, mýto a pravidla pro řidiče', title='{n}: ceny paliv, mýto a pravidla | TankSmart',
  desc='{n}: ceny benzinu a nafty tento týden, kde se vyplatí natankovat, mýto a dálniční známka, zimní výbava a povinná výbava v autě.',
  upd='Ceny aktualizovány: {d}', intro='Ceny paliv, mýto, zimní pravidla a povinná výbava na jednom místě. Nahoře jsou ceny tohoto týdne, níže srovnání se sousedními zeměmi, ať vidíš, kde se vyplatí natankovat.',
  h_prices='Ceny paliv tento týden', b95='Benzin 95', diesel='Nafta', b98='Benzin 98/100', week='za týden',
  tank='50 l benzinu stojí asi <strong>{a} €</strong>, 50 l nafty asi <strong>{b} €</strong>.',
  mw='Na dálnici je palivo dražší: benzin asi {a} €/l, nafta asi {b} €/l.',
  rank='Podle ceny benzinu je na {r}. místě z {n} zemí na TankSmartu, podle ceny nafty na {d}. místě (1. místo je nejlevnější).',
  tip='Tip:', h_where='Kde se vyplatí natankovat?', where='Srovnání se sousedními zeměmi. Jde o průměry, takže rozdíl na konkrétní pumpě může být jiný.',
  there='Levněji tam: o {x} € méně za 50 l', here='Levněji tady: o {x} € méně za 50 l', eq='Skoro stejně', ferry='trajekt',
  h_eu='Ve srovnání s Evropou', island='{n} nemá pozemní hranici s jinou zemí na TankSmartu, proto je tu',
  belarus='Srovnání se sousedními zeměmi pro Bělorusko neukazuji, protože hraniční přechody jsou zavřené nebo silně omezené. Místo toho je tu',
  eu=' srovnání s průměrem všech 43 zemí: benzin 95 stojí v průměru {a} €/l, nafta {b} €/l. Za 50 l benzinu tu zaplatíš {c}, za naftu {e}.',
  cheaper='o {x} € méně', dearer='o {x} € více',
  h_toll='Mýto a dálniční známka', h_winter='Zimní výbava', h_equip='Povinná výbava v autě',
  calc='Spočítat náklady na cestu', all='Ceny ve všech 43 zemích', more='Více:', g_toll='Dálniční známky a mýto v Evropě', g_winter='Zimní pneumatiky v Evropě', g_equip='Povinná výbava v autě',
  hub_title='Ceny paliv podle zemí | TankSmart', hub_h1='Ceny paliv podle zemí', hub_desc='Ceny benzinu a nafty, mýto, zimní pravidla a povinná výbava pro 43 evropských zemí, každá na vlastní stránce.',
  hub_intro='Vyber zemi a uvidíš ceny tohoto týdne, kde se vyplatí natankovat, mýto a pravidla pro řidiče.', hub_link='Ceny podle zemí'),
'uk': dict(h1='{n}: пальне, платні дороги і правила для водіїв', title='{n}: ціни на пальне, платні дороги і правила | TankSmart',
  desc='{n}: ціни на бензин і дизель цього тижня, де вигідно заправитися, платні дороги і віньєтки, зимове спорядження і обовʼязкове обладнання в авто.',
  upd='Ціни оновлено: {d}', intro='Ціни на пальне, платні дороги, зимові правила і обовʼязкове обладнання в одному місці. Угорі ціни цього тижня, нижче порівняння з сусідніми країнами, щоб було видно, де вигідно заправитися.',
  h_prices='Ціни на пальне цього тижня', b95='Бензин 95', diesel='Дизель', b98='Бензин 98/100', week='за тиждень',
  tank='50 л бензину коштують приблизно <strong>{a} €</strong>, 50 л дизеля приблизно <strong>{b} €</strong>.',
  mw='На автомагістралі пальне дорожче: бензин приблизно {a} €/л, дизель приблизно {b} €/л.',
  rank='За ціною бензину країна на {r} місці з {n} країн на TankSmart, за ціною дизеля на {d} місці (1 місце найдешевше).',
  tip='Порада:', h_where='Де вигідно заправитися?', where='Порівняння з сусідніми країнами. Це середні ціни, тож різниця на окремій АЗС може бути іншою.',
  there='Дешевше там: на {x} € менше за 50 л', here='Дешевше тут: на {x} € менше за 50 л', eq='Майже однаково', ferry='пором',
  h_eu='Порівняно з Європою', island='{n} не має сухопутного кордону з іншою країною на TankSmart, тому тут',
  belarus='Порівняння з сусідніми країнами для Білорусі я не показую, бо пункти пропуску закриті або дуже обмежені. Натомість тут',
  eu=' порівняння із середнім по всіх 43 країнах: бензин 95 у середньому коштує {a} €/л, дизель {b} €/л. За 50 л бензину тут заплатиш {c}, за дизель {e}.',
  cheaper='на {x} € менше', dearer='на {x} € більше',
  h_toll='Платні дороги і віньєтка', h_winter='Зимове спорядження', h_equip='Обовʼязкове обладнання в авто',
  calc='Розрахувати вартість поїздки', all='Ціни в усіх 43 країнах', more='Більше:', g_toll='Віньєтки і платні дороги в Європі', g_winter='Зимові шини в Європі', g_equip='Обовʼязкове обладнання в авто',
  hub_title='Ціни на пальне за країнами | TankSmart', hub_h1='Ціни на пальне за країнами', hub_desc='Ціни на бензин і дизель, платні дороги, зимові правила і обовʼязкове обладнання для 42 європейських країн, кожна на своїй сторінці.',
  hub_intro='Обери країну, щоб побачити ціни цього тижня, де вигідно заправитися, платні дороги і правила для водіїв.', hub_link='Ціни за країнами'),
}

HIST = {'sl': ('Kako so se gibale cene', 'Tedenska povprečja na TankSmart od {d}. Graf se vsako sredo podaljša za en teden.'), 'en': ('How prices have moved', 'Weekly averages on TankSmart since {d}. The chart grows by one week every Wednesday.'), 'hr': ('Kako su se kretale cijene', 'Tjedni prosjeci na TankSmartu od {d}. Graf se svake srijede produži za jedan tjedan.'), 'de': ('So haben sich die Preise entwickelt', 'Wochendurchschnitte auf TankSmart seit {d}. Die Grafik wächst jeden Mittwoch um eine Woche.'), 'es': ('Cómo han cambiado los precios', 'Medias semanales en TankSmart desde el {d}. El gráfico suma una semana cada miércoles.'), 'it': ('Come sono cambiati i prezzi', 'Medie settimanali su TankSmart dal {d}. Il grafico si allunga di una settimana ogni mercoledì.'), 'cs': ('Jak se vyvíjely ceny', 'Týdenní průměry na TankSmartu od {d}. Graf se každou středu prodlouží o jeden týden.'), 'uk': ('Як змінювалися ціни', 'Тижневі середні на TankSmart з {d}. Графік щосереди доповнюється ще одним тижнем.')}
MON = {'en':['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']}

CSS = '''<style>
.ct-cards{display:flex;flex-wrap:wrap;gap:10px;margin:10px 0 6px}.ct-card{flex:1;min-width:130px;background:var(--bg2);border:1px solid var(--border);padding:12px 14px}
.ct-card .lab{font-size:0.75rem;color:var(--text3);text-transform:uppercase;letter-spacing:.04em}.ct-card .big{font-family:var(--font-mono,monospace);font-size:1.35rem;font-weight:700;color:var(--text)}.ct-card .sm{font-size:0.8rem;color:var(--text2)}
.dn{color:#5fb37a}.up{color:var(--red)}
.nb-tabs{display:flex;gap:6px;margin:12px 0 8px}.nb-tabs button{flex:1;padding:10px;border:1px solid var(--border);background:var(--bg2);color:var(--text2);font:inherit;font-weight:600;cursor:pointer}
.nb-tabs button.on{background:var(--orange);color:#1a1a1a;border-color:var(--orange)}
.nb-here-line{padding:10px 12px;border:1px solid var(--orange);margin-bottom:6px}
.nb-row{padding:10px 12px;border-bottom:1px solid var(--border)}.nb-top{display:flex;justify-content:space-between;gap:10px}.nb-top a{color:var(--text);text-decoration:none}.nb-top b{font-family:var(--font-mono,monospace);white-space:nowrap}
.nb-row>span{display:block;font-size:0.82rem;margin-top:3px}.nb-there{color:#5fb37a}.nb-here{color:var(--text2)}.nb-eq{color:var(--text3)}
.eq{display:grid;grid-template-columns:1fr 1fr;gap:6px}.eq div{border:1px solid var(--border);background:var(--bg2);padding:8px 10px;font-size:0.9rem}
.tl div{font-family:var(--font-mono,monospace);font-weight:700;font-size:1rem}.tl small{font-family:inherit;font-weight:400}
.eq small{display:block;color:var(--text3);font-size:0.75rem}.eq span{font-weight:700;margin-right:4px}.eq-req span{color:#5fb37a}.eq-rec span{color:var(--orange)}.eq-no span{color:var(--text2)}
.ct-box{border:1px solid var(--border);background:var(--bg2);padding:10px 12px}.ct-new{border-left:3px solid var(--orange);background:var(--bg2);padding:10px 12px;margin-top:10px}
.ct-btns{margin:22px 0 8px}.ct-btns a{display:inline-block;padding:11px 16px;font-weight:600;text-decoration:none;margin:4px 8px 4px 0}.ct-btns a.b1{background:var(--orange);color:#1a1a1a}.ct-btns a.b2{border:1px solid var(--orange);color:var(--orange)}
.hist svg{width:100%;height:auto;display:block}.hist .lg{display:flex;gap:14px;font-size:0.8rem;color:var(--text2);margin:6px 0}.hist .lg i{display:inline-block;width:12px;height:3px;vertical-align:middle;margin-right:5px}.ev-line{display:block;margin:16px 0 4px;padding:10px 12px;border:1px solid var(--border);background:var(--bg2);color:var(--text2);text-decoration:none;font-size:0.85rem}.ev-line b{color:var(--orange);font-weight:600}
.hub-reg h2{margin-top:22px}.hub-head{display:flex;justify-content:space-between;padding:0 12px 4px;font-size:0.75rem;color:var(--text3);text-transform:uppercase;letter-spacing:.04em}.hub-list a{display:flex;justify-content:space-between;gap:10px;padding:10px 12px;border-bottom:1px solid var(--border);color:var(--text);text-decoration:none}.hub-list b{font-family:var(--font-mono,monospace);white-space:nowrap}
@media (max-width:380px){.eq{grid-template-columns:1fr}}
</style>'''
JS = '''<script>document.querySelectorAll('.nb-tabs button').forEach(function(b){b.onclick=function(){var f=b.getAttribute('data-f');document.querySelectorAll('.nb-tabs button').forEach(function(x){x.classList.toggle('on',x===b)});document.querySelectorAll('.nb-list').forEach(function(l){l.hidden=l.getAttribute('data-fuel')!==f});document.querySelectorAll('.nb-here-line b').forEach(function(x){x.hidden=x.getAttribute('data-f')!==f})}});</script>'''


def load():
    return json.load(open(os.path.join(ROOT, 'tools', '.data.json'), encoding='utf-8'))


def slug_of(key):
    return key.lower().replace('. ', '-').replace(' ', '-')


# Countries where 98/100 is the price of the biggest network, not a national average (shown next to the price).
B98_BRAND = {
    'Slovenia': {'sl': 'cena na Petrolu, Q Max 100', 'en': 'Petrol price, Q Max 100', 'hr': 'cijena na Petrolu, Q Max 100', 'de': 'Preis bei Petrol, Q Max 100', 'es': 'precio en Petrol, Q Max 100', 'it': 'prezzo Petrol, Q Max 100', 'cs': 'cena u Petrolu, Q Max 100', 'uk': 'ціна на Petrol, Q Max 100'},
    'Croatia': {'sl': 'cena na INI, Eurosuper 100', 'en': 'INA price, Eurosuper 100', 'hr': 'cijena na INA-i, Eurosuper 100', 'de': 'Preis bei INA, Eurosuper 100', 'es': 'precio en INA, Eurosuper 100', 'it': 'prezzo INA, Eurosuper 100', 'cs': 'cena u INA, Eurosuper 100', 'uk': 'ціна на INA, Eurosuper 100'},
    'Serbia': {'sl': 'cena na NIS, BMB 100', 'en': 'NIS price, BMB 100', 'hr': 'cijena na NIS-u, BMB 100', 'de': 'Preis bei NIS, BMB 100', 'es': 'precio en NIS, BMB 100', 'it': 'prezzo NIS, BMB 100', 'cs': 'cena u NIS, BMB 100', 'uk': 'ціна на NIS, BMB 100'},
}

def num(l, x, d=3):
    s = '%.*f' % (d, x)
    return s if l == 'en' else s.replace('.', ',')


def guide_cards(fname):
    """{lang: {iso: card_html}} from a guide page with <div class="wc"> cards."""
    s = open(os.path.join(ROOT, fname), encoding='utf-8').read()
    out = {}
    for l in LANGS:
        a = s.index('id="section-%s"' % l)
        rest = [s.find('id="section-%s"' % x) for x in LANGS if s.find('id="section-%s"' % x) > a]
        sec = s[a:min(rest) if rest else len(s)]
        out[l] = {}
        for m in re.finditer(r'<div class="wc" data-name="[^"]*">\s*<div class="wc-head"><img src="assets/flags/(\w+)\.svg"(.*?)</div>\s*</div>', sec, re.S):
            out[l][m.group(1)] = m.group(2)
    return out


def esc(t):
    return html.escape(t, quote=False)


class Site:
    def __init__(self):
        d = load()
        self.P, self.PREV, self.MW, self.T, self.REG = d['prices'], d['prev'], d['motorway'], d['T'], d['region']
        self.tolls = {t['flag']: t for t in d['tolls']}
        self.winter = guide_cards('winter-tyres.html')
        self.equip = guide_cards('car-equipment.html')
        hp = os.path.join(ROOT, 'prices-history.json')
        self.hist = json.load(open(hp, encoding='utf-8'))['weeks'] if os.path.exists(hp) else []

    def name(self, l, k):
        return FULL.get(l, {}).get(k) or self.T[l]['countries'].get(k, k)

    def short(self, l, k):
        return self.T[l]['countries'].get(k, k)

    def rank(self, k, f):
        arr = sorted([x for x in self.P if self.P[x][f] is not None], key=lambda x: self.P[x][f])
        return arr.index(k) + 1, len(arr)

    def delta(self, l, k, f):
        d = self.P[k][f] - self.PREV[k][f]
        if abs(d) < 0.001:
            return '&nbsp;'
        return '<span class="%s">%s %s c</span> %s' % ('dn' if d < 0 else 'up', '▼' if d < 0 else '▲', num(l, abs(d) * 100, 1), L[l]['week'])

    def nb_list(self, l, k, f):
        here = self.P[k][f]
        rows = []
        for n in NB[k]:
            ferry = n.endswith('*'); n = n.rstrip('*')
            v = self.P[n][f]
            if v is None:
                continue
            diff = v - here
            if abs(diff) < 0.01:
                line = '<span class="nb-eq">%s</span>' % L[l]['eq']
            elif diff < 0:
                line = '<span class="nb-there">%s</span>' % L[l]['there'].format(x=num(l, -diff * 50, 2))
            else:
                line = '<span class="nb-here">%s</span>' % L[l]['here'].format(x=num(l, diff * 50, 2))
            nm = '%s <a href="/%s/%s.html">%s</a>%s' % (self.P[n]['flag'], l, slug_of(n), esc(self.short(l, n)), ' <small>(%s)</small>' % L[l]['ferry'] if ferry else '')
            rows.append((v, '<div class="nb-row"><div class="nb-top"><span>%s</span><b>%s €</b></div>%s</div>' % (nm, num(l, v), line)))
        rows.sort(key=lambda r: r[0])
        return '<div class="nb-list" data-fuel="%s"%s>' % (f, '' if f == 'b95' else ' hidden') + ''.join(r[1] for r in rows) + '</div>'

    def dlabel(self, l, iso):
        y, m, d = iso.split('-'); d = int(d); m = int(m)
        if l == 'en': return '%d %s' % (d, MON['en'][m - 1])
        if l in ('es', 'it'): return '%d/%d' % (d, m)
        if l == 'uk': return '%02d.%02d' % (d, m)
        return '%d. %d.' % (d, m)

    def history_chart(self, l, k):
        weeks = [w for w in self.hist if k in w['prices']]
        if len(weeks) < 3:
            return ''
        b = [w['prices'][k]['b95'] for w in weeks]; dz = [w['prices'][k]['diesel'] for w in weeks]
        lo = min(b + dz); hi = max(b + dz)
        pad = max(0.02, (hi - lo) * 0.12); lo -= pad; hi += pad
        W, H, L0, R0, T0, B0 = 600, 220, 52, 12, 12, 30
        def xy(i, v):
            x = L0 + (W - L0 - R0) * i / (len(weeks) - 1)
            y = T0 + (H - T0 - B0) * (hi - v) / (hi - lo)
            return x, y
        def line(vals, col):
            pts = [xy(i, v) for i, v in enumerate(vals)]
            path = ' '.join('%s%.1f,%.1f' % ('M' if i == 0 else 'L', x, y) for i, (x, y) in enumerate(pts))
            dots = ''.join('<circle cx="%.1f" cy="%.1f" r="3" fill="%s"/>' % (x, y, col) for x, y in pts)
            return '<path d="%s" fill="none" stroke="%s" stroke-width="2.5"/>%s' % (path, col, dots)
        grid = ''
        for v in (hi - pad, (hi + lo) / 2, lo + pad):
            x0, y = xy(0, v)
            grid += '<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="var(--border)" stroke-width="1"/><text x="%d" y="%.1f" font-size="12" fill="var(--text3)" text-anchor="end">%s</text>' % (L0, y, W - R0, y, L0 - 6, y + 4, num(l, v, 2))
        idx = sorted(set([0, len(weeks) // 2, len(weeks) - 1]))
        xl = ''.join('<text x="%.1f" y="%d" font-size="12" fill="var(--text3)" text-anchor="%s">%s</text>' % (xy(i, lo)[0], H - 8, 'start' if i == 0 else 'end' if i == len(weeks) - 1 else 'middle', self.dlabel(l, weeks[i]['date'])) for i in idx)
        t = L[l]; h, note = HIST[l]
        label = '%s: %s %s → %s €/l, %s %s → %s €/l' % (h, t['b95'], num(l, b[0]), num(l, b[-1]), t['diesel'], num(l, dz[0]), num(l, dz[-1]))
        svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="%s">%s%s%s%s</svg>' % (W, H, html.escape(label), grid, line(dz, '#4fb6ec'), line(b, 'var(--orange)'), xl)
        lg = '<div class="lg"><span><i style="background:var(--orange)"></i>%s</span><span><i style="background:#4fb6ec"></i>%s</span></div>' % (t['b95'], t['diesel'])
        return '<h2>%s</h2><div class="hist">%s%s</div><p style="font-size:0.85rem;color:var(--text3)">%s</p>' % (h, lg, svg, note.format(d=self.dlabel(l, weeks[0]['date']) + ' ' + weeks[0]['date'][:4]))

    def body(self, l, k):
        t = L[l]; p = self.P[k]; nm = self.name(l, k)
        out = ['<p>%s</p>' % t['intro'], '<h2>%s</h2>' % t['h_prices'], '<div class="ct-cards">']
        for f in ('b95', 'diesel'):
            out.append('<div class="ct-card"><div class="lab">%s</div><div class="big">%s €/l</div><div class="sm">%s</div></div>' % (t[f], num(l, p[f]), self.delta(l, k, f)))
        out.append('</div>')
        line = ('%s: <strong>%s €/l</strong>%s. ' % (t['b98'], num(l, p['b98']), (' (' + B98_BRAND[k][l] + ')') if k in B98_BRAND else '')) if p.get('b98') else ''
        line += t['tank'].format(a=num(l, p['b95'] * 50, 2), b=num(l, p['diesel'] * 50, 2))
        if k in self.MW:
            line += ' ' + t['mw'].format(a=num(l, self.MW[k]['b95'], 2), b=num(l, self.MW[k]['diesel'], 2))
        r95, n95 = self.rank(k, 'b95'); rd, _ = self.rank(k, 'diesel')
        out.append('<p>%s</p><p>%s</p>' % (line, t['rank'].format(r=r95, n=n95, d=rd)))
        tip = next((x['t'] for x in self.T[l]['tips'] if x['flag'] == p['flag']), None)
        if tip:
            out.append('<p><strong>%s</strong> %s</p>' % (t['tip'], tip))
        hist = self.history_chart(l, k)
        if hist:
            out.append(hist)
        if NB[k]:
            out.append('<h2>%s</h2><p>%s</p>' % (t['h_where'], t['where']))
            out.append('<div class="nb-tabs"><button type="button" class="on" data-f="b95">%s</button><button type="button" data-f="diesel">%s</button></div>' % (t['b95'], t['diesel']))
            out.append('<div class="nb-here-line">%s %s: <b data-f="b95">%s €/l</b><b data-f="diesel" hidden>%s €/l</b></div>' % (p['flag'], esc(self.short(l, k)), num(l, p['b95']), num(l, p['diesel'])))
            out.append(self.nb_list(l, k, 'b95') + self.nb_list(l, k, 'diesel'))
        else:
            a95 = sum(v['b95'] for v in self.P.values()) / len(self.P)
            ad = sum(v['diesel'] for v in self.P.values()) / len(self.P)
            def cmp(mine, avg):
                return (t['cheaper'] if mine < avg else t['dearer']).format(x=num(l, abs(avg - mine) * 50, 2))
            intro = t['belarus'] if k == 'Belarus' else t['island'].format(n=esc(nm))
            out.append('<h2>%s</h2><p>%s%s</p>' % (t['h_eu'], intro, t['eu'].format(a=num(l, a95), b=num(l, ad), c=cmp(p['b95'], a95), e=cmp(p['diesel'], ad))))
        tl = self.tolls.get(p['flag'])
        if tl:
            d = tl[l]
            pairs = re.findall(r'<strong>([^<]*?):?</strong>\s*([^<]*)', d['prices'])
            if pairs and all(len(a) <= 16 and re.search(r'\d', b) for a, b in pairs):
                grid = '<div class="eq tl">' + ''.join('<div><small>%s</small>%s</div>' % (a.rstrip(':'), b.strip().lstrip(':').strip()) for a, b in pairs) + '</div>'
                # text before the first price (e.g. "For cars not registered in Moldova") would be lost in the grid
                lead = re.sub(r'(<br>\s*)+$', '', d['prices'].split('<strong>')[0]).strip()
                if lead:
                    grid = '<p>%s</p>%s' % (lead, grid)
            else:
                grid = '<div class="ct-box">%s</div>' % d['prices']
            note = d['note']; extra = ''
            m = re.search(r'\s*(<strong>[^<]*2027[^<]*</strong>.*)$', note)
            if m:
                extra = '<div class="ct-new">%s</div>' % m.group(1); note = note[:m.start()]
            out.append('<h2>%s</h2><p><strong>%s</strong></p>%s<p style="margin-top:10px">%s</p>%s' % (t['h_toll'], d['badge'], grid, note, extra))
        iso = ISO[k]
        w = self.winter[l].get(iso)
        if w:
            badge = re.search(r'class="wb[^"]*">([^<]*)<', w)
            ps = [re.sub(r'<(?!/?(strong|b|a)\b)[^>]+>', '', x).strip() for x in re.findall(r'<p>(.*?)</p>', w, re.S)]
            facts = re.findall(r'<span><b>([^<]*)</b>\s*([^<]*)</span>', w)
            ft = ''.join('<div><small>%s</small>%s</div>' % (x.rstrip(':'), y.strip()) for x, y in facts)
            out.append('<h2>%s</h2><p><strong>%s</strong> %s</p>%s' % (t['h_winter'], (badge.group(1).rstrip('.') + '.') if badge else '', ' '.join(ps), ('<div class="eq tl">%s</div>' % ft) if ft else ''))
        e = self.equip[l].get(iso)
        if e:
            items = re.findall(r'<li class="s-(\w+)"><span>([^<]*)</span><b>([^<]*)</b>', e)
            ic = {'req': ('✔', 'eq-req'), 'rec': ('★', 'eq-rec'), 'no': ('–', 'eq-no')}
            out.append('<h2>%s</h2><div class="eq">' % t['h_equip'] + ''.join('<div class="%s"><span>%s</span> %s<small>%s</small></div>' % (ic.get(s, ('•', ''))[1], ic.get(s, ('•', ''))[0], a, b) for s, a, b in items) + '</div>')
        out.append('<a class="ev-line" href="/%s/ev-charging.html">%s</a>' % (l, self.T[l]['evLine']))
        out.append('<div class="ct-btns"><a class="b1" href="%s">%s</a><a class="b2" href="/%s/countries.html">%s</a></div>' % ('/' if l == 'en' else '/%s/' % l, t['calc'], l, t['all']))
        out.append('<p style="font-size:0.85rem">%s <a href="/%s/vignettes-tolls.html">%s</a> · <a href="/%s/winter-tyres.html">%s</a> · <a href="/%s/car-equipment.html">%s</a></p>' % (t['more'], l, t['g_toll'], l, t['g_winter'], l, t['g_equip']))
        return '\n'.join(out)

    def shell(self, l, fname, title, desc, h1, meta, body):
        s = open(os.path.join(ROOT, l, 'ev-charging.html'), encoding='utf-8').read()
        a = s.index('<div class="lang-section active"'); b = s.index('  <p class="subnav"')
        back = '/%s/countries.html' % l if fname != 'countries.html' else ('/' if l == 'en' else '/%s/' % l)
        backtxt = '← ' + (L[l]['hub_link'] if fname != 'countries.html' else 'TankSmart')
        s = re.sub(r'<a href="[^"]*" class="back-link" id="back-link">[^<]*</a>', '<a href="%s" class="back-link" id="back-link">%s</a>' % (back, esc(backtxt)), s, count=1)
        s = s.replace("  document.getElementById('back-link').textContent = backTexts[l];\n", '').replace("  document.getElementById('back-link').href = '/' + l + '/guides.html';\n", '').replace("  document.title = pageTitles[l] || pageTitles.en;\n", '')
        main = '<div class="lang-section active" id="section-%s">\n<h1 class="article-title">%s</h1>\n<div class="article-meta">%s</div>\n<div class="article-body">\n%s\n</div>\n</div>\n' % (l, h1, meta, body)
        a = s.index('<div class="lang-section active"'); b = s.index('  <p class="subnav"')
        s = s[:a] + main + s[b:]
        url = '%s/%s/%s' % (SITE, l, fname)
        s = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % esc(title), s, count=1, flags=re.S)
        s = re.sub(r'<meta name="description" content="[^"]*">', lambda m: '<meta name="description" content="%s">' % html.escape(desc), s, count=1)
        s = re.sub(r'<meta property="og:title" content="[^"]*">', lambda m: '<meta property="og:title" content="%s">' % html.escape(title.replace(' | TankSmart', '')), s, count=1)
        s = re.sub(r'<meta property="og:description" content="[^"]*">', lambda m: '<meta property="og:description" content="%s">' % html.escape(desc), s, count=1)
        s = re.sub(r'<meta property="og:url" content="[^"]*">', lambda m: '<meta property="og:url" content="%s">' % url, s, count=1)
        s = re.sub(r'\s*<link rel="canonical" href="[^"]*">', '', s)
        s = re.sub(r'\s*<link rel="alternate" hreflang="[^"]*" href="[^"]*">', '', s)
        alt = ['<link rel="canonical" href="%s">' % url] + ['<link rel="alternate" hreflang="%s" href="%s/%s/%s">' % (x, SITE, x, fname) for x in LANGS]
        alt.append('<link rel="alternate" hreflang="x-default" href="%s/en/%s">' % (SITE, fname))
        s = s.replace('</head>', '\n'.join(alt) + '\n' + CSS + '\n</head>', 1)
        s = s.replace("onchange=\"location.href='/'+this.value+'/ev-charging.html'\"", "onchange=\"location.href='/'+this.value+'/%s'\"" % fname)
        s = s.replace('</body>', JS + '</body>', 1)
        return s

    def build(self):
        n = 0
        for l in LANGS:
            t = L[l]
            for k in self.P:
                nm = self.name(l, k)
                fname = slug_of(k) + '.html'
                page = self.shell(l, fname, t['title'].format(n=nm), t['desc'].format(n=nm), '%s %s' % (self.P[k]['flag'], esc(t['h1'].format(n=nm))),
                                  t['upd'].format(d=self.T[l]['date']), self.body(l, k))
                open(os.path.join(ROOT, l, fname), 'w', encoding='utf-8').write(page); n += 1
            # hub
            order = ['balkan', 'cee', 'south', 'west', 'nordic', 'baltic', 'micro', 'east']
            parts = ['<p>%s</p>' % t['hub_intro']]
            for r in order:
                ks = sorted([k for k in self.P if self.REG.get(k) == r], key=lambda k: self.short(l, k))
                if not ks:
                    continue
                parts.append('<div class="hub-reg"><h2>%s</h2><div class="hub-list"><div class="hub-head"><span></span><span>%s</span></div>' % (self.T[l]['regions'].get(r, r), t['b95']) +
                             ''.join('<a href="/%s/%s.html"><span>%s %s</span><b>%s €</b></a>' % (l, slug_of(k), self.P[k]['flag'], esc(self.name(l, k)), num(l, self.P[k]['b95'])) for k in ks) + '</div></div>')
            page = self.shell(l, 'countries.html', t['hub_title'], t['hub_desc'], esc(t['hub_h1']), t['upd'].format(d=self.T[l]['date']), '\n'.join(parts))
            open(os.path.join(ROOT, l, 'countries.html'), 'w', encoding='utf-8').write(page); n += 1
        return n


def sitemap_urls():
    keys = list(load()['prices'].keys())
    return ['%s/%s/%s.html' % (SITE, l, slug_of(k)) for k in keys for l in LANGS] + ['%s/%s/countries.html' % (SITE, l) for l in LANGS]


if __name__ == '__main__':
    n = Site().build()
    print('build_countries: %d pages' % n)
