const current = document.querySelector('.overview');
const history = document.querySelector('#evolution');
const frame = document.querySelector('#evolution-frame');
const heading = document.querySelector('#evolution-title');
const versions = [...document.querySelectorAll('.versions a')];

// The embedded document grows with its article. Size the preview against
// the reader's viewport, independently of that document's height.
function sizePreview() {
 frame.contentDocument?.documentElement.style.setProperty('--preview-height', window.innerHeight * .92 + 'px');
}
frame.addEventListener('load', sizePreview);
window.addEventListener('resize', sizePreview);

const picker = document.querySelector('#editions');
const button = picker.querySelector('summary');
document.addEventListener('click', event => {
 if (!picker.contains(event.target) || event.target.closest('a')) picker.open = false;
});
document.addEventListener('keydown', event => {
 if (event.key === 'Escape' && picker.open) {
   picker.open = false;
   button.focus();
 }
});
picker.addEventListener('focusout', event => {
 if (event.relatedTarget && !picker.contains(event.relatedTarget)) picker.open = false;
});
function jump(target) {
 target.tabIndex = -1;
 target.focus({preventScroll:true});
 target.scrollIntoView({block:'start'});
}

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
   if (document.activeElement !== document.body) jump(heading);
   else window.scrollTo(0, 0);
 } else {
   document.title = '双域协同 2.0 · AWM';
   if (selection === '2.0') {
     document.querySelector('.brand').focus({preventScroll:true});
     window.scrollTo(0,0);
   } else if (selection) {
     const target = document.getElementById(selection);
     if (target) {
       if (target instanceof HTMLDetailsElement) target.open = true;
       jump(target);
     }
   }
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
