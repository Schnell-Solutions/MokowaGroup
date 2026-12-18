(() => {
  /* —— Page-change scroll: land at top cleanly on phones —— */
  if ("scrollRestoration" in history) {
    history.scrollRestoration = "manual";
  }

  const resetScrollTop = () => {
    window.scrollTo(0, 0);
    document.documentElement.scrollTop = 0;
    document.body.scrollTop = 0;
  };

  if (!window.location.hash) {
    resetScrollTop();
    requestAnimationFrame(resetScrollTop);
  }

  window.addEventListener("pageshow", (event) => {
    // Avoid bfcache restoring a mid-page offset on forward navigations.
    if (!window.location.hash) {
      resetScrollTop();
    }
    if (event.persisted && document.body.classList.contains("nav-open")) {
      document.documentElement.classList.remove("nav-open");
      document.body.classList.remove("nav-open");
      document.body.style.top = "";
    }
  });

  /* Same-page anchors keep a short smooth scroll */
  document.addEventListener("click", (event) => {
    const link = event.target.closest('a[href^="#"]');
    if (!link) return;
    const id = link.getAttribute("href");
    if (!id || id === "#") return;
    const target = document.querySelector(id);
    if (!target) return;
    event.preventDefault();
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    target.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "start" });
    history.pushState(null, "", id);
  });

  /* —— Primary navbar + Properties dropdown —— */
  const toggle = document.querySelector("[data-nav-toggle]");
  const primaryNav = document.querySelector("[data-primary-nav]");
  const overlay = document.querySelector("[data-nav-overlay]");
  const dropdowns = [...document.querySelectorAll("[data-nav-dropdown]")];

  const closeDropdowns = () => {
    dropdowns.forEach((item) => {
      item.classList.remove("is-open");
      const trigger = item.querySelector("[data-nav-dropdown-trigger]");
      const panel = item.querySelector("[data-nav-dropdown-panel]");
      if (trigger) trigger.setAttribute("aria-expanded", "false");
      if (panel) panel.hidden = true;
    });
  };

  let navScrollY = 0;
  let navOpen = false;

  const preventBackgroundTouch = (event) => {
    if (!navOpen) return;
    if (primaryNav && primaryNav.contains(event.target)) return;
    if (toggle && toggle.contains(event.target)) return;
    event.preventDefault();
  };

  const setNavOpen = (open) => {
    const root = document.documentElement;
    navOpen = open;
    toggle?.setAttribute("aria-expanded", String(open));
    primaryNav?.classList.toggle("is-open", open);

    if (overlay) {
      overlay.setAttribute("aria-hidden", String(!open));
      overlay.tabIndex = open ? 0 : -1;
    }

    if (open) {
      navScrollY = window.scrollY || window.pageYOffset || 0;
      root.classList.add("nav-open");
      document.body.classList.add("nav-open");
      document.body.style.top = `-${navScrollY}px`;
      document.addEventListener("touchmove", preventBackgroundTouch, {
        passive: false,
      });
    } else {
      document.removeEventListener("touchmove", preventBackgroundTouch);
      root.classList.remove("nav-open");
      document.body.classList.remove("nav-open");
      document.body.style.top = "";
      window.scrollTo(0, navScrollY);
      closeDropdowns();
    }

    const label = toggle?.querySelector(".visually-hidden");
    if (label) label.textContent = open ? "Close menu" : "Open menu";
  };

  if (toggle && primaryNav) {
    toggle.addEventListener("click", () => {
      const open = toggle.getAttribute("aria-expanded") !== "true";
      setNavOpen(open);
    });

    overlay?.addEventListener("click", () => setNavOpen(false));
    overlay?.addEventListener(
      "touchmove",
      (event) => {
        event.preventDefault();
      },
      { passive: false }
    );

    primaryNav.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => setNavOpen(false));
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") {
        const openDropdown = dropdowns.find((item) => item.classList.contains("is-open"));
        if (openDropdown) {
          const trigger = openDropdown.querySelector("[data-nav-dropdown-trigger]");
          closeDropdowns();
          trigger?.focus();
          return;
        }
        setNavOpen(false);
      }
    });
  }

  const canHoverOpenDropdown = () =>
    window.matchMedia("(min-width: 960px)").matches &&
    window.matchMedia("(hover: hover)").matches;

  dropdowns.forEach((item) => {
    const trigger = item.querySelector("[data-nav-dropdown-trigger]");
    const panel = item.querySelector("[data-nav-dropdown-panel]");
    if (!trigger || !panel) return;

    let hoverCloseTimer = 0;

    const openDropdown = () => {
      closeDropdowns();
      item.classList.add("is-open");
      trigger.setAttribute("aria-expanded", "true");
      panel.hidden = false;
    };

    const scheduleHoverClose = () => {
      window.clearTimeout(hoverCloseTimer);
      hoverCloseTimer = window.setTimeout(() => {
        if (item.contains(document.activeElement) && !canHoverOpenDropdown()) {
          return;
        }
        if (item.matches(":hover")) return;
        closeDropdowns();
      }, 140);
    };

    trigger.addEventListener("click", (event) => {
      event.stopPropagation();
      if (canHoverOpenDropdown()) {
        openDropdown();
        return;
      }
      const willOpen = !item.classList.contains("is-open");
      closeDropdowns();
      if (willOpen) openDropdown();
    });

    item.addEventListener("mouseenter", () => {
      if (!canHoverOpenDropdown()) return;
      window.clearTimeout(hoverCloseTimer);
      openDropdown();
    });

    item.addEventListener("mouseleave", () => {
      if (!canHoverOpenDropdown()) return;
      scheduleHoverClose();
    });

    trigger.addEventListener("keydown", (event) => {
      if (event.key === "ArrowDown" || event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        openDropdown();
        const firstLink = panel.querySelector("a");
        firstLink?.focus();
      }
    });

    panel.addEventListener("keydown", (event) => {
      const links = [...panel.querySelectorAll("a")];
      if (!links.length) return;
      const index = links.indexOf(document.activeElement);
      if (event.key === "ArrowDown") {
        event.preventDefault();
        links[(index + 1) % links.length]?.focus();
      } else if (event.key === "ArrowUp") {
        event.preventDefault();
        links[(index - 1 + links.length) % links.length]?.focus();
      } else if (event.key === "Home") {
        event.preventDefault();
        links[0]?.focus();
      } else if (event.key === "End") {
        event.preventDefault();
        links[links.length - 1]?.focus();
      }
    });
  });

  document.addEventListener("click", (event) => {
    if (!event.target.closest("[data-nav-dropdown]")) closeDropdowns();
  });

  /* —— Hide mobile CTA when footer enters the viewport —— */
  const mobileCtaBar = document.querySelector(".mobile-cta-bar");
  const siteFooter = document.querySelector(".site-footer");
  if (
    mobileCtaBar &&
    siteFooter &&
    !document.body.classList.contains("page-contact") &&
    "IntersectionObserver" in window
  ) {
    const footerObserver = new IntersectionObserver(
      ([entry]) => {
        document.body.classList.toggle("cta-bar-hidden", entry.isIntersecting);
      },
      { root: null, threshold: 0 }
    );
    footerObserver.observe(siteFooter);
  }

  /* —— Hero background carousel —— */
  const heroCarousel = document.querySelector("[data-hero-carousel]");
  if (heroCarousel) {
    const slides = [...heroCarousel.querySelectorAll(".hero__slide")];
    const dotsRoot = heroCarousel.querySelector("[data-hero-dots]");
    let index = slides.findIndex((slide) => slide.classList.contains("is-active"));
    if (index < 0) index = 0;
    let timer = null;
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const intervalMs = 6000;

    const setActive = (next) => {
      index = (next + slides.length) % slides.length;
      slides.forEach((slide, i) => {
        slide.classList.toggle("is-active", i === index);
      });
      if (dotsRoot) {
        [...dotsRoot.querySelectorAll(".hero__dot")].forEach((dot, i) => {
          const active = i === index;
          dot.classList.toggle("is-active", active);
          dot.setAttribute("aria-selected", String(active));
        });
      }
    };

    if (dotsRoot && slides.length > 1) {
      dotsRoot.replaceChildren();
      slides.forEach((_, i) => {
        const dot = document.createElement("button");
        dot.type = "button";
        dot.className = "hero__dot" + (i === index ? " is-active" : "");
        dot.setAttribute("aria-label", `Show image ${i + 1}`);
        dot.setAttribute("aria-selected", String(i === index));
        dot.addEventListener("click", () => {
          setActive(i);
          restart();
        });
        dotsRoot.appendChild(dot);
      });
    }

    const restart = () => {
      if (timer) window.clearInterval(timer);
      if (!reduceMotion && slides.length > 1) {
        timer = window.setInterval(() => setActive(index + 1), intervalMs);
      }
    };

    setActive(index);
    restart();
  }

  /* —— Portfolio category filters (client-side; small set) —— */
  const filterRoot = document.querySelector("[data-portfolio-filters]");
  const propertyGrid = document.querySelector("[data-property-grid]");
  const emptyState = document.querySelector("[data-filter-empty]");

  if (filterRoot && propertyGrid) {
    const cards = [...propertyGrid.querySelectorAll("[data-category]")];
    const buttons = [...filterRoot.querySelectorAll("[data-filter]")];

    const applyFilter = (filter) => {
      let visible = 0;
      cards.forEach((card) => {
        const match = filter === "all" || card.dataset.category === filter;
        card.hidden = !match;
        if (match) visible += 1;
      });
      if (emptyState) emptyState.hidden = visible > 0;
      propertyGrid.hidden = visible === 0;
    };

    buttons.forEach((button) => {
      button.addEventListener("click", () => {
        const filter = button.dataset.filter || "all";
        buttons.forEach((btn) => {
          const active = btn === button;
          btn.classList.toggle("is-active", active);
          btn.setAttribute("aria-selected", String(active));
        });
        applyFilter(filter);
      });
    });
  }

  /* —— Contact segmented tabs + submit loading —— */
  const leadForm = document.querySelector("[data-lead-form]");
  if (leadForm) {
    const tabs = [...leadForm.querySelectorAll("[data-tab]")];
    const panels = [...leadForm.querySelectorAll("[data-panel]")];

    const activate = (tabId, pushUrl = true) => {
      tabs.forEach((tab) => {
        const active = tab.dataset.tab === tabId;
        tab.classList.toggle("is-active", active);
        tab.setAttribute("aria-selected", String(active));
      });
      panels.forEach((panel) => {
        const active = panel.dataset.panel === tabId;
        panel.classList.toggle("is-active", active);
        panel.hidden = !active;
      });
      leadForm.dataset.activeTab = tabId;
      if (pushUrl) {
        const url = new URL(window.location.href);
        url.searchParams.set("tab", tabId);
        url.searchParams.delete("thanks");
        window.history.replaceState({}, "", url);
      }
    };

    tabs.forEach((tab) => {
      tab.addEventListener("click", () => activate(tab.dataset.tab));
    });

    leadForm.querySelectorAll("form").forEach((form) => {
      form.addEventListener("submit", () => {
        const submitBtn = form.querySelector('button[type="submit"]');
        if (!submitBtn || submitBtn.disabled) return;
        submitBtn.disabled = true;
        submitBtn.classList.add("is-loading");
        const original = submitBtn.dataset.label || submitBtn.textContent;
        submitBtn.dataset.label = original;
        submitBtn.textContent = "Sending…";
      });
    });
  }

  /* —— Contact thank-you modal —— */
  const thanksModal = document.querySelector("[data-thanks-modal]");
  if (thanksModal) {
    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";

    const closeThanks = () => {
      thanksModal.remove();
      document.body.style.overflow = previousOverflow;
      const url = new URL(window.location.href);
      if (url.searchParams.has("thanks")) {
        url.searchParams.delete("thanks");
        window.history.replaceState({}, "", url);
      }
    };

    thanksModal.querySelectorAll("[data-thanks-close]").forEach((el) => {
      el.addEventListener("click", closeThanks);
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && document.body.contains(thanksModal)) {
        closeThanks();
      }
    });

    thanksModal.querySelector(".btn, [data-thanks-close]")?.focus();
  }

  /* —— Custom select menus —— */
  const chevronSvg =
    '<svg class="custom-select__icon" width="16" height="16" viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M4.2 6.2a.75.75 0 0 1 1.06 0L8 8.94l2.74-2.74a.75.75 0 1 1 1.06 1.06l-3.27 3.27a.75.75 0 0 1-1.06 0L4.2 7.26a.75.75 0 0 1 0-1.06Z" fill="currentColor"/></svg>';

  const closeAllCustomSelects = (except = null) => {
    document.querySelectorAll("[data-custom-select].is-open").forEach((wrap) => {
      if (wrap === except) return;
      wrap.classList.remove("is-open");
      const trigger = wrap.querySelector("[data-custom-select-trigger]");
      const menu = wrap.querySelector("[data-custom-select-menu]");
      if (trigger) trigger.setAttribute("aria-expanded", "false");
      if (menu) menu.hidden = true;
    });
  };

  const enhanceSelect = (select) => {
    if (select.dataset.customized === "true") return;
    select.dataset.customized = "true";

    const wrap = document.createElement("div");
    wrap.className = "custom-select";
    wrap.dataset.customSelect = "";

    const trigger = document.createElement("button");
    trigger.type = "button";
    trigger.className = "custom-select__trigger";
    trigger.dataset.customSelectTrigger = "";
    trigger.setAttribute("aria-haspopup", "listbox");
    trigger.setAttribute("aria-expanded", "false");
    if (select.id) trigger.id = `${select.id}-trigger`;
    if (select.disabled) trigger.disabled = true;

    const valueEl = document.createElement("span");
    valueEl.className = "custom-select__value";
    trigger.appendChild(valueEl);
    trigger.insertAdjacentHTML("beforeend", chevronSvg);

    const menu = document.createElement("ul");
    menu.className = "custom-select__menu";
    menu.dataset.customSelectMenu = "";
    menu.setAttribute("role", "listbox");
    menu.hidden = true;
    if (select.id) menu.id = `${select.id}-listbox`;
    trigger.setAttribute("aria-controls", menu.id);

    const syncLabel = () => {
      const selected = select.options[select.selectedIndex];
      valueEl.textContent = selected ? selected.textContent : "";
      valueEl.classList.toggle("is-placeholder", !selected || !selected.value);
    };

    const buildOptions = () => {
      menu.replaceChildren();
      [...select.options].forEach((option, index) => {
        const item = document.createElement("li");
        item.className = "custom-select__option";
        item.setAttribute("role", "option");
        item.dataset.index = String(index);
        item.dataset.value = option.value;
        item.textContent = option.textContent;
        item.setAttribute("aria-selected", String(option.selected));
        if (option.disabled) {
          item.setAttribute("aria-disabled", "true");
          item.classList.add("is-disabled");
        }
        if (option.selected) item.classList.add("is-selected");
        menu.appendChild(item);
      });
    };

    const setOpen = (open) => {
      wrap.classList.toggle("is-open", open);
      trigger.setAttribute("aria-expanded", String(open));
      menu.hidden = !open;
      if (open) {
        const selected = menu.querySelector(".is-selected");
        selected?.scrollIntoView({ block: "nearest" });
      }
    };

    const choose = (index) => {
      const option = select.options[index];
      if (!option || option.disabled) return;
      select.selectedIndex = index;
      select.dispatchEvent(new Event("change", { bubbles: true }));
      buildOptions();
      syncLabel();
      setOpen(false);
      trigger.focus();
    };

    select.classList.add("custom-select__native");
    select.parentNode.insertBefore(wrap, select);
    wrap.appendChild(select);
    wrap.appendChild(trigger);
    wrap.appendChild(menu);

    buildOptions();
    syncLabel();

    trigger.addEventListener("click", (event) => {
      event.preventDefault();
      const willOpen = !wrap.classList.contains("is-open");
      closeAllCustomSelects(wrap);
      setOpen(willOpen);
    });

    menu.addEventListener("click", (event) => {
      const option = event.target.closest("[role='option']");
      if (!option || option.getAttribute("aria-disabled") === "true") return;
      choose(Number(option.dataset.index));
    });

    trigger.addEventListener("keydown", (event) => {
      const options = [...menu.querySelectorAll("[role='option']:not(.is-disabled)")];
      const current = options.findIndex((opt) => opt.classList.contains("is-selected"));
      if (event.key === "ArrowDown" || event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        if (!wrap.classList.contains("is-open")) {
          closeAllCustomSelects(wrap);
          setOpen(true);
          return;
        }
        if (event.key === "ArrowDown") {
          const next = options[Math.min(current + 1, options.length - 1)];
          if (next) choose(Number(next.dataset.index));
        }
      }
      if (event.key === "ArrowUp" && wrap.classList.contains("is-open")) {
        event.preventDefault();
        const prev = options[Math.max(current - 1, 0)];
        if (prev) choose(Number(prev.dataset.index));
      }
      if (event.key === "Escape") {
        setOpen(false);
      }
    });

    select.addEventListener("change", () => {
      buildOptions();
      syncLabel();
    });
  };

  document.querySelectorAll(".field select").forEach(enhanceSelect);

  document.addEventListener("click", (event) => {
    if (!event.target.closest("[data-custom-select]")) closeAllCustomSelects();
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") closeAllCustomSelects();
  });

  /* —— Owner testimonials: one at a time, random start per session —— */
  const proofRoot = document.querySelector("[data-proof-carousel]");
  if (proofRoot) {
    const slides = [...proofRoot.querySelectorAll("[data-proof-slide]")];
    const storageKey = "mokawa-proof-index";
    let index = 0;

    if (slides.length) {
      const stored = sessionStorage.getItem(storageKey);
      if (stored !== null && Number.isInteger(Number(stored))) {
        index = ((Number(stored) % slides.length) + slides.length) % slides.length;
      } else {
        index = Math.floor(Math.random() * slides.length);
      }

      const show = (nextIndex) => {
        index = ((nextIndex % slides.length) + slides.length) % slides.length;
        slides.forEach((slide, i) => {
          const active = i === index;
          slide.classList.toggle("is-active", active);
          slide.hidden = !active;
        });
        sessionStorage.setItem(storageKey, String(index));
      };

      show(index);

      proofRoot.addEventListener("click", (event) => {
        if (event.target.closest("[data-proof-prev]")) {
          show(index - 1);
        }
        if (event.target.closest("[data-proof-next]")) {
          show(index + 1);
        }
      });
    }
  }

  /* —— FAQ accordion: one open at a time —— */
  const faqAccordions = document.querySelectorAll("[data-faq-accordion]");
  faqAccordions.forEach((list) => {
    const items = [...list.querySelectorAll("details.faq-item")];
    items.forEach((item) => {
      item.addEventListener("toggle", () => {
        if (!item.open) return;
        items.forEach((other) => {
          if (other !== item) other.open = false;
        });
      });
    });
  });

  /* —— Simple gallery lightbox —— */
  const lightbox = document.querySelector("[data-lightbox]");
  const lightboxStage = document.querySelector("[data-lightbox-stage]");
  const lightboxClose = document.querySelector("[data-lightbox-close]");

  if (lightbox && lightboxStage) {
    const openLightbox = (source) => {
      const img = source.querySelector("img");
      lightboxStage.className = "lightbox__stage";
      lightboxStage.replaceChildren();
      if (img) {
        const clone = img.cloneNode(true);
        clone.removeAttribute("loading");
        lightboxStage.appendChild(clone);
      } else {
        lightboxStage.classList.add(...source.classList);
      }
      lightbox.hidden = false;
      document.body.style.overflow = "hidden";
      lightboxClose?.focus();
    };

    const closeLightbox = () => {
      lightbox.hidden = true;
      lightboxStage.replaceChildren();
      document.body.style.overflow = "";
    };

    document.querySelectorAll("[data-lightbox-open]").forEach((trigger) => {
      trigger.addEventListener("click", () => openLightbox(trigger));
    });

    lightboxClose?.addEventListener("click", closeLightbox);
    lightbox.addEventListener("click", (event) => {
      if (event.target === lightbox) closeLightbox();
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && !lightbox.hidden) closeLightbox();
    });
  }
})();
