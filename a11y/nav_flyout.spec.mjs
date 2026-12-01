// {% bw_flyout %} keyboard model (icvoss/django-brickwork#791, upstream
// icvoss/brickwork#289): the WAI-ARIA APG disclosure navigation pattern, not a
// menu. Nothing else exercises nav_flyout.js, so this suite is the only proof
// that the Tab bridge, Escape focus return and focusout close actually run.
//
// Loads nav-flyout-js-<theme>.html (a11y/generate_fixtures.py): the real rail
// trigger and flyout panel under real Alpine + bwNavFlyout, with the flyout
// root rendered after <main> (away from the rail, as documented), so the
// trigger and the panel are NOT adjacent in the DOM and only the bridge puts
// them in one tab sequence.
//
//   DOM order: #before-rail, Home, [Channels trigger], Settings, #in-main,
//              then the flyout root (Email, SMS, Push once open).

import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { fileURLToPath, pathToFileURL } from "node:url";
import { dirname, join } from "node:path";

const HERE = dirname(fileURLToPath(import.meta.url));
const fx = (name) => pathToFileURL(join(HERE, "fixtures", name)).href;
const THEMES = ["light", "dark"];
const WCAG_TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];

// The fixture imports Alpine and the compiled bundle as ES modules from
// file://, which Chromium blocks by default; scoped to this file only, as
// theme_switch.spec.mjs does.
test.use({ launchOptions: { args: ["--allow-file-access-from-files"] } });

const trigger = (page) =>
  page.locator("[data-bw-nav-menu-trigger='fx-nf-channels']");
const panel = (page) => page.locator("#bw-flyout-fx-nf-channels");
const panelLink = (page, name) => panel(page).getByRole("link", { name });
const focusedText = (page) =>
  page.evaluate(() => document.activeElement?.textContent?.trim() ?? "");

async function boot(page, theme) {
  await page.goto(fx(`nav-flyout-js-${theme}.html`));
  await page.waitForFunction(() => !!window.Alpine);
  // Alpine removes x-cloak from the flyout root once bwNavFlyout has initialised
  await page.waitForFunction(
    () =>
      !!document.querySelector(".bw-flyout") &&
      !document.querySelector(".bw-flyout[x-cloak]"),
  );
}

for (const theme of THEMES) {
  test.describe(`nav flyout keyboard model (${theme})`, () => {
    test.beforeEach(async ({ page }) => {
      await boot(page, theme);
    });

    test("trigger is a disclosure button and the panel is a labelled nav with no menu roles", async ({
      page,
    }) => {
      await expect(trigger(page)).toHaveAttribute(
        "aria-controls",
        "bw-flyout-fx-nf-channels",
      );
      await expect(trigger(page)).toHaveAttribute("aria-expanded", "false");
      await expect(trigger(page)).not.toHaveAttribute("aria-haspopup", /.*/);
      await expect(panel(page)).toHaveJSProperty("tagName", "NAV");
      await expect(panel(page)).toHaveAttribute("aria-label", "Channels");
      await expect(
        page.locator('[role="menu"], [role="menuitem"]'),
      ).toHaveCount(0);
      // closed: the panel is not exposed
      await expect(panel(page)).toBeHidden();
    });

    test("Enter opens the panel and focus stays on the trigger", async ({
      page,
    }) => {
      await trigger(page).focus();
      await page.keyboard.press("Enter");
      await expect(trigger(page)).toHaveAttribute("aria-expanded", "true");
      await expect(panel(page)).toBeVisible();
      await expect(trigger(page)).toBeFocused();
    });

    test("Space also opens it", async ({ page }) => {
      await trigger(page).focus();
      await page.keyboard.press("Space");
      await expect(trigger(page)).toHaveAttribute("aria-expanded", "true");
      await expect(panel(page)).toBeVisible();
      await expect(trigger(page)).toBeFocused();
    });

    test("Tab from the trigger enters the panel even though it is far away in the DOM", async ({
      page,
    }) => {
      await trigger(page).focus();
      await page.keyboard.press("Enter");
      // The panel's links only take focus once Alpine has un-hidden the panel
      // (x-show applies on the next microtask, not inside the click handler),
      // so wait on what a user can see before tabbing into it.
      await expect(panelLink(page, "Email")).toBeVisible();
      await page.keyboard.press("Tab");
      await expect(panelLink(page, "Email")).toBeFocused();
      // the panel stays open while focus moves within it
      await page.keyboard.press("Tab");
      await expect(panelLink(page, "SMS")).toBeFocused();
      await expect(panel(page)).toBeVisible();
    });

    test("Shift+Tab on the first panel link returns to the trigger", async ({
      page,
    }) => {
      await trigger(page).focus();
      await page.keyboard.press("Enter");
      // The panel's links only take focus once Alpine has un-hidden the panel
      // (x-show applies on the next microtask, not inside the click handler),
      // so wait on what a user can see before tabbing into it.
      await expect(panelLink(page, "Email")).toBeVisible();
      await page.keyboard.press("Tab");
      await expect(panelLink(page, "Email")).toBeFocused();
      await page.keyboard.press("Shift+Tab");
      await expect(trigger(page)).toBeFocused();
      await expect(trigger(page)).toHaveAttribute("aria-expanded", "true");
      await expect(panel(page)).toBeVisible();
    });

    test("Tab past the last panel link closes it and moves to the element after the trigger", async ({
      page,
    }) => {
      await trigger(page).focus();
      await page.keyboard.press("Enter");
      // The panel's links only take focus once Alpine has un-hidden the panel
      // (x-show applies on the next microtask, not inside the click handler),
      // so wait on what a user can see before tabbing into it.
      await expect(panelLink(page, "Email")).toBeVisible();
      await page.keyboard.press("Tab");
      await page.keyboard.press("Tab");
      await page.keyboard.press("Tab");
      await expect(panelLink(page, "Push")).toBeFocused();
      await page.keyboard.press("Tab");
      await expect(trigger(page)).toHaveAttribute("aria-expanded", "false");
      await expect(panel(page)).toBeHidden();
      // the next tabbable after the trigger in DOM order is the rail's Settings link
      expect(await focusedText(page)).toBe("Settings");
    });

    test("Shift+Tab on the trigger closes it and moves to the element before the trigger", async ({
      page,
    }) => {
      await trigger(page).focus();
      await page.keyboard.press("Enter");
      await expect(panel(page)).toBeVisible();
      await page.keyboard.press("Shift+Tab");
      await expect(trigger(page)).toHaveAttribute("aria-expanded", "false");
      await expect(panel(page)).toBeHidden();
      expect(await focusedText(page)).toBe("Home");
    });

    test("Escape from inside the panel closes it and returns focus to the trigger", async ({
      page,
    }) => {
      await trigger(page).focus();
      await page.keyboard.press("Enter");
      // The panel's links only take focus once Alpine has un-hidden the panel
      // (x-show applies on the next microtask, not inside the click handler),
      // so wait on what a user can see before tabbing into it.
      await expect(panelLink(page, "Email")).toBeVisible();
      await page.keyboard.press("Tab");
      await expect(panelLink(page, "Email")).toBeFocused();
      await page.keyboard.press("Escape");
      await expect(panel(page)).toBeHidden();
      await expect(trigger(page)).toHaveAttribute("aria-expanded", "false");
      await expect(trigger(page)).toBeFocused();
    });

    test("Escape on the trigger itself closes it and keeps focus there", async ({
      page,
    }) => {
      await trigger(page).focus();
      await page.keyboard.press("Enter");
      await page.keyboard.press("Escape");
      await expect(panel(page)).toBeHidden();
      await expect(trigger(page)).toBeFocused();
    });

    test("Enter on the open trigger toggles it closed", async ({ page }) => {
      await trigger(page).focus();
      await page.keyboard.press("Enter");
      await expect(panel(page)).toBeVisible();
      await page.keyboard.press("Enter");
      await expect(panel(page)).toBeHidden();
      await expect(trigger(page)).toHaveAttribute("aria-expanded", "false");
    });

    test("moving focus to an unrelated element closes it (focusout)", async ({
      page,
    }) => {
      await trigger(page).focus();
      await page.keyboard.press("Enter");
      await expect(panel(page)).toBeVisible();
      await page.locator("#in-main").focus();
      await expect(panel(page)).toBeHidden();
      await expect(trigger(page)).toHaveAttribute("aria-expanded", "false");
      // focus was already moved by the user; the close must not steal it back
      await expect(page.locator("#in-main")).toBeFocused();
    });

    test("closed panel links are not in the tab order", async ({ page }) => {
      await page.locator("#before-rail").focus();
      const seen = [];
      for (let i = 0; i < 4; i += 1) {
        await page.keyboard.press("Tab");
        seen.push(await focusedText(page));
      }
      expect(seen).toEqual(["Home", "Channels", "Settings", "A link in main"]);
    });

    test("axe finds no WCAG 2.2 AA violations with the panel open", async ({
      page,
    }) => {
      await trigger(page).focus();
      await page.keyboard.press("Enter");
      await expect(panel(page)).toBeVisible();
      const results = await new AxeBuilder({ page })
        .withTags(WCAG_TAGS)
        .analyze();
      expect(results.violations).toEqual([]);
    });
  });
}
