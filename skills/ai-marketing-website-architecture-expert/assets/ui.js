/* Progressive enhancement: links and all service copy remain usable without JS. */
(() => {
  const root = document.documentElement;
  const toggle = document.querySelector('.menu-toggle');
  const menu = document.getElementById('primary-nav');
  const mobile = window.matchMedia('(max-width: 800px)');
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  const closeMenu = (restoreFocus = false) => {
    document.body.classList.remove('menu-open');
    toggle?.setAttribute('aria-expanded', 'false');
    if (restoreFocus) toggle?.focus();
  };
  toggle?.addEventListener('click', () => {
    const open = toggle.getAttribute('aria-expanded') !== 'true';
    toggle.setAttribute('aria-expanded', String(open));
    document.body.classList.toggle('menu-open', open);
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && document.body.classList.contains('menu-open')) closeMenu(true);
  });
  document.addEventListener('click', event => {
    if (document.body.classList.contains('menu-open') && !event.target.closest('.navbar')) closeMenu();
  });
  menu?.addEventListener('focusout', () => {
    setTimeout(() => {
      if (!document.activeElement?.closest('.navbar')) closeMenu();
    }, 0);
  });
  mobile.addEventListener('change', () => closeMenu());

  const groups = [];
  document.querySelectorAll('.service-tabs').forEach(list => {
    const tabs = [...list.querySelectorAll('[data-tab]')];
    const panels = tabs.map(tab => document.getElementById(tab.dataset.tab));
    if (!tabs.length || panels.some(panel => !panel)) return;
    list.setAttribute('role', 'tablist');
    const activate = (index, focus = false) => {
      tabs.forEach((tab, i) => {
        const active = i === index;
        tab.setAttribute('aria-selected', String(active));
        tab.tabIndex = active ? 0 : -1;
        tab.classList.toggle('active', active);
        panels[i].hidden = !active;
        panels[i].classList.toggle('active', active);
      });
      if (focus) tabs[index].focus();
    };
    tabs.forEach((tab, index) => {
      tab.setAttribute('role', 'tab');
      tab.setAttribute('aria-controls', panels[index].id);
      panels[index].setAttribute('role', 'tabpanel');
      panels[index].tabIndex = 0;
      tab.addEventListener('click', event => {
        event.preventDefault();
        activate(index);
      });
      tab.addEventListener('keydown', event => {
        let next = index;
        if (event.key === 'ArrowRight') next = (index + 1) % tabs.length;
        else if (event.key === 'ArrowLeft') next = (index + tabs.length - 1) % tabs.length;
        else if (event.key === 'Home') next = 0;
        else if (event.key === 'End') next = tabs.length - 1;
        else return;
        event.preventDefault();
        activate(next, true);
      });
    });
    const hashIndex = panels.findIndex(panel => '#' + panel.id === location.hash);
    activate(hashIndex >= 0 ? hashIndex : 0);
    groups.push({tabs, panels, activate});
  });

  const selectService = id => {
    for (const group of groups) {
      const index = group.panels.findIndex(panel => panel.id === id);
      if (index >= 0) { group.activate(index); return; }
    }
  };
  document.querySelectorAll('a[href^="#"]:not(.tab-btn)').forEach(link => {
    link.addEventListener('click', event => {
      const id = link.getAttribute('href').slice(1);
      if (!id) return;
      const target = document.getElementById(id);
      if (!target) return;
      if (link.dataset.serviceTarget) selectService(link.dataset.serviceTarget);
      selectService(id);
      const topic = id === 'contact' && link.dataset.contactTopic;
      const contactTopic = document.getElementById('contact-topic');
      if (id === 'contact' && contactTopic) {
        contactTopic.textContent = topic ? '本次咨询 · ' + topic : '';
        contactTopic.hidden = !topic;
      }
      event.preventDefault();
      closeMenu();
      target.scrollIntoView({behavior: reduced.matches ? 'instant' : 'smooth', block: 'start'});
      // Shift keyboard focus out of the collapsed menu and onto the destination.
      const focusTarget = target.matches('main') ? target : target.querySelector('h1, h2, h3');
      if (focusTarget) {
        focusTarget.setAttribute('tabindex', '-1');
        focusTarget.focus({preventScroll: true});
      }
      try { history.replaceState(null, '', '#' + id); } catch (_) { /* file previews */ }
    });
  });
  window.addEventListener('hashchange', () => selectService(location.hash.slice(1)));

  const navLinks = [...document.querySelectorAll('#primary-nav a[href^="#"]')];
  const navTargets = navLinks.map(link => document.getElementById(link.hash.slice(1)));
  const navbar = document.querySelector('.navbar');
  let scheduled = false;
  const updateNav = () => {
    scheduled = false;
    navbar?.classList.toggle('is-scrolled', window.scrollY > 20);
    let current = 0;
    navTargets.forEach((target, index) => {
      if (target && target.getBoundingClientRect().top <= window.innerHeight * .3) current = index;
    });
    navLinks.forEach((link, index) => {
      if (index === current) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
  };
  window.addEventListener('scroll', () => {
    if (!scheduled) { scheduled = true; requestAnimationFrame(updateNav); }
  }, {passive: true});
  document.querySelectorAll('img').forEach(img => {
    const fallback = () => {
      img.hidden = true;
      const figure = img.closest('figure');
      if (figure) {
        figure.classList.add('media-unavailable');
        if (!figure.querySelector('.media-error')) {
          const label = document.createElement('p');
          label.className = 'media-error';
          label.textContent = img.alt ? '图片暂不可用 · ' + img.alt : '图片暂不可用';
          figure.append(label);
        }
      }
    };
    img.addEventListener('error', fallback, {once: true});
    if (img.complete && img.naturalWidth === 0) fallback();
  });
  root.classList.add('js');
  updateNav();
})();
