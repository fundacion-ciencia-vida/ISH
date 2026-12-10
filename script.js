const body = document.body;
const root = document.documentElement;
const menu = document.querySelector("[data-menu]");
const menuToggle = document.querySelector("[data-menu-toggle]");
const menuBackdrop = document.querySelector("[data-menu-backdrop]");
const themeToggle = document.querySelector("[data-theme-toggle]");
const themeLabel = document.querySelector("[data-theme-label]");
const navLinks = Array.from(document.querySelectorAll(".site-nav a"));
const mobileQuery = window.matchMedia("(max-width: 1240px)");
const themeStorageKey = "ish-theme";
const sections = navLinks
  .map((link) => {
    const href = link.getAttribute("href") || "";
    if (!href.startsWith("#")) return null;
    try {
      return document.querySelector(href);
    } catch {
      return null;
    }
  })
  .filter(Boolean);

const editorPreview = window.parent !== window && window.location.pathname.startsWith("/preview/");

if (editorPreview) {
  body.classList.add("cms-preview-mode");
  window.parent.postMessage({ type: "ish-preview-ready" }, "*");

  document.addEventListener(
    "click",
    (event) => {
      const target = event.target instanceof Element ? event.target.closest("[data-cms-section]") : null;
      if (!target) return;
      event.preventDefault();
      event.stopPropagation();
      window.parent.postMessage(
        { type: "ish-select-section", sectionId: target.getAttribute("data-cms-section") },
        "*"
      );
    },
    true
  );

  window.addEventListener("message", (event) => {
    if (event.data?.type !== "ish-highlight-section") return;
    document.querySelectorAll(".cms-preview-selected").forEach((element) => {
      element.classList.remove("cms-preview-selected");
    });
    const sectionId = event.data.sectionId;
    if (!sectionId) return;
    const target = Array.from(document.querySelectorAll("[data-cms-section]")).find(
      (element) => element.getAttribute("data-cms-section") === sectionId
    );
    if (!target) return;
    target.classList.add("cms-preview-selected");
    target.scrollIntoView({ behavior: "smooth", block: "center" });
  });
}

function storedTheme() {
  try {
    const value = localStorage.getItem(themeStorageKey);
    return value === "dark" || value === "light" ? value : null;
  } catch {
    return null;
  }
}

function syncThemeToggle(theme) {
  if (!themeToggle || !themeLabel) return;
  const nextTheme = theme === "dark" ? "light" : "dark";
  const currentLabel = theme === "dark" ? "Dark mode active" : "Light mode active";
  const nextLabel = nextTheme === "dark" ? "dark mode" : "light mode";
  const label = `${currentLabel}. Switch to ${nextLabel}.`;
  themeToggle.setAttribute("aria-label", label);
  themeToggle.setAttribute("aria-pressed", String(theme === "dark"));
  themeToggle.setAttribute("data-theme-tooltip", label);
  themeToggle.title = label;
  themeLabel.textContent = label;
}

function applyTheme(theme) {
  root.dataset.theme = theme;
  root.style.colorScheme = theme;
  syncThemeToggle(theme);
}

applyTheme(root.dataset.theme === "dark" || root.dataset.theme === "light" ? root.dataset.theme : storedTheme() || "light");

if (themeToggle) {
  themeToggle.addEventListener("click", () => {
    const nextTheme = root.dataset.theme === "dark" ? "light" : "dark";
    applyTheme(nextTheme);
    try {
      localStorage.setItem(themeStorageKey, nextTheme);
    } catch {
      // Ignore storage failures; the visible theme still changes for this page load.
    }
  });
}

function setMenu(open) {
  menu.classList.toggle("is-open", open);
  menuToggle.setAttribute("aria-expanded", String(open));
  menuToggle.setAttribute("aria-label", open ? "Close navigation" : "Open navigation");
  body.classList.toggle("menu-open", open);
  if (menuBackdrop) {
    menuBackdrop.hidden = !open;
  }
  syncMenuAccessibility(open);
}

function syncMenuAccessibility(open = menu.classList.contains("is-open")) {
  const hidden = mobileQuery.matches && !open;
  menu.setAttribute("aria-hidden", String(hidden));
  navLinks.forEach((link) => {
    if (hidden) {
      link.setAttribute("tabindex", "-1");
    } else {
      link.removeAttribute("tabindex");
    }
  });
}

menuToggle.addEventListener("click", () => {
  setMenu(!menu.classList.contains("is-open"));
});

navLinks.forEach((link) => {
  link.addEventListener("click", () => setMenu(false));
});

if (menuBackdrop) {
  menuBackdrop.addEventListener("click", () => setMenu(false));
}

const revealObserver = new IntersectionObserver(
  (entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("is-visible");
        revealObserver.unobserve(entry.target);
      }
    });
  },
  { threshold: 0.12 }
);

document.querySelectorAll(".reveal:not(.is-visible)").forEach((element) => {
  revealObserver.observe(element);
});

const lightboxLinks = Array.from(document.querySelectorAll("[data-lightbox-src]"));
if (lightboxLinks.length) {
  const lightbox = document.createElement("div");
  lightbox.className = "lightbox";
  lightbox.setAttribute("role", "dialog");
  lightbox.setAttribute("aria-modal", "true");
  lightbox.setAttribute("aria-label", "Image preview");
  lightbox.setAttribute("aria-hidden", "true");
  lightbox.inert = true;
  lightbox.innerHTML = `
    <button class="lightbox-close" type="button" aria-label="Close image preview"><span aria-hidden="true">×</span></button>
    <div class="lightbox-download-panel" hidden>
      <a class="lightbox-download" target="_blank" rel="noopener noreferrer" title="Open high-resolution photo on Google Drive"><span class="lightbox-download-icon" aria-hidden="true"></span>Download HD photo</a>
      <span class="lightbox-download-info"></span>
    </div>
    <button class="lightbox-nav lightbox-prev" type="button" aria-label="Previous image">
      <span class="lightbox-nav-icon" aria-hidden="true"></span>
      <span class="sr-only">Previous image</span>
    </button>
    <figure class="lightbox-frame">
      <img alt="">
      <figcaption></figcaption>
    </figure>
    <button class="lightbox-nav lightbox-next" type="button" aria-label="Next image">
      <span class="lightbox-nav-icon" aria-hidden="true"></span>
      <span class="sr-only">Next image</span>
    </button>
    <div class="lightbox-count" aria-live="polite"></div>
  `;
  body.appendChild(lightbox);

  const lightboxImage = lightbox.querySelector("img");
  const lightboxCaption = lightbox.querySelector("figcaption");
  const lightboxClose = lightbox.querySelector(".lightbox-close");
  const lightboxPrev = lightbox.querySelector(".lightbox-prev");
  const lightboxNext = lightbox.querySelector(".lightbox-next");
  const lightboxCount = lightbox.querySelector(".lightbox-count");
  const downloadPanel = lightbox.querySelector(".lightbox-download-panel");
  const downloadLink = lightbox.querySelector(".lightbox-download");
  const downloadInfo = lightbox.querySelector(".lightbox-download-info");
  let lastLightboxTrigger = null;
  let activeLightboxGroup = [];
  let activeLightboxIndex = 0;
  let lightboxRenderToken = 0;

  const lightboxGroups = lightboxLinks.reduce((groups, link, index) => {
    const groupName = link.dataset.lightboxGroup || `single-${index}`;
    if (!groups.has(groupName)) groups.set(groupName, []);
    groups.get(groupName).push(link);
    return groups;
  }, new Map());

  const syncLightboxNav = () => {
    const hasGallery = activeLightboxGroup.length > 1;
    lightboxPrev.hidden = !hasGallery;
    lightboxNext.hidden = !hasGallery;
    lightboxCount.hidden = !hasGallery;
    if (hasGallery) {
      lightboxCount.textContent = `${activeLightboxIndex + 1} / ${activeLightboxGroup.length}`;
    }
  };

  const preloadLightboxGroup = () => {
    // Only warm the neighbouring images; an album can contain hundreds of photos.
    [-1, 1].forEach((offset) => {
      const index = (activeLightboxIndex + offset + activeLightboxGroup.length) % activeLightboxGroup.length;
      const item = activeLightboxGroup[index];
      if (!item) return;
      if (!item.dataset.lightboxSrc) return;
      const preload = new Image();
      preload.decoding = "async";
      preload.src = item.dataset.lightboxSrc;
    });
  };

  const renderLightboxImage = () => {
    const item = activeLightboxGroup[activeLightboxIndex];
    if (!item) return;
    const image = item.querySelector("img");
    const caption = item.dataset.lightboxCaption || image?.alt || "";
    const nextSrc = item.dataset.lightboxSrc;
    const nextAlt = item.dataset.lightboxAlt || image?.alt || caption || "Former meeting image";
    if (!nextSrc) return;
    const renderToken = lightboxRenderToken + 1;
    lightboxRenderToken = renderToken;
    lightbox.classList.add("is-loading");
    lightbox.setAttribute("aria-busy", "true");
    lightboxImage.classList.remove("is-loaded");
    downloadPanel.hidden = true;
    downloadLink.removeAttribute("href");
    lightbox.classList.remove("has-download");

    const commitImage = () => {
      if (renderToken !== lightboxRenderToken) return;
      lightboxImage.src = nextSrc;
      lightboxImage.alt = nextAlt;
      lightboxCaption.textContent = caption;
      const download = item.dataset.lightboxDownload;
      if (download) {
        downloadLink.href = download;
        downloadInfo.textContent = item.dataset.lightboxDownloadInfo || "";
        downloadPanel.hidden = false;
        lightbox.classList.add("has-download");
      }
      syncLightboxNav();
      lightbox.classList.remove("is-loading");
      lightbox.setAttribute("aria-busy", "false");
      requestAnimationFrame(() => lightboxImage.classList.add("is-loaded"));
      preloadLightboxGroup();
    };

    const preload = new Image();
    preload.decoding = "async";
    preload.onload = commitImage;
    preload.onerror = commitImage;
    preload.src = nextSrc;
  };

  const moveLightbox = (direction) => {
    if (activeLightboxGroup.length < 2) return;
    activeLightboxIndex = (activeLightboxIndex + direction + activeLightboxGroup.length) % activeLightboxGroup.length;
    renderLightboxImage();
  };

  const closeLightbox = () => {
    if (!lightbox.classList.contains("is-open")) return;
    lightbox.classList.remove("is-open");
    lightbox.setAttribute("aria-hidden", "true");
    lightbox.inert = true;
    lightbox.setAttribute("aria-busy", "false");
    lightbox.classList.remove("is-loading");
    body.classList.remove("lightbox-open");
    lightboxRenderToken += 1;
    lightboxImage.removeAttribute("src");
    lightboxCaption.textContent = "";
    downloadPanel.hidden = true;
    downloadLink.removeAttribute("href");
    lightbox.classList.remove("has-download");
    activeLightboxGroup = [];
    activeLightboxIndex = 0;
    if (lastLightboxTrigger) {
      lastLightboxTrigger.focus({ preventScroll: true });
    }
  };

  const openLightbox = (trigger) => {
    const groupName = trigger.dataset.lightboxGroup || "";
    activeLightboxGroup = lightboxGroups.get(groupName) || [trigger];
    activeLightboxIndex = Math.max(0, activeLightboxGroup.indexOf(trigger));
    lastLightboxTrigger = trigger;
    renderLightboxImage();
    lightbox.classList.add("is-open");
    lightbox.setAttribute("aria-hidden", "false");
    lightbox.inert = false;
    body.classList.add("lightbox-open");
    lightboxClose.focus({ preventScroll: true });
  };

  lightboxLinks.forEach((link) => {
    link.addEventListener("click", (event) => {
      event.preventDefault();
      openLightbox(link);
    });
  });

  lightboxClose.addEventListener("click", closeLightbox);
  lightboxPrev.addEventListener("click", () => moveLightbox(-1));
  lightboxNext.addEventListener("click", () => moveLightbox(1));
  lightbox.addEventListener("click", (event) => {
    if (event.target === lightbox) closeLightbox();
  });
  document.addEventListener("keydown", (event) => {
    if (!lightbox.classList.contains("is-open")) return;
    if (event.key === "Escape") closeLightbox();
    if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
      event.preventDefault();
      moveLightbox(event.key === "ArrowLeft" ? -1 : 1);
    }
    if (event.key === "Tab") {
      const controls = Array.from(lightbox.querySelectorAll("button:not([hidden]), a[href]"));
      const index = controls.indexOf(document.activeElement);
      const next = event.shiftKey ? index - 1 : index + 1;
      event.preventDefault();
      controls[(next + controls.length) % controls.length].focus();
    }
  });

  let touchStart = null;
  lightbox.addEventListener("touchstart", (event) => {
    touchStart = event.touches.length === 1 ? { x: event.touches[0].clientX, y: event.touches[0].clientY } : null;
  }, { passive: true });
  lightbox.addEventListener("touchend", (event) => {
    if (!touchStart || !event.changedTouches.length) return;
    const dx = event.changedTouches[0].clientX - touchStart.x;
    const dy = event.changedTouches[0].clientY - touchStart.y;
    touchStart = null;
    if (Math.abs(dx) > 60 && Math.abs(dx) > Math.abs(dy) * 1.5) moveLightbox(dx < 0 ? 1 : -1);
  }, { passive: true });
}

document.querySelectorAll("[data-photo-album]").forEach((album) => {
  const button = album.querySelector("[data-album-more]");
  const count = album.querySelector("[data-album-count]");
  const tiles = Array.from(album.querySelectorAll(".photo-tile"));
  if (!button) return;
  button.addEventListener("click", () => {
    const next = tiles.filter((tile) => tile.hidden).slice(0, 12);
    next.forEach((tile) => {
      tile.hidden = false;
      const item = tile.closest(".photo-item");
      if (item) item.hidden = false;
    });
    const visible = tiles.filter((tile) => !tile.hidden).length;
    if (count) count.textContent = `${visible} of ${tiles.length} photos`;
    button.hidden = visible === tiles.length;
    if (next.length) next[0].focus();
  });
});

const navObserver = new IntersectionObserver(
  (entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      const id = `#${entry.target.id}`;
      navLinks.forEach((link) => {
        link.classList.toggle("active", link.getAttribute("href") === id);
      });
    });
  },
  { rootMargin: "-35% 0px -55% 0px", threshold: 0 }
);

sections.forEach((section) => navObserver.observe(section));

const currentPage = body.dataset.page;
if (currentPage) {
  navLinks.forEach((link) => {
    link.classList.toggle("active", link.dataset.nav === currentPage);
  });
}

const heroCarousel = document.querySelector("[data-hero-carousel]");
if (heroCarousel) {
  const heroSlides = Array.from(heroCarousel.querySelectorAll("[data-hero-slide]"));
  const heroControls = Array.from(heroCarousel.querySelectorAll("[data-hero-control]"));
  const heroPrev = heroCarousel.querySelector("[data-hero-prev]");
  const heroNext = heroCarousel.querySelector("[data-hero-next]");
  let activeHeroIndex = 0;

  function setHeroVariant(index) {
    if (!heroSlides.length) return;
    activeHeroIndex = (index + heroSlides.length) % heroSlides.length;
    heroCarousel.dataset.activeHero = String(activeHeroIndex);

    heroSlides.forEach((slide, slideIndex) => {
      const active = slideIndex === activeHeroIndex;
      slide.classList.toggle("is-active", active);
      slide.setAttribute("aria-hidden", String(!active));
    });

    heroControls.forEach((control) => {
      const active = Number(control.dataset.heroIndex) === activeHeroIndex;
      control.classList.toggle("is-active", active);
      control.setAttribute("aria-pressed", String(active));
    });
  }

  heroControls.forEach((control) => {
    control.addEventListener("click", () => setHeroVariant(Number(control.dataset.heroIndex)));
  });

  if (heroPrev) {
    heroPrev.addEventListener("click", () => setHeroVariant(activeHeroIndex - 1));
  }

  if (heroNext) {
    heroNext.addEventListener("click", () => setHeroVariant(activeHeroIndex + 1));
  }

  setHeroVariant(activeHeroIndex);
}

const locationCarousels = Array.from(document.querySelectorAll("[data-location-carousel]"));
locationCarousels.forEach((carousel) => {
  const slides = Array.from(carousel.querySelectorAll("[data-location-slide]"));
  const controls = Array.from(carousel.querySelectorAll("[data-location-control]"));
  const prev = carousel.querySelector("[data-location-prev]");
  const next = carousel.querySelector("[data-location-next]");
  let activeIndex = slides.findIndex((slide) => slide.classList.contains("is-active"));
  let dragStartX = 0;
  let dragging = false;

  if (activeIndex < 0) activeIndex = 0;

  function setLocationSlide(index) {
    if (!slides.length || !Number.isFinite(index)) return;
    activeIndex = (index + slides.length) % slides.length;
    carousel.dataset.activeLocation = String(activeIndex);

    slides.forEach((slide, slideIndex) => {
      const active = slideIndex === activeIndex;
      slide.classList.toggle("is-active", active);
      slide.setAttribute("aria-hidden", String(!active));
    });

    controls.forEach((control) => {
      const active = Number(control.dataset.locationControl) === activeIndex;
      control.classList.toggle("is-active", active);
      control.setAttribute("aria-pressed", String(active));
    });
  }

  controls.forEach((control) => {
    control.addEventListener("click", () => setLocationSlide(Number(control.dataset.locationControl)));
  });

  if (prev) {
    prev.addEventListener("click", () => setLocationSlide(activeIndex - 1));
  }

  if (next) {
    next.addEventListener("click", () => setLocationSlide(activeIndex + 1));
  }

  carousel.addEventListener("keydown", (event) => {
    if (event.key === "ArrowLeft") {
      event.preventDefault();
      setLocationSlide(activeIndex - 1);
    }
    if (event.key === "ArrowRight") {
      event.preventDefault();
      setLocationSlide(activeIndex + 1);
    }
  });

  carousel.addEventListener("pointerdown", (event) => {
    if (!event.target.closest(".location-carousel-stage")) return;
    dragStartX = event.clientX;
    dragging = true;
  });

  carousel.addEventListener("pointerup", (event) => {
    if (!dragging) return;
    dragging = false;
    const distance = event.clientX - dragStartX;
    if (Math.abs(distance) < 48) return;
    setLocationSlide(distance < 0 ? activeIndex + 1 : activeIndex - 1);
  });

  setLocationSlide(activeIndex);
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") {
    setMenu(false);
  }
});

const committeeFilters = Array.from(document.querySelectorAll("[data-committee-filter]"));
const committeeSections = Array.from(document.querySelectorAll("[data-committee-section]"));
const committeeDirectory = document.querySelector("[data-committee-view]");

function setCommitteeFilter(filter) {
  committeeFilters.forEach((button) => {
    const active = button.dataset.committeeFilter === filter;
    button.classList.toggle("is-active", active);
    button.setAttribute("aria-pressed", String(active));
  });

  committeeSections.forEach((section) => {
    const visible = filter === "all" || section.dataset.committeeSection === filter;
    section.classList.toggle("is-hidden", !visible);
  });

  if (committeeDirectory) {
    committeeDirectory.dataset.committeeView = filter;
  }
}

committeeFilters.forEach((button) => {
  button.addEventListener("click", () => setCommitteeFilter(button.dataset.committeeFilter));
});

if (committeeFilters.length) {
  setCommitteeFilter("all");
}

mobileQuery.addEventListener("change", () => {
  if (!mobileQuery.matches) {
    setMenu(false);
  }
  syncMenuAccessibility();
});

syncMenuAccessibility();

const copyButtons = Array.from(document.querySelectorAll("[data-copy-text]"));

async function copyText(value) {
  if (navigator.clipboard?.writeText && window.isSecureContext) {
    await navigator.clipboard.writeText(value);
    return;
  }

  const textarea = document.createElement("textarea");
  textarea.value = value;
  textarea.setAttribute("readonly", "");
  textarea.style.position = "fixed";
  textarea.style.opacity = "0";
  textarea.style.pointerEvents = "none";
  body.appendChild(textarea);
  textarea.select();
  const copied = document.execCommand("copy");
  textarea.remove();
  if (!copied) throw new Error("Copy command was not available.");
}

copyButtons.forEach((button) => {
  let resetTimer;
  button.addEventListener("click", async () => {
    const label = button.querySelector("[data-copy-label]");
    const value = button.dataset.copyText || "";
    if (!label || !value) return;

    try {
      await copyText(value);
      window.clearTimeout(resetTimer);
      button.classList.add("is-copied");
      button.setAttribute("aria-label", "Zoom password copied");
      label.textContent = "Copied";
      resetTimer = window.setTimeout(() => {
        button.classList.remove("is-copied");
        button.setAttribute("aria-label", "Copy Zoom password");
        label.textContent = "Copy";
      }, 2200);
    } catch {
      button.setAttribute("aria-label", "Unable to copy Zoom password");
      label.textContent = "Try again";
    }
  });
});

/* ── Scroll progress bar ── */
const scrollProgress = document.querySelector(".scroll-progress");
if (scrollProgress) {
  const updateProgress = () => {
    const total = document.documentElement.scrollHeight - window.innerHeight;
    const pct = total > 0 ? (window.scrollY / total) * 100 : 0;
    scrollProgress.style.setProperty("--progress", pct + "%");
  };
  window.addEventListener("scroll", updateProgress, { passive: true });
  updateProgress();
}

/* ── Back to top ── */
const backToTop = document.querySelector(".back-to-top");
if (backToTop) {
  window.addEventListener("scroll", () => {
    backToTop.classList.toggle("is-visible", window.scrollY > 500);
  }, { passive: true });
  backToTop.addEventListener("click", () => {
    window.scrollTo({ top: 0, behavior: "smooth" });
  });
}

/* ── Countdown timer ── */
function updateCountdown() {
  const el = document.querySelector("[data-countdown]");
  if (!el) return;
  const target = new Date(el.dataset.countdown + "T09:00:00-03:00");
  const now = new Date();
  const diff = target - now;

  const set = (unit, val) => {
    const node = el.querySelector(`[data-unit="${unit}"]`);
    if (node) node.textContent = diff <= 0 ? "0" : String(val).padStart(2, "0");
  };

  if (diff <= 0) {
    set("days", 0); set("hours", 0); set("minutes", 0);
    return;
  }
  set("days", Math.floor(diff / 864e5));
  set("hours", Math.floor((diff % 864e5) / 36e5));
  set("minutes", Math.floor((diff % 36e5) / 6e4));
}
updateCountdown();
setInterval(updateCountdown, 30000);
