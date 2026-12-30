const current = document.querySelector('.overview');
const history = document.querySelector('#evolution');
const frame = document.querySelector('#evolution-frame');
const heading = document.querySelector('#evolution-title');
const versions = [...document.querySelectorAll('.versions a')];

function updateEdition() {
 const selection = location.hash.slice(1);
 const historical = /^1[.][0-9]$/.test(selection);
 history.hidden = !historical;
 current.hidden = historical;
 for (const anchor of versions) {
   const active = anchor.hash === '#' + (historical ? selection : '2.0');
   if (active) anchor.setAttribute('aria-current', 'true');
   else anchor.removeAttribute('aria-current');
 }
 if (historical) {
   heading.textContent = '双域协同演化史 · ' + selection;
   document.title = '双域协同演化史 · ' + selection;
   const target = new URL('evolution.html#' + selection, location.href).href;
   if (frame.getAttribute('src') !== target) frame.src = target;
 } else {
   document.title = '双域协同 2.0 · AWM';
   if (selection === '2.0') document.getElementById(selection)?.scrollIntoView();
 }
}

window.addEventListener('message', event => {
 if (event.origin !== location.origin || event.source !== frame.contentWindow) return;
 const msg = event.data;
 if (!msg || typeof msg !== 'object') return;
 if (msg.type === 'dual-history-size' && Number.isSafeInteger(msg.height) && msg.height >= 200) {
   frame.style.height = Math.min(msg.height, 16000) + 'px';
 }
 if (msg.type === 'dual-history-version' && /^1[.][0-9]$/.test(msg.version)) {
   location.hash = msg.version;
 }
});
window.addEventListener('hashchange', updateEdition);
updateEdition();
