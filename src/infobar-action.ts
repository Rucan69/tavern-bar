import streamDeck, { action, SingletonAction, type DidReceiveSettingsEvent, type WillAppearEvent, type WillDisappearEvent } from "@elgato/streamdeck";
import * as fs from "node:fs";
import * as path from "node:path";
import { fileURLToPath } from "node:url";
import { pickLanguage, pickTheme } from "./names.js";
import { clampPage, renderBar, type Art } from "./renderer.js";

/** Settings of one Infobar, so of one page of the profile. */
export type PageSettings = { page?: number | string; pages?: number | string; name?: string; color?: number | string };
/** Settings shared by every page. */
export type SharedSettings = { theme?: string; language?: string; hours?: string; snow?: string };

function loadArt(): Art {
	const art: Record<string, string> = {};
	const dir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "imgs", "art");
	try {
		for (const f of fs.readdirSync(dir)) {
			if (f.endsWith(".png")) art[f.slice(0, -4)] = `data:image/png;base64,${fs.readFileSync(path.join(dir, f)).toString("base64")}`;
		}
	} catch (err) {
		streamDeck.logger.error("Cannot read the artwork:", err);
	}
	return art;
}
/** True when the computer's regional settings use a 12-hour clock. */
function systemUses12h(): boolean {
	return new Intl.DateTimeFormat(undefined, { hour: "numeric" }).resolvedOptions().hour12 === true;
}

@action({ UUID: "com.rucan69.tavernbar.infobar" })
export class InfobarAction extends SingletonAction<PageSettings> {
	private readonly art = loadArt();
	private readonly auto12h = systemUses12h();
	private readonly settings = new Map<string, PageSettings>();
	private readonly lastSvg = new Map<string, string>();
	private shared: SharedSettings = {};
	private timer: ReturnType<typeof setInterval> | null = null;

	public async setShared(shared: SharedSettings): Promise<void> {
		this.shared = shared ?? {};
		await this.paint();
	}

	public override async onWillAppear(ev: WillAppearEvent<PageSettings>): Promise<void> {
		if (!ev.action.isNeoInfobar()) return;
		this.settings.set(ev.action.id, ev.payload.settings ?? {});
		this.lastSvg.delete(ev.action.id);
		await ev.action.setFeedbackLayout("layouts/infobar.json");
		this.timer ??= setInterval(() => void this.paint(), 1000);
		await this.paint();
	}
	public override onWillDisappear(ev: WillDisappearEvent<PageSettings>): void {
		this.settings.delete(ev.action.id);
		this.lastSvg.delete(ev.action.id);
		if (this.settings.size === 0 && this.timer) {
			clearInterval(this.timer);
			this.timer = null;
		}
	}
	public override async onDidReceiveSettings(ev: DidReceiveSettingsEvent<PageSettings>): Promise<void> {
		this.settings.set(ev.action.id, ev.payload.settings ?? {});
		await this.paint();
	}

	private async paint(): Promise<void> {
		for (const item of this.actions) {
			if (!item.isNeoInfobar()) continue;
			const s = this.settings.get(item.id) ?? {};
			const pages = clampPage(s.pages, 10, 5);
			const svg = renderBar(
				{
					now: new Date(),
					pages,
					page: clampPage(s.page, pages),
					name: String(s.name ?? "").slice(0, 40),
					color: Number(s.color) || 0,
					theme: pickTheme(this.shared.theme),
					language: pickLanguage(this.shared.language, streamDeck.info.application.language),
					hour12: this.shared.hours === "12" || (this.shared.hours !== "24" && this.auto12h),
					snow: this.shared.snow !== "off",
				},
				this.art,
			);
			if (this.lastSvg.get(item.id) === svg) continue;
			this.lastSvg.set(item.id, svg);
			try {
				await item.setFeedback({ canvas: `data:image/svg+xml;base64,${Buffer.from(svg, "utf8").toString("base64")}` });
			} catch (err) {
				this.lastSvg.delete(item.id);
				streamDeck.logger.error("Cannot draw the Infobar:", err);
			}
		}
	}
}
