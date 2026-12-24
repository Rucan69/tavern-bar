import streamDeck from "@elgato/streamdeck";
import { InfobarAction, type SharedSettings } from "./infobar-action.js";

const infobar = new InfobarAction();
streamDeck.actions.registerAction(infobar);
streamDeck.settings.onDidReceiveGlobalSettings<SharedSettings>((ev) => void infobar.setShared(ev.settings));
await streamDeck.connect();
await infobar.setShared(await streamDeck.settings.getGlobalSettings<SharedSettings>());
