import re
R='/home/claude/tanksmart-web/'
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
