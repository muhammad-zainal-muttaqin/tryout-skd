(() => {
  const tocLinks = [...document.querySelectorAll('[data-toc-nav] a[href^="#"]')];
  const progressBar = document.querySelector('[data-reading-progress]');
  const mobileToc = document.querySelector('[data-mobile-toc]');

  // Close mobile TOC panel automatically after jumping to a section
  if (mobileToc) {
    mobileToc.querySelectorAll('a[href^="#"]').forEach((link) => {
      link.addEventListener('click', () => {
        mobileToc.open = false;
      });
    });
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && mobileToc.open) {
        mobileToc.open = false;
        mobileToc.querySelector('summary')?.focus();
      }
    });
  }

  // Subtle reading progress bar
  if (progressBar) {
    let ticking = false;
    const updateProgress = () => {
      const doc = document.documentElement;
      const scrollable = doc.scrollHeight - window.innerHeight;
      const ratio = scrollable > 0 ? Math.min(1, Math.max(0, window.scrollY / scrollable)) : 0;
      progressBar.style.transform = `scaleX(${ratio.toFixed(4)})`;
      ticking = false;
    };
    window.addEventListener('scroll', () => {
      if (!ticking) {
        ticking = true;
        window.requestAnimationFrame(updateProgress);
      }
    }, { passive: true });
    updateProgress();
  }

  // Scrollspy for sidebar TOC (progressive enhancement, works across all browsers)
  if (!tocLinks.length) return;

  const targets = tocLinks
    .map((link) => {
      const id = link.getAttribute('href').slice(1);
      const el = document.getElementById(id);
      return el ? { id, el } : null;
    })
    .filter(Boolean);

  // Deduplicate target elements by id
  const uniqueTargets = [...new Map(targets.map((item) => [item.id, item.el])).entries()];

  function setActive(activeId) {
    tocLinks.forEach((link) => {
      const isCurrent = link.getAttribute('href') === `#${activeId}`;
      link.classList.toggle('is-current', isCurrent);
      if (isCurrent) {
        link.setAttribute('aria-current', 'true');
      } else {
        link.removeAttribute('aria-current');
      }
    });
  }

  if (uniqueTargets.length) {
    setActive(uniqueTargets[0][0]);
  }

  if ('IntersectionObserver' in window && uniqueTargets.length) {
    const visible = new Map();
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            visible.set(entry.target.id, entry.boundingClientRect.top);
          } else {
            visible.delete(entry.target.id);
          }
        });
        if (visible.size) {
          const topMost = [...visible.entries()].sort((a, b) => a[1] - b[1])[0][0];
          setActive(topMost);
        }
      },
      { rootMargin: '-88px 0px -65% 0px', threshold: 0 }
    );

    uniqueTargets.forEach(([, el]) => observer.observe(el));
  }
})();
