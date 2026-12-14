#!/usr/bin/env python3
"""Adds Turkey to TankSmart on a fresh main. Usage: python3 tools/add_turkey/apply.py [repo_root]
Then set Turkey's prices in index.html (prices and pricesPrev), add flag assets/flags/tr.svg (copied by this script),
and run extract_data, split_languages, build_countries, tools/check.py."""
import re, sys, os, shutil
R=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(__file__),'..','..'))+'/'
if "'Turkey'" in open(R+'tools/build_countries.py',encoding='utf-8').read() or '"Turkey"' in open(R+'index.html',encoding='utf-8').read():
    sys.exit('Turkey is already there, nothing to do')
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tr.svg'), R+'assets/flags/tr.svg')
# ===== part 1: index.html =====
L=['sl','en','hr','de','es','it','cs','uk']
NAME={'sl':'Turčija','en':'Turkey','hr':'Turska','de':'Türkei','es':'Turquía','it':'Turchia','cs':'Turecko','uk':'Туреччина'}
KGM='<a href="https://www.kgm.gov.tr/Sayfalar/KGM/SiteEng/Root/ForeignPlates.aspx" target="_blank">kgm.gov.tr</a>'
TOLL={
'sl':('Plačaš po odsekih avtocest ter na nekaterih mostovih in predorih, samo elektronsko prek HGS.<br>Cenik: '+KGM,
      'Račun HGS odpreš na pošti PTT, tudi na mejnih prehodih, ali na banki in nanj naložiš dovolj denarja. Če zapelješ brez HGS ali brez dobroimetja, imaš 15 dni, da plačaš na ivd.gib.gov.tr ali kgm.gov.tr. Neplačane cestnine in kazni plačaj pred odhodom, sicer te carina ne spusti iz države.'),
'en':('Pay per motorway section and on some bridges and tunnels, electronically via HGS only.<br>Price list: '+KGM,
      'Open an HGS account at a PTT post office (also at border crossings) or a bank and top it up with enough credit. If you drive through without HGS or without enough credit, you have 15 days to pay at ivd.gib.gov.tr or kgm.gov.tr. Pay any unpaid tolls and fines before you leave, or customs won\'t let you out of the country.'),
'hr':('Plaćaš po dionicama autocesta te na nekim mostovima i tunelima, samo elektronički preko HGS-a.<br>Cjenik: '+KGM,
      'HGS račun otvoriš u pošti PTT, i na graničnim prijelazima, ili u banci i uplatiš dovoljno sredstava. Ako prođeš bez HGS-a ili bez dovoljno sredstava, imaš 15 dana da platiš na ivd.gib.gov.tr ili kgm.gov.tr. Neplaćene cestarine i kazne plati prije odlaska jer te inače carina ne pusti iz zemlje.'),
'de':('Bezahlt wird pro Autobahnabschnitt sowie an einigen Brücken und Tunneln, nur elektronisch über HGS.<br>Preisliste: '+KGM,
      'Ein HGS-Konto eröffnest du bei der Post PTT, auch an Grenzübergängen, oder bei einer Bank und lädst genug Guthaben auf. Fährst du ohne HGS oder ohne genug Guthaben durch, hast du 15 Tage Zeit, auf ivd.gib.gov.tr oder kgm.gov.tr zu zahlen. Offene Maut und Bußgelder zahlst du vor der Ausreise, sonst lässt dich der Zoll nicht aus dem Land.'),
'es':('Se paga por tramo de autopista y en algunos puentes y túneles, solo de forma electrónica con HGS.<br>Tarifas: '+KGM,
      'La cuenta HGS se abre en Correos PTT, también en los pasos fronterizos, o en un banco, y se recarga con saldo suficiente. Si pasas sin HGS o sin saldo, tienes 15 días para pagar en ivd.gib.gov.tr o kgm.gov.tr. Paga los peajes y multas pendientes antes de salir, o la aduana no te dejará salir del país.'),
'it':('Si paga per tratta autostradale e su alcuni ponti e gallerie, solo elettronicamente con HGS.<br>Tariffe: '+KGM,
      'Il conto HGS si apre negli uffici postali PTT, anche ai valichi di frontiera, o in banca, e va ricaricato con credito sufficiente. Se passi senza HGS o senza credito, hai 15 giorni per pagare su ivd.gib.gov.tr o kgm.gov.tr. Paga pedaggi e multe arretrati prima di partire, altrimenti la dogana non ti lascia uscire dal paese.'),
'cs':('Platí se za úseky dálnic a za některé mosty a tunely, jen elektronicky přes HGS.<br>Ceník: '+KGM,
      'Účet HGS si založíš na poště PTT, i na hraničních přechodech, nebo v bance a nabiješ dost kreditu. Když projedeš bez HGS nebo bez kreditu, máš 15 dní na zaplacení na ivd.gib.gov.tr nebo kgm.gov.tr. Nezaplacené mýtné a pokuty zaplať před odjezdem, jinak tě celníci nepustí ze země.'),
'uk':('Платиш за ділянки автомагістралей і за деякі мости й тунелі, лише електронно через HGS.<br>Тарифи: '+KGM,
      'Рахунок HGS відкриваєш у пошті PTT, зокрема на пунктах пропуску, або в банку й поповнюєш достатньою сумою. Якщо проїзд був без HGS або без коштів, є 15 днів, щоб оплатити на ivd.gib.gov.tr або kgm.gov.tr. Несплачені збори та штрафи сплати до виїзду, інакше митниця не випустить з країни.'),
}
TIP={
'sl':'Cene se razlikujejo po mestih in okrožjih, v Istanbulu tudi med evropsko in azijsko stranjo. Avtoceste in nekateri mostovi so plačljivi samo prek HGS, zato si ga uredi takoj po prihodu.',
'en':'Prices vary between cities and districts, and in Istanbul between the European and Asian sides. Motorways and some bridges can only be paid via HGS, so set it up as soon as you arrive.',
'hr':'Cijene se razlikuju po gradovima i četvrtima, a u Istanbulu i između europske i azijske strane. Autoceste i neki mostovi plaćaju se samo preko HGS-a, pa ga sredi odmah po dolasku.',
'de':'Die Preise unterscheiden sich je nach Stadt und Bezirk, in Istanbul auch zwischen europäischer und asiatischer Seite. Autobahnen und einige Brücken kannst du nur über HGS bezahlen, also richte es gleich nach der Ankunft ein.',
'es':'Los precios cambian según la ciudad y el distrito, y en Estambul entre la parte europea y la asiática. Las autopistas y algunos puentes solo se pagan con HGS, así que contrátalo nada más llegar.',
'it':'I prezzi cambiano da città a città e da quartiere a quartiere, a Istanbul anche tra la parte europea e quella asiatica. Autostrade e alcuni ponti si pagano solo con HGS, quindi attivalo appena arrivi.',
'cs':'Ceny se liší podle města a čtvrti, v Istanbulu i mezi evropskou a asijskou stranou. Dálnice a některé mosty zaplatíš jen přes HGS, takže si ho zařiď hned po příjezdu.',
'uk':'Ціни різняться залежно від міста й району, а в Стамбулі ще й між європейською та азійською частинами. Автомагістралі й деякі мости оплачуються лише через HGS, тож оформи його одразу після приїзду.',
}
q=lambda s:s.replace("\\","\\\\").replace("'","\\'")
p=R+'index.html'; h=open(p,encoding='utf-8').read()
def rep1(a,b):
    global h; assert h.count(a)==1,(a[:80],h.count(a)); h=h.replace(a,b)
# region
rep1('"Ukraine":"east","Moldova":"east","Belarus":"east"','"Ukraine":"east","Moldova":"east","Belarus":"east",\n  "Turkey":"south"')
# prices (current) and previous week: insert after Moldova line in each
cur=re.search(r'\n  "Moldova":\s+\{flag:.*?\},?\n',h); assert cur
line=cur.group(0)
new=line.rstrip('\n'); new=new if new.endswith(',') else new+','
h=h.replace(line, new+'\n  "Turkey":       {flag:\'🇹🇷\', b95:1.351, b98:null, diesel:1.550},\n',1)
prev=re.search(r'\n  "Moldova": \{b95:[^}]*\},?\n',h); assert prev
line=prev.group(0); new=line.rstrip('\n'); new=new if new.endswith(',') else new+','
h=h.replace(line,new+'\n  "Turkey": {b95:1.351, b98:null, diesel:1.550},\n',1)
# toll entry before Ukraine
gr=re.search(r"\n  \{flag:'🇬🇷', type:'toll',(.*?)\}\},\n",h).group(0)
badge={l:re.search(r"\b%s:\{name:'[^']*',badge:'([^']*)'"%l,gr).group(1) for l in L}
ent="  {flag:'🇹🇷', type:'toll', "+", ".join("%s:{name:'%s',badge:'%s',prices:'%s',note:'%s'}"%(l,q(NAME[l]),q(badge[l]),q(TOLL[l][0]),q(TOLL[l][1])) for l in L)+"},\n"
i=h.index("\n  {flag:'🇺🇦', type:")
h=h[:i+1]+ent+h[i+1:]
# tips + countries per language block in T
t0=h.index('var T = {')
for l in L:
    m=re.search(r"\n  %s:\{"%l,h[t0:]); s=t0+m.start()
    nxt=[t0+x.start() for x in re.finditer(r"\n  (sl|en|hr|de|es|it|cs|uk):\{",h[t0:]) if t0+x.start()>s]
    e=nxt[0] if nxt else h.index('\n};',s)
    blk=h[s:e]
    j=blk.index("{flag:'🇺🇦',c:")
    ls=blk.rfind('\n',0,j)+1; indent=blk[ls:j]
    blk=blk[:ls]+indent+"{flag:'🇹🇷',c:'%s',t:'%s'},\n"%(q(NAME[l]),q(TIP[l]))+blk[ls:]
    k=blk.index('countries:{'); k2=blk.index('}',k)
    blk=blk[:k2]+',"Turkey":"%s"'%NAME[l]+blk[k2:]
    h=h[:s]+blk+h[e:]
open(p,'w',encoding='utf-8').write(h)
print('index ok', badge)

# ===== part 2: guides =====
L=['sl','en','hr','de','es','it','cs','uk']
NAME={'sl':'Turčija','en':'Turkey','hr':'Turska','de':'Türkei','es':'Turquía','it':'Turchia','cs':'Turecko','uk':'Туреччина'}
WIN={
'en':'For cars there is no winter tyre obligation. From 15 Nov to 15 Apr winter tyres are mandatory only for commercial vehicles carrying passengers or goods between cities, foreign ones included.',
'sl':'Za osebne avtomobile zimske gume niso obvezne. Od 15. 11. do 15. 4. so obvezne samo za gospodarska vozila, ki prevažajo potnike ali blago med mesti, tudi za tuja.',
'hr':'Za osobne automobile zimske gume nisu obvezne. Od 15. 11. do 15. 4. obvezne su samo za gospodarska vozila koja prevoze putnike ili robu između gradova, uključujući strana.',
'de':'Für Pkw gibt es keine Winterreifenpflicht. Vom 15.11. bis 15.4. sind Winterreifen nur für Nutzfahrzeuge Pflicht, die Personen oder Güter zwischen Städten befördern, auch für ausländische.',
'es':'Para turismos no hay obligación de neumáticos de invierno. Del 15 nov al 15 abr solo son obligatorios para vehículos comerciales que transportan pasajeros o mercancías entre ciudades, también los extranjeros.',
'it':'Per le auto non c\'è obbligo di gomme invernali. Dal 15 nov al 15 apr sono obbligatorie solo per i veicoli commerciali che trasportano passeggeri o merci tra città, anche stranieri.',
'cs':'Pro osobní auta zimní pneumatiky povinné nejsou. Od 15. 11. do 15. 4. jsou povinné jen pro užitková vozidla, která vozí cestující nebo zboží mezi městy, i pro zahraniční.',
'uk':'Для легкових авто зимові шини не обов\'язкові. З 15.11 до 15.04 вони обов\'язкові лише для комерційного транспорту, що перевозить пасажирів або вантажі між містами, зокрема іноземного.'}
EQ={
'sl':'Turški prometni pravilnik za avtomobile zahteva gasilni aparat z vsaj 1 kg suhega prahu, prvo pomoč in dva varnostna trikotnika. Prometna policija to preverja, zato imej vse s seboj tudi s tujim avtom.',
'en':'The Turkish traffic regulation requires cars to carry a fire extinguisher with at least 1 kg of dry powder, a first-aid kit and two warning triangles. Traffic police check them, so carry all of it in a foreign car too.',
'hr':'Turski prometni pravilnik za automobile traži aparat za gašenje s najmanje 1 kg suhog praha, prvu pomoć i dva sigurnosna trokuta. Prometna policija to provjerava, pa sve to imaj i u stranom autu.',
'de':'Die türkische Verkehrsordnung schreibt für Pkw einen Feuerlöscher mit mindestens 1 kg Pulver, einen Verbandskasten und zwei Warndreiecke vor. Die Verkehrspolizei kontrolliert das, also nimm alles auch im ausländischen Auto mit.',
'es':'El reglamento de tráfico turco exige en los turismos un extintor de al menos 1 kg de polvo seco, un botiquín y dos triángulos de emergencia. La policía de tráfico lo comprueba, así que llévalo todo también en un coche extranjero.',
'it':'Il regolamento stradale turco richiede per le auto un estintore con almeno 1 kg di polvere, un kit di pronto soccorso e due triangoli. La polizia stradale li controlla, quindi portali anche con un\'auto straniera.',
'cs':'Turecký dopravní předpis vyžaduje v osobních autech hasicí přístroj s alespoň 1 kg prášku, lékárničku a dva výstražné trojúhelníky. Dopravní policie to kontroluje, takže to všechno vezi i v zahraničním autě.',
'uk':'Турецькі правила дорожнього руху вимагають мати в легковому авто вогнегасник щонайменше з 1 кг порошку, аптечку й два знаки аварійної зупинки. Дорожня поліція це перевіряє, тож усе це варто мати й в іноземному авто.'}
VT={
'en':'In Turkey, motorways and some bridges and tunnels are paid only electronically via HGS, foreign cars included. You open an account at a PTT post office, also at border crossings, or at a bank.',
'sl':'V Turčiji avtoceste ter nekatere mostove in predore plačaš samo elektronsko prek HGS, tudi s tujim avtom. Račun odpreš na pošti PTT, tudi na mejnih prehodih, ali na banki.',
'hr':'U Turskoj se autoceste te neki mostovi i tuneli plaćaju samo elektronički preko HGS-a, i za strane automobile. Račun otvoriš u pošti PTT, i na graničnim prijelazima, ili u banci.',
'de':'In der Türkei zahlst du Autobahnen sowie einige Brücken und Tunnel nur elektronisch über HGS, auch mit ausländischem Auto. Das Konto eröffnest du bei der Post PTT, auch an Grenzübergängen, oder bei einer Bank.',
'es':'En Turquía las autopistas y algunos puentes y túneles solo se pagan de forma electrónica con HGS, también con coche extranjero. La cuenta se abre en Correos PTT, también en los pasos fronterizos, o en un banco.',
'it':'In Turchia autostrade e alcuni ponti e gallerie si pagano solo elettronicamente con HGS, anche con un\'auto straniera. Il conto si apre negli uffici postali PTT, anche ai valichi di frontiera, o in banca.',
'cs':'V Turecku se dálnice a některé mosty a tunely platí jen elektronicky přes HGS, i se zahraničním autem. Účet si založíš na poště PTT, i na hraničních přechodech, nebo v bance.',
'uk':'У Туреччині автомагістралі та деякі мости й тунелі оплачуються лише електронно через HGS, зокрема для іноземних авто. Рахунок відкриваєш у пошті PTT, також на пунктах пропуску, або в банку.'}
SRC_W='<a href="https://www.alomaliye.com/2017/04/01/kis-lastigi-kullanma-zorunlulugu-ile/" target="_blank" rel="noopener">Tebliğ (RG 4. 10. 2025)</a>'
SRC_E='<a href="https://www.alomaliye.com/wp-content/uploads/2000/07/karayollari-trafik-04-11-2025.pdf" target="_blank" rel="noopener">Karayolları Trafik Yönetmeliği</a>'

def sections(h):
    idx=[(m.start(),m.group(1)) for m in re.finditer(r'id="section-(\w\w)"',h)]
    out={}
    for n,(s,l) in enumerate(idx):
        e=idx[n+1][0] if n+1<len(idx) else len(h); out[l]=(s,e)
    return out

def add_cards(fn, make):
    p=R+fn; h=open(p,encoding='utf-8').read()
    assert 'flags/tr.svg' not in h
    sec=sections(h); assert set(sec)==set(L),sec.keys()
    for l in sorted(L,key=lambda x:-sec[x][0]):
        s,e=sec[l]; part=h[s:e]
        cards=[(m.start(),m.end(),m.group(0)) for m in re.finditer(r'\n      <div class="wc" data-name="[^"]*">.*?\n      </div>',part,re.S)]
        ua=[c for c in cards if 'flags/ua.svg' in c[2]][0][2]
        es=[c for c in cards if 'flags/es.svg' in c[2]][0]
        nx=part.find('class="wreg-h"',es[1]); nx=len(part) if nx<0 else nx
        last=[c for c in cards if c[0]>=es[0] and c[0]<nx][-1]
        card=make(l,ua).replace('data-name="%s"'%re.search(r'data-name="([^"]*)"',ua).group(1),'data-name="%s"'%NAME[l].lower())
        part=part[:last[1]]+card+part[last[1]:]
        h=h[:s]+part+h[e:]
    open(p,'w',encoding='utf-8').write(h)

def wmake(l,ua):
    c=ua.replace('flags/ua.svg','flags/tr.svg')
    c=re.sub(r'<h3>[^<]*</h3>','<h3>%s</h3>'%NAME[l],c)
    c=re.sub(r'<p>.*?</p>','<p>%s</p>'%WIN[l],c,count=1,flags=re.S)
    c=re.sub(r'(<div class="wc-src">[^<]*)<a [^>]*>[^<]*</a>',lambda m:m.group(1)+SRC_W,c)
    return c
def emake(l,ua):
    c=ua.replace('flags/ua.svg','flags/tr.svg')
    c=re.sub(r'<h3>[^<]*</h3>','<h3>%s</h3>'%NAME[l],c)
    items=re.findall(r'\n\s*<li class="s-req">.*?</li>',c)
    assert len(items)==4,(l,items)
    tri,fa,fe=items[0],items[1],items[2]
    tri=re.sub(r'<b>([^<]*)</b>',lambda m:'<b>%s (2)</b>'%m.group(1),tri)
    c=re.sub(r'\n\s*<li class="s-no">.*?</li>','',c)
    c=re.sub(r'(\n\s*<li class="s-req">.*?</li>)+',tri+fa+fe,c,count=1,flags=re.S)
    c=re.sub(r'<p>.*?</p>','<p>%s</p>'%EQ[l],c,count=1,flags=re.S)
    c=re.sub(r'(<div class="wc-src">[^<]*)<a [^>]*>[^<]*</a>',lambda m:m.group(1)+SRC_E,c)
    return c
add_cards('winter-tyres.html',wmake)
add_cards('car-equipment.html',emake)

# vignettes-tolls: add to toll row + paragraph after table
p=R+'vignettes-tolls.html'; h=open(p,encoding='utf-8').read(); sec=sections(h)
for l in sorted(L,key=lambda x:-sec[x][0]):
    s,e=sec[l]; part=h[s:e]
    rows=re.findall(r'<tr><td style="white-space:normal">[^<]*</td><td>([^<]*)</td></tr>',part)
    row=rows[1]
    names=[x.strip() for x in row.split(',')]; names.append(NAME[l])
    part=part.replace('<td>'+row+'</td>','<td>'+', '.join(names)+'</td>',1)
    t=part.index('</table>',part.index(row[:20]) if False else 0)
    # first table in section
    t=part.index('</table>')+len('</table>')
    part=part[:t]+'\n      <p>%s</p>'%VT[l]+part[t:]
    h=h[:s]+part+h[e:]
open(p,'w',encoding='utf-8').write(h)
print('guides ok')

# --- uk order fix in vignettes guide
p=R+'vignettes-tolls.html'; h=open(p,encoding='utf-8').read()
h=h.replace('Сербія, Франція, Хорватія, Туреччина</td>','Сербія, Туреччина, Франція, Хорватія</td>'); open(p,'w',encoding='utf-8').write(h)
# --- country pages: ISO and neighbours
p=R+'tools/build_countries.py'; s=open(p,encoding='utf-8').read()
s=s.replace("'Belarus':'by'}","'Belarus':'by','Turkey':'tr'}",1)
s=re.sub(r"(\n 'Bulgaria': \[[^\]]*)\]",lambda m:m.group(1)+",'Turkey']",s,count=1)
s=re.sub(r"(\n 'Greece': \[[^\]]*)\]",lambda m:m.group(1)+",'Turkey']",s,count=1)
s=s.replace(" 'Belarus': [],\n"," 'Belarus': [],\n 'Turkey': ['Bulgaria','Greece'],\n",1)
open(p,'w',encoding='utf-8').write(s)
# --- 42 -> 43 country count (never in blog.html or changes.html history)
pat=re.compile(r'(?<![\d.,€#\-])42(?=(\s|&nbsp;)(držav|countries|zemlj|zemí|Länder|Ländern|países|paesi|країн|evropsk|europsk|europäisch|evropských|European|europe|Europe|europei|europeos|država|države|zemalja|zemljama|zemích|zemi|krajin))')
for f in ['index.html','about.html','car-equipment.html','winter-tyres.html','guides.html','fuel-labels.html','fuel-saving.html','vignettes-tolls.html','privacy.html','ev-charging.html','tools/split_languages.py','tools/build_countries.py']:
    try: t=open(R+f,encoding='utf-8').read()
    except FileNotFoundError: continue
    t2,n=pat.subn('43',t)
    if n: open(R+f,'w',encoding='utf-8').write(t2); print(f,n)

print('apply ok')
