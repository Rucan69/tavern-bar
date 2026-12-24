"use strict";
const TEXTS = {
	en: { thisPage: "This page", page: "Page number", pages: "Total pages", name: "Name", nameHint: "Leave empty for the theme's own name.", color: "Color", auto: "Automatic", colorN: "Color", allPages: "All pages", theme: "Theme", tavern: "Tavern", elf: "Elven forest", dwarf: "Dwarven forge", camp: "War camp", castle: "Royal citadel", crypt: "Frozen crypt", hours: "Clock", h24: "24-hour", h12: "12-hour (AM/PM)", language: "Page names", snow: "Snow", on: "On", off: "Off", snowHint: "From December 16 to February 1." },
	fr: { thisPage: "Cette page", page: "Numéro de page", pages: "Pages en tout", name: "Nom", nameHint: "Laisser vide pour le nom prévu par le thème.", color: "Couleur", auto: "Automatique", colorN: "Couleur", allPages: "Toutes les pages", theme: "Thème", tavern: "Taverne", elf: "Forêt elfique", dwarf: "Forge naine", camp: "Camp de guerre", castle: "Citadelle royale", crypt: "Crypte gelée", hours: "Horloge", h24: "24 heures", h12: "12 heures (AM/PM)", language: "Noms des pages", snow: "Neige", on: "Oui", off: "Non", snowHint: "Du 16 décembre au 1er février." },
	de: { thisPage: "Diese Seite", page: "Seitennummer", pages: "Seiten gesamt", name: "Name", nameHint: "Leer lassen für den Namen des Themas.", color: "Farbe", auto: "Automatisch", colorN: "Farbe", allPages: "Alle Seiten", theme: "Thema", tavern: "Taverne", elf: "Elfenwald", dwarf: "Zwergenschmiede", camp: "Kriegslager", castle: "Königsburg", crypt: "Eisgruft", hours: "Uhr", h24: "24 Stunden", h12: "12 Stunden (AM/PM)", language: "Seitennamen", snow: "Schnee", on: "Ein", off: "Aus", snowHint: "Vom 16. Dezember bis 1. Februar." },
	es: { thisPage: "Esta página", page: "N.º de página", pages: "Total de páginas", name: "Nombre", nameHint: "Déjalo vacío para usar el nombre del tema.", color: "Color", auto: "Automático", colorN: "Color", allPages: "Todas las páginas", theme: "Tema", tavern: "Taberna", elf: "Bosque élfico", dwarf: "Forja enana", camp: "Campamento de guerra", castle: "Ciudadela real", crypt: "Cripta helada", hours: "Reloj", h24: "24 horas", h12: "12 horas (AM/PM)", language: "Nombres", snow: "Nieve", on: "Sí", off: "No", snowHint: "Del 16 de diciembre al 1 de febrero." },
};
const DEFAULTS = { page: "1", pages: "5", name: "", color: "0", theme: "tavern", hours: "auto", language: "auto", snow: "on" };
const byId = (id) => document.getElementById(id);
const store = { page: {}, shared: {} };
let socket, uuid;

function build(t) {
	document.querySelectorAll("[data-t]").forEach((el) => { el.textContent = t[el.dataset.t]; });
	const numbers = Array.from({ length: 10 }, (_, i) => [String(i + 1), String(i + 1)]);
	const options = {
		page: numbers,
		pages: numbers,
		color: [["0", t.auto], ...[1, 2, 3, 4, 5].map((n) => [String(n), `${t.colorN} ${n}`])],
		theme: ["tavern", "elf", "dwarf", "camp", "castle", "crypt"].map((k) => [k, t[k]]),
		hours: [["auto", t.auto], ["24", t.h24], ["12", t.h12]],
		language: [["auto", t.auto], ["en", "English"], ["fr", "Français"], ["de", "Deutsch"], ["es", "Español"]],
		snow: [["on", t.on], ["off", t.off]],
	};
	for (const [id, list] of Object.entries(options)) byId(id).replaceChildren(...list.map(([value, label]) => new Option(label, value)));
}
function show(scope) {
	document.querySelectorAll(`[data-scope="${scope}"]`).forEach((el) => {
		if (el === document.activeElement && el.id === "name") return; // do not disturb typing
		el.value = String(store[scope][el.id] ?? DEFAULTS[el.id]);
	});
}
function save(el) {
	const scope = el.dataset.scope;
	store[scope] = { ...store[scope], [el.id]: el.value };
	socket?.send(JSON.stringify({ event: scope === "page" ? "setSettings" : "setGlobalSettings", context: uuid, payload: store[scope] }));
}
// Called by Stream Deck.
window.connectElgatoStreamDeckSocket = (port, context, registerEvent, info, actionInfo) => {
	uuid = context;
	const language = String(JSON.parse(info).application.language || "en").slice(0, 2);
	document.documentElement.lang = TEXTS[language] ? language : "en";
	build(TEXTS[language] ?? TEXTS.en);
	store.page = JSON.parse(actionInfo).payload.settings ?? {};
	show("page");
	show("shared");
	socket = new WebSocket(`ws://127.0.0.1:${port}`);
	socket.onopen = () => {
		socket.send(JSON.stringify({ event: registerEvent, uuid }));
		socket.send(JSON.stringify({ event: "getGlobalSettings", context: uuid }));
	};
	socket.onmessage = (msg) => {
		const { event, payload } = JSON.parse(msg.data);
		const scope = { didReceiveSettings: "page", didReceiveGlobalSettings: "shared" }[event];
		if (scope) { store[scope] = payload.settings ?? {}; show(scope); }
	};
};
document.querySelectorAll("[data-scope]").forEach((el) => el.addEventListener(el.id === "name" ? "input" : "change", () => save(el)));
