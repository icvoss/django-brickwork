// Motion behaviours for the Alpine delivery (docs/components/motion.md,
// motion-plus.md, carousel.md, marquee.md).
//
// GENERATED from packages/js/src/behaviours.js by the monorepo's
// motion generator: every function below is a verbatim copy, and
// packages/css/test/django-motion.test.mjs fails if they drift. Edit the
// gallery behaviours, then regenerate; never edit this file by hand.
//
// Public shape (semver-public once mirrored): Alpine.data names
//   bwCarousel, bwMarquee, bwSplitText, bwPointer, bwCountUp, bwScramble,
//   bwTypewriter, bwDraw, bwSlidingTabs, bwOdometer, bwScrubVideo,
//   bwSwipeDismiss, bwCursor
// and the exports viewTransition(update), reorder(list, update) and
// odometerSet(el, value). Each component enhances the same markup as the
// gallery (the bw-* classes); with no JS, reduced motion or
// data-bw-motion="none" the CSS floor stands. Motion is CSS-owned: these
// only set state and custom properties.

const REDUCED_MOTION = "(prefers-reduced-motion: reduce)";

const FINE_POINTER = "(hover: hover) and (pointer: fine)";

const scaledMs = (token, fallback) => {
  const root = window.getComputedStyle(document.documentElement);
  const raw = root.getPropertyValue(token).trim();
  const ms = raw.endsWith("ms") ? parseFloat(raw) : raw.endsWith("s") ? parseFloat(raw) * 1000 : fallback;
  const scale = parseFloat(root.getPropertyValue("--bw-motion-scale"));
  return (Number.isFinite(ms) ? ms : fallback) * (Number.isFinite(scale) ? scale : 1);
};

let reorderSeq = 0;

function $(sel, root) {
  return (root || document).querySelector(sel);
}

function $$(sel, root) {
  return Array.from((root || document).querySelectorAll(sel));
}

function matches(query) {
  return typeof window.matchMedia === "function" && window.matchMedia(query).matches;
}

function motionAllowed() {
  if (document.documentElement.getAttribute("data-bw-motion") === "none") return false;
  return !matches(REDUCED_MOTION);
}

function viewTransition(update) {
  if (typeof document.startViewTransition !== "function" || !motionAllowed()) {
    return Promise.resolve().then(update);
  }
  return document.startViewTransition(update).updateCallbackDone;
}

function initCarousel(root) {
  const track = $(".bw-carousel__track", root);
  if (!track) return;
  const slides = $$(".bw-carousel__slide", track);
  const prev = $(".bw-carousel__prev", root);
  const next = $(".bw-carousel__next", root);
  const status = $(".bw-carousel__status", root);
  const template = (status && status.getAttribute("data-bw-template")) || "{n} of {total}";
  slides.forEach((slide, i) => {
    slide.setAttribute("role", "group");
    slide.setAttribute("aria-roledescription", "slide");
    if (!slide.hasAttribute("aria-label")) slide.setAttribute("aria-label", `${i + 1} of ${slides.length}`);
  });
  const rtl = () => window.getComputedStyle(track).direction === "rtl";
  const step = () => (slides[1] ? Math.abs(slides[1].offsetLeft - slides[0].offsetLeft) : track.clientWidth);
  const current = () => Math.round(Math.abs(track.scrollLeft) / Math.max(step(), 1));
  const sync = () => {
    const max = track.scrollWidth - track.clientWidth;
    const at = Math.abs(track.scrollLeft);
    if (prev) prev.disabled = at <= 1;
    if (next) next.disabled = at >= max - 1;
    if (status) {
      const text = template.replace("{n}", String(Math.min(current() + 1, slides.length))).replace("{total}", String(slides.length));
      if (status.textContent !== text) status.textContent = text;
    }
  };
  const go = (dir) => {
    track.scrollBy({ left: dir * step() * (rtl() ? -1 : 1), behavior: motionAllowed() ? "smooth" : "auto" });
  };
  prev?.addEventListener("click", () => go(-1));
  next?.addEventListener("click", () => go(1));
  [prev, next].forEach((b) => b && (b.hidden = false));
  let frame = 0;
  track.addEventListener("scroll", () => {
    window.cancelAnimationFrame(frame);
    frame = window.requestAnimationFrame(sync);
  }, { passive: true });
  window.addEventListener("resize", sync);
  sync();
}

function initMarquee(root) {
  const track = $(".bw-marquee__track", root);
  const groups = track ? $$(".bw-marquee__group", track) : [];
  if (!track || !groups.length) return;
  if (groups.length === 1) {
    const twin = groups[0].cloneNode(true);
    twin.setAttribute("aria-hidden", "true");
    twin.setAttribute("inert", "");
    twin.removeAttribute("id");
    $$("[id]", twin).forEach((el) => el.removeAttribute("id"));
    track.appendChild(twin);
  }
  root.setAttribute("data-bw-marquee-ready", "");
  const toggle = $(".bw-marquee__toggle", root);
  if (toggle) {
    toggle.hidden = false;
    toggle.setAttribute("aria-pressed", "false");
    toggle.addEventListener("click", () => {
      const paused = toggle.getAttribute("aria-pressed") !== "true";
      toggle.setAttribute("aria-pressed", String(paused));
      if (paused) root.setAttribute("data-bw-paused", "");
      else root.removeAttribute("data-bw-paused");
    });
  }
}

function initSplitText(el) {
  if (el.hasAttribute("data-bw-split-ready") || el.children.length) return;
  const text = el.textContent || "";
  if (!text.trim()) return;
  const readable = document.createElement("span");
  readable.className = "bw-visually-hidden";
  readable.textContent = text;
  const visual = document.createElement("span");
  visual.setAttribute("aria-hidden", "true");
  text.trim().split(/(\s+)/).forEach((part) => {
    if (!part) return;
    if (/^\s+$/.test(part)) {
      visual.appendChild(document.createTextNode(" "));
      return;
    }
    const word = document.createElement("span");
    word.className = "bw-split-text__word";
    word.style.setProperty("--bw-index", String(visual.querySelectorAll(".bw-split-text__word").length));
    word.textContent = part;
    visual.appendChild(word);
  });
  el.textContent = "";
  el.append(readable, visual);
  el.setAttribute("data-bw-split-ready", "");
}

function initPointer(el) {
  if (!matches(FINE_POINTER) || !motionAllowed()) return;
  const spot = el.classList.contains("bw-spotlight");
  const magnetic = el.classList.contains("bw-magnetic");
  const tilt = el.classList.contains("bw-tilt");
  let frame = 0;
  el.addEventListener("pointermove", (e) => {
    window.cancelAnimationFrame(frame);
    frame = window.requestAnimationFrame(() => {
      const box = el.getBoundingClientRect();
      const x = e.clientX - box.left;
      const y = e.clientY - box.top;
      el.setAttribute("data-bw-pointer", "");
      if (spot) {
        el.style.setProperty("--bw-pointer-x", `${x}px`);
        el.style.setProperty("--bw-pointer-y", `${y}px`);
      }
      const dx = box.width ? (x / box.width) * 2 - 1 : 0;
      const dy = box.height ? (y / box.height) * 2 - 1 : 0;
      if (magnetic) {
        const strength = Number(window.getComputedStyle(el).getPropertyValue("--bw-magnetic-strength")) || 0.25;
        el.style.setProperty("--bw-magnetic-x", `${(dx * box.width * strength) / 2}px`);
        el.style.setProperty("--bw-magnetic-y", `${(dy * box.height * strength) / 2}px`);
      }
      if (tilt) {
        el.style.setProperty("--bw-tilt-x", dx.toFixed(3));
        el.style.setProperty("--bw-tilt-y", dy.toFixed(3));
      }
    });
  });
  el.addEventListener("pointerleave", () => {
    window.cancelAnimationFrame(frame);
    el.removeAttribute("data-bw-pointer");
    ["--bw-magnetic-x", "--bw-magnetic-y", "--bw-tilt-x", "--bw-tilt-y"].forEach((p) => el.style.removeProperty(p));
  });
}

function reorder(list, update) {
  if (typeof document.startViewTransition !== "function" || !motionAllowed()) {
    return Promise.resolve().then(update);
  }
  const matchElement = window.CSS && CSS.supports("view-transition-name", "match-element");
  const named = [];
  const name = () => {
    if (matchElement) {
      Array.from(list.children).forEach((el) => {
        if (!el.style.viewTransitionName) {
          el.style.viewTransitionName = "match-element";
          named.push(el);
        }
      });
      return;
    }
    Array.from(list.children).forEach((el) => {
      if (!el.dataset.bwReorderName) el.dataset.bwReorderName = `bw-reorder-${++reorderSeq}`;
      if (!el.style.viewTransitionName) {
        el.style.viewTransitionName = el.dataset.bwReorderName;
        named.push(el);
      }
    });
  };
  name();
  const vt = document.startViewTransition(() => {
    update();
    name();
  });
  vt.finished.finally(() => named.forEach((el) => (el.style.viewTransitionName = "")));
  return vt.updateCallbackDone;
}

function onceInView(el, fn) {
  if (typeof IntersectionObserver !== "function") return fn();
  const io = new IntersectionObserver((entries) => {
    if (entries.some((e) => e.isIntersecting)) {
      io.disconnect();
      fn();
    }
  }, { threshold: 0.2 });
  io.observe(el);
}

function textTwin(el) {
  if (el.children.length) return null;
  const text = el.textContent || "";
  if (!text.trim()) return null;
  const readable = document.createElement("span");
  readable.className = "bw-visually-hidden";
  readable.textContent = text;
  const twin = document.createElement("span");
  twin.setAttribute("aria-hidden", "true");
  twin.textContent = text;
  el.textContent = "";
  el.append(readable, twin);
  return twin;
}

function initCountUp(el) {
  if (!motionAllowed() || el.hasAttribute("data-bw-count-ready")) return;
  const original = (el.textContent || "").trim();
  const m = original.match(/^(\D*?)(-?[\d,]*\.?\d+)(.*)$/);
  if (!m) return;
  const [, prefix, digits, suffix] = m;
  const target = Number(digits.replace(/,/g, ""));
  const decimals = (digits.split(".")[1] || "").length;
  const from = Number(el.getAttribute("data-bw-from") || 0);
  const twin = textTwin(el);
  if (!twin) return;
  el.setAttribute("data-bw-count-ready", "");
  const fmt = new Intl.NumberFormat(document.documentElement.lang || undefined, {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
    useGrouping: digits.includes(","),
  });
  const render = (v) => (twin.textContent = prefix + fmt.format(v) + suffix);
  render(from);
  onceInView(el, () => {
    const duration = Math.max(scaledMs("--bw-duration-reveal", 600) * 2.5, 1);
    const start = performance.now();
    const tick = (now) => {
      const t = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - t, 3);
      render(from + (target - from) * eased);
      if (t < 1) window.requestAnimationFrame(tick);
      else twin.textContent = original;
    };
    window.requestAnimationFrame(tick);
  });
}

function initScramble(el) {
  if (!motionAllowed() || el.hasAttribute("data-bw-scramble-ready")) return;
  const twin = textTwin(el);
  if (!twin) return;
  el.setAttribute("data-bw-scramble-ready", "");
  const text = twin.textContent;
  const duration = Math.max(scaledMs("--bw-duration-reveal", 600) * 2, 1);
  const scramble = (settled) =>
    Array.from(text)
      .map((ch, i) => (i < settled || /\s/.test(ch) ? ch : SCRAMBLE_GLYPHS[Math.floor(Math.random() * SCRAMBLE_GLYPHS.length)]))
      .join("");
  twin.textContent = scramble(0);
  onceInView(el, () => {
    const start = performance.now();
    let last = 0;
    const tick = (now) => {
      const t = Math.min((now - start) / duration, 1);
      if (now - last > 45 || t === 1) {
        twin.textContent = t === 1 ? text : scramble(Math.floor(t * text.length));
        last = now;
      }
      if (t < 1) window.requestAnimationFrame(tick);
    };
    window.requestAnimationFrame(tick);
  });
}

function initTypewriter(el) {
  if (!motionAllowed() || el.hasAttribute("data-bw-typewriter-ready")) return;
  const twin = textTwin(el);
  if (!twin) return;
  el.setAttribute("data-bw-typewriter-ready", "");
  const text = twin.textContent;
  twin.textContent = "";
  twin.setAttribute("data-bw-typed", "");
  const step = Math.max(scaledMs("--bw-motion-stagger", 60) * 0.75, 1);
  onceInView(el, () => {
    let i = 0;
    const timer = window.setInterval(() => {
      twin.textContent = text.slice(0, ++i);
      if (i >= text.length) {
        window.clearInterval(timer);
        window.setTimeout(() => twin.removeAttribute("data-bw-typed"), 2400);
      }
    }, step);
  });
}

function initDraw(svg) {
  $$("path, line, polyline, polygon, circle, ellipse, rect", svg).forEach((shape) => {
    if (!shape.hasAttribute("pathLength")) shape.setAttribute("pathLength", "1");
  });
}

function initCursor() {
  if (!document.body.hasAttribute("data-bw-cursor")) return;
  if (!matches(FINE_POINTER) || !motionAllowed()) return;
  const ring = document.createElement("div");
  ring.className = "bw-cursor";
  ring.setAttribute("aria-hidden", "true");
  document.body.appendChild(ring);
  let x = -100, y = -100, cx = x, cy = y, frame = 0;
  const follow = () => {
    cx += (x - cx) * 0.2;
    cy += (y - cy) * 0.2;
    ring.style.setProperty("--bw-cursor-x", `${cx}px`);
    ring.style.setProperty("--bw-cursor-y", `${cy}px`);
    frame = Math.abs(x - cx) + Math.abs(y - cy) > 0.5 ? window.requestAnimationFrame(follow) : 0;
  };
  document.addEventListener("pointermove", (e) => {
    if (e.pointerType !== "mouse") return;
    x = e.clientX;
    y = e.clientY;
    ring.setAttribute("data-bw-active", "");
    const hit = e.target instanceof Element && e.target.closest("a[href], button, [role='button'], label, summary, input, select, textarea");
    if (hit) ring.setAttribute("data-bw-hover", "");
    else ring.removeAttribute("data-bw-hover");
    if (!frame) frame = window.requestAnimationFrame(follow);
  });
  document.documentElement.addEventListener("pointerleave", () => ring.removeAttribute("data-bw-active"));
}

function initSlidingTabs(root) {
  const list = root.querySelector(".bw-tabs__list");
  if (!list) return;
  let indicator = list.querySelector(".bw-tabs__indicator");
  if (!indicator) {
    indicator = document.createElement("span");
    indicator.className = "bw-tabs__indicator";
    indicator.setAttribute("aria-hidden", "true");
    list.prepend(indicator);
  }
  const SELECTED = ".bw-tabs__tab--active, .bw-tabs__tab[data-bw-active], .bw-tabs__tab[aria-selected='true']";
  const place = () => {
    const tab = list.querySelector(SELECTED);
    if (!tab) {
      root.style.setProperty("--bw-tab-w", "0px");
      return;
    }
    const listBox = list.getBoundingClientRect();
    const tabBox = tab.getBoundingClientRect();
    root.style.setProperty("--bw-tab-x", `${tabBox.left - listBox.left + list.scrollLeft}px`);
    root.style.setProperty("--bw-tab-w", `${tabBox.width}px`);
  };
  place();
  root.setAttribute("data-bw-sliding-ready", "");
  new MutationObserver(place).observe(list, {
    subtree: true,
    attributes: true,
    attributeFilter: ["class", "aria-selected", "data-bw-active"],
  });
  if ("ResizeObserver" in window) new ResizeObserver(place).observe(list);
}

function odometerSet(el, value) {
  const text = String(value);
  let readable = el.querySelector(":scope > .bw-visually-hidden");
  let reels = el.querySelector(":scope > [data-bw-reels]");
  if (!readable || !reels) {
    el.textContent = "";
    readable = document.createElement("span");
    readable.className = "bw-visually-hidden";
    reels = document.createElement("span");
    reels.setAttribute("aria-hidden", "true");
    reels.setAttribute("data-bw-reels", "");
    reels.style.display = "inline-flex";
    el.append(readable, reels);
  }
  readable.textContent = text;
  const shape = text.replace(/\d/g, "0");
  if (reels.getAttribute("data-shape") !== shape) {
    reels.textContent = "";
    let index = 0;
    for (const ch of text) {
      if (/\d/.test(ch)) {
        const digit = document.createElement("span");
        digit.className = "bw-odometer__digit";
        const reel = document.createElement("span");
        reel.className = "bw-odometer__reel";
        reel.style.setProperty("--bw-index", String(index++));
        for (let n = 0; n <= 9; n++) {
          const s = document.createElement("span");
          s.textContent = String(n);
          reel.append(s);
        }
        digit.append(reel);
        reels.append(digit);
      } else {
        const still = document.createElement("span");
        still.textContent = ch;
        reels.append(still);
      }
    }
    reels.setAttribute("data-shape", shape);
    // Let the new reels paint at 0 before rolling them.
    void reels.offsetWidth;
  }
  const digits = text.replace(/\D/g, "");
  reels.querySelectorAll(".bw-odometer__reel").forEach((reel, i) => {
    reel.style.setProperty("--bw-digit", digits[i] || "0");
  });
}

function initOdometer(el) {
  const start = el.getAttribute("data-bw-value") ?? el.textContent.trim();
  odometerSet(el, start);
  new MutationObserver(() => odometerSet(el, el.getAttribute("data-bw-value") || "0")).observe(el, {
    attributes: true,
    attributeFilter: ["data-bw-value"],
  });
}

function initScrubVideo(frame) {
  const video = frame.querySelector("video");
  if (!video || !motionAllowed()) return;
  video.muted = true;
  video.pause();
  video.removeAttribute("controls");
  video.removeAttribute("autoplay");
  video.preload = "auto";
  let frameReq = 0;
  const seek = () => {
    frameReq = 0;
    if (!video.duration) return;
    const box = frame.getBoundingClientRect();
    const vh = window.innerHeight;
    const progress = Math.min(1, Math.max(0, (vh - box.top) / (vh + box.height)));
    const target = progress * (video.duration - 0.05);
    if (Math.abs(video.currentTime - target) > 0.01) video.currentTime = target;
  };
  const queue = () => {
    if (!frameReq) frameReq = window.requestAnimationFrame(seek);
  };
  window.addEventListener("scroll", queue, { passive: true });
  window.addEventListener("resize", queue);
  video.addEventListener("loadedmetadata", queue);
  queue();
}

function initSwipeDismiss(el) {
  let startX = 0;
  let startY = 0;
  let dx = 0;
  let active = null;
  let decided = false;
  const reset = () => {
    el.removeAttribute("data-bw-swiping");
    el.style.setProperty("--bw-swipe-x", "0px");
    el.style.setProperty("--bw-swipe-progress", "0");
  };
  el.addEventListener("pointerdown", (e) => {
    if (active !== null || (e.pointerType === "mouse" && e.button !== 0)) return;
    if (e.target instanceof Element && e.target.closest("button, a[href], input, select, textarea")) return;
    active = e.pointerId;
    decided = false;
    startX = e.clientX;
    startY = e.clientY;
    dx = 0;
  });
  el.addEventListener("pointermove", (e) => {
    if (e.pointerId !== active) return;
    const mx = e.clientX - startX;
    const my = e.clientY - startY;
    if (!decided) {
      if (Math.abs(mx) < 8 && Math.abs(my) < 8) return;
      if (Math.abs(my) > Math.abs(mx)) {
        active = null;
        return;
      }
      decided = true;
      el.setPointerCapture(e.pointerId);
      el.setAttribute("data-bw-swiping", "");
    }
    dx = mx;
    el.style.setProperty("--bw-swipe-x", `${dx}px`);
    el.style.setProperty("--bw-swipe-progress", String(dx / (el.offsetWidth || 1)));
  });
  const end = (e) => {
    if (e.pointerId !== active) return;
    active = null;
    if (!decided) return;
    const width = el.offsetWidth || 1;
    if (Math.abs(dx) > width / 3) {
      el.removeAttribute("data-bw-swiping");
      el.setAttribute("data-bw-dismissed", "");
      const dir = dx > 0 ? 1 : -1;
      el.style.setProperty("--bw-swipe-x", `${dir * width * 1.2}px`);
      el.style.setProperty("--bw-swipe-progress", String(dir));
      window.setTimeout(
        () => {
          el.hidden = true;
          el.dispatchEvent(new CustomEvent("bw:dismiss", { bubbles: true }));
        },
        motionAllowed() ? scaledMs("--bw-duration-slow", 300) : 0,
      );
    } else {
      reset();
    }
  };
  el.addEventListener("pointerup", end);
  el.addEventListener("pointercancel", (e) => {
    if (e.pointerId !== active) return;
    active = null;
    reset();
  });
}

// Alpine wrappers: x-data="bwCarousel" on the element that carries the class.
const once = (fn) => () => ({
  init() {
    fn(this.$el);
  },
});

export const motionComponents = {
  bwCarousel: once(initCarousel),
  bwMarquee: once(initMarquee),
  bwSplitText: once(initSplitText),
  bwPointer: once(initPointer),
  bwCountUp: once(initCountUp),
  bwScramble: once(initScramble),
  bwTypewriter: once(initTypewriter),
  bwDraw: once((el) => initDraw(el.matches("svg") ? el : el.querySelector("svg"))),
  bwSlidingTabs: once(initSlidingTabs),
  bwOdometer: (config = {}) => ({
    value: config.value ?? null,
    init() {
      if (this.value !== null) this.$el.setAttribute("data-bw-value", String(this.value));
      initOdometer(this.$el);
      this.$watch("value", (v) => this.$el.setAttribute("data-bw-value", String(v)));
    },
  }),
  bwScrubVideo: once(initScrubVideo),
  bwSwipeDismiss: once(initSwipeDismiss),
  bwCursor: () => ({
    init() {
      initCursor();
    },
  }),
};

export { viewTransition, reorder, odometerSet, motionAllowed, initSlidingTabs };
