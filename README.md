# Tavern Bar

Fantasy themes for the Infobar of the Stream Deck Neo. Free and open source.

*[Version française plus bas](#en-français)*

![Tavern Bar](docs/1-thumbnail.png)

The bar shows the time, the name of the current page and page markers. Its dial moves from dawn to day, dusk and night.

- Six themes: tavern, elven forest, dwarven forge, war camp, royal citadel, frozen crypt
- 12-hour or 24-hour clock, or follow your computer
- Page names in English, French, German and Spanish, or type your own
- Up to 10 pages, with one color per page or the color you choose
- Snow from December 16 to February 1, which you can turn off
- No account and no network connection

![Six themes](docs/2-themes.png)

## Install

You need a Stream Deck Neo and Stream Deck 7.6 or later.

1. Download `com.rucan69.tavernbar.streamDeckPlugin` from the [latest release](../../releases/latest).
2. Double-click it and accept the installation in Stream Deck.
3. Drag **Themed Infobar** onto the Infobar of each page.
4. On each page, set the page number and the total number of pages. Stream Deck does not tell plugins which page is showing.
5. Choose the theme, clock and language once: they apply to every page.

Developed and used on Windows. The plugin should also run on macOS 13 or later, but nobody has tested it there yet.

## Pictures

| Time of day | Languages and names | Snow |
|---|---|---|
| ![Time of day](docs/3-day.png) | ![Languages](docs/4-languages.png) | ![Snow](docs/5-snow.png) |

## Build

Node.js 24 is required.

```
npm ci
npm test
npm run build
npm run pack
```

`npm run pack` creates the installable file. To redraw the artwork, run `python3 scripts/make-art.py` (needs `numpy`, `Pillow` and `cairocffi`).

| File | Contents |
|---|---|
| `src/names.ts` | Themes, languages and page names |
| `src/renderer.ts` | Drawing of the bar |
| `src/infobar-action.ts` | Link with Stream Deck |
| `com.rucan69.tavernbar.sdPlugin/ui/` | Settings panel |

Corrections to the German and Spanish names are welcome: no native speaker has reviewed them.

## Made with AI

The concept, direction and testing are by Rucan69. The code, artwork, translations and pictures were made with Claude, an AI assistant.

## License

[MIT](LICENSE). This project is not affiliated with Elgato or Corsair.

---

## En français

Tavern Bar habille la barre du Stream Deck Neo aux couleurs de l'héroïque fantasy. Elle affiche l'heure, le nom de la page et des repères de page, avec un cadran qui suit l'aube, le jour, le crépuscule et la nuit.

Il faut un Stream Deck Neo et Stream Deck 7.6 ou plus récent.

1. Télécharge `com.rucan69.tavernbar.streamDeckPlugin` dans la [dernière version](../../releases/latest).
2. Double-clique dessus et accepte l'installation dans Stream Deck.
3. Glisse **Infobar à thème** sur la barre de chaque page.
4. Sur chaque page, règle son numéro et le nombre total de pages.
5. Choisis le thème, l'horloge et la langue une seule fois : ils valent pour toutes les pages.
