export const LANGUAGES = ["en", "fr", "de", "es"] as const;
export type Language = (typeof LANGUAGES)[number];
export const THEMES = ["tavern", "elf", "dwarf", "camp", "castle", "crypt"] as const;
export type Theme = (typeof THEMES)[number];

/** Default page names. Pages without a name of their own show "Page 9". */
const NAMES: Record<Theme, Record<Language, string[]>> = {
	tavern: {
		en: ["Inn", "Satchels", "Battle", "Village", "Tavern", "Quests", "Forge", "Market"],
		fr: ["Auberge", "Sacoches", "Combat", "Village", "Taverne", "Quêtes", "Forge", "Marché"],
		de: ["Gasthof", "Taschen", "Kampf", "Dorf", "Taverne", "Aufträge", "Schmiede", "Markt"],
		es: ["Posada", "Alforjas", "Combate", "Aldea", "Taberna", "Misiones", "Forja", "Mercado"],
	},
	elf: {
		en: ["Glade", "Pouch", "Hunt", "Grove", "Spring", "Moon", "Trail", "Treetops"],
		fr: ["Clairière", "Besace", "Chasse", "Bosquet", "Source", "Lune", "Sentier", "Cimes"],
		de: ["Lichtung", "Beutel", "Jagd", "Hain", "Quelle", "Mond", "Pfad", "Wipfel"],
		es: ["Claro", "Zurrón", "Caza", "Arboleda", "Manantial", "Luna", "Sendero", "Copas"],
	},
	dwarf: {
		en: ["Great hall", "Chests", "Hammer", "Mine", "Brewery", "Runes", "Anvil", "Treasure"],
		fr: ["Grand hall", "Coffres", "Marteau", "Mine", "Brasserie", "Runes", "Enclume", "Trésor"],
		de: ["Halle", "Truhen", "Hammer", "Mine", "Brauerei", "Runen", "Amboss", "Schatz"],
		es: ["Gran salón", "Cofres", "Martillo", "Mina", "Cervecería", "Runas", "Yunque", "Tesoro"],
	},
	camp: {
		en: ["Camp", "Loot", "Assault", "Totems", "Campfire", "Drums", "Arena", "Raid"],
		fr: ["Camp", "Butin", "Assaut", "Totems", "Feu de camp", "Tambours", "Arène", "Raid"],
		de: ["Lager", "Beute", "Angriff", "Totems", "Lagerfeuer", "Trommeln", "Arena", "Raubzug"],
		es: ["Campamento", "Botín", "Asalto", "Tótems", "Hoguera", "Tambores", "Arena", "Incursión"],
	},
	castle: {
		en: ["Throne", "Armory", "Siege", "Court", "Banquet", "Archives", "Tower", "Ramparts"],
		fr: ["Trône", "Armurerie", "Siège", "Cour", "Banquet", "Archives", "Donjon", "Remparts"],
		de: ["Thron", "Rüstkammer", "Belagerung", "Hof", "Bankett", "Archiv", "Turm", "Wehrgang"],
		es: ["Trono", "Armería", "Asedio", "Corte", "Banquete", "Archivo", "Torre", "Murallas"],
	},
	crypt: {
		en: ["Crypt", "Relics", "Terror", "Graveyard", "Altar", "Hexes", "Abyss", "Catacombs"],
		fr: ["Crypte", "Reliques", "Terreur", "Cimetière", "Autel", "Maléfices", "Abîme", "Catacombes"],
		de: ["Gruft", "Relikte", "Schrecken", "Friedhof", "Altar", "Flüche", "Abgrund", "Katakomben"],
		es: ["Cripta", "Reliquias", "Terror", "Cementerio", "Altar", "Maleficios", "Abismo", "Catacumbas"],
	},
};
const PAGE: Record<Language, string> = { en: "Page", fr: "Page", de: "Seite", es: "Página" };

export function pickLanguage(choice: unknown, app: string): Language {
	const wanted = choice && choice !== "auto" ? String(choice) : app;
	return LANGUAGES.find((l) => wanted.toLowerCase().startsWith(l)) ?? "en";
}
export const pickTheme = (choice: unknown): Theme => THEMES.find((t) => t === choice) ?? "tavern";

export function pageName(theme: Theme, language: Language, page: number): string {
	return NAMES[theme][language][page - 1] ?? `${PAGE[language]} ${page}`;
}
