// bwNavFlyout: rail menu_trigger companion (brickwork#758).
//
// Public shape (semver-public, BR-BW-JS-004/005):
//   Alpine.data("bwNavFlyout", ...) with no required config
//   state   isOpen (boolean), activeKey (string | null)
//   methods open(key), close(reason), toggle(key)
//   events  bw:flyout:open (detail { key }), bw:flyout:close (detail { key,
//           reason }), bubbling CustomEvents from the component root
//           (BR-BW-HTMX-004). reason is "escape", "outside", "focusout",
//           "trigger" or "programmatic". "focusout" also covers Tab past the
//           last panel link (focus moves on to the element after the trigger).
//
// DOM contract this module enhances (_flyout.html renders the floor):
//
//   <div class="bw-flyout" x-data="bwNavFlyout()" x-cloak x-show="isOpen">
//     <nav class="bw-flyout__panel" data-bw-flyout-panel="<key>" ...>
//
// The root is rendered once per page, away from the rail, so the panel does
// not follow its trigger in DOM order; this module bridges the Tab order.
//
// Triggers live outside this root on the rail:
//   <button data-bw-nav-menu-trigger="<key>" aria-controls="bw-flyout-<key>"
//           aria-expanded="false">
//
// Pattern: WAI-ARIA APG Disclosure (navigation), not Menu. The panel is a
// <nav> of plain links reached with Tab; there is no arrow-key roving and
// focus does not move into the panel on open (it stays on the trigger).
//
// Behaviour:
//   open       click a matching trigger; set aria-expanded on that button
//   toggle     click the open trigger again to close
//   Escape     closes, clears aria-expanded and returns focus to the trigger
//              that opened it (ignored if another handler already consumed
//              the key via preventDefault)
//   Tab bridge while open (the panel is not adjacent to the trigger in DOM):
//              Tab on the trigger -> first panel link
//              Shift+Tab on the first link -> the trigger
//              Tab on the last link -> closes (reason "focusout") and focuses
//              the tabbable element after the trigger in DOM order (the
//              trigger itself if there is none)
//              Shift+Tab on the trigger closes (reason "focusout") and moves
//              to the tabbable element before the trigger in DOM order,
//              skipping the flyout root, so it does not depend on where the
//              root is rendered (native behaviour if there is none)
//   focusout   focus moving to an element outside both the root and the
//              opening trigger closes (no focus change; the user already
//              moved). Trigger <-> panel moves never close.
//   outside    pointerdown outside the root and outside any menu trigger
//              closes
//
// The no-JS floor is the mobile drawer {% bw_nav %} tree, not this panel
// (BR-BW-HTMX-001). Without Alpine the root stays cloaked/hidden.

import { dispatch } from "./overlay_shared.js";

export default function navFlyout() {
  return {
    isOpen: false,
    activeKey: null,

    _onTriggerClick: null,
    _onOutsidePointerDown: null,
    _onFocusOut: null,
    _onKeyDown: null,
    _trigger: null,
    _pendingTrigger: null,

    init() {
      this._onTriggerClick = (event) => {
        const trigger = event.target.closest("[data-bw-nav-menu-trigger]");
        if (!trigger) return;
        event.preventDefault();
        const key = trigger.getAttribute("data-bw-nav-menu-trigger");
        if (!key) return;
        // Remember the element actually used (keyboard activation arrives as
        // a click too), so duplicate or hidden rails cannot misdirect focus.
        this._pendingTrigger = trigger;
        this.toggle(key, "trigger");
        this._pendingTrigger = null;
      };
      document.addEventListener("click", this._onTriggerClick);

      this._onOutsidePointerDown = (event) => {
        if (!this.isOpen) return;
        const target = event.target;
        if (!(target instanceof Element)) return;
        if (this.$el.contains(target)) return;
        if (target.closest("[data-bw-nav-menu-trigger]")) return;
        this.close("outside");
      };
      document.addEventListener("pointerdown", this._onOutsidePointerDown);

      this._onFocusOut = (event) => {
        if (!this.isOpen) return;
        const next = event.relatedTarget;
        // null means focus left the document (window blur, Tab out to browser
        // chrome) or landed on a non-focusable surface; outside pointerdown
        // handles clicks, so leave those alone.
        if (!(next instanceof Element)) return;
        if (this.$el.contains(next)) return;
        const trigger = this._activeTrigger();
        if (trigger && trigger.contains(next)) return;
        const from = event.target;
        if (!(from instanceof Element)) return;
        if (!this.$el.contains(from) && !(trigger && trigger.contains(from))) return;
        this.close("focusout");
      };
      document.addEventListener("focusout", this._onFocusOut);

      this._onKeyDown = (event) => {
        if (!this.isOpen || event.key !== "Tab" || event.defaultPrevented) return;
        if (event.altKey || event.ctrlKey || event.metaKey) return;
        const trigger = this._activeTrigger();
        const links = this._panelLinks();
        const target = event.target;
        if (!trigger || !links.length || !(target instanceof Element)) return;
        if (!event.shiftKey && trigger.contains(target)) {
          event.preventDefault();
          const first = links[0];
          if (first.getClientRects().length) {
            first.focus();
            return;
          }
          // The panel is not displayed yet: Alpine applies x-show after
          // open() returns, so a Tab pressed in the same tick as Enter would
          // focus a display:none link and do nothing (icvoss/brickwork#304).
          // Focus it once the panel renders; if it still cannot take focus,
          // fall through to the next tabbable after the trigger, so Tab is
          // never swallowed.
          this.$nextTick(() => {
            first.focus();
            if (document.activeElement === first) return;
            const next = this._tabbableAfter(trigger);
            if (next) {
              this.close("focusout");
              next.focus();
            }
          });
        } else if (event.shiftKey && trigger.contains(target)) {
          const prev = this._tabbableBefore(trigger);
          if (!prev) return;
          event.preventDefault();
          this.close("focusout");
          prev.focus();
        } else if (event.shiftKey && target === links[0]) {
          event.preventDefault();
          trigger.focus();
        } else if (!event.shiftKey && target === links[links.length - 1]) {
          event.preventDefault();
          const next = this._tabbableAfter(trigger) || trigger;
          this.close("focusout");
          next.focus();
        }
      };
      document.addEventListener("keydown", this._onKeyDown);
    },

    destroy() {
      if (this._onTriggerClick) {
        document.removeEventListener("click", this._onTriggerClick);
      }
      if (this._onOutsidePointerDown) {
        document.removeEventListener("pointerdown", this._onOutsidePointerDown);
      }
      if (this._onFocusOut) {
        document.removeEventListener("focusout", this._onFocusOut);
      }
      if (this._onKeyDown) {
        document.removeEventListener("keydown", this._onKeyDown);
      }
    },

    open(key, reason = "programmatic") {
      if (!key) return;
      this._syncTriggers(key);
      this._trigger = this._pendingTrigger || this._findTrigger(key);
      this.activeKey = key;
      this.isOpen = true;
      dispatch(this.$el, "bw:flyout:open", { key });
      void reason;
    },

    close(reason = "programmatic") {
      if (!this.isOpen && this.activeKey === null) return;
      const key = this.activeKey;
      const trigger = reason === "escape" ? this._activeTrigger() : null;
      this.isOpen = false;
      this.activeKey = null;
      this._syncTriggers(null);
      this._trigger = null;
      if (trigger) trigger.focus();
      dispatch(this.$el, "bw:flyout:close", { key, reason });
    },

    toggle(key, reason = "trigger") {
      if (this.isOpen && this.activeKey === key) {
        this.close(reason);
        return;
      }
      this.open(key, reason);
    },

    _activeTrigger() {
      if (!this.activeKey) return null;
      if (this._trigger && this._trigger.isConnected) return this._trigger;
      return this._findTrigger(this.activeKey);
    },

    // Programmatic open has no clicked element: prefer a visible trigger.
    _findTrigger(key) {
      const matches = Array.from(
        document.querySelectorAll("[data-bw-nav-menu-trigger]"),
      ).filter((btn) => btn.getAttribute("data-bw-nav-menu-trigger") === key);
      return matches.find((btn) => btn.getClientRects().length > 0) || matches[0] || null;
    },

    _panelLinks() {
      const panel = Array.from(this.$el.querySelectorAll("[data-bw-flyout-panel]")).find(
        (el) => el.getAttribute("data-bw-flyout-panel") === this.activeKey,
      );
      return panel ? Array.from(panel.querySelectorAll("a[href]")) : [];
    },

    // First tabbable element after `trigger` in DOM order, outside the flyout
    // root and the trigger itself. Positive tabindex ordering is not modelled.
    _tabbableAfter(trigger) {
      return this._tabbables(trigger, Node.DOCUMENT_POSITION_FOLLOWING)[0] || null;
    },

    // Last tabbable element before `trigger` in DOM order (same exclusions).
    _tabbableBefore(trigger) {
      return this._tabbables(trigger, Node.DOCUMENT_POSITION_PRECEDING).pop() || null;
    },

    _tabbables(trigger, position) {
      const selector =
        "a[href], button, input, select, textarea, summary, [tabindex], [contenteditable='true']";
      return Array.from(document.querySelectorAll(selector)).filter((el) => {
        if (el === trigger || trigger.contains(el) || this.$el.contains(el)) return false;
        if (el.contains(trigger)) return false;
        if (!(trigger.compareDocumentPosition(el) & position)) return false;
        if (el.disabled || el.closest("[inert]")) return false;
        const tabindex = el.getAttribute("tabindex");
        if (tabindex !== null && Number(tabindex) < 0) return false;
        if (el.getClientRects().length === 0) return false;
        return getComputedStyle(el).visibility !== "hidden";
      });
    },

    _syncTriggers(activeKey) {
      document.querySelectorAll("[data-bw-nav-menu-trigger]").forEach((btn) => {
        const key = btn.getAttribute("data-bw-nav-menu-trigger");
        btn.setAttribute("aria-expanded", key === activeKey ? "true" : "false");
      });
    },
  };
}
