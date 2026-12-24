import { expect, it } from "vitest";
import { LANGUAGES, THEMES, pageName, pickLanguage } from "../src/names.js";
import { clampPage, clock, fit, isSnowy, renderBar, skyFor, textWidth, type BarState } from "../src/renderer.js";
const base: BarState = { now: new Date("2027-02-10T13:05:00"), page: 1, pages: 5, name: "", color: 0, theme: "tavern", language: "fr", hour12: false, snow: true };
it("12 and 24-hour clock", () => {
	const at = (t: string, h12: boolean) => Object.values(clock(new Date(`2027-02-10T${t}:00`), h12)).join(" ").trim();
	expect(["00:05", "11:59", "12:00", "13:05"].map((t) => at(t, true))).toEqual(["12:05 AM", "11:59 AM", "12:00 PM", "1:05 PM"]);
	expect(["00:05", "13:05"].map((t) => at(t, false))).toEqual(["00:05", "13:05"]);
	expect(renderBar({ ...base, hour12: true }, {})).toContain(">PM<");
	expect(renderBar(base, {})).not.toContain(">PM<");
});
it("language: choice, then Stream Deck, then English", () => {
	expect([pickLanguage("auto", "de"), pickLanguage("es", "de"), pickLanguage(undefined, "zh_CN"), pickLanguage("auto", "fr_FR")]).toEqual(["de", "es", "en", "fr"]);
	expect(LANGUAGES.map((l) => pageName("tavern", l, 5))).toEqual(["Tavern", "Taverne", "Taverne", "Taberna"]);
	expect(pageName("tavern", "es", 9)).toBe("Página 9");
});
it("no built-in name is cut or reaches the clock", () => {
	for (const theme of THEMES) for (const language of LANGUAGES) for (let page = 1; page <= 10; page++) {
		const svg = renderBar({ ...base, theme, language, page, pages: 10, now: new Date("2027-02-10T20:08:00") }, {});
		expect(svg).not.toContain("…");
		expect(svg).toContain(`>${pageName(theme, language, page)}<`);
	}
});
it("custom names: long, special characters", () => {
	const f = fit("Georgia", "Un nom vraiment beaucoup trop long", 90, 16.5, 10);
	expect(f.value.endsWith("…")).toBe(true);
	expect(textWidth("Georgia", f.size, f.value)).toBeLessThanOrEqual(90);
	expect(renderBar({ ...base, name: `<a & "b">` }, {})).toContain("&lt;a &amp; &quot;b&quot;&gt;");
});
it("bad settings, sky, season", () => {
	expect([clampPage("3"), clampPage("x"), clampPage(0), clampPage(99)]).toEqual([3, 1, 1, 10]);
	expect([5, 6, 9, 18, 21].map(skyFor)).toEqual(["night", "dawn", "day", "dusk", "night"]);
	expect(["2026-12-15", "2026-12-16", "2027-01-20", "2027-02-01", "2027-02-02", "2027-07-01"].map((d) => isSnowy(new Date(`${d}T12:00`)))).toEqual([false, true, true, true, false, false]);
});
