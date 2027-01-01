<div align="center">

# 🔌 omxconsole

**Download, run and share MAX models.**

### [👉 See the cover](https://abhisheksreesaila.github.io/omxcode/omxconsole.html) · [⬇ Linux](https://github.com/abhisheksreesaila/omxcode/releases/download/gallery-apps/omxconsole-linux-x86_64.tar.gz) · [⬇ Mac](https://github.com/abhisheksreesaila/omxcode/releases/download/gallery-apps/omxconsole-mac-arm64.zip)

![platform](https://img.shields.io/badge/platform-Linux%20%C2%B7%20Mac-555) ![MAX](https://img.shields.io/badge/runs%20on-Modular%20MAX-0d7d70)

</div>

## 💡 Why

MAX already serves models well. omxconsole is the convenience around it: it finds models on Hugging Face and downloads them,
keeps every model behind one local URL with a key per app, and measures them. Private, and offline once a model is downloaded.

## ✨ What it does

- 🔎 **Find and download.** Search Hugging Face by name. It checks that MAX supports the model's architecture before any weights come down; downloads resume where they stopped and are checked against the Hub's file sizes.
- 💬 **Chat.** Every model has a Chat tab.
- 🔌 **One endpoint.** Every model behind `http://127.0.0.1:11435/v1` (chat, completions, embeddings, models). A model starts on its first request and unloads after 5 idle minutes.
- ✅ **Ready means it answered.** After a download the app starts the model and asks it a first question; the Ready card comes after the reply.
- 🔑 **One key per app.** Shown once, stored only as a hash; revoke one and only that app stops.
- ⏱️ **Benchmarks.** A 512-token prompt, 128 tokens back, five timed runs through the same endpoint your apps use.

## 🚀 Try it

- **Mac** (Apple Silicon): download, unzip, open. It is signed and checked by Apple. MAX needs Xcode, free in the App Store.
- **Linux** (x86_64, GTK 4): download, unpack, `./omxconsole`.

Press **Install MAX** the first time (about 1 GB, from Modular), add a model, and open its Chat tab.

Then point any OpenAI client at `http://127.0.0.1:11435/v1` with a key from the Keys page. 🎉

## 🧱 Inside

All [omxcode](https://github.com/abhisheksreesaila/omxcode): the app (GTK on Linux, AppKit on the Mac) and `consoled`, a Mojo
service the app starts beside itself and stops when it closes. MAX runs the models. Source:
[examples/console](https://github.com/abhisheksreesaila/omxcode/tree/main/examples/console) and
[examples/consoled](https://github.com/abhisheksreesaila/omxcode/tree/main/examples/consoled).

## 📄 Licence

MIT. MAX and Mojo are Modular's; omxlabs is independent. Part of [omxlabs](https://omxlabs.tech/).
