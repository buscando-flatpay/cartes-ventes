// Reconnexion au portail Flatpay quand la session a expiré (Claude in Chrome).
// Le lanceur définit avant ce code : window.CONNEXION = {email:'prenom.nom@flatpay.fr'}
// La page de connexion Flatpay ne demande que l'adresse e-mail puis « Se connecter » : la session Microsoft/Google
// de Chrome fait le reste. Ce script ne saisit QUE l'adresse e-mail, uniquement sur un domaine flatpay, et
// s'arrête dès qu'il voit un mot de passe, un code ou autre chose qu'il ne connaît pas.
// Réponses : DEJA_CONNECTE | CLIC_FAIT (la page change : attendre ~12 s puis vérifier qu'on est sur portal.flatpay.fr) | CONNEXION_KO <raison>
(async () => {
const C = window.CONNEXION || {};
const sleep = t => new Promise(r => setTimeout(r, t));
const waitFor = async (f, ms) => { const t = Date.now(); while (Date.now() - t < ms) { const v = f(); if (v) return v; await sleep(250); } return null; };
const vis = el => !!el && el.offsetParent !== null && getComputedStyle(el).visibility !== 'hidden';
const h = location.hostname;
if (h === 'portal.flatpay.fr' && !/login|signin|auth/i.test(location.pathname)) return 'DEJA_CONNECTE';
if (!/(^|\.)flatpay\.(fr|com)$/.test(h)) return 'CONNEXION_KO page inattendue (' + h + ') : rien saisi';
if (!/^[^@\s]+@flatpay\.(fr|com)$/i.test(C.email || '')) return 'CONNEXION_KO adresse e-mail absente ou non Flatpay';
const champs = () => [...document.querySelectorAll('input')].filter(vis);
await waitFor(() => champs().length, 10000);
if (champs().some(i => i.type === 'password')) return 'CONNEXION_KO la page demande un mot de passe : rien saisi';
if (champs().some(i => /otp|code/i.test((i.name || '') + (i.id || '') + (i.autocomplete || '')))) return 'CONNEXION_KO la page demande un code : rien saisi';
const mail = champs().find(i => i.type === 'email' || /mail|user|login|identifiant/i.test((i.name || '') + (i.id || '') + (i.placeholder || '') + (i.autocomplete || '')));
if (!mail || champs().filter(i => !['hidden', 'checkbox', 'radio', 'submit', 'button'].includes(i.type)).length !== 1) return 'CONNEXION_KO formulaire inattendu : rien saisi';
mail.focus();
const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
set.call(mail, C.email);
mail.dispatchEvent(new Event('input', { bubbles: true }));
mail.dispatchEvent(new Event('change', { bubbles: true }));
await sleep(400);
const btn = [...document.querySelectorAll('button, input[type=submit]')].filter(vis)
  .find(b => /connect|continu|suivant|valider|log ?in|sign ?in/i.test(b.innerText || b.value || ''));
if (btn) btn.click(); else if (mail.form) mail.form.requestSubmit(); else return 'CONNEXION_KO bouton « Se connecter » introuvable';
return 'CLIC_FAIT';
})();
