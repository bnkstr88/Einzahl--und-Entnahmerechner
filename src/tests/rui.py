# Oberflächentest der geführten Ansicht „Schnell“ (Playwright). Aufruf: python3 tests/rui.py [datei.html]
from playwright.sync_api import sync_playwright
import os, sys, json
F = sys.argv[1] if len(sys.argv) > 1 else 'anspar-entnahme-rechner.html'
KEY = 'aer-view-demo2' if 'beispiel' in F else 'aer-view2'
fails = []
def ok(c, msg):
    print(('OK   ' if c else 'FEHL ') + msg)
    if not c: fails.append(msg)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 390, 'height': 900}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    url = 'file://' + os.getcwd() + '/' + F
    pg.goto(url); pg.evaluate(f'localStorage.setItem("{KEY}", "easy")'); pg.reload(); pg.wait_for_timeout(4500)
    E = pg.evaluate
    ok(E('document.querySelectorAll("[data-view]").length') == 2, 'nur noch zwei Ansichten')
    ok(E('!document.getElementById("qk").hidden') and E(f'localStorage.getItem("{KEY}")') == 'quick', 'gespeichertes „Einfach“ landet bei „Schnell“')
    if not os.path.exists('tests/params.json'): open('tests/params.json', 'w').write(E('JSON.stringify(readParams())'))
    vis = lambda sel: E('(s)=>{const e=document.querySelector(s); return !!e && e.checkVisibility()}', sel)
    inqk = lambda id: E(f'!!document.querySelector("#qk #{id}")')
    go = lambda n: (E(f'document.querySelector("[data-qgo=\'{n}\']").click()'), pg.wait_for_timeout(400))
    openm = lambda: E('document.querySelectorAll("#qk details.qk-more").forEach(d=>d.open=true)')
    ST0 = E('!document.getElementById("qk-st").open')
    # Schritt 1
    ok(inqk('sg') and not vis('#sg') and E('document.getElementById("qm-1").textContent.length') > 3, 'Heute: Gehalt und Mehrverdienst zugeklappt, Summary mit Wert')
    FACT = "age0 inc0 cap contrib pens ppkv0 ktg debt lz lzb lrate lshare lsond lsshare rv rdebt rrate rrent rkost rlz rlzb hv hshare net".split()
    ok(E('(ids)=>ids.every(i=>!document.getElementById(i).checkVisibility() || !document.querySelector("#qk #"+i))', FACT) and vis('#cap-n') and vis('#age0-n'), 'Schnell: bekannte Werte ohne Regler, Zahlenfeld da')
    E('(()=>{const e=document.getElementById("cap-n");e.focus();e.value="250.000";e.dispatchEvent(new Event("input",{bubbles:true}));e.dispatchEvent(new Event("change",{bubbles:true}));e.blur()})()'); pg.wait_for_timeout(300)
    ok(abs(E('+document.getElementById("cap").value') - 250000) < 1, 'Zahlenfeld setzt den Wert (Depot 250.000 €)')
    # Schritt 2
    go(2); E('document.querySelector("#qk [data-yn=pOn] [data-v=\'1\']").click()'); E('document.querySelector("#qk [data-kvm=pkv]").click()'); pg.wait_for_timeout(300)
    ok(vis('[data-qpkvg="3.5"]') and inqk('pkv-h'), 'Rente: PKV-Steigerung sichtbar, mit PKV-Box')
    E('document.querySelector("[data-qpkvg=\'2.5\']").click()'); ok(E('+document.getElementById("pkvg").value') == 2.5, 'PKV-Knopf setzt 2,5 %')
    openm(); E('document.querySelector("#qk [data-ptm=auto]").click()'); pg.wait_for_timeout(200)
    ok(vis('#tg') and not vis('#ptax'), 'Steuer nach Tarif: Tarifsteigerung sichtbar, eigener Satz aus')
    E('document.querySelector("#qk [data-ptm=fix]").click()'); pg.wait_for_timeout(200); ok(vis('#ptax') and not vis('#tg'), 'Eigener Satz: Steuersatz sichtbar')
    E('document.querySelector("[data-qpg=\'0\']").click()'); ok(E('+document.getElementById("pg").value') == 0 and 'Steuer' in E('document.getElementById("qm-2").textContent'), 'Rentensteigerung 0 % und Summary')
    E('document.querySelector("[data-qpg=\'2\']").click()')
    E('document.querySelector("#qk [data-kvm=gkv]").click()'); pg.wait_for_timeout(200); ok(vis('#pkv') and not vis('[data-qpkvg="3.5"]'), 'GKV: Beitragssatz in Mehr Angaben, PKV-Knöpfe weg')
    E('document.querySelector("#qk [data-kvm=pkv]").click()')
    # Schritt 3
    go(3); E('document.querySelector("#qk [data-yn=home] [data-v=\'1\']").click()'); E('document.querySelector("#qk [data-yn=rOn] [data-v=\'1\']").click()'); openm(); pg.wait_for_timeout(300)
    ok(all(vis(s) for s in ['#lz2', '#hv-n', '#hshare-n', '#rlz-n', '#rlzb-n', '#rkost-n', '#rtax']) and not vis('#hv'), 'Haus/Miete: Mehr Angaben vollständig, Hauswert ohne Regler, Anschlusszins mit Regler')
    E('document.querySelector("#qk [data-yn=rOn] [data-v=\'0\']").click()'); pg.wait_for_timeout(200); ok(not vis('#rlz'), 'Miete aus: Mietdetails weg')
    # Schritt 4
    go(4); ok(not E('!!document.querySelector("#qk [data-scen]")'), 'Plan: keine Börsenfrage mehr')
    E('document.querySelector("[data-qgap=fix]").click()'); pg.wait_for_timeout(200)
    ok(not E('document.getElementById("gapOn").checked') and vis('#net-n') and not vis('#net') and E('!document.getElementById("net").disabled'), 'Fester Betrag: Zahlenfeld da, Rentenlücke aus')
    E('document.querySelector("[data-qgap=\'120\']").click()'); pg.wait_for_timeout(200)
    ok(E('document.getElementById("gapOn").checked') and E('+document.getElementById("gapPct").value') == 120 and not vis('#net-n'), '120 %: Rentenlücke an, Regler weg')
    openm(); E('document.querySelector("[data-qwm=fix]").click()'); pg.wait_for_timeout(200); ok(vis('#age1') and vis('#ter') and not vis('#dfloor'), 'fest: Planung bis/Kosten da, Mindestrate weg')
    E('document.querySelector("[data-qwm=dyn]").click()'); pg.wait_for_timeout(200); ok(vis('#dfloor') and 'Mindestrate' in E('document.getElementById("qm-5").textContent'), 'flexibel: Mindestrate da und in Summary')
    # Ergebnis
    go(5); pg.wait_for_timeout(9000)
    ok(E('document.querySelectorAll("#qk-res [data-qsc]").length') == 2 and '…' not in E('document.getElementById("qk-res").innerText'), 'Ergebnis: zwei Kacheln mit Zahlen')
    E('document.querySelector("#qk-res [data-qsc=v]").click()'); pg.wait_for_timeout(600)
    ok(E('document.querySelector("#sec-markt [data-scen][aria-pressed=true]").dataset.scen') == 'v' and E('+document.getElementById("re").value') == 5, 'Kachel „Vorsichtig“ stellt den Markt um')
    E('document.querySelector("#qk-res [data-qsc=o]").click()'); pg.wait_for_timeout(600); ok(E('document.querySelector("#sec-markt [data-scen][aria-pressed=true]").dataset.scen') == 'o', 'Kachel „Normal“')
    E('document.querySelector("[data-qinf=\'4\']").click()'); pg.wait_for_timeout(300)
    ok(E('+document.getElementById("inf").value') == 4 and vis('#qk-band') and '4' in E('document.getElementById("qk-band-t").textContent'), 'Inflation 4 %: Band am Urteil')
    E('document.querySelector("#qk-res [data-qsc=v]").click()'); pg.wait_for_timeout(300); ok(E('+document.getElementById("inf").value') == 4, 'Marktwechsel lässt die Inflation stehen')
    E('document.getElementById("qk-band-inf").click()'); pg.wait_for_timeout(300); ok(E('+document.getElementById("inf").value') == 2 and not vis('#qk-band'), 'Band: Inflation zurück auf 2 %')
    ok(E('!!document.querySelector("#qk-st #stress-p")') and ST0, 'Härtetest im Ergebnis, anfangs zugeklappt')
    E('document.getElementById("qk-st").open=true'); E('document.querySelector("#qk [data-stress=cgfc]").click()'); pg.wait_for_timeout(9000)
    ok(vis('#qk-band') and 'Finanzkrise' in E('document.getElementById("qk-band-t").textContent') and E('document.querySelectorAll("#qk-res .tag").length') == 2 and 'Aktiv' in E('document.getElementById("qm-st").textContent'), 'Härtetest aktiv: Band, Hinweis an beiden Kacheln, Summary')
    E('document.getElementById("qk-band-st").click()'); pg.wait_for_timeout(500); ok(E('document.querySelector("#stress-p [data-stress][aria-pressed=true]").dataset.stress') == 'none' and not vis('#qk-band'), '„Test beenden“')
    # eigene Renditen bleiben erhalten
    E('document.querySelector("[data-view=full]").click()'); pg.wait_for_timeout(500)
    ok(E('getComputedStyle(document.getElementById("cap")).display') != 'none' and E('getComputedStyle(document.getElementById("debt")).display') != 'none', 'Ausführlich: Regler für bekannte Werte weiter da')
    E('(()=>{const e=document.getElementById("re");e.value=6.5;e.dispatchEvent(new Event("input",{bubbles:true}))})()'); pg.wait_for_timeout(300)
    ok(E('document.querySelector("#sec-markt [data-scen][aria-pressed=true]").dataset.scen') == 'e', 'Ausführlich: eigene Rendite → „Individuell“')
    E('document.querySelector("[data-view=quick]").click()'); pg.wait_for_timeout(9000)
    ok('Deine Annahmen' in E('document.getElementById("qk-res").innerText'), 'Schnell: Kachel „Deine Annahmen“')
    E('document.querySelector("#qk-res [data-qsc=v]").click()'); pg.wait_for_timeout(9000)
    ok(E('+document.getElementById("re").value') == 5 and 'Deine Annahmen' in E('document.getElementById("qk-res").innerText') and '…' not in E('document.getElementById("qk-res").innerText'), 'Vorsichtig gewählt, eigene Werte gemerkt und weiter verglichen')
    E('document.querySelector("#qk-res [data-qsc=e]").click()'); pg.wait_for_timeout(500)
    ok(E('+document.getElementById("re").value') == 6.5 and E('document.querySelector("#sec-markt [data-scen][aria-pressed=true]").dataset.scen') == 'e' , 'Zurück zu „Deine Annahmen“ stellt sie wieder her')
    pg.screenshot(path='/tmp/t_res.png', full_page=True)
    with pg.expect_download(timeout=60000) as d: E('document.getElementById("pdf-b").click()')
    ok(d.value.path() is not None, 'PDF-Export')
    ok(not errs, 'keine JS-Fehler ' + str(errs[:3]))
    b.close()
print('Ergebnis:', 'alles OK' if not fails else f'{len(fails)} Fehler')
sys.exit(1 if fails else 0)
