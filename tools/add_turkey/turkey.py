import re, json
R='/home/claude/tanksmart-web/'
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
