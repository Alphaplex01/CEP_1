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

  /* ── High-Performance Custom Cursor ── */
  const cursor = document.createElement('div');
  const follower = document.createElement('div');
  const trail = document.createElement('div');
  cursor.className = 'custom-cursor';
  follower.className = 'cursor-follower';
  trail.className = 'cursor-trail';
  document.body.append(cursor, follower, trail);

  let mouse = { x: -100, y: -100 };
  let pos = { x: -100, y: -100 };
  let fPos = { x: -100, y: -100 };
  let tPos = { x: -100, y: -100 };
  let speed = 0;

  window.addEventListener('mousemove', e => {
    mouse.x = e.clientX;
    mouse.y = e.clientY;
  });

  const updateCursor = () => {
    // Core cursor lerp (near-instant)
    pos.x += (mouse.x - pos.x) * 0.5;
    pos.y += (mouse.y - pos.y) * 0.5;
    
    // Follower lerp (smooth)
    const dx = mouse.x - fPos.x;
    const dy = mouse.y - fPos.y;
    speed = Math.sqrt(dx * dx + dy * dy);
    
    fPos.x += dx * 0.15;
    fPos.y += dy * 0.15;
    
    // Trail lerp (delayed ghost)
    tPos.x += (mouse.x - tPos.x) * 0.07;
    tPos.y += (mouse.y - tPos.y) * 0.07;

    // Apply transforms with translate3d for GPU acceleration
    cursor.style.transform = `translate3d(${pos.x}px, ${pos.y}px, 0) translate(-50%, -50%)`;
    
    // Dynamic deformation: follower stretches based on speed
    const stretch = Math.min(1.4, 1 + speed / 600);
    const rotation = Math.atan2(dy, dx) * 180 / Math.PI;
    follower.style.transform = `translate3d(${fPos.x}px, ${fPos.y}px, 0) translate(-50%, -50%) rotate(${rotation}deg) scaleX(${stretch})`;
    
    trail.style.transform = `translate3d(${tPos.x}px, ${tPos.y}px, 0) translate(-50%, -50%)`;

    requestAnimationFrame(updateCursor);
  };
  updateCursor();

  /* Hover effect on interactive elements */
  const addHover = () => {
    const targets = 'a, button, .card, .nav-logo, .footer-col a, .btn, .terminal-bar, .dct-cell';
    document.querySelectorAll(targets).forEach(el => {
      el.addEventListener('mouseenter', () => document.body.classList.add('cursor-hover'));
      el.addEventListener('mouseleave', () => document.body.classList.remove('cursor-hover'));
    });
  };
  addHover();

  /* Click effect */
  window.addEventListener('mousedown', () => document.body.classList.add('cursor-clicked'));
  window.addEventListener('mouseup', () => document.body.classList.remove('cursor-clicked'));

  /* Refresh on dynamic DOM changes */
  const cursorObserver = new MutationObserver(() => addHover());
  cursorObserver.observe(document.body, { childList: true, subtree: true });

});
