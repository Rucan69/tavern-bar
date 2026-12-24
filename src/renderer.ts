import { WIDTHS } from "./widths.js";
import { pageName, type Language, type Theme } from "./names.js";

export type Art = Readonly<Record<string, string>>;
export interface BarState {
	now: Date;
	page: number;
	pages: number;
	name: string;
	/** 1 to 5, or 0 for one colour per page. */
	color: number;
	theme: Theme;
	language: Language;
	hour12: boolean;
	snow: boolean;
}

interface Look {
	name: string;
	time: string;
	on: string;
	off: string;
	line: string;
	/** Page marker, as a polygon in a square from -1 to 1. */
	mark: readonly (readonly [number, number])[];
}
const FONT = "Georgia"; // on every Windows and Mac
const GEM = [[0, -1], [1, 0], [0, 1], [-1, 0]] as const;
const LOOKS: Record<Theme, Look> = {
	tavern: { name: "#FFD36B", time: "#FFF1CC", on: "#FFD36B", off: "#1A120A", line: "#A9803F", mark: GEM },
	elf: { name: "#C9F7B4", time: "#F2FFF4", on: "#B6F58C", off: "#0C1F1C", line: "#7FB59C", mark: [[0, -1.1], [0.6, -0.4], [0.68, 0.2], [0.35, 0.75], [0, 1.1], [-0.35, 0.75], [-0.68, 0.2], [-0.6, -0.4]] },
	dwarf: { name: "#FFB65C", time: "#FFF0DC", on: "#FF9A2E", off: "#1C1816", line: "#A39A90", mark: [[-0.45, -0.9], [0.45, -0.9], [0.9, 0], [0.45, 0.9], [-0.45, 0.9], [-0.9, 0]] },
	camp: { name: "#FFC48A", time: "#FFF0D6", on: "#FF6A3C", off: "#200C08", line: "#C79A68", mark: [[-0.85, -0.85], [0.85, -0.85], [0.35, 0.3], [0, 1.1], [-0.35, 0.3]] },
	castle: { name: "#FFE08A", time: "#FFFFFF", on: "#FFD75E", off: "#0E1430", line: "#C9A24A", mark: [[-0.85, -0.9], [0.85, -0.9], [0.85, 0.2], [0, 1], [-0.85, 0.2]] },
	crypt: { name: "#A9F5E6", time: "#EEFBFF", on: "#7DF5DC", off: "#0A1424", line: "#7FA6C4", mark: [[0, -1.2], [0.6, -0.35], [0.45, 0.8], [0, 1.1], [-0.45, 0.8], [-0.6, -0.35]] },
};

export function skyFor(hour: number): "dawn" | "day" | "dusk" | "night" {
	if (hour >= 6 && hour < 9) return "dawn";
	if (hour >= 9 && hour < 18) return "day";
	if (hour >= 18 && hour < 21) return "dusk";
	return "night";
}
/** 16 December to 1 February, both included. */
export function isSnowy(d: Date): boolean {
	return (d.getMonth() === 11 && d.getDate() >= 16) || d.getMonth() === 0 || (d.getMonth() === 1 && d.getDate() === 1);
}

export function textWidth(font: string, size: number, value: string): number {
	let sum = 0;
	for (const c of value) sum += WIDTHS[font]?.[c] ?? 1000;
	return (sum * size) / 1000;
}
/** Shrinks the text, then cuts it, so that it never reaches the clock. */
export function fit(font: string, value: string, max: number, size: number, min: number): { size: number; value: string } {
	const full = textWidth(font, size, value);
	if (full <= max) return { size, value };
	const smaller = Math.floor(((size * max) / full) * 2) / 2;
	if (smaller >= min) return { size: smaller, value };
	const chars = [...value];
	while (chars.length > 1 && textWidth(font, min, `${chars.join("").trimEnd()}…`) > max) chars.pop();
	return { size: min, value: `${chars.join("").trimEnd()}…` };
}
export function clock(d: Date, hour12: boolean): { time: string; suffix: string } {
	const h = d.getHours();
	const mm = String(d.getMinutes()).padStart(2, "0");
	return hour12 ? { time: `${h % 12 || 12}:${mm}`, suffix: h < 12 ? "AM" : "PM" } : { time: `${String(h).padStart(2, "0")}:${mm}`, suffix: "" };
}
export const clampPage = (v: unknown, max = 10, fallback = 1): number => {
	const n = Math.round(Number(v));
	return Number.isFinite(n) && n >= 1 ? Math.min(max, n) : fallback;
};

const escape = (s: string) => s.replace(/[\u0000-\u001f]/g, " ").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

export function renderBar(s: BarState, art: Art): string {
	const look = LOOKS[s.theme];
	const tone = s.color >= 1 && s.color <= 5 ? s.color : ((s.page - 1) % 5) + 1;
	const image = (key: string, w: number) => (art[key] ? `<image x="0" y="0" width="${w}" height="50" href="${art[key]}"/>` : "");
	const text = (x: number, y: number, size: number, color: string, value: string, anchor: string) => {
		const draw = (dx: number, fill: string) =>
			`<text x="${x + dx}" y="${y + dx}" font-family="${FONT}" font-weight="bold" font-size="${size}" text-anchor="${anchor}" fill="${fill}">${escape(value)}</text>`;
		return draw(1, "#000000") + draw(0, color);
	};
	const out = [image(`${s.theme}-bg-${tone}`, 232)];
	if (s.snow && isSnowy(s.now)) out.push(image("snow", 232));
	out.push(image(`${s.theme}-dial-${skyFor(s.now.getHours())}`, 50));

	const { time, suffix } = clock(s.now, s.hour12);
	const timeSize = 25;
	out.push(text(222, suffix ? 27 : 33, timeSize, look.time, time, "end"));
	if (suffix) out.push(text(222, 43, 9.5, look.on, suffix, "end"));

	const room = 222 - textWidth(FONT, timeSize, time) - 6 - 54;
	const name = fit(FONT, s.name.trim() || pageName(s.theme, s.language, s.page), room, 16.5, 10);
	out.push(text(54, 25, name.size, look.name, name.value, "start"));

	if (s.pages > 1) {
		const step = Math.min(14, (room - 12) / (s.pages - 1));
		for (let i = 0; i < s.pages; i++) {
			const cx = +(60 + i * step).toFixed(1);
			const on = i === s.page - 1;
			const r = Math.min(on ? 5.5 : 4.5, step * (on ? 0.5 : 0.36));
			const points = look.mark.map(([x, y]) => `${+(cx + x * r).toFixed(2)},${+(36 + y * r).toFixed(2)}`).join(" ");
			out.push(`<polygon points="${points}" fill="${on ? look.on : look.off}" stroke="${on ? "#FFFFFF" : look.line}" stroke-width="1"/>`);
		}
	}
	return `<svg xmlns="http://www.w3.org/2000/svg" width="232" height="50" viewBox="0 0 232 50">${out.join("")}</svg>`;
}
