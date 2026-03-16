/* =========================================================
   THE INVISIBLE WATERMARK AUDITOR — Global Script
   ========================================================= */

document.addEventListener('DOMContentLoaded', () => {

  /* ── Full-screen Page Loader ── */
  const pageLoader = document.getElementById('page-loader');
  const loaderPct = document.getElementById('loaderPct');
  const loaderFill = document.getElementById('loaderFill');
  const loaderStatus = document.getElementById('loaderStatus');
  const bar = document.getElementById('loading-bar');

  if (pageLoader) {
    let progress = 0;
    const statusMessages = [
      'Initializing DCT engine…',
      'Loading frequency modules…',
      'Calibrating spectral analysis…',
      'Establishing secure channels…',
      'Rendering interface…',
      'System ready.'
    ];
    let msgIdx = 0;

    /* Cycle status messages */
    const msgIv = setInterval(() => {
      if (loaderStatus && msgIdx < statusMessages.length) {
        loaderStatus.textContent = statusMessages[msgIdx++];
      }
    }, 350);

    /* Simulate progress 0→90 */
    const progressIv = setInterval(() => {
      progress += Math.random() * 12 + 3;
      if (progress >= 90) { progress = 90; clearInterval(progressIv); }
      if (loaderPct) loaderPct.innerHTML = Math.floor(progress) + '<span>%</span>';
      if (loaderFill) loaderFill.style.width = progress + '%';
      if (bar) bar.style.width = progress + '%';
    }, 140);

    /* Jump to 100% on full load */
    window.addEventListener('load', () => {
      clearInterval(progressIv);
      clearInterval(msgIv);
      progress = 100;
      if (loaderPct) loaderPct.innerHTML = '100<span>%</span>';
      if (loaderFill) loaderFill.style.width = '100%';
      if (loaderStatus) loaderStatus.textContent = 'System ready.';
      if (bar) bar.style.width = '100%';

      /* Dismiss after a beat */
      setTimeout(() => {
        pageLoader.classList.add('loaded');
        if (bar) { bar.style.opacity = '0'; bar.style.transition = 'opacity 0.5s'; }
      }, 500);
    });
  } else if (bar) {
    /* Fallback: simple loading bar if page-loader markup is missing */
    let w = 0;
    const iv = setInterval(() => {
      w += Math.random() * 18;
      if (w >= 90) { clearInterval(iv); w = 90; }
      bar.style.width = w + '%';
    }, 120);
    window.addEventListener('load', () => {
      bar.style.width = '100%';
      setTimeout(() => { bar.style.opacity = '0'; bar.style.transition = 'opacity 0.5s'; }, 400);
    });
  }

  /* ── Custom Cursor ── */
  const dot = document.getElementById('cursor-dot');
  const ring = document.getElementById('cursor-ring');
  let rx = 0, ry = 0;

  document.addEventListener('mousemove', e => {
    if (dot) { dot.style.left = e.clientX + 'px'; dot.style.top = e.clientY + 'px'; }
    if (ring) {
      requestAnimationFrame(() => {
        rx += (e.clientX - rx) * 0.12;
        ry += (e.clientY - ry) * 0.12;
        ring.style.left = rx + 'px';
        ring.style.top = ry + 'px';
      });
    }
  });

  // Keep ring lagging via rAF loop
  (function loop() {
    if (ring) {
      ring.style.left = rx + 'px';
      ring.style.top = ry + 'px';
    }
    requestAnimationFrame(loop);
  })();

  /* ── Fade-Up on Scroll ── */
  const fadeEls = document.querySelectorAll('.fade-up');
  const obs = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        obs.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12 });
  fadeEls.forEach(el => obs.observe(el));

  /* ── Active Nav Link ── */
  const currPage = window.location.pathname.split('/').pop() || 'index.html';
  document.querySelectorAll('.nav-links a').forEach(a => {
    const href = a.getAttribute('href');
    if (href === currPage || (currPage === '' && href === 'index.html')) {
      a.classList.add('active');
    }
  });

  /* ── Mobile Menu Toggle ── */
  const hamburger = document.querySelector('.nav-hamburger');
  const mobileMenu = document.getElementById('mobile-menu');
  if (hamburger && mobileMenu) {
    hamburger.addEventListener('click', () => {
      mobileMenu.classList.toggle('open');
    });
  }

  /* ── Resilience Bars Animation ── */
  const resilBars = document.querySelectorAll('.res-bar-fill[data-pct]');
  const barObs = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const el = entry.target;
        el.style.width = el.dataset.pct + '%';
        barObs.unobserve(el);
      }
    });
  }, { threshold: 0.3 });
  resilBars.forEach(b => {
    b.style.width = '0%';
    barObs.observe(b);
  });

  /* ── Glitch Hover (add data-text automatically) ── */
  document.querySelectorAll('.glitch').forEach(el => {
    if (!el.dataset.text) el.dataset.text = el.textContent;
  });

  /* ── Demo: Draggable Comparison Slider ── */
  const slider = document.querySelector('.compare-slider');
  if (slider) {
    const track = slider.closest('.compare-track');
    const before = slider.querySelector('.compare-before');
    const handle = slider.querySelector('.compare-handle');
    let dragging = false;

    const setPos = (x) => {
      const rect = track.getBoundingClientRect();
      let pct = Math.max(0, Math.min(100, ((x - rect.left) / rect.width) * 100));
      before.style.width = pct + '%';
      handle.style.left = pct + '%';
    };

    handle.addEventListener('mousedown', () => dragging = true);
    handle.addEventListener('touchstart', () => dragging = true, { passive: true });
    window.addEventListener('mouseup', () => dragging = false);
    window.addEventListener('touchend', () => dragging = false);
    window.addEventListener('mousemove', e => { if (dragging) setPos(e.clientX); });
    window.addEventListener('touchmove', e => { if (dragging) setPos(e.touches[0].clientX); }, { passive: true });
  }

  /* ── Typewriter for terminal lines ── */
  const typeLines = document.querySelectorAll('[data-typewrite]');
  typeLines.forEach((el, i) => {
    const text = el.textContent;
    el.textContent = '';
    setTimeout(() => {
      let j = 0;
      const ti = setInterval(() => {
        el.textContent += text[j++];
        if (j >= text.length) clearInterval(ti);
      }, 28);
    }, i * 600);
  });

});
