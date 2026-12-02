// L'Écho du Pentagone — comportements communes à toutes les pages (aucun cookie, aucun suivi)
(() => {
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => [...c.querySelectorAll(s)];

  // ---------- Menu mobile : bouton accessible au clavier, Échap pour fermer ----------
  const burger = $('.burger'), voile = $('.voile'), menu = $('#menu-principal');
  if (burger && menu) {
    const ouvrir = oui => {
      document.body.classList.toggle('menu-ouvert', oui);
      burger.setAttribute('aria-expanded', oui);
      voile.hidden = !oui;
      if (oui) ($('a, input', menu) || menu).focus(); else burger.focus();
    };
    burger.addEventListener('click', () => ouvrir(burger.getAttribute('aria-expanded') !== 'true'));
    voile.addEventListener('click', () => ouvrir(false));
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && document.body.classList.contains('menu-ouvert')) ouvrir(false); });
  }

  // ---------- Bandeau « En continu » : bouton pause (mémorisé pour la visite) ----------
  const pause = $('.pause'), continu = $('.continu');
  if (pause && continu) {
    const regler = oui => { continu.classList.toggle('en-pause', oui); pause.setAttribute('aria-pressed', oui);
      pause.setAttribute('aria-label', oui ? 'Reprendre le défilement' : 'Mettre en pause le défilement'); };
    let stocke = null; try { stocke = sessionStorage.getItem('bandeau-pause'); } catch (e) {}
    regler(stocke === '1');
    pause.addEventListener('click', () => { const oui = !continu.classList.contains('en-pause'); regler(oui);
      try { sessionStorage.setItem('bandeau-pause', oui ? '1' : '0'); } catch (e) {} });
  }

  // ---------- Vidéos : chargées seulement au clic (accueil, page Vidéos, article sur mobile) ----------
  $$('.lance-video').forEach(b => b.addEventListener('click', () => {
    const video = document.createElement('video');
    Object.assign(video, { src: b.dataset.video, poster: $('img', b).src, controls: true, playsInline: true, autoplay: true });
    video.setAttribute('aria-label', b.getAttribute('aria-label') || 'Vidéo');
    b.replaceWith(video); video.focus(); video.play().catch(() => {});
  }));
  // Article sur grand écran : la vidéo de la colonne de droite ne se charge que si elle est affichée
  const v = $('.art-media video');
  if (v && getComputedStyle(v.parentElement).display !== 'none') { v.poster = v.dataset.poster; v.src = v.dataset.src; }

  // ---------- Listes longues : 24 articles, puis « Voir plus » ----------
  $$('.grille[data-par-page]').forEach(grille => {
    const pas = +grille.dataset.parPage, cartes = $$('.carte', grille), bouton = $('.voir-plus', grille.parentElement);
    if (!bouton || cartes.length <= pas) return;
    let montre = pas;
    const maj = () => { cartes.forEach((c, i) => c.hidden = i >= montre); bouton.hidden = montre >= cartes.length;
      bouton.textContent = `Voir plus d'articles (${cartes.length - montre} restants)`; };
    bouton.addEventListener('click', () => { const premier = cartes[montre]; montre += pas; maj(); premier && premier.focus(); });
    maj();
  });

  // ---------- À la une : diaporama (pause si l'utilisateur interagit ou préfère moins d'animations) ----------
  const piste = $('#une'), points = $$('.points button');
  if (piste && points.length) {
    const aller = i => piste.scrollTo({ left: piste.clientWidth * i, behavior: 'smooth' });
    const marquer = () => { const i = Math.round(piste.scrollLeft / piste.clientWidth);
      points.forEach((b, k) => { b.classList.toggle('on', k === i); b.setAttribute('aria-current', k === i); }); };
    points.forEach(b => b.addEventListener('click', () => { stop(); aller(+b.dataset.i); }));
    piste.addEventListener('scroll', marquer, { passive: true }); marquer();
    const calme = matchMedia('(prefers-reduced-motion: reduce)').matches;
    let auto = calme ? null : setInterval(() => aller((Math.round(piste.scrollLeft / piste.clientWidth) + 1) % points.length), 7000);
    const stop = () => { clearInterval(auto); auto = null; };
    ['pointerdown', 'focusin', 'mouseenter'].forEach(ev => piste.addEventListener(ev, stop, { once: true }));
  }
})();
