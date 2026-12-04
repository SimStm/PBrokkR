// Help > Leave feedback: name, e-mail, kind, a 1-5 star rating and comments, plus optional "liked" / "disliked"
// fields. The page posts to the local server (POST /api/feedback), which relays only the fields the author's
// feedback API accepts (pbrgen/feedback.py).
import { el, openDialog } from "./dialogs.js";
import { language, t } from "./i18n.js";

export const FEEDBACK_TYPES = ["general", "bug", "feature", "suggestion", "complaint", "other"];
const LIMITS = { name: 120, comment: 2000, liked: 1000, disliked: 1000 };
const CONTACT_KEY = "pbrokkr.feedback.contact";  // name and e-mail, kept on this computer only
const EMAIL = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;

function remembered() {
  try { return JSON.parse(localStorage.getItem(CONTACT_KEY)) || {}; } catch { return {}; }
}
function remember(name, email) {
  try { localStorage.setItem(CONTACT_KEY, JSON.stringify({ name, email })); } catch { /* private window */ }
}

// One logical submission = one Idempotency-Key (a UUID v4). A retry after a network error, a 429 or a 5xx reuses
// it, so the API never stores the same feedback twice; after a refusal (400) nothing was stored and a new key is used.
function newKey() {
  if (crypto.randomUUID) return crypto.randomUUID();
  const b = crypto.getRandomValues(new Uint8Array(16));
  b[6] = (b[6] & 0x0f) | 0x40; b[8] = (b[8] & 0x3f) | 0x80;
  const h = [...b].map((x) => x.toString(16).padStart(2, "0")).join("");
  return `${h.slice(0, 8)}-${h.slice(8, 12)}-${h.slice(12, 16)}-${h.slice(16, 20)}-${h.slice(20)}`;
}

function textField(id, label, limit, { area = false, rows = 4, value = "", type = "text", required = false } = {}) {
  const input = area
    ? el("textarea", { id, rows, maxLength: limit, value, spellcheck: true })
    : el("input", { id, type, maxLength: limit, value, spellcheck: false });
  if (required) input.required = true;
  const count = area ? el("span", { class: "muted small counter" }) : null;
  const update = () => { if (count) count.textContent = `${input.value.length} / ${limit}`; };
  input.addEventListener("input", update);
  update();
  const head = el("span", { class: "label" }, label, required ? el("span", { class: "req", textContent: " *" }) : null);
  return { input, node: el("label", { class: "field" }, head, input, count) };
}

export function feedbackDialog({ version }) {
  const contact = remembered();
  let key = newKey();
  let rating = 0;
  let note, sendButton;
  const name = textField("fb-name", t("feedback.name"), LIMITS.name, { value: contact.name || "", required: true });
  const email = textField("fb-email", t("feedback.email"), 254, { value: contact.email || "", type: "email", required: true });
  const comment = textField("fb-comment", t("feedback.comment"), LIMITS.comment, { area: true, rows: 5, required: true });
  const liked = textField("fb-liked", t("feedback.liked"), LIMITS.liked, { area: true, rows: 3 });
  const disliked = textField("fb-disliked", t("feedback.disliked"), LIMITS.disliked, { area: true, rows: 3 });
  const type = el("select", { id: "fb-type" }, ...FEEDBACK_TYPES.map((value) =>
    el("option", { value, textContent: t(`feedback.type.${value}`) })));

  const stars = el("div", { class: "stars", id: "fb-stars", role: "radiogroup" });
  const starButtons = [1, 2, 3, 4, 5].map((value) => {
    const button = el("button", { type: "button", class: "star", textContent: "★", title: t(`feedback.star.${value}`) });
    button.setAttribute("role", "radio");
    button.setAttribute("aria-label", t(`feedback.star.${value}`));
    button.dataset.value = value;
    button.addEventListener("click", () => setRating(value));
    button.addEventListener("mouseenter", () => paint(value));
    return button;
  });
  stars.addEventListener("mouseleave", () => paint(rating));
  stars.append(...starButtons);
  const ratingLabel = el("span", { class: "muted small", id: "fb-rating-label" });
  function paint(upTo) { starButtons.forEach((b, i) => b.classList.toggle("on", i < upTo)); }
  function setRating(value) {
    rating = value;
    paint(value);
    starButtons.forEach((b, i) => b.setAttribute("aria-checked", String(i + 1 === value)));
    ratingLabel.textContent = t(`feedback.star.${value}`);
  }

  const extra = el("div", { class: "form", id: "fb-extra", hidden: true }, liked.node, disliked.node);
  const toggle = el("input", { type: "checkbox", id: "fb-more", onchange: () => { extra.hidden = !toggle.checked; } });

  function problem() {
    if (!name.input.value.trim()) return ["name", name.input];
    if (!EMAIL.test(email.input.value.trim())) return ["email", email.input];
    if (!rating) return ["rating", starButtons[0]];
    if (!comment.input.value.trim()) return ["comment", comment.input];
    return null;
  }

  function show(text, kind = "error") { note.textContent = text; note.className = `${kind} small`; note.hidden = !text; }

  async function send() {
    const bad = problem();
    if (bad) { show(t(`feedback.error.${bad[0]}`)); bad[1].focus(); return undefined; }
    const body = {
      key, type: type.value, rating, name: name.input.value.trim(), email: email.input.value.trim(),
      comment: comment.input.value.trim(),
      liked: toggle.checked ? liked.input.value.trim() : "", disliked: toggle.checked ? disliked.input.value.trim() : "",
      locale: language() === "pt" ? "pt-BR" : "en",
    };
    sendButton.disabled = true;
    show(t("feedback.sending"), "muted");
    try {
      const response = await fetch("/api/feedback", { method: "POST", headers: { "Content-Type": "application/json" },
                                                       body: JSON.stringify(body) });
      const data = await response.json().catch(() => ({ error: "server" }));
      if (response.ok) { remember(body.name, body.email); return { sent: true, status: data.status }; }
      if (response.status === 400) key = newKey();  // refused: nothing stored, the next try is a new submission
      const code = data.error || "server";
      let text = t(`feedback.error.${code}`, { after: data.retry_after || "?" });
      if (text === `feedback.error.${code}`) text = t("feedback.error.server");
      show(data.detail ? `${text} (${data.detail})` : text);
      return undefined;
    } catch {
      show(t("feedback.error.offline"));
      return undefined;
    } finally {
      sendButton.disabled = false;
    }
  }

  return openDialog({
    title: t("feedback.title"), id: "feedback-dialog",
    build: () => {
      note = el("div", { class: "error small", id: "fb-note", hidden: true });
      queueMicrotask(() => {
        sendButton = document.getElementById("fb-send");
        (name.input.value ? (email.input.value ? type : email.input) : name.input).focus();
      });
      return el("div", { class: "form feedback" },
        el("p", { class: "muted small", textContent: t("feedback.intro") }),
        el("div", { class: "fb-two" }, name.node, email.node),
        el("label", { class: "field" }, el("span", { class: "label", textContent: t("feedback.type") }), type),
        el("div", { class: "field" },
          el("span", { class: "label" }, t("feedback.rating"), el("span", { class: "req", textContent: " *" })),
          el("div", { class: "stars-row" }, stars, ratingLabel)),
        comment.node,
        el("label", { class: "check-line" }, toggle, el("span", { textContent: t("feedback.more") })),
        extra,
        el("p", { class: "muted small", textContent: t("feedback.privacy", { version }) }),
        note);
    },
    buttons: [
      { label: t("dlg.cancel"), value: null },
      { label: t("feedback.send"), primary: true, id: "fb-send", run: send },
    ],
  });
}
