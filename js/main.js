/* ============================================================
   MCM Flexible Stone - Main JavaScript
   Shared functionality across all pages
   ============================================================ */
document.addEventListener('DOMContentLoaded', () => {

  // ── Mobile Menu Toggle ────────────────────────────
  const toggle = document.querySelector('.mobile-toggle');
  const nav = document.querySelector('.nav-links');
  if (toggle && nav) {
    toggle.addEventListener('click', () => nav.classList.toggle('open'));
    document.querySelectorAll('.nav-links a').forEach(link => {
      link.addEventListener('click', () => nav.classList.remove('open'));
    });
  }

  // ── FAQ Accordion ─────────────────────────────────
  document.querySelectorAll('.faq-q').forEach(btn => {
    btn.addEventListener('click', () => {
      const item = btn.parentElement;
      const wasOpen = item.classList.contains('open');
      document.querySelectorAll('.faq-item').forEach(i => i.classList.remove('open'));
      if (!wasOpen) item.classList.add('open');
    });
  });

  // ── Floating WhatsApp ─────────────────────────────
  const waBtn = document.querySelector('.float-wa');
  const waPopup = document.querySelector('.float-wa-popup');
  if (waBtn && waPopup) {
    waBtn.addEventListener('click', () => waPopup.classList.toggle('show'));
    document.addEventListener('click', (e) => {
      if (!waBtn.contains(e.target) && !waPopup.contains(e.target)) {
        waPopup.classList.remove('show');
      }
    });
  }

  // ── Lazy Loading Images ───────────────────────────
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          const img = entry.target;
          const src = img.dataset.src;
          if (src) { img.src = src; img.removeAttribute('data-src'); }
          observer.unobserve(img);
        }
      });
    }, { rootMargin: '200px' });
    document.querySelectorAll('img[data-src]').forEach(img => observer.observe(img));
  }

  // ── Current Page Active Nav ───────────────────────
  const currentPath = location.pathname.split('/').pop() || './';
  document.querySelectorAll('.nav-links a').forEach(link => {
    if (link.getAttribute('href') === currentPath) {
      link.classList.add('active');
    }
  });

  // ── Smooth Scroll for Anchor Links ────────────────
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
      const target = document.querySelector(this.getAttribute('href'));
      if (target) { e.preventDefault(); target.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
    });
  });

  // ── Language Switcher (single dropdown) ────────────
  const navLinks = document.querySelector('.nav-links');
  if (navLinks) {
    let path = location.pathname;
    let cur = 'en';
    let base = path;
    if (path.startsWith('/ru/')) { cur = 'ru'; base = path.slice(3); }
    else if (path.startsWith('/zh/')) { cur = 'zh'; base = path.slice(3); }
    else if (path.startsWith('/ko/')) { cur = 'ko'; base = path.slice(3); }
    else if (path.startsWith('/fr/')) { cur = 'fr'; base = path.slice(3); }
    else if (path.startsWith('/es/')) { cur = 'es'; base = path.slice(3); }
    else if (path.startsWith('/ar/')) { cur = 'ar'; base = path.slice(3); }
    if (base === '' || base === '/') base = '/';
    const enUrl = base;
    const ruUrl = '/ru' + base;
    const zhUrl = '/zh' + base;
    const koUrl = '/ko' + base;
    const frUrl = '/fr' + base;
    const esUrl = '/es' + base;
    const arUrl = '/ar' + base;
    const langs = [
      { code: 'EN', url: enUrl, active: cur === 'en' },
      { code: '中文', url: zhUrl, active: cur === 'zh' },
      { code: 'RU', url: ruUrl, active: cur === 'ru' },
      { code: '한국어', url: koUrl, active: cur === 'ko' },
      { code: 'FR', url: frUrl, active: cur === 'fr' },
      { code: 'ES', url: esUrl, active: cur === 'es' },
      { code: 'العربية', url: arUrl, active: cur === 'ar' }
    ];
    const curLabel = { en: 'EN', zh: '中文', ru: 'RU', ko: '한국어', fr: 'FR', es: 'ES', ar: 'العربية' }[cur] || 'EN';
    const li = document.createElement('li');
    li.className = 'lang-switch-wrap';
    li.innerHTML = '<button class="lang-btn" type="button" aria-label="Language">🌐 <span>' +
      curLabel + '</span></button>' +
      '<ul class="lang-dropdown">' +
      langs.map(l => '<li><a href="' + l.url + '"' + (l.active ? ' class="active"' : '') + '>' + l.code + '</a></li>').join('') +
      '</ul>';
    navLinks.appendChild(li);
    li.querySelector('.lang-btn').addEventListener('click', function(e) {
      e.stopPropagation();
      li.classList.toggle('open');
    });
    document.addEventListener('click', function() { li.classList.remove('open'); });
  }

  // ── 3D Tilt Hover for Product Cards ────────────────
  (function() {
    // Desktop-only: skip on small screens / touch devices to avoid forced reflow on mobile
    if (!window.matchMedia || window.matchMedia('(max-width: 768px)').matches || !window.matchMedia('(hover: hover) and (pointer: fine)').matches) return;
    let raf = null;
    document.addEventListener('mousemove', function(e) {
      const card = e.target.closest ? e.target.closest('.product-card') : null;
      if (!card) return;
      if (raf) cancelAnimationFrame(raf);
      raf = requestAnimationFrame(function() {
        const r = card.getBoundingClientRect();
        const x = (e.clientX - r.left) / r.width - 0.5;
        const y = (e.clientY - r.top) / r.height - 0.5;
        card.style.transform = 'perspective(900px) rotateX(' + (-y * 10).toFixed(1) + 'deg) rotateY(' + (x * 10).toFixed(1) + 'deg) translateY(-4px)';
      });
    });
    document.addEventListener('mouseout', function(e) {
      const card = e.target.closest ? e.target.closest('.product-card') : null;
      if (card && (!e.relatedTarget || !card.contains(e.relatedTarget))) {
        card.style.transform = '';
      }
    });
  })();

  // ── Split Text Reveal (all pages, except image captions) ──
  (function() {
    // Mobile perf: skip split-text (DOM-heavy) on small screens / reduced motion
    if (window.matchMedia && window.matchMedia('(max-width: 768px), (prefers-reduced-motion: reduce)').matches) return;
    const skip = '.product-card, .project-card, .app-card, .blog-card, .cert-card, .factory-card, .site-footer, .site-header, .float-wa-popup, .faq-item';
    const els = [];
    document.querySelectorAll('h1, h2, h3, .section-label').forEach(function(el) {
      if (el.closest(skip)) return;
      els.push(el);
    });
    if (!els.length) return;
    els.forEach(function(el) {
      const text = el.textContent;
      el.classList.add('split-text');
      el.setAttribute('aria-label', text);
      el.textContent = '';
      const byWord = false;
      const delay = el.dataset.splitDelay ? parseFloat(el.dataset.splitDelay) : (byWord ? 0.06 : 0.025);
      const units = byWord ? text.split(/\s+/).filter(Boolean) : [...text];
      units.forEach(function(u, i) {
        const span = document.createElement('span');
        span.className = 'char';
        span.textContent = (byWord || u !== ' ') ? u : '\u00a0';
        span.style.transitionDelay = (i * delay).toFixed(3) + 's';
        el.appendChild(span);
        if (byWord) el.appendChild(document.createTextNode('\u00a0'));
      });
    });
    if ('IntersectionObserver' in window) {
      const io = new IntersectionObserver(function(entries) {
        entries.forEach(function(entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('in-view');
            io.unobserve(entry.target);
          }
        });
      }, { threshold: 0.15 });
      els.forEach(function(el) { io.observe(el); });
    } else {
      els.forEach(function(el) { el.classList.add('in-view'); });
    }
  })();

});

/* == Lenis smooth scroll (desktop only, respects reduced motion) == */
(function () {
  if (typeof Lenis === 'undefined') return;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var touch = window.matchMedia && window.matchMedia('(hover: none)').matches;
  if (reduce || touch) return;

  var lenis = new Lenis({
    duration: 1.1,
    easing: function (t) { return Math.min(1, 1.001 - Math.pow(2, -10 * t)); },
    smoothWheel: true,
    wheelMultiplier: 1,
    touchMultiplier: 1.5,
    infinite: false
  });

  function raf(time) {
    lenis.raf(time);
    requestAnimationFrame(raf);
  }
  requestAnimationFrame(raf);

  document.querySelectorAll('a[href^="#"]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      var id = a.getAttribute('href');
      if (id && id.length > 1) {
        var el = document.querySelector(id);
        if (el) { e.preventDefault(); lenis.scrollTo(el, { offset: -80 }); }
      }
    });
  });

  window.__lenis = lenis;
})();

/* == Magnetic buttons (desktop only) == */
(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var touch = window.matchMedia && window.matchMedia('(hover: none)').matches;
  if (reduce || touch) return;

  var STRENGTH = 0.30;   // how strongly the button follows the cursor
  var MAX = 10;          // max displacement in px

  function clamp(v) { return Math.max(-MAX, Math.min(MAX, v)); }

  document.querySelectorAll('.btn').forEach(function (btn) {
    var raf = null;
    var tx = 0, ty = 0;

    function apply() {
      btn.style.transition = 'transform 0.12s ease-out';
      btn.style.transform = 'translate(' + tx.toFixed(2) + 'px,' + ty.toFixed(2) + 'px)';
      raf = null;
    }

    btn.addEventListener('mousemove', function (e) {
      var r = btn.getBoundingClientRect();
      var cx = r.left + r.width / 2;
      var cy = r.top + r.height / 2;
      tx = clamp((e.clientX - cx) * STRENGTH);
      ty = clamp((e.clientY - cy) * STRENGTH);
      if (!raf) raf = requestAnimationFrame(apply);
    });

    btn.addEventListener('mouseleave', function () {
      if (raf) { cancelAnimationFrame(raf); raf = null; }
      tx = 0; ty = 0;
      btn.style.transition = 'transform 0.55s cubic-bezier(.16,1,.3,1)';
      btn.style.transform = 'translate(0,0)';
      // clear inline transform after the spring completes
      setTimeout(function () {
        btn.style.transition = '';
        btn.style.transform = '';
      }, 600);
    });
  });
})();

/* == Number counter (animates .stat-num when scrolled into view) == */
(function () {
  var els = Array.prototype.slice.call(document.querySelectorAll('.stat-num'));
  if (!els.length) return;

  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function parse(raw) {
    var t = (raw || '').trim();
    var m = t.match(/^([^\d]*)([\d,]+(?:\.\d+)?)(.*)$/);
    if (!m) return null;
    var target = parseFloat(m[2].replace(/,/g, ''));
    if (isNaN(target)) return null;
    return {
      prefix: m[1],
      target: target,
      suffix: m[3],
      decimals: (m[2].split('.')[1] || '').length,
      useComma: m[2].indexOf(',') !== -1
    };
  }

  function fmt(val, info) {
    var s = info.decimals > 0 ? val.toFixed(info.decimals) : String(Math.round(val));
    if (info.useComma) s = s.replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    return info.prefix + s + info.suffix;
  }

  // Cache the original target BEFORE we zero the text
  var jobs = [];
  els.forEach(function (el) {
    var info = parse(el.textContent);
    if (!info) return;
    jobs.push({ el: el, info: info });
    if (!reduce) el.textContent = fmt(0, info);
  });

  if (reduce || !('IntersectionObserver' in window)) {
    jobs.forEach(function (j) { j.el.textContent = fmt(j.info.target, j.info); });
    return;
  }

  function animate(job) {
    var el = job.el, info = job.info;
    var duration = 1600;
    var startTs = null;
    function step(ts) {
      if (startTs === null) startTs = ts;
      var p = Math.min(1, (ts - startTs) / duration);
      var eased = p === 1 ? 1 : 1 - Math.pow(2, -10 * p); // easeOutExpo
      el.textContent = fmt(info.target * eased, info);
      if (p < 1) requestAnimationFrame(step);
      else el.textContent = fmt(info.target, info);
    }
    requestAnimationFrame(step);
  }

  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) return;
      var job = jobs.find(function (j) { return j.el === entry.target; });
      if (!job || job.done) return;
      job.done = true;
      animate(job);
      io.unobserve(entry.target);
    });
  }, { threshold: 0.35 });

  jobs.forEach(function (j) { io.observe(j.el); });
})();

/* == GSAP ScrollTrigger reveals (deeper slide-up + fade) == */
(function () {
  if (typeof gsap === 'undefined' || typeof ScrollTrigger === 'undefined') return;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce) return;

  gsap.registerPlugin(ScrollTrigger);

  var cardSel = [
    '.adv-card',
    '.stat-item',
    '.app-card',
    '.cert-card',
    '.factory-card',
    '.hub-card',
    '.art-card',
    '.expo-card',
    '.product-card'
  ].join(',');

  // Cards: deeper rise + fade + slight scale + soft blur
  gsap.utils.toArray(cardSel).forEach(function (el) {
    gsap.from(el, {
      y: 64,
      opacity: 0,
      scale: 0.96,
      filter: 'blur(6px)',
      duration: 1.05,
      ease: 'power3.out',
      clearProps: 'filter,scale',
      scrollTrigger: { trigger: el, start: 'top 88%', once: true }
    });
  });

  // Larger blocks get a slightly different feel
  gsap.utils.toArray('.company-text, .company-image, .cta-bar').forEach(function (el) {
    gsap.from(el, {
      y: 60,
      opacity: 0,
      duration: 1.1,
      ease: 'power3.out',
      scrollTrigger: { trigger: el, start: 'top 88%', once: true }
    });
  });

  // Subtle parallax on the hero background image
  var heroBg = document.querySelector('.hero-bg img');
  if (heroBg) {
    gsap.to(heroBg, {
      yPercent: 10,
      ease: 'none',
      scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true }
    });
  }

  window.addEventListener('load', function () { ScrollTrigger.refresh(); });
})();
