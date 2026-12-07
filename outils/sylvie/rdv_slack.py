#!/usr/bin/env python3
"""Sylvie × Sylvain — alerte « agendas à remplir » pour la qualité, dans le channel Slack #sud-est-x-qualité.

Usage : python3 rdv_slack.py rapport_sylvain.json sortie_dossier AAAA-MM-JJ(aujourd'hui) [--test]

- rapport_sylvain.json : le rapport de Sylvain (agents.sylvain.rapport du QG).
- Règle (demande de Quentin, 07/12/2026) : chaque commercial qui a 1 RDV ou moins (0 compris) sur un des
  3 jours relevés par Sylvain (aujourd'hui compris). Anisse Caputo est exclue.
- Écrit dans sortie_dossier : messages.json ({jour, test, alertes, messages:[{dest, dm, url, texte}]}),
  apercu.txt et envoi_1.js (texte + script d'envoi outils/sylvie/slack.js), seulement s'il y a des alertes.
- --test : le message part dans l'espace perso de Quentin (« Quentin Dicharry (you) ») avec en tête
  « [ESSAI — message prévu pour #sud-est-x-qualité] ». Rien n'est posté dans le channel.
Sortie : « RIEN » (aucune alerte, rien à envoyer), « PERIME » (rapport pas d'aujourd'hui) ou « 1 MESSAGE ».
"""
import json, os, sys
from datetime import date

EQUIPE = 'T06TFEQQ0UV'
QUENTIN = ('Quentin Dicharry', 'D099DHUJW2X')
CHANNEL = ('sud-est-x-qualité', 'C0A7ENM2GHX')   # relevé le 07/12/2026
EXCLUS = {'Anisse Caputo'}
SEUIL = 1   # alerte si RDV <= SEUIL sur un jour
JOURS = ['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche']


def libelle(iso):
    d = date.fromisoformat(iso)
    return f"{JOURS[d.weekday()]} {d.strftime('%d/%m')}"


def alertes(rap):
    out = []
    for c in rap.get('commerciaux', []):
        if c['nom'] in EXCLUS: continue
        for j in rap.get('jours', []):
            n = c.get('par_jour', {}).get(j, 0)
            if n <= SEUIL: out.append({'sales': c['nom'], 'jour': j, 'rdv': n})
    out.sort(key=lambda a: (a['jour'], a['rdv'], a['sales']))
    return out


def texte(al, jour):
    lignes = ['Coucou la qualité,', f"Petit point sur les rdvs de mon équipe ({libelle(jour)}) :", '']
    lignes += [f"{'🔴' if a['rdv'] == 0 else '🟠'} {a['sales']} a {a['rdv']} rdv {libelle(a['jour'])}" for a in al]
    lignes += ['', 'Pouvez-vous svp remplir leurs agendassssss ?', '', 'Bisous ❤️']
    return '\n'.join(lignes)


def main():
    args = sys.argv[1:]
    test = '--test' in args
    pos = [a for a in args if not a.startswith('--')]
    rap = json.load(open(pos[0], encoding='utf-8'))
    if 'rapport' in rap and 'commerciaux' not in rap: rap = rap['rapport']
    dossier, J = pos[1], pos[2]
    os.makedirs(dossier, exist_ok=True)
    if rap.get('jour') != J:
        json.dump({'jour': J, 'rapport_jour': rap.get('jour'), 'test': test, 'alertes': [], 'messages': []},
                  open(os.path.join(dossier, 'messages.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('PERIME', rap.get('jour')); return
    al = alertes(rap)
    msgs = []
    if al:
        t = texte(al, J)
        dest, dm = QUENTIN if test else CHANNEL
        if test: t = f"[ESSAI — message prévu pour #{CHANNEL[0]}, {libelle(J)}]\n" + t
        msgs.append({'dest': dest, 'dm': dm, 'url': f"https://app.slack.com/client/{EQUIPE}/{dm}", 'texte': t})
    json.dump({'jour': J, 'test': test, 'alertes': al, 'messages': msgs},
              open(os.path.join(dossier, 'messages.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if not msgs:
        open(os.path.join(dossier, 'apercu.txt'), 'w', encoding='utf-8').write('Aucune alerte : rien à envoyer.\n')
        print('RIEN'); return
    base = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'slack.js'), encoding='utf-8').read()
    corps = base[base.index('(async () => {'):]
    m = msgs[0]
    open(os.path.join(dossier, 'envoi_1.js'), 'w', encoding='utf-8').write(
        'window.SLACK_ENVOI=' + json.dumps({'dest': m['dest'], 'dm': m['dm'], 'texte': m['texte']}, ensure_ascii=False)
        + ';\nawait ' + corps)
    open(os.path.join(dossier, 'apercu.txt'), 'w', encoding='utf-8').write(
        f"===== → {m['dest']} ({m['url']})\n{m['texte']}\n")
    print('1 MESSAGE')
    print(m['texte'])


if __name__ == '__main__':
    main()
